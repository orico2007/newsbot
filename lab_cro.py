"""Lab run 184 (2026-12-10): CHRONOLOGICAL RETURN ORDERING (web idea; Mohrschladt, JBF 2021; Cakici & Zaremba, JIFMIM 2023).
Sources: https://www.sciencedirect.com/science/article/abs/pii/S0378426621000224 ,
https://www.evidenceinvestor.com/post/the-impact-of-recency-bias-on-equity-markets
CRO = correlation, inside a formation window, between a day's return and how many days AGO it happened. High = the good days are
old and the recent days are weak; the papers say high CRO earns more afterwards. Windows 21 / 63 / 252 sessions.
Tested as a monthly top-quintile sleeve, as a skip filter of the live setup and as its same-day ranker. 2026 sealed (dropped).
Backtest only."""
import random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from sweep import sim
from lab_52wh import row

WINDOWS = (21, 63, 252)

def cro(c, i, n):
    """corr(return, days ago) over the n daily returns ending at bar i; None without n returns or with no variation."""
    if i - n < 0: return None
    r = [c[j] / c[j - 1] - 1 for j in range(i - n + 1, i + 1)]
    age = range(n - 1, -1, -1)
    mr, ma = sum(r) / n, (n - 1) / 2
    srr = sum((x - mr) ** 2 for x in r); saa = sum((a - ma) ** 2 for a in age)
    if srr <= 0 or saa <= 0: return None
    return sum((x - mr) * (a - ma) for x, a in zip(r, age)) / (srr * saa) ** 0.5

def residual(y, x):
    """y minus its straight-line fit on x (cross-section), to strip the plain 1-month return out of CRO."""
    mx, my = statistics.mean(x), statistics.mean(y); sxx = sum((a - mx) ** 2 for a in x)
    b = sum((a - mx) * (v - my) for a, v in zip(x, y)) / sxx if sxx else 0.0
    return [v - my - b * (a - mx) for a, v in zip(x, y)]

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
    T = [dict(t, _flat=f["pnl_pct"], **{f"c{n}": cro(AS[t["sym"]]["c"], IX[t["sym"]][t["t"]], n) for n in WINDOWS}) for t, f in zip(T, flat)]
    print("data to", last, "signals 2021-25:", len(T), "missing:", {n: sum(t[f"c{n}"] is None for t in T) for n in WINDOWS})
    early = lambda X: [t for t in X if t["t"][:4] <= "2023"]; late = lambda X: [t for t in X if t["t"][:4] >= "2024"]
    def show(name, X):
        full = row(name, X, kw, cut)
        e = row("   2021-23", early(X), kw, cut)
        row("   2024-25", late(X), kw, cut)
        return full, e
    show("CHAMPION (tilted)", T)

    print("\n== skip filters (terciles from 2021-23 signals; missing value keeps the signal)")
    E, KEEP = {}, {}
    for n in WINDOWS:
        k = f"c{n}"; v = sorted(t[k] for t in early(T) if t[k] is not None); q1, q2 = v[len(v) // 3], v[2 * len(v) // 3]
        print(k, "terciles:", round(q1, 3), round(q2, 3))
        for nm, b in (("low", lambda x: x <= q1), ("mid", lambda x: q1 < x <= q2), ("high", lambda x: x > q2)):
            row(f"  bucket {k} {nm}", [t for t in T if t[k] is not None and b(t[k])], kw, cut)
        KEEP[f"skip low {k}"] = lambda t, k=k, q=q1: t[k] is None or t[k] > q
        KEEP[f"skip high {k}"] = lambda t, k=k, q=q2: t[k] is None or t[k] <= q
    for nm, keep in KEEP.items():
        E[nm] = show(nm, [t for t in T if keep(t)])[1]["pf_pct"]
    pick = max(E, key=E.get); keep = KEEP[pick]; print("EARLY PICK:", pick, E)
    show("TILT on early pick 1.25/0.75, clipped", [dict(t, pnl_pct=clip_tilt(t["pnl_pct"], t["_flat"], keep(t))) for t in T])
    real = lab.portfolio([t for t in T if keep(t)], **kw)
    rng = random.Random(184); n_keep = sum(keep(t) for t in T); days = sorted({t["t"] for t in T}); N = []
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
    for n in WINDOWS:
        show(f"rank by high c{n}", [dict(t, score=t[f"c{n}"] if t[f"c{n}"] is not None else 0) for t in T])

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
                if i is None or k is None or i < 253: continue
                v = {f"c{n}": cro(A["c"], i, n) for n in WINDOWS}
                if None in v.values(): continue
                r = sim(A, i, "long", 4.0, "none", k - i)
                if not r: continue
                r.update(sym=s, t_exit=r["te"], side="long", rule="cro", ret=A["c"][i] / A["c"][i - 21] - 1, **v)
                c.append(r)
            if not c: continue
            for x, z in zip(c, residual([x["c21"] for x in c], [x["ret"] for x in c])): x["c21r"] = z
            out[d] = c
        return out
    G, NG = panel(True), panel(False)
    def tail(c, k, high=True): return sorted(c, key=lambda x: x[k], reverse=high)[:max(1, round(len(c) * 0.2))]
    V = [("top c21, gate", G, "c21", True), ("top c63, gate", G, "c63", True), ("top c252, gate", G, "c252", True),
         ("top c21 residual on 1m return, gate", G, "c21r", True), ("top c21, no gate", NG, "c21", True),
         ("control: BOTTOM c21, gate", G, "c21", False), ("control: BOTTOM c252, gate", G, "c252", False),
         ("control: plain 1m losers, gate", G, "ret", False), ("control: plain 1m losers, no gate", NG, "ret", False)]
    S = {}
    for name, P, k, high in V:
        X = [dict(t, score=t[k] if high else -t[k]) for c in P.values() for t in tail(c, k, high)]; S[name] = X
        row(name, X, SLEEVE_PORT, cut)
        ex = {d: statistics.mean(t["pnl_pct"] for t in tail(c, k, high)) - statistics.mean(t["pnl_pct"] for t in c) for d, c in P.items() if c}
        f = lambda a, b: [e for d, e in ex.items() if a <= d[:4] <= b]
        print("   excess vs equal-weight %/month:", {s: (round(statistics.mean(f(a, b)), 2), round(tstat(f(a, b)), 2))
              for s, a, b in (("all", "2020", "2025"), ("early", "2020", "2023"), ("late", "2024", "2025"))})
    print("\n== champion + sleeve in the same 12 slots")
    for name in list(S)[:4]:
        show("champion + " + name, T + S[name])
    # monthly correlation of the sleeves with the champion (by exit month)
    def monthly(X, k):
        m = {}
        for t in lab.portfolio(X, **k)["trades"]: m[t["t_exit"][:7]] = m.get(t["t_exit"][:7], 0) + t["pnl_pct"]
        return m
    a = monthly(T, kw); months = sorted({d[:7] for d in sweep.build(raw_bars["SPY"])["t"] if "2021" <= d[:4] <= "2025"})
    for name in list(S)[:4]:
        b = monthly(S[name], SLEEVE_PORT)
        print("monthly corr with champion:", name, round(statistics.correlation([a.get(m, 0) for m in months], [b.get(m, 0) for m in months]), 2))
