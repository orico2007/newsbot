"""Lab run 101 (2026-11-30): is the live vol60>=1.75% filter about ABSOLUTE volatility or volatility RELATIVE to the market?
A fixed % cutoff passes many more stocks in turbulent years and few in calm ones. Compare it with market-relative versions on the
live-like signal set (run 97/99). Chosen on 2021-23, checked on 2024-25, 2026 opened only at the end. Own idea. Backtest only."""
import bisect, datetime, statistics, sys
import lab, sweep, challenger
import portfolio_test as PT
import lab_filteraudit as FA
from lab_52wh import row
from lab_breadth import breadth_series
from lab_sector import feats
from lab_stmom import NON_STOCKS

def pct_rank(value, ordered):
    """share of the sorted cross-section strictly below value."""
    return bisect.bisect_left(ordered, value) / len(ordered)

def cross_section(AS, stocks, min_names=30):
    """date -> sorted vol60 of every stock that has one that day (known at that close)."""
    out = {}
    for s in stocks:
        A = AS[s]
        for i in range(61, len(A["c"])):
            out.setdefault(A["t"][i], []).append(challenger.vol60(A, i))
    return {d: sorted(v) for d, v in out.items() if len(v) >= min_names}

def measures(sig, X, spy):
    """measure name -> raw signals with the 'vol' field replaced by that measure (None when unknown)."""
    def swap(f):
        return [dict(s, vol=None if s["vol"] is None else f(s)) for s in sig]
    return {
        "abs": sig,
        "rank": swap(lambda s: pct_rank(s["vol"], X[s["d"]]) if s["d"] in X else None),
        "x_median": swap(lambda s: s["vol"] / statistics.median(X[s["d"]]) if s["d"] in X else None),
        "x_spy": swap(lambda s: s["vol"] / spy[s["d"]] if spy.get(s["d"]) else None),
    }

def matched_threshold(values, n):
    """cutoff that keeps (about) the n largest values."""
    v = sorted(values, reverse=True)
    return v[min(n, len(v)) - 1]

GRID = {"abs": [1.5, 1.75, 2.0], "rank": [0.5, 0.6, 0.7, 0.8], "x_median": [1.0, 1.15, 1.3, 1.5], "x_spy": [1.5, 1.75, 2.0, 2.5]}

def main():
    AS, ctx = sweep.load_all(); raw_bars = lab.load_bars(); last = raw_bars["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    PT.gate_ok = challenger.gate2; B = breadth_series(AS); F = feats(AS)
    stocks = sorted(s for s in AS if s not in NON_STOCKS)
    sig = FA.raw_signals(AS, ctx, B, F); cache = {}
    X = cross_section(AS, stocks)
    SA = sweep.build(raw_bars["SPY"]); spy = {SA["t"][i]: challenger.vol60(SA, i) for i in range(61, len(SA["c"]))}
    M = measures(sig, X, spy)
    print("data through", last, "| stocks", len(stocks))
    live = FA.build(AS, sig, cache)
    nv = FA.build(AS, sig, cache, vol=None)
    sealed = lambda T: FA.span(T, "2021", "2025")
    def windows(name, T):
        row(name, sealed(T), challenger.DEF_PORT, cut)
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            Q = FA.span(T, a, b)
            if len(Q) >= 20 and any(t["pnl_pct"] < 0 for t in Q): row("   " + lbl, Q, challenger.DEF_PORT, cut)

    print("\n-- yearly: median stock vol60, share of stock-days >= 1.75, SPY vol60")
    for y in "2021 2022 2023 2024 2025".split():
        ds = [d for d in X if d[:4] == y]
        print(y, round(statistics.median(statistics.median(X[d]) for d in ds), 2),
              f"{100 * sum(v >= 1.75 for d in ds for v in X[d]) / sum(len(X[d]) for d in ds):.0f}%",
              round(statistics.median(spy[d] for d in ds if d in spy), 2))

    print("\n-- A. screen (2021-25 only; 2026 sealed)")
    V = {}
    windows("no vol filter", nv)
    for m, ths in GRID.items():
        for th in ths:
            V[f"{m}>={th}"] = FA.build(AS, M[m], cache, vol=th)
            windows(f"{m}>={th}", V[f"{m}>={th}"])
    print("\n-- B. same 2021-23 trade count as live")
    n = len(FA.span(live, "2021", "2023"))
    for m in ("rank", "x_median", "x_spy"):
        pool = FA.build(AS, M[m], cache, vol=0.0)
        keys = {(t["sym"], t["t"]) for t in FA.span(pool, "2021", "2023")}
        th = matched_threshold([s["vol"] for s in M[m] if (s["sym"], s["d"]) in keys], n)
        V[f"{m} matched"] = FA.build(AS, M[m], cache, vol=th)
        windows(f"{m} matched ({th:.2f}), live 2021-23 n={n}", V[f"{m} matched"])
    print("\n-- C. 2x2: absolute pass/fail x relative (rank>=0.6) pass/fail, trade-level (not portfolio)")
    key = lambda T: {(t["sym"], t["t"]) for t in T}
    a, r = key(live), key(V["rank>=0.6"])
    cells = {"abs pass, rank pass": a & r, "abs pass, rank FAIL": a - r, "abs FAIL, rank pass": r - a,
             "both fail": key(nv) - a - r}
    for nm, k in cells.items():
        T = [t for t in nv if (t["sym"], t["t"]) in k]
        for lbl, lo, hi in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            Q = FA.span(T, lo, hi)
            print(f"{nm:22} {lbl} n={len(Q)}", sweep.stats(Q) if Q else "")
    print("\n-- D. hybrids")
    V["abs AND rank>=0.5"] = [t for t in live if (t["sym"], t["t"]) in key(V["rank>=0.5"])]
    union = a | key(V["rank>=0.8"])
    V["abs OR rank>=0.8"] = [t for t in nv if (t["sym"], t["t"]) in union]
    for nm in ("abs AND rank>=0.5", "abs OR rank>=0.8"): windows(nm, V[nm])

    print("\n-- E. choice on 2021-23 only: best PF among relative/hybrid variants keeping >=90% of live 2021-23 return")
    early = lambda T: FA.port(FA.span(T, "2021", "2023"))
    e0 = early(live)
    ok = {k: early(T) for k, T in V.items() if not k.startswith("abs>=")}
    ok = {k: p for k, p in ok.items() if p["ret_pct"] >= 0.9 * e0["ret_pct"]}
    best = max(ok, key=lambda k: ok[k]["pf_pct"])
    print("live 2021-23 PF/ret", e0["pf_pct"], e0["ret_pct"], "| eligible", len(ok), "| chosen", best, ok[best]["pf_pct"], ok[best]["ret_pct"])
    l0, l1 = (FA.port(FA.span(T, "2024", "2025")) for T in (live, V[best]))
    print("2024-25 live PF/ret", l0["pf_pct"], l0["ret_pct"], "| chosen", l1["pf_pct"], l1["ret_pct"])
    print("\n-- F. all years including 2026, live vs chosen (flat and with the live size tilt)")
    from lab_cooldown import tilted
    for nm, T in (("LIVE-like", live), (best, V[best])):
        row(nm, T, challenger.DEF_PORT, cut); row(nm + " + tilt", tilted(T), challenger.DEF_PORT, cut)
    if "all" in sys.argv:
        for nm, T in V.items(): row(nm, T, challenger.DEF_PORT, cut)

if __name__ == "__main__":
    main()
