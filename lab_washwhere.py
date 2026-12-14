"""Lab run 218 (2026-12-14): WHERE the market washout is (own idea; no web source). The live breadth filter counts RSI2<10
over the whole universe. Is it the same if the washout sits only in the volatile names (vol60>=1.75%, the ones the bot
can buy) or also reaches the calm ones? Primary (fixed before the first run): also require >=10% of the CALM names
(vol60<1.75% that day) to have RSI2<10. 2026 sealed (dropped). Backtest only."""
import random
import lab, sweep, challenger
import portfolio_test as PT
import lab_filteraudit as FA
from lab_52wh import row
from lab_breadth import breadth_series
from lab_sector import feats
from lab_dipthermo import clip_tilt

VOL = 1.75

def split_breadth(AS, vol=VOL, min_n=10):
    """date -> (share of volatile names with RSI2<10, same share of calm names). Volatile = the stock's own vol60 >= vol on
    that day, so no look-ahead. A date is skipped when either group has fewer than min_n names."""
    n, a = {}, {}
    for A in AS.values():
        for i, d in enumerate(A["t"]):
            v = challenger.vol60(A, i)
            if v is None or A["r2"][i] is None: continue
            k = (d, v >= vol); n[k] = n.get(k, 0) + 1; a[k] = a.get(k, 0) + (A["r2"][i] < 10)
    return {d: (a[d, True] / n[d, True], a[d, False] / n[d, False]) for d, hi in n
            if hi and n[d, True] >= min_n and n.get((d, False), 0) >= min_n}

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); last = lab.load_bars()["SPY"][-1]["t"][:10]
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2; cut = "2025-01-01"
    B = breadth_series(AS); S = split_breadth(AS)
    raw = FA.raw_signals(AS, ctx, B, feats(AS)); cache = {}
    miss = sum(1 for s in raw if s["d"] not in S and "2021" <= s["d"][:4] <= "2025")
    print("data to", last, "raw signals", len(raw), "without a split value 2021-25:", miss)
    sealed = lambda T: [t for t in T if t["t"][:4] <= "2025"]
    def build(rs=raw, **change):
        flat = sealed(FA.build(AS, rs, cache, **change))
        return [dict(t, _flat=f["pnl_pct"]) for t, f in zip(challenger.stack3cap(flat), flat)]
    def show(name, X):
        row(name, X, kw, cut)
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            v = [t for t in X if a <= t["t"][:4] <= b]
            if any(t["pnl_pct"] < 0 for t in v): row("   " + lbl, v, kw, cut)   # row() needs at least one loss
            else: print(f"   {lbl}: n={len(v)}, no losing trade")
    live = build(); show("CHAMPION (tilted)", live)
    hi = lambda t: S.get(t["t"], (0, 0))[0]; lo = lambda t: S.get(t["t"], (0, 0))[1]
    show("P1 live + calm names washed out >=10%", [t for t in live if lo(t) >= .10])
    show("V4 opposite: live, calm names < 10%", [t for t in live if lo(t) < .10])
    for k, nm in ((0, "V2 breadth counted on volatile names only"), (1, "V3 breadth counted on calm names only")):
        rs = [dict(s, breadth=S.get(s["d"], (0, 0))[k]) for s in raw]
        X = build(rs); show(nm, X)
        key = lambda T: {(t["sym"], t["t"]) for t in T}
        show("   added vs champion", [t for t in X if (t["sym"], t["t"]) not in key(live)])
        show("   removed vs champion", [t for t in live if (t["sym"], t["t"]) not in key(X)])
    tilt = [dict(t, pnl_pct=clip_tilt(t["pnl_pct"], t["_flat"], lo(t) >= .10)) for t in live]
    show("V5 tilt 1.25x calm>=10% else 0.75x", tilt)
    print("variants tried: 5 (P1 primary; V2-V5)")
    print("\nflat per signal (before slot limits):")
    for lbl, ok in (("calm <5%", lambda x: x < .05), ("calm 5-10%", lambda x: .05 <= x < .10),
                    ("calm 10-25%", lambda x: .10 <= x < .25), ("calm >=25%", lambda x: x >= .25)):
        for per, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            v = [t["_flat"] for t in live if ok(lo(t)) and a <= t["t"][:4] <= b]
            if not v: print(f"  {lbl:12} {per} n=0"); continue
            g = sum(x for x in v if x > 0); l = -sum(x for x in v if x < 0)
            print(f"  {lbl:12} {per} n={len(v):4} win={100 * sum(x > 0 for x in v) / len(v):5.1f} avg={sum(v) / len(v):+.2f} PF={g / l if l else float('inf'):.2f}")
    # neighbours and placebo of the primary
    for th in (.05, .15, .20): row(f"neighbour: calm >= {th}", [t for t in live if lo(t) >= th], kw, cut)
    for v in (1.5, 2.0):
        S2 = split_breadth(AS, v); row(f"neighbour: calm = vol60<{v}", [t for t in live if S2.get(t["t"], (0, 0))[1] >= .10], kw, cut)
    keep = [t for t in live if lo(t) >= .10]; rng = random.Random(218)
    print("placebo, whole entry days (percentile of random thinnings beaten):", FA.placebo(keep, live, True, seed=rng.randint(0, 9999)))

    # control (added after seeing the neighbours improve): is this just MORE total breadth? Keep the same number of
    # champion signals by highest TOTAL breadth instead (whole days, so counts differ by a few).
    print("\ncontrol: same number of signals picked by TOTAL breadth")
    for th in (.10, .15, .20):
        n = sum(lo(t) >= th for t in live); tot = lambda t: B[t["t"]][0]
        cutoff = sorted((tot(t) for t in live), reverse=True)[n - 1]
        show(f"calm >= {th} (n={n})", [t for t in live if lo(t) >= th])
        show(f"total breadth >= {cutoff:.3f} (matched)", [t for t in live if tot(t) >= cutoff])
    for th in (.10, .15, .20):
        X = [dict(t, pnl_pct=clip_tilt(t["pnl_pct"], t["_flat"], lo(t) >= th)) for t in live]
        row(f"post-hoc tilt calm >= {th}", X, kw, cut)

    # follow-up to the control: the live TOTAL-breadth threshold itself, rebuilt exactly (slots refilled, live tilt).
    # Run 99 tried 0.15 and 0.20 on older data without the tilt; the steps between are new.
    print("\ntotal breadth threshold, rebuilt (2021-25)")
    for th in (.11, .12, .13, .14, .15, .16, .17, .18, .20):
        X = build(breadth=th); show(f"breadth >= {th}", X)
        if th == .15:
            keys = {(t["sym"], t["t"]) for t in X}; out = [t for t in live if (t["sym"], t["t"]) not in keys]
            row("   removed vs champion", out, kw, cut)
            print("   placebo vs champion, whole days:", FA.placebo(X, live, True, seed=218))
