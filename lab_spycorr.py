"""Lab run 173 (2026-12-08): the stock's CORRELATION WITH SPY (daily returns) before the signal, as skip filter / size tilt of
the live champion (own idea; no stock-vs-SPY correlation or R^2 feature in the log: run 42 was correlation between open
positions, beta runs 8/161 mixed correlation with volatility). Hypothesis: a dip in a stock that normally moves with the market
is a market-driven dip that reverts; a dip in a stock that moves on its own (low correlation) is stock-specific news that may not.
Features at signal bar i, measured on sessions i-N..i-1 (signal day excluded, all known at the close):
  rho60  = Pearson correlation of the stock's and SPY's daily close-to-close returns over 60 sessions
  rho250 = the same over 250 sessions
Pre-registered: 4 skip rules (skip low / high tercile of rho60 and of rho250) picked on 2021-23 PF of the tilted champion,
confirmed on 2024-25; the early pick then tried as a 1.25x/0.75x size tilt multiplied into the live tilt, clipped 0.5-1.5x.
2026 not used for the choice. Backtest only; no live behavior."""
import datetime
import lab, sweep, challenger
from lab_52wh import row
from lab_retrace import tilt

def rets(c, a, b):
    """daily close-to-close returns for bars a..b-1 (return of bar k = c[k]/c[k-1]-1)."""
    return [c[k] / c[k - 1] - 1 for k in range(a, b)]

def pearson(x, y):
    n = len(x)
    if n < 3 or n != len(y): return None
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x); syy = sum((b - my) ** 2 for b in y)
    return None if sxx <= 0 or syy <= 0 else sxy / (sxx * syy) ** .5

def corr_spy(A, i, spy_close_by_date, n):
    """correlation of the stock's returns with SPY over sessions i-n..i-1 (dates aligned), or None."""
    if i is None or i - n - 1 < 0: return None
    xs, ys = [], []
    for k in range(i - n, i):
        d0, d1 = A["t"][k - 1][:10], A["t"][k][:10]
        s0, s1 = spy_close_by_date.get(d0), spy_close_by_date.get(d1)
        if s0 is None or s1 is None or A["c"][k - 1] <= 0: continue
        xs.append(A["c"][k] / A["c"][k - 1] - 1); ys.append(s1 / s0 - 1)
    return pearson(xs, ys) if len(xs) >= 0.9 * n else None

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    SP = {b["t"][:10]: b["c"] for b in spy}
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT
    import portfolio_test as PT; PT.gate_ok = challenger.gate2
    flat = challenger.live_like(AS, ctx, tilt=False); tl = challenger.live_like(AS, ctx)
    IX = {s: {d[:10]: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    F, T = [], []
    for f, t in zip(flat, tl):
        A = AS[t["sym"]]; i = IX[t["sym"]].get(t["t"][:10])
        r60, r250 = corr_spy(A, i, SP, 60), corr_spy(A, i, SP, 250)
        if r60 is None or r250 is None: continue
        F.append(f); T.append(dict(t, _r60=r60, _r250=r250))
    print("trades with features:", len(T), "of", len(tl))
    row("CHAMPION (tilted)", T, kw, cut)
    a = sorted(t["_r60"] for t in T); b = sorted(t["_r250"] for t in T)
    a1, a2 = a[len(a) // 3], a[2 * len(a) // 3]; b1, b2 = b[len(b) // 3], b[2 * len(b) // 3]
    print(f"rho60 terciles {a1:.3f}/{a2:.3f} (median {a[len(a)//2]:.3f}); rho250 terciles {b1:.3f}/{b2:.3f}")
    for nm, keep in (("rho60 low third", lambda t: t["_r60"] <= a1), ("rho60 mid", lambda t: a1 < t["_r60"] <= a2),
                     ("rho60 high third", lambda t: t["_r60"] > a2), ("rho250 low third", lambda t: t["_r250"] <= b1),
                     ("rho250 mid", lambda t: b1 < t["_r250"] <= b2), ("rho250 high third", lambda t: t["_r250"] > b2)):
        row("  bucket " + nm, [t for t in T if keep(t)], kw, cut)
    RULES = [("skip low rho60 (low third)", lambda t: t["_r60"] > a1),
             ("skip high rho60 (high third)", lambda t: t["_r60"] <= a2),
             ("skip low rho250 (low third)", lambda t: t["_r250"] > b1),
             ("skip high rho250 (high third)", lambda t: t["_r250"] <= b2)]
    early = lambda t: "2021" <= t["t"][:4] <= "2023"; late = lambda t: "2024" <= t["t"][:4] <= "2025"
    E = {}
    row("early 21-23 ref", [t for t in T if early(t)], kw, cut); row("late 24-25 ref", [t for t in T if late(t)], kw, cut)
    for nm, keep in RULES:
        E[nm] = row("early " + nm, [t for t in T if early(t) and keep(t)], kw, cut)["pf_pct"]
        row("late  " + nm, [t for t in T if late(t) and keep(t)], kw, cut)
        row("full  " + nm, [t for t in T if keep(t)], kw, cut)
    pick = max(E, key=E.get); keep = dict(RULES)[pick]
    print("EARLY PICK:", pick, E[pick])
    TT = tilt(F, T, keep)
    row("TILT 1.25/0.75 on early pick (clipped with live tilt)", TT, kw, cut)
    for en, f in (("early", early), ("late", late)):
        row(f"TILT early pick, {en}", [u for u, t in zip(TT, T) if f(t)], kw, cut)
    print("variants tried: 4 skip rules + 1 tilt = 5 (run173)")
