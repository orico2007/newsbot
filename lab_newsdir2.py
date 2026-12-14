"""Lab run 220, POST HOC follow-up: the pre-set idea came out backwards (dips after a DOWN news day did better). Tilt the
reverse way and see whether that survives a random-halves check. Not a pre-registered test.
    python3 lab_newsdir2.py"""
import random, statistics
import lab, sweep, challenger
import portfolio_test as PT
import lab_newsdir as N
from lab_52wh import row
from lab_dipthermo import clip_tilt

AS, ctx = sweep.load_all(); kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2; cut = "2025-01-01"
sealed = lambda T: [t for t in T if t["t"][:4] <= "2025"]
live = sealed(challenger.live_like(AS, ctx)); flat = sealed(challenger.live_like(AS, ctx, tilt=False))
idx = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
EV = {s: N.news_days(A) for s, A in AS.items()}
D = [N.last_dir(EV[t["sym"]], idx[t["sym"]][t["t"]]) for t in live]
for big, small in ((1.25, 0.75), (1.25, 0.86)):
    X = [t if not d else dict(t, pnl_pct=clip_tilt(t["pnl_pct"], f["pnl_pct"], d < 0, big, small)) for t, f, d in zip(live, flat, D)]
    row(f"reverse tilt DOWN {big} / UP {small}", X, kw, cut)
syms = sorted(AS); rng = random.Random(220); higher = 0
for k in range(6):
    half = set(rng.sample(syms, len(syms) // 2))
    for part in (half, set(syms) - half):
        down = [f["pnl_pct"] for f, d in zip(flat, D) if d < 0 and f["sym"] in part]
        up = [f["pnl_pct"] for f, d in zip(flat, D) if d > 0 and f["sym"] in part]
        higher += statistics.mean(down) > statistics.mean(up)
        print(f"half {k}: DOWN n={len(down)} avg={statistics.mean(down):+.2f} | UP n={len(up)} avg={statistics.mean(up):+.2f}")
print(f"DOWN beats UP in {higher} of 12 symbol halves")
