"""Lab run 168 robustness checks (post hoc): oscillator thresholds, size-tilt forms, summation trend, overlap with the RSI2 breadth filter. Backtest only."""
import datetime, lab, sweep, challenger
from lab_mcclellan import *
AS, ctx = sweep.load_all(); S = lab.load_bars()["SPY"]
cut = (datetime.date.fromisoformat(S[-1]["t"][:10]) - datetime.timedelta(days=365)).isoformat()
M = mcclellan(ad_series(AS)); kw = challenger.DEF_PORT
flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if t["t"][:4] <= "2025"]; tl = challenger.stack3cap(flat)
osc = lambda t: M.get(t["t"][:10], (0, 0))[0]
for th in (0, -10, -15, -19, -25, -30, -40):
    row(f"skip osc > {th}", [t for t in tl if osc(t) <= th], kw, cut)
row("tilt 0.75x if osc>-19 else 1.25x", tilt(flat, tl, lambda t: 0.75 if osc(t) > -19 else 1.25), kw, cut)
row("tilt 0.5x if osc>-19 else 1.0x", tilt(flat, tl, lambda t: 0.5 if osc(t) > -19 else 1.0), kw, cut)
row("tilt 0.5x if osc>-19 else 1.25x", tilt(flat, tl, lambda t: 0.5 if osc(t) > -19 else 1.25), kw, cut)
# summation index relative to 20d-ago (trend in breadth)
ds = sorted(M); idx = {d: k for k, d in enumerate(ds)}
sd = lambda t: (lambda k: M[ds[k]][1] - M[ds[k-20]][1] if k and k >= 20 else 0)(idx.get(t["t"][:10], 0))
row("skip summation 20d change > 0", [t for t in tl if sd(t) <= 0], kw, cut)
# flat (no live tilt) skip, to see the filter alone
row("flat ref", flat, kw, cut); row("flat skip osc>-19", [t for t in flat if osc(t) <= -19], kw, cut)
from lab_breadth import breadth_series
B = breadth_series(AS); br = lambda t: B.get(t["t"][:10], (0, 0))[0]
import statistics
print("corr osc vs breadth on signals:", round(statistics.correlation([osc(t) for t in tl], [br(t) for t in tl]), 2))
for th in (.15, .20, .25):
    row(f"skip breadth < {th}", [t for t in tl if br(t) >= th], kw, cut)
    k = sum(br(t) >= th for t in tl); s = sorted(tl, key=osc)[:k]
    row(f"  same count lowest osc ({k})", sorted(s, key=lambda t: t["t"]), kw, cut)
# year-by-year trade counts removed by osc>-10
from collections import Counter
print("removed by osc>-10 per year:", Counter(t["t"][:4] for t in tl if osc(t) > -10))
