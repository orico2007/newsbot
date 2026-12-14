"""Lab run 219, POST HOC checks on C (champion dips with a pocket pivot in the prior N sessions): neighbouring N, what the
volume test adds, placebo thinning, symbol halves, and size-neutral tilts. 2026 sealed. python3 lab_pocket2.py"""
import random
import lab, sweep, challenger, research
import lab_filteraudit as FA
from lab_atrext import port, span
from lab_dipthermo import clip_tilt
import lab_pocket as P

def main():
    AS, ctx = sweep.load_all()
    champ = [t for t in challenger.live_like(AS, ctx) if t["t"][:4] <= "2025"]
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if t["t"][:4] <= "2025"]
    idx = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    def flags(T, back, fn): return [any(fn(AS[t["sym"]], j) for j in range(max(0, idx[t["sym"]][t["t"]] - back), idx[t["sym"]][t["t"]])) for t in T]
    piv = lambda A, j: P.pivot(A, j) is not None
    def both(name, f):
        port(None, [t for t, x in zip(champ, f) if x], name + " with")
        port(None, [t for t, x in zip(champ, f) if not x], name + " without")
    print("== neighbouring lookbacks")
    for back in (5, 15, 30, 50, 60, 80): both(f"pivot {back}d", flags(champ, back, piv))
    print("== controls, 40d: same price pattern without the volume test / volume spike on an up day without the price pattern")
    both("price pattern only", flags(champ, 40, lambda A, j: P.pivot(A, j, volume=False) is not None))
    def volonly(A, j):
        down = [A["v"][k] for k in range(j - 10, j) if A["c"][k] < A["c"][k - 1]]
        return j > 10 and A["c"][j] > A["c"][j - 1] and bool(down) and A["v"][j] > max(down)
    f = flags(champ, 40, volonly); print("volume test only: flagged", sum(f), "of", len(f), "(flags nearly everything)")
    both("40d return > 0", [AS[t["sym"]]["c"][idx[t["sym"]][t["t"]]] > AS[t["sym"]]["c"][idx[t["sym"]][t["t"]] - 40] for t in champ])
    f40 = flags(champ, 40, piv)
    print("== per signal (flat size, before slot limits)")
    g = flags(flat, 40, piv)
    for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
        for x in (True, False):
            v = [t for t, y in zip(flat, g) if y == x and a <= t["t"][:4] <= b]
            s = research.stat(v); print(f"  {lbl} pivot={x} n={s['n']} win={s['win']} avg={s['avg_pct']} PF={s['pf_pct']}")
    keep = [t for t, x in zip(champ, f40) if x]; rng = random.Random(219)
    print("placebo, whole entry days, share of random thinnings beaten (keep 40d):", FA.placebo(keep, champ, True, seed=rng.randint(0, 9999)))
    syms = sorted(AS)
    for k in range(3):
        rnd = random.Random(k); half = set(rnd.sample(syms, len(syms) // 2))
        for nm, s in (("A", half), ("B", set(syms) - half)):
            for x in (True, False):
                v = [t for t, y in zip(champ, f40) if y == x and t["sym"] in s]
                r = research.stat(v); print(f"  split {k}{nm} pivot={x} n={r['n']} avg={r['avg_pct']} PF={r['pf_pct']}")
    print("== size tilts, 40d")
    p = sum(g) / len(g)
    for hi, lo in ((1.25, 0.75), (1.25, round((1 - 1.25 * p) / (1 - p), 2)), (1.5, 1.0), (1.25, 1.0)):
        port(None, [dict(t, pnl_pct=clip_tilt(t["pnl_pct"], q["pnl_pct"], x, hi, lo)) for t, q, x in zip(champ, flat, f40)], f"tilt {hi}/{lo}")
    print("share of champion signals with a pivot in 40d:", round(p, 2))

if __name__ == "__main__":
    main()
