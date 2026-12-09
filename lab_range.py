"""Lab run 176 (2026-12-09): MULTI-HORIZON RANGE POSITION and WEEKLY-SAMPLED RSI as skip filters / size tilt of the live champion
(web-seeded: Quantpedia/Algomatic multi-day pullback pages surfaced by search, not fetched, unverified; own translation).
Features at signal bar i (known at the close):
  pr50 = (c[i]-min(l[i-49..i]))/(max(h)-min(l)) of the last 50 bars (Williams %R(50) position; 0 = at the 10-week low)
  wrsi = RSI(3) of the closes sampled every 5 bars ending at i (c[i], c[i-5], ... 4 weekly steps): weekly-bar oversold context
  wret = weekly step: c[i]/c[i-5]-1 not used; only pr50 and wrsi, plus SPY pr50 on the signal date (market context)
Pre-registered: 6 skip rules (skip low/high tercile of each) picked on 2021-23 PF, confirmed 2024-25; early pick tried as a
1.25x/0.75x tilt multiplied into the live tilt, clipped 0.5-1.5x. 2026 not used for the choice. Backtest only."""
import datetime
import lab, sweep, challenger
from lab_52wh import row
from lab_retrace import tilt

def range_pos(h, l, c, i, n=50):
    if i is None or i < n - 1: return None
    hi = max(h[i - n + 1:i + 1]); lo = min(l[i - n + 1:i + 1])
    return (c[i] - lo) / (hi - lo) if hi > lo else None

def weekly_rsi(c, i, steps=4, step=5):
    """RSI over `steps` weekly-sampled changes ending at bar i (Wilder-free simple averages), or None."""
    if i is None or i - steps * step < 0: return None
    p = [c[i - (steps - k) * step] for k in range(steps + 1)]
    g = sum(max(p[k + 1] - p[k], 0) for k in range(steps)); d = sum(max(p[k] - p[k + 1], 0) for k in range(steps))
    return 100.0 if d == 0 and g > 0 else (50.0 if d == 0 else 100 - 100 / (1 + g / d))

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]; last = spy[-1]["t"][:10]
    sh, sl, sc = [b["h"] for b in spy], [b["l"] for b in spy], [b["c"] for b in spy]
    SPR = {b["t"][:10]: range_pos(sh, sl, sc, k) for k, b in enumerate(spy)}
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    kw = challenger.DEF_PORT
    import portfolio_test as PT; PT.gate_ok = challenger.gate2
    flat = challenger.live_like(AS, ctx, tilt=False); tl = challenger.live_like(AS, ctx)
    IX = {s: {d[:10]: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    F, T = [], []
    for f, t in zip(flat, tl):
        s = t["sym"]; A = AS[s]; i = IX[s].get(t["t"][:10])
        a = range_pos(A["h"], A["l"], A["c"], i); e = weekly_rsi(A["c"], i); m = SPR.get(t["t"][:10])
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
    print("variants tried: 6 skip rules + 1 tilt = 7 (run176)")
