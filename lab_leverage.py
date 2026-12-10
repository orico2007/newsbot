"""Lab run 188 (2026-12-10): FIRM-LEVEL LEVERAGE EFFECT (web idea; Doshi et al., "betting on the leverage effect", 2026 draft).
Source: https://www.bauer.uh.edu/hdoshi/docs/DJS_LeverageEffect_2026.pdf (claim, unverified: stocks whose returns are most
NEGATIVELY correlated with same-day changes in realized variance earn more next month; the part from variance RISES, rho_up,
carries it, about 48 bp/month value-weighted 1996-2023). The paper uses 5-minute realized variance; the daily-bar PROXY here is
the Parkinson range variance ln(high/low)^2. rho = sum(r*x)/sqrt(sum r^2 * sum x^2), not de-meaned, x = the change in variance
(all, rises only, falls only) over the window ending on the decision day. PRIMARY (fixed before the first run): rho_up, 21 days,
monthly sleeve of the LOWEST quintile; and the same measure as skip filter / ranker of the live setup. 2026 sealed (dropped).
Backtest only."""
import math, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from sweep import sim
from lab_52wh import row
from lab_cro import residual

def rho(h, l, c, i, n=21, part="up"):
    """realized correlation of daily log returns with the daily change in range variance, over the n days ending at bar i.
    part: all / up (variance rises) / dn (variance falls). None without n+1 earlier bars or with a zero denominator."""
    if i - n < 0 or min(l[i - n:i + 1]) <= 0 or min(c[i - n:i + 1]) <= 0: return None  # a bad print (low 0) voids the window
    num = rr = xx = 0.0
    for j in range(i - n + 1, i + 1):
        x = math.log(h[j] / l[j]) ** 2 - math.log(h[j - 1] / l[j - 1]) ** 2
        if part == "up": x = max(x, 0.0)
        elif part == "dn": x = min(x, 0.0)
        r = math.log(c[j] / c[j - 1])
        num += r * x; rr += r * r; xx += x * x
    return num / math.sqrt(rr * xx) if rr > 0 and xx > 0 else None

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
    def R(s, i, n, part): A = AS[s]; return rho(A["h"], A["l"], A["c"], i, n, part)
    T = [dict(t, _flat=f["pnl_pct"], r21=R(t["sym"], IX[t["sym"]][t["t"]], 21, "up"), r63=R(t["sym"], IX[t["sym"]][t["t"]], 63, "up"))
         for t, f in zip(T, flat)]
    print("data to", last, "signals 2021-25:", len(T), "missing:", sum(t["r21"] is None for t in T), sum(t["r63"] is None for t in T))
    early = lambda X: [t for t in X if t["t"][:4] <= "2023"]; late = lambda X: [t for t in X if t["t"][:4] >= "2024"]
    def show(name, X):
        full = row(name, X, kw, cut)
        e = row("   2021-23", early(X), kw, cut)
        row("   2024-25", late(X), kw, cut)
        return full, e
    show("CHAMPION (tilted)", T)

    print("\n== skip filters (terciles of rho_up from 2021-23 signals; missing keeps the signal)")
    KEEP = {}
    for k in ("r21", "r63"):
        v = sorted(t[k] for t in early(T) if t[k] is not None); q1, q2 = v[len(v) // 3], v[2 * len(v) // 3]
        print(k, "terciles:", round(q1, 3), round(q2, 3))
        for nm, b in (("low", lambda x: x <= q1), ("mid", lambda x: q1 < x <= q2), ("high", lambda x: x > q2)):
            row(f"  bucket {k} {nm}", [t for t in T if t[k] is not None and b(t[k])], kw, cut)
        KEEP[f"{k} skip high"] = lambda t, k=k, q=q2: t[k] is None or t[k] <= q
        KEEP[f"{k} skip low"] = lambda t, k=k, q=q1: t[k] is None or t[k] > q
    E = {nm: show(nm, [t for t in T if keep(t)])[1]["pf_pct"] for nm, keep in KEEP.items()}
    pick = max(E, key=E.get); keep = KEEP[pick]; print("EARLY PICK:", pick, E)
    show("TILT on early pick 1.25/0.75, clipped", [dict(t, pnl_pct=clip_tilt(t["pnl_pct"], t["_flat"], keep(t))) for t in T])
    real = lab.portfolio([t for t in T if keep(t)], **kw)
    rng = random.Random(188); n_keep = sum(keep(t) for t in T); days = sorted({t["t"] for t in T}); N = []
    by = {d: [t for t in T if t["t"] == d] for d in days}
    for _ in range(1000):  # random whole entry days thinned to the same signal count (signals cluster by day)
        rng.shuffle(days); X = []
        for d in days:
            if len(X) >= n_keep: break
            X += by[d]
        r = lab.portfolio(X, **kw); N.append((r["pf_pct"], r["ret_pct"]))
    print("placebo (whole days): share PF >=", sum(a >= real["pf_pct"] for a, _ in N) / 1000, "share ret >=",
          sum(b >= real["ret_pct"] for _, b in N) / 1000)

    print("\n== same-day ranker (replaces weakest-peer rank)")
    for nm, sg in (("rank low rho_up first", -1), ("rank high rho_up first", 1)):
        show(nm, [dict(t, score=sg * (t["r21"] or 0)) for t in T])

    print("\n== monthly sleeve: quintile, month end to month end, 4 ATR stop")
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
                v = {"up21": R(s, i, 21, "up"), "all21": R(s, i, 21, "all"), "dn21": R(s, i, 21, "dn"),
                     "up63": R(s, i, 63, "up"), "all63": R(s, i, 63, "all")}
                if any(x is None for x in v.values()): continue
                r = sim(A, i, "long", 4.0, "none", k - i)
                if not r: continue
                r.update(v, sym=s, t_exit=r["te"], side="long", rule="lev", ret21=A["c"][i] / A["c"][i - 21] - 1)
                c.append(r)
            if not c: continue
            for x, z in zip(c, residual([x["up21"] for x in c], [x["ret21"] for x in c])): x["up21r"] = z
            out[d] = c
        return out
    G, NG = panel(True), panel(False)
    def tail(c, k, high=False):
        return sorted(c, key=lambda x: (x[k], x["sym"]), reverse=high)[:max(1, round(len(c) * 0.2))]
    V = [("S1 low rho_up 21d, gate (PRIMARY)", G, "up21", False), ("S2 low rho_all 21d", G, "all21", False),
         ("S3 low rho_up 63d", G, "up63", False), ("S4 low rho_all 63d", G, "all63", False),
         ("S5 low rho_up net of 21d return", G, "up21r", False), ("S6 low rho_up 21d, no gate", NG, "up21", False),
         ("control: HIGH rho_up 21d", G, "up21", True), ("control: low rho_dn 21d", G, "dn21", False),
         ("control: 21d losers", G, "ret21", False)]
    S = {}
    for name, P, k, high in V:
        X = [dict(t, score=t[k] if high else -t[k]) for c in P.values() for t in tail(c, k, high)]; S[name] = X
        row(name, X, SLEEVE_PORT, cut)
        ex = {d: statistics.mean(t["pnl_pct"] for t in tail(c, k, high)) - statistics.mean(t["pnl_pct"] for t in c) for d, c in P.items()}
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

    print("\n== post-hoc diagnostics on the HIGH rho_up control (opposite of the paper; not a candidate by construction)")
    for d, c in G.items():
        for x in c:
            A = AS[x["sym"]]; x["v60"] = challenger.vol60(A, IX[x["sym"]][d]) or 0.0; x["mom"] = A["c"][IX[x["sym"]][d] - 21] / A["c"][IX[x["sym"]][d] - 252] - 1
        for key in ("ret21", "v60", "mom"):
            for x, z in zip(c, residual([x["up21"] for x in c], [x[key] for x in c])): x["net_" + key] = z
    def excess(k):
        return {d: statistics.mean(t["pnl_pct"] for t in tail(c, k, True)) - statistics.mean(t["pnl_pct"] for t in c) for d, c in G.items()}
    for k in ("up21", "net_ret21", "net_v60", "net_mom", "up63", "all21"):
        ex = excess(k); X = [dict(t, score=t[k]) for c in G.values() for t in tail(c, k, True)]
        row(f"high {k}", X, SLEEVE_PORT, cut)
        print("   excess %/month by year:", {y: round(statistics.mean(e for d, e in ex.items() if d[:4] == y), 2) for y in sorted({d[:4] for d in ex})},
              "t", round(tstat(list(ex.values())), 2), "ex-best-3-months", round(statistics.mean(sorted(ex.values())[:-3]), 2))
    X = S["control: HIGH rho_up 21d"]
    show("champion + high rho_up sleeve", T + X)
    b = monthly(X, SLEEVE_PORT); print("monthly corr with champion:", round(statistics.correlation([a.get(m, 0) for m in months], [b.get(m, 0) for m in months]), 2))
    real = lab.portfolio(X, **SLEEVE_PORT); res = []
    for k in range(1000):
        rg = random.Random(k); P = []
        for d, c in sorted(G.items()):
            P += [dict(t, score=rg.random()) for t in rg.sample(c, len(tail(c, "up21", True)))]
        r = lab.portfolio(P, **SLEEVE_PORT); res.append((r["pf_pct"], r["ret_pct"]))
    print("random-pick placebo: share PF >=", sum(x >= real["pf_pct"] for x, _ in res) / 1000, "share ret >=", sum(y >= real["ret_pct"] for _, y in res) / 1000,
          "median ret", sorted(y for _, y in res)[500])

    print("\n== is it just last month's winners? (control)")
    ex = excess("ret21"); X = [dict(t, score=t["ret21"]) for c in G.values() for t in tail(c, "ret21", True)]
    row("high ret21 (plain 1-month winners)", X, SLEEVE_PORT, cut)
    print("   excess %/month by year:", {y: round(statistics.mean(e for d, e in ex.items() if d[:4] == y), 2) for y in sorted({d[:4] for d in ex})}, "t", round(tstat(list(ex.values())), 2))
    show("champion + 1-month-winner sleeve", T + X)
    ov = [len({t["sym"] for t in tail(c, "up21", True)} & {t["sym"] for t in tail(c, "ret21", True)}) / len(tail(c, "ret21", True)) for c in G.values()]
    print("share of high-rho_up picks that are also top-quintile 1-month winners:", round(statistics.mean(ov), 2))
