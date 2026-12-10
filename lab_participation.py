"""Lab run 183 (2026-12-10): PARTICIPATION BREADTH (own idea). Share of the single stocks closing above their own SMA50 / SMA200
as skip filter of the live setup, and share>SMA200 as a market gate (instead of, or on top of, SPY>200d). Earlier breadth work
used short-term washouts (RSI2, 5d lows) and McClellan advances/declines, never the level of medium/long-term participation.
Rules fixed before the first run: terciles from 2021-23 signal values; skip low/high third of p50 and p200 (4 rules) plus the two
gates at p200>0.5. Pick on 2021-23 PF, confirm 2024-25. 2026 sealed (dropped). Backtest only."""
import random
import lab, sweep, challenger, research
import portfolio_test as PT
from lab_52wh import row

MIN_STOCKS = 30

def participation(AS, n, min_stocks=MIN_STOCKS):
    """date -> share of stocks whose close is above their own n-day SMA (only stocks that have the SMA that day)."""
    tot, up = {}, {}
    for A in AS.values():
        s = A[f"s{n}"]
        for d, c, m in zip(A["t"], A["c"], s):
            if m is None: continue
            tot[d] = tot.get(d, 0) + 1; up[d] = up.get(d, 0) + (c > m)
    return {d: up[d] / tot[d] for d in tot if tot[d] >= min_stocks}

if __name__ == "__main__":
    import lab_filteraudit as FA
    from lab_breadth import breadth_series
    from lab_sector import feats
    from lab_dipthermo import clip_tilt
    AS, ctx = sweep.load_all(); last = lab.load_bars()["SPY"][-1]["t"][:10]
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2; cut = "2025-01-01"
    P = {n: participation(AS, n) for n in (50, 200)}
    raw = FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS))
    sealed = lambda T: [t for t in T if t["t"][:4] <= "2025"]
    flat = sealed(FA.build(AS, raw)); T = challenger.stack3cap(flat)
    T = [dict(t, _flat=f["pnl_pct"], _p50=P[50].get(t["t"]), _p200=P[200].get(t["t"])) for t, f in zip(T, flat)]
    print("data to", last, "signals 2021-25:", len(T), "missing p50/p200:", sum(t["_p50"] is None for t in T), sum(t["_p200"] is None for t in T))
    early = lambda X: [t for t in X if t["t"][:4] <= "2023"]; late = lambda X: [t for t in X if t["t"][:4] >= "2024"]
    def show(name, X):
        full = row(name, X, kw, cut)
        e = row("   2021-23", early(X), kw, cut) if early(X) else None
        if late(X): row("   2024-25", late(X), kw, cut)
        return full, e
    show("CHAMPION (tilted)", T)
    E, KEEP = {}, {}
    for k in ("_p50", "_p200"):
        v = sorted(t[k] for t in early(T) if t[k] is not None); q1, q2 = v[len(v) // 3], v[2 * len(v) // 3]
        print(k, "terciles 2021-23:", round(q1, 3), round(q2, 3))
        for nm, b in (("low", lambda x: x <= q1), ("mid", lambda x: q1 < x <= q2), ("high", lambda x: x > q2)):
            row(f"  bucket {k} {nm}", [t for t in T if t[k] is not None and b(t[k])], kw, cut)
        # a missing reading keeps the signal, as a live bot would
        KEEP[f"skip low {k}"] = lambda t, k=k, q1=q1: t[k] is None or t[k] > q1
        KEEP[f"skip high {k}"] = lambda t, k=k, q2=q2: t[k] is None or t[k] <= q2
    for nm, keep in KEEP.items():
        E[nm] = show(nm, [t for t in T if keep(t)])[1]["pf_pct"]
    # gates
    both = [t for t in T if (t["_p200"] or 0) > 0.5]
    E["SPY>200d AND p200>0.5"] = show("SPY>200d AND p200>0.5", both)[1]["pf_pct"]
    swapped = [dict(s, gate=P[200].get(s["d"], 0) > 0.5) for s in raw]
    sw = challenger.stack3cap(sealed(FA.build(AS, swapped)))
    E["gate p200>0.5 instead of SPY"] = show("gate p200>0.5 instead of SPY>200d", sw)[1]["pf_pct"]
    pick = max(E, key=E.get); print("EARLY PICK:", pick, {k: v for k, v in E.items()})
    if pick in KEEP:
        keep = KEEP[pick]
        show("TILT on early pick 1.25/0.75, clipped", [dict(t, pnl_pct=clip_tilt(t["pnl_pct"], t["_flat"], keep(t))) for t in T])
        rng = random.Random(183); real = row("pick again", [t for t in T if keep(t)], kw, cut)
        n_keep = sum(keep(t) for t in T); days = sorted({t["t"] for t in T}); N = []
        by = {d: [t for t in T if t["t"] == d] for d in days}
        for _ in range(1000):  # random whole entry days thinned to the same signal count (signals cluster by day)
            rng.shuffle(days); X = []
            for d in days:
                if len(X) >= n_keep: break
                X += by[d]
            r = lab.portfolio(X, **kw); N.append((r["pf_pct"], r["ret_pct"]))
        print("placebo (whole days): share PF >=", sum(n[0] >= real["pf_pct"] for n in N) / 1000, "share ret >=", sum(n[1] >= real["ret_pct"] for n in N) / 1000,
              "median PF", sorted(n[0] for n in N)[500])
