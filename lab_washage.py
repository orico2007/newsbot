"""Lab run 187 (2026-12-10): AGE OF THE MARKET WASHOUT (own idea; no web source). The live breadth filter asks only whether
at least 10% of the universe has RSI2<10 today. Run 32 looked at breadth deepening vs easing and run 152 at the age of the
STOCK's own trigger; none asked how long the MARKET washout has been running. age = consecutive washout sessions ending on
the signal day (1 = first day); load = washout days among the 10 sessions before it; quiet = non-washout sessions just before
this episode began. Primary (fixed before the first run): size 1.25x if age >= 2 else 0.75x, clipped with the live tilt.
2026 sealed (dropped). Backtest only."""
import random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from lab_52wh import row

def washout_state(flags, window=10):
    """flags: one bool per session in date order. Returns per session (age, load, quiet); age 0 and quiet None when not a
    washout day, quiet also None while the quiet stretch runs back to the start of the data."""
    out, age, quiet, calm, seen = [], 0, None, 0, False
    for i, on in enumerate(flags):
        load = sum(flags[max(0, i - window):i])
        if on:
            if age == 0: quiet = calm if seen else None
            age += 1; calm = 0; seen = True
            out.append((age, load, quiet))
        else:
            age = 0; calm += 1; out.append((0, load, None))
    return out

if __name__ == "__main__":
    import lab_filteraudit as FA
    from lab_breadth import breadth_series
    from lab_sector import feats
    from lab_dipthermo import clip_tilt
    AS, ctx = sweep.load_all(); last = lab.load_bars()["SPY"][-1]["t"][:10]
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2; cut = "2025-01-01"
    B = breadth_series(AS); days = sorted(B)
    S = dict(zip(days, washout_state([B[d][0] >= 0.10 for d in days])))
    raw = FA.raw_signals(AS, ctx, B, feats(AS))
    sealed = lambda T: [t for t in T if t["t"][:4] <= "2025"]
    flat = sealed(FA.build(AS, raw)); T = challenger.stack3cap(flat)
    T = [dict(t, _flat=f["pnl_pct"], age=S[t["t"]][0], load=S[t["t"]][1], quiet=S[t["t"]][2]) for t, f in zip(T, flat)]
    assert all(t["age"] >= 1 for t in T), "live signals must sit on washout days"
    wd = [d for d in days if "2021" <= d[:4] <= "2025"]
    print("data to", last, "sessions 2021-25:", len(wd), "washout days:", sum(S[d][0] > 0 for d in wd),
          "episodes:", sum(S[d][0] == 1 for d in wd), "signals:", len(T))
    early = lambda X: [t for t in X if t["t"][:4] <= "2023"]; late = lambda X: [t for t in X if t["t"][:4] >= "2024"]
    def show(name, X):
        full = row(name, X, kw, cut)
        e = row("   2021-23", early(X), kw, cut)
        row("   2024-25", late(X), kw, cut)
        return full, e
    show("CHAMPION (tilted)", T)

    def buckets(name, X):
        """flat per-signal results by washout age, before slot limits; days = independent entry dates."""
        print(f"\n== {name}: flat per signal by washout age")
        for lbl, ok in (("age 1", lambda a: a == 1), ("age 2", lambda a: a == 2), ("age 3", lambda a: a == 3), ("age 4+", lambda a: a >= 4)):
            for per, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
                v = [t for t in X if ok(S[t["t"]][0]) and a <= t["t"][:4] <= b]
                if not v: print(f"  {lbl:6} {per} n=0"); continue
                g = sum(t["pnl_pct"] for t in v if t["pnl_pct"] > 0); l = -sum(t["pnl_pct"] for t in v if t["pnl_pct"] < 0)
                print(f"  {lbl:6} {per} n={len(v):4} days={len({t['t'] for t in v}):3} win={100 * sum(t['pnl_pct'] > 0 for t in v) / len(v):5.1f} "
                      f"avg={statistics.mean(t['pnl_pct'] for t in v):+.2f} PF={g / l if l else float('inf'):.2f}")
    buckets("live signals", flat)
    buckets("wider pool (no vol60, no zreg)", sealed(FA.build(AS, raw, vol=None, z=None)))

    def terc(k):
        v = sorted(t[k] for t in early(T) if t[k] is not None); return v[len(v) // 3], v[2 * len(v) // 3]
    (l1, l2), (q1, q2) = terc("load"), terc("quiet")
    print("\nload terciles", l1, l2, "| quiet terciles", q1, q2)
    KEEP = {"skip age 1": lambda t: t["age"] >= 2,
            "skip age >= 2 (opposite)": lambda t: t["age"] == 1,
            "skip age >= 3": lambda t: t["age"] <= 2,
            "skip high load": lambda t: t["load"] <= l2,
            "skip low load": lambda t: t["load"] > l1,
            "skip short quiet": lambda t: t["quiet"] is None or t["quiet"] > q1,
            "skip long quiet": lambda t: t["quiet"] is None or t["quiet"] <= q2}
    print()
    tilt = lambda keep: [dict(t, pnl_pct=clip_tilt(t["pnl_pct"], t["_flat"], keep(t))) for t in T]
    show("PRIMARY tilt: 1.25x age>=2 else 0.75x", tilt(KEEP["skip age 1"]))
    E = {nm: show(nm, [t for t in T if keep(t)])[1] for nm, keep in KEEP.items()}
    pick = max(E, key=lambda n: E[n]["pf_pct"]); keep = KEEP[pick]
    print("EARLY PICK:", pick, {n: (p["pf_pct"], p["ret_pct"], p["n"]) for n, p in E.items()})
    show("tilt on early pick", tilt(keep))
    real = lab.portfolio([t for t in T if keep(t)], **kw)
    rng = random.Random(187); n_keep = sum(keep(t) for t in T); ds = sorted({t["t"] for t in T}); N = []
    by = {d: [t for t in T if t["t"] == d] for d in ds}
    for _ in range(1000):  # random whole entry days thinned to the same signal count (signals cluster by day)
        rng.shuffle(ds); X = []
        for d in ds:
            if len(X) >= n_keep: break
            X += by[d]
        r = lab.portfolio(X, **kw); N.append((r["pf_pct"], r["ret_pct"]))
    print("placebo (whole days): share PF >=", sum(a >= real["pf_pct"] for a, _ in N) / 1000, "share ret >=",
          sum(b >= real["ret_pct"] for _, b in N) / 1000, "median PF", sorted(a for a, _ in N)[500])
