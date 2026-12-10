"""Lab run 187 robustness checks for lab_washage (diagnostics only, nothing is selected here). `python3 lab_washage2.py 2026`
runs the one-time 2026 look at the frozen primary tilt and the frozen "skip age 1" filter."""
import random, statistics, sys
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row
from lab_washage import washout_state
import lab_filteraudit as FA
from lab_breadth import breadth_series
from lab_sector import feats
from lab_dipthermo import clip_tilt

def trades(AS, ctx, thr=0.10):
    """live trade list (tilted) with _flat pnl and washout age at breadth threshold `thr`."""
    B = breadth_series(AS); days = sorted(B)
    S = dict(zip(days, washout_state([B[d][0] >= thr for d in days])))
    flat = FA.build(AS, FA.raw_signals(AS, ctx, B, feats(AS))); T = challenger.stack3cap(flat)
    return [dict(t, _flat=f["pnl_pct"], age=S[t["t"]][0]) for t, f in zip(T, flat)]

def tilted(T, on):
    return [dict(t, pnl_pct=clip_tilt(t["pnl_pct"], t["_flat"], on(t))) for t in T]

def variant(AS, ctx):
    """challenger.py row: size 1.25x when the washout is at least in its 2nd session, else 0.75x."""
    return tilted(trades(AS, ctx), lambda t: t["age"] >= 2)

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2; kw = challenger.DEF_PORT; cut = "2025-01-01"
    ALL = trades(AS, ctx); old = lambda t: t["age"] >= 2
    if sys.argv[1:] == ["2026"]:
        T = [t for t in ALL if t["t"][:4] == "2026"]
        for nm, X in (("champion", T), ("primary tilt", tilted(T, old)), ("skip age 1", [t for t in T if old(t)])):
            row("2026 " + nm, X, kw, "2026-01-01")
        for nm, v in (("age 1", [t for t in T if not old(t)]), ("age 2+", [t for t in T if old(t)])):
            print(f"2026 flat {nm}: n={len(v)} days={len({t['t'] for t in v})} avg={statistics.mean(t['_flat'] for t in v):+.2f} "
                  f"win={100 * sum(t['_flat'] > 0 for t in v) / len(v):.1f}")
        sys.exit()
    T = [t for t in ALL if t["t"][:4] <= "2025"]
    print("== flat avg per signal by year, age 1 vs 2+ (days)")
    for y in "2021 2022 2023 2024 2025".split():
        out = []
        for ok in (lambda t: not old(t), old):
            v = [t for t in T if t["t"][:4] == y and ok(t)]
            out.append((len(v), len({t["t"] for t in v}), round(statistics.mean(t["_flat"] for t in v), 2) if v else None))
        print(" ", y, "age1", out[0], "age2+", out[1])
    day = {}
    for t in T:
        if t["age"] == 1: day.setdefault(t["t"], []).append(t["_flat"])
    worst = sorted(day, key=lambda d: sum(day[d]))[:4]
    print("age-1 entry days:", len(day), "negative-sum days:", sum(sum(v) < 0 for v in day.values()))
    print("worst age-1 days:", [(d, len(day[d]), round(sum(day[d]), 1)) for d in worst])
    print("\n== drop the 1..3 worst age-1 days from BOTH champion and tilt")
    for k in (1, 2, 3):
        X = [t for t in T if t["t"] not in worst[:k]]
        row(f"champion minus {k}", X, kw, cut); row(f"tilt minus {k}", tilted(X, old), kw, cut)
    print("\n== neighbouring washout thresholds used only to date the episode")
    for thr in (0.05, 0.08, 0.12, 0.15):
        X = [t for t in trades(AS, ctx, thr) if t["t"][:4] <= "2025"]
        for nm, V in (("tilt", tilted(X, old)), ("skip", [t for t in X if old(t)])):
            row(f"thr {thr} {nm}", V, kw, cut)
            row("   2021-23", [t for t in V if t["t"][:4] <= "2023"], kw, cut)
    print("\n== day-shuffled flags (1000 draws): share of draws at least as good as the real rule")
    ds = sorted({t["t"] for t in T}); flag = [any(t["age"] >= 2 for t in T if t["t"] == d) for d in ds]
    base = lab.portfolio(T, **kw)
    for per, a, b in (("2021-25", "2021", "2025"), ("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
        X = [t for t in T if a <= t["t"][:4] <= b]; rng = random.Random(187)
        for nm, make in (("tilt", lambda on: tilted(X, on)), ("skip", lambda on: [t for t in X if on(t)])):
            real = lab.portfolio(make(old), **kw); N = []
            for _ in range(1000):
                v = [f for d, f in zip(ds, flag) if a <= d[:4] <= b]; rng.shuffle(v)
                M = dict(zip([d for d in ds if a <= d[:4] <= b], v)); N.append(lab.portfolio(make(lambda t: M[t["t"]]), **kw))
            print(f"  {per} {nm}: " + ", ".join(f"{k} real {real[k]} / p={sum(p[k] >= real[k] for p in N) / 1000}" for k in ("pf_pct", "ret_pct", "avg_pct", "sharpe")))
    print("\n== per unit of capital: avg size multiplier of the extra flag", round(statistics.mean(
        (a["pnl_pct"] / b["pnl_pct"]) for a, b in zip(tilted(T, old), T) if b["pnl_pct"]), 3))
