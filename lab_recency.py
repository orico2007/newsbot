"""Lab run 186 (2026-12-10): RECENCY OF THE 52-WEEK HIGH (web idea; Bhootra & Hur, J. Banking & Finance 2013).
Source: https://ideas.repec.org/a/eee/jbfina/v37y2013i10p3773-3782.html (claim, unverified: stocks that made their 52-week high
recently beat those whose high is old by about 0.70%/month). Different from runs 1/24 (DISTANCE below the high) and run 64
(age of the decline from a 60-day high). dsh = sessions since the highest close of the last 252, rec = -dsh (high = recent).
Tested as a monthly top-quintile sleeve, as a skip filter of the live setup and as its same-day ranker. 2026 sealed (dropped).
Backtest only."""
import random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from sweep import sim
from lab_52wh import row
from lab_cro import residual

def high_stats(c, i, n=252):
    """(sessions since the latest highest close of the n closes ending at bar i, close / that high); None without n closes."""
    if i - n + 1 < 0: return None
    hi = max(c[i - n + 1:i + 1])
    j = i
    while c[j] != hi: j -= 1
    return i - j, c[i] / hi

if __name__ == "__main__":
    import lab_filteraudit as FA
    from lab_breadth import breadth_series
    from lab_sector import feats
    from lab_dipthermo import clip_tilt
    from lab_stmom import month_ends, NON_STOCKS, tstat, SLEEVE_PORT
    AS, ctx = sweep.load_all(); raw_bars = lab.load_bars(); last = raw_bars["SPY"][-1]["t"][:10]
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2; cut = "2025-01-01"
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    raw = FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS))
    sealed = lambda T: [t for t in T if t["t"][:4] <= "2025"]
    flat = sealed(FA.build(AS, raw)); T = challenger.stack3cap(flat)
    def dsh(t):
        h = high_stats(AS[t["sym"]]["c"], IX[t["sym"]][t["t"]]); return None if h is None else h[0]
    T = [dict(t, _flat=f["pnl_pct"], dsh=dsh(t)) for t, f in zip(T, flat)]
    print("data to", last, "signals 2021-25:", len(T), "missing:", sum(t["dsh"] is None for t in T))
    early = lambda X: [t for t in X if t["t"][:4] <= "2023"]; late = lambda X: [t for t in X if t["t"][:4] >= "2024"]
    def show(name, X):
        full = row(name, X, kw, cut)
        e = row("   2021-23", early(X), kw, cut)
        row("   2024-25", late(X), kw, cut)
        return full, e
    show("CHAMPION (tilted)", T)

    print("\n== skip filters (terciles of days-since-high from 2021-23 signals; missing keeps the signal)")
    v = sorted(t["dsh"] for t in early(T) if t["dsh"] is not None); q1, q2 = v[len(v) // 3], v[2 * len(v) // 3]
    print("days-since-high terciles:", q1, q2)
    for nm, b in (("recent", lambda x: x <= q1), ("mid", lambda x: q1 < x <= q2), ("old", lambda x: x > q2)):
        row(f"  bucket {nm}", [t for t in T if t["dsh"] is not None and b(t["dsh"])], kw, cut)
    KEEP = {"skip old high": lambda t: t["dsh"] is None or t["dsh"] <= q2,
            "skip recent high": lambda t: t["dsh"] is None or t["dsh"] > q1}
    E = {nm: show(nm, [t for t in T if keep(t)])[1]["pf_pct"] for nm, keep in KEEP.items()}
    pick = max(E, key=E.get); keep = KEEP[pick]; print("EARLY PICK:", pick, E)
    show("TILT on early pick 1.25/0.75, clipped", [dict(t, pnl_pct=clip_tilt(t["pnl_pct"], t["_flat"], keep(t))) for t in T])
    real = lab.portfolio([t for t in T if keep(t)], **kw)
    rng = random.Random(186); n_keep = sum(keep(t) for t in T); days = sorted({t["t"] for t in T}); N = []
    by = {d: [t for t in T if t["t"] == d] for d in days}
    for _ in range(1000):  # random whole entry days thinned to the same signal count (signals cluster by day)
        rng.shuffle(days); X = []
        for d in days:
            if len(X) >= n_keep: break
            X += by[d]
        r = lab.portfolio(X, **kw); N.append((r["pf_pct"], r["ret_pct"]))
    print("placebo (whole days): share PF >=", sum(a >= real["pf_pct"] for a, _ in N) / 1000, "share ret >=",
          sum(b >= real["ret_pct"] for _, b in N) / 1000, "median PF", sorted(a for a, _ in N)[500])

    print("\n== same-day ranker (replaces weakest-peer rank)")
    for nm, sg in (("rank by recent high", -1), ("rank by old high", 1)):
        show(nm, [dict(t, score=sg * (t["dsh"] or 0)) for t in T])

    print("\n== monthly sleeve: top quintile, month end to month end, 4 ATR stop")
    ends = [d for d in month_ends(sweep.build(raw_bars["SPY"])["t"]) if "2020-12" <= d[:7] <= "2025-12"]
    def panel(gate):
        out = {}
        for d, nx in zip(ends, ends[1:]):
            if gate and not PT.gate_ok(ctx, d, "long", "spy200"): continue
            c = []
            for s, A in AS.items():
                if s in NON_STOCKS: continue
                i, k = IX[s].get(d), IX[s].get(nx)
                if i is None or k is None or i < 252: continue
                h = high_stats(A["c"], i)
                r = sim(A, i, "long", 4.0, "none", k - i)
                if not r: continue
                prox = h[1]
                # recency ties (many stocks at the high today) go to the stock nearer its high, then by name
                r.update(sym=s, t_exit=r["te"], side="long", rule="rec", prox=prox, rec=-h[0] + prox * 1e-3,
                         mom=A["c"][i - 21] / A["c"][i - 252] - 1)
                c.append(r)
            if not c: continue
            for x, z in zip(c, residual([x["rec"] for x in c], [x["prox"] for x in c])): x["recr"] = z
            med = statistics.median(x["mom"] for x in c)
            for x in c: x["win"] = x["mom"] > med
            out[d] = c
        return out
    G, NG = panel(True), panel(False)
    def tail(c, k, high=True, only=None):
        u = [x for x in c if only is None or x["win"] == only]
        return sorted(u, key=lambda x: (x[k], x["sym"]), reverse=high)[:max(1, round(len(c) * 0.2))]
    V = [("S1 recent high, gate", G, "rec", True, None), ("S2 recent high among 12-1m winners", G, "rec", True, True),
         ("S3 recency residual on proximity", G, "recr", True, None), ("S4 recent high, no gate", NG, "rec", True, None),
         ("control: OLD high, gate", G, "rec", False, None), ("control: old high among 12-1m losers", G, "rec", False, False),
         ("control: nearest to high (proximity)", G, "prox", True, None), ("control: plain 12-1m momentum", G, "mom", True, None)]
    S = {}
    for name, P, k, high, only in V:
        X = [dict(t, score=t[k] if high else -t[k]) for c in P.values() for t in tail(c, k, high, only)]; S[name] = X
        row(name, X, SLEEVE_PORT, cut)
        ex = {d: statistics.mean(t["pnl_pct"] for t in tail(c, k, high, only)) - statistics.mean(t["pnl_pct"] for t in c) for d, c in P.items() if c}
        f = lambda a, b: [e for d, e in ex.items() if a <= d[:4] <= b]
        print("   excess vs equal-weight %/month:", {s: (round(statistics.mean(f(a, b)), 2), round(tstat(f(a, b)), 2))
              for s, a, b in (("all", "2020", "2025"), ("early", "2020", "2023"), ("late", "2024", "2025"))})
    print("\n== champion + sleeve in the same 12 slots")
    for name in list(S)[:3]:
        show("champion + " + name, T + S[name])
    def monthly(X, k):
        m = {}
        for t in lab.portfolio(X, **k)["trades"]: m[t["t_exit"][:7]] = m.get(t["t_exit"][:7], 0) + t["pnl_pct"]
        return m
    a = monthly(T, kw); months = sorted({d[:7] for d in sweep.build(raw_bars["SPY"])["t"] if "2021" <= d[:4] <= "2025"})
    for name in list(S)[:3]:
        b = monthly(S[name], SLEEVE_PORT)
        print("monthly corr with champion:", name, round(statistics.correlation([a.get(m, 0) for m in months], [b.get(m, 0) for m in months]), 2))
