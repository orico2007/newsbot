"""Lab run 177 (2026-12-09): ULTIMATE OSCILLATOR (Williams 7/14/28) and ELDER FORCE INDEX(2) of the stock, plus SPY's Ultimate Oscillator,
as skip filters / size tilt of the live champion (web-seeded by search hits only, not fetched, unverified:
https://quantifiedstrategies.substack.com/p/ultimate-oscillator-indicator-trading ; own translation).
Features at signal bar i: uo = 100*(4*A7+2*A14+A28)/7 with Ak = sum(close-truelow)/sum(truerange) over k bars;
  fi = 2-day EMA of (c-c_prev)*volume divided by (50d mean volume * c[i]) (volume-weighted 2d price push, scale free);
  suo = SPY uo on the signal date. Pre-registered: 6 skip rules (skip low/high tercile) picked on 2021-23 PF, confirmed 2024-25;
early pick tried as 1.25x/0.75x tilt times the live tilt, clipped 0.5-1.5x. 2026 not used for the choice. Backtest only."""
import datetime
import lab, sweep, challenger
from lab_52wh import row
from lab_retrace import tilt


def uo(h, l, c, i):
    if i is None or i < 29: return None
    bp = [c[k] - min(l[k], c[k - 1]) for k in range(i - 27, i + 1)]
    tr = [max(h[k], c[k - 1]) - min(l[k], c[k - 1]) for k in range(i - 27, i + 1)]
    def a(n):
        t = sum(tr[-n:]); return sum(bp[-n:]) / t if t > 0 else None
    x = (a(7), a(14), a(28))
    if None in x: return None
    return 100 * (4 * x[0] + 2 * x[1] + x[2]) / 7

def force2(c, v, i):
    if i is None or i < 51: return None
    f = [(c[k] - c[k - 1]) * v[k] for k in range(i - 9, i + 1)]
    e = f[0]
    for x in f[1:]: e = e * (1 / 3) + x * (2 / 3) if False else e + (2 / 3) * (x - e)
    m = sum(v[i - 49:i + 1]) / 50
    return e / (m * c[i]) if m > 0 else None

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    sh, sl, sc = [b["h"] for b in spy], [b["l"] for b in spy], [b["c"] for b in spy]
    SPR = {b["t"][:10]: uo(sh, sl, sc, k) for k, b in enumerate(spy)}
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT
    import portfolio_test as PT; PT.gate_ok = challenger.gate2
    flat = challenger.live_like(AS, ctx, tilt=False); tl = challenger.live_like(AS, ctx)
    IX = {s: {d[:10]: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    F, T = [], []
    for f, t in zip(flat, tl):
        s = t["sym"]; A = AS[s]; i = IX[s].get(t["t"][:10])
        a = uo(A["h"], A["l"], A["c"], i); e = force2(A["c"], A["v"], i); m = SPR.get(t["t"][:10])
        if a is None or e is None or m is None: continue
        F.append(f); T.append(dict(t, _pr=a, _wr=e, _spr=m))
    print("trades with features:", len(T), "of", len(tl))
    row("CHAMPION (tilted)", T, kw, cut)
    Q = {}
    for k in ("_pr", "_wr", "_spr"):
        v = sorted(t[k] for t in T); Q[k] = (v[len(v) // 3], v[2 * len(v) // 3])
        print(f"{k} terciles {Q[k][0]:.3f}/{Q[k][1]:.3f}")
        for nm, keep in (("low", lambda t, k=k: t[k] <= Q[k][0]), ("mid", lambda t, k=k: Q[k][0] < t[k] <= Q[k][1]),
                         ("high", lambda t, k=k: t[k] > Q[k][1])):
            row(f"  bucket {k} {nm}", [t for t in T if keep(t)], kw, cut)
    RULES = []
    for k in ("_pr", "_wr", "_spr"):
        RULES.append((f"skip low {k}", lambda t, k=k: t[k] > Q[k][0]))
        RULES.append((f"skip high {k}", lambda t, k=k: t[k] <= Q[k][1]))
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
    print("variants tried: 6 skip rules + 1 tilt = 7 (run177)")

SPY_UO_CUT = 55.956   # upper tercile of SPY Ultimate Oscillator over the 396 live-like signals (run 177)

def variant(AS, ctx):
    """Champion trade list minus signals taken when SPY's Ultimate Oscillator (7/14/28) is above SPY_UO_CUT (tracked by challenger.py)."""
    spy = lab.load_bars()["SPY"]
    sh, sl, sc = [b["h"] for b in spy], [b["l"] for b in spy], [b["c"] for b in spy]
    M = {b["t"][:10]: uo(sh, sl, sc, k) for k, b in enumerate(spy)}
    return [t for t in challenger.live_like(AS, ctx) if M.get(t["t"][:10]) is not None and M[t["t"][:10]] <= SPY_UO_CUT]
