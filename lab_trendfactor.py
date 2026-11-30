"""Lab run 102 (2026-11-30): the "trend factor" (web idea: Han, Zhou & Zhu, JFE 2016).
Sources (both SECONDARY; the original paper was not read): https://www.cxoadvisory.com/technical-trading/trend-factor-and-stock-returns/
(CXO summary, via https://cxoadvisory.com/?p=22343) and https://core.ac.uk/download/162136972.pdf (a 2018 Aalto replication thesis).
Published claim (unverified): US common stocks 1926-2014, quintile long-short 1.63%/month GROSS, turnover 66%/month.
Rules: at each month-end, A(L) = mean of the last L closes / today's close. Cross-sectional OLS (with intercept) of the month's
stock return on A(L) measured at the previous month-end. Expected coefficient = mean of the last 12 monthly estimates.
Forecast = sum(expected coef x today's A(L)), intercept left out. Long the top quintile, hold one month.
DEVIATIONS: lags 3..200 only (400-1000 days need more history than the cache has); 126 large-cap watchlist stocks, not CRSP;
signal and fill on the same close. Nothing is chosen on any period. Backtest only."""
import bisect, datetime, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from sweep import sim
from lab_52wh import row
from lab_stmom import NON_STOCKS, SLEEVE_PORT, month_ends
from lab_salience import spearman, periods, pick, excess

LAGS = (3, 5, 10, 20, 50, 100, 200)

def ma_ratios(c, i, lags=LAGS):
    if i < max(lags) - 1: return None
    return [sum(c[i - n + 1:i + 1]) / n / c[i] for n in lags]

def ols_slopes(X, y):
    """slopes of y on the columns of X with an intercept (demeaned normal equations, Gaussian elimination with pivoting)."""
    n, k = len(y), len(X[0])
    mx = [sum(r[j] for r in X) / n for j in range(k)]; my = sum(y) / n
    Z = [[r[j] - mx[j] for j in range(k)] for r in X]
    M = [[sum(z[a] * z[b] for z in Z) for b in range(k)] + [sum(z[a] * (v - my) for z, v in zip(Z, y))] for a in range(k)]
    for col in range(k):
        p = max(range(col, k), key=lambda r: abs(M[r][col]))
        if abs(M[p][col]) < 1e-14: raise ValueError("singular design")
        M[col], M[p] = M[p], M[col]
        for r in range(k):
            if r != col:
                f = M[r][col] / M[col][col]
                M[r] = [a - f * b for a, b in zip(M[r], M[col])]
    return [M[j][k] / M[j][j] for j in range(k)]

def coefficients(AS, IX, stocks, ends, lags=LAGS, min_n=40):
    """[(month-end d, slopes)] where slopes explain the return (prev -> d) with ratios known at prev. Known at the close of d."""
    out = []
    for prev, d in zip(ends, ends[1:]):
        X, y = [], []
        for s in stocks:
            h, i = IX[s].get(prev), IX[s].get(d)
            if h is None or i is None: continue
            a = ma_ratios(AS[s]["c"], h, lags)
            if a is None: continue
            X.append(a); y.append(AS[s]["c"][i] / AS[s]["c"][h] - 1)
        if len(y) >= min_n: out.append((d, ols_slopes(X, y)))
    return out

def expected(coefs, window=12):
    """{month-end d: mean slopes over the `window` estimates ending at d}."""
    return {coefs[j][0]: [statistics.mean(c[1][m] for c in coefs[j - window + 1:j + 1]) for m in range(len(coefs[j][1]))]
            for j in range(window - 1, len(coefs))}

def forecast(E, a):
    return sum(b * x for b, x in zip(E, a))

def panel(AS, IX, stocks, ends, EB, ctx=None, lags=LAGS, skip=0):
    """{(month-end, next month-end): [candidate]}; er = trend forecast. skip measures the ratios that many sessions early."""
    out = {}
    for d, nx in zip(ends, ends[1:]):
        if d not in EB or (ctx is not None and not PT.gate_ok(ctx, d, "long", "spy200")): continue
        c = []
        for s in sorted(stocks):
            A = AS[s]; i, k = IX[s].get(d), IX[s].get(nx)
            if i is None or k is None or i - skip < 0: continue
            a = ma_ratios(A["c"], i - skip, lags)
            if a is None or i < 205: continue
            r = sim(A, i, "long", 4.0, "none", k - i)
            if not r: continue
            r.update(sym=s, t_exit=r["te"], side="long", rule="trendf", i=i, er=forecast(EB[d], a),
                     ret1=A["c"][i] / A["c"][i - 21] - 1, next_cc=(A["c"][k] / A["c"][i] - 1) * 100)
            c.append(r)
        if len(c) >= 40: out[(d, nx)] = c
    return out

def book(P, key="er", high=True):
    return [dict(t, score=t[key] if high else -t[key]) for _, c in sorted(P.items()) for t in pick(c, key, high)]

def main():
    import lab_filteraudit as FA
    from lab_breadth import breadth_series
    from lab_sector import feats
    from lab_smallacct import simulate, stats
    AS, ctx = sweep.load_all(); raw = lab.load_bars(); last = raw["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    PT.gate_ok = challenger.gate2
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    stocks = {s for s in AS if s not in NON_STOCKS}
    cal = sweep.build(raw["SPY"])["t"]; ends = month_ends(cal)

    def make(e=ends, lags=LAGS, window=12, gate=False, skip=0):
        EB = expected(coefficients(AS, IX, stocks, e, lags), window)
        return panel(AS, IX, stocks, e, EB, ctx if gate else None, lags, skip), EB
    NG, EB = make(); G, _ = make(gate=True)
    print("data through", last, "| stocks", len(stocks), "| forecast months", len(NG), "gated", len(G), "| first", min(NG)[0][:10],
          "| stocks/month", statistics.median(len(c) for c in NG.values()))

    print("\n-- A. next-month return, % per month vs equal-weight universe (paper: HIGH forecast wins)")
    def spread(P, key="er"):
        hi, lo = excess(P, key, True), excess(P, key, False)
        return hi, lo, {d: hi[d] - lo[d] for d in hi}
    ic = {d: spearman([t["er"] for t in c], [t["next_cc"] for t in c]) for (d, _), c in NG.items()}
    print("  rank IC          ", periods(ic, 3))
    for nm, v in zip(("HIGH excess", "LOW excess", "HIGH-LOW"), spread(NG)): print(f"  {nm:17}", periods(v))
    print("  1m reversal LOW-HIGH", periods({d: -v for d, v in spread(NG, "ret1")[2].items()}))
    print("  rank corr forecast vs same-month return",
          round(statistics.mean(spearman([t["er"] for t in c], [t["ret1"] for t in c]) for c in NG.values()), 2))

    print("\n-- A2. robustness of HIGH-LOW (15 diagnostics; never used to pick)")
    V = [("window 6", dict(window=6)), ("window 18", dict(window=18)), ("lags 3..100", dict(lags=LAGS[:-1])),
         ("lags 3,10,50,200", dict(lags=(3, 10, 50, 200))), ("lags 20..200", dict(lags=(20, 50, 100, 200))), ("skip 1 session", dict(skip=1)),
         ("skip 5 sessions", dict(skip=5))] + [(f"every 21 sessions, offset {o}", dict(e=cal[o::21])) for o in range(0, 21, 3)] \
        + [("lags + 400 (shorter sample)", dict(lags=LAGS + (400,)))]
    for lbl, kw in V:
        P, _ = make(**kw); print(f"  {lbl:30} {periods(spread(P)[2])}")

    sig = FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS)); live = FA.build(AS, sig)
    start = min(G)[0]
    live_w = [t for t in live if t["t"] > start]
    def show(name, T, port=challenger.DEF_PORT):
        if len(T) < 20 or not any(t["pnl_pct"] < 0 for t in T):
            print(f"{name:42} n={len(T)} too few trades or no losers: not reported"); return
        row(name, T, port, cut)
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            Q = FA.span(T, a, b)
            if len(Q) >= 20 and any(t["pnl_pct"] < 0 for t in Q): row("   " + lbl, Q, port, cut)
    print(f"\n-- B. monthly sleeve, SPY>200d, 10% x 10, 4 ATR stop; first gated month {start[:10]}")
    S = book(G)
    show("LIVE-like, full history", live); show("LIVE-like, sleeve window only", live_w)
    show("S top quintile forecast", S, SLEEVE_PORT)
    show("C bottom quintile forecast", book(G, high=False), SLEEVE_PORT)
    show("LIVE-like + S (shared 12 slots)", live_w + S)
    print("  random-pick placebo, 1000 draws (same months and counts)")
    real = lab.portfolio(S, **SLEEVE_PORT); res = []
    for n in range(1000):
        rng = random.Random(n)
        Q = [dict(t, score=rng.random()) for _, v in sorted(G.items()) for t in rng.sample(v, len(pick(v, "er", True)))]
        x = lab.portfolio(Q, **SLEEVE_PORT); res.append((x["pf_pct"], x["ret_pct"]))
    print(f"  S PF {real['pf_pct']} beats {sum(real['pf_pct'] > a for a, _ in res)/10:.0f}% (median {sorted(a for a, _ in res)[500]}) | "
          f"return {real['ret_pct']} beats {sum(real['ret_pct'] > b for _, b in res)/10:.0f}% (median {sorted(b for _, b in res)[500]})")
    closes = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    days = [d for d in cal if d > start]
    def mtm(name, T, **k):
        res = simulate([dict(t, px=closes[t["sym"]][t["t"]]) for t in T], closes, days, cash0=1e5, whole=False, **k); s = stats(res, cut)
        print(f"  {name:32} n={s['n']} PF={s['pf']} ret={s['ret']} mtmDD={s['mdd']} L12={s['l12']} years={s['years']}")
        me = {}
        for d, v in res["curve"]: me[d[:7]] = v
        vals = [1e5] + [me[m] for m in sorted(me)]
        return [y / x - 1 for x, y in zip(vals, vals[1:])]
    print("  dollar simulator, daily mark-to-market (same window)")
    a = mtm("LIVE-like", live_w, size_pct=10, max_pos=12, per_day=4, gross_pct=100)
    b = mtm("S alone", S, size_pct=10, max_pos=10, per_day=10, gross_pct=100)
    mtm("LIVE + S", live_w + S, size_pct=10, max_pos=12, per_day=4, gross_pct=100)
    print("  monthly corr with LIVE:", round(statistics.correlation(a, b), 2))
    spy = dict(zip(cal, sweep.build(raw["SPY"])["c"]))
    print("  SPY return same window %:", round((spy[cal[-1]] / spy[start] - 1) * 100, 1))

    print("\n-- C. conditioner on LIVE-like trades: forecast rank across stocks (latest month-end coefficients before the signal day)")
    months = sorted(EB); cache = {}
    def rank(t):
        d = t["t"]; j = bisect.bisect_left(months, d) - 1
        if j < 0: return None
        if d not in cache:
            vals = {}
            for s in stocks:
                i = IX[s].get(d)
                a = ma_ratios(AS[s]["c"], i) if i is not None else None
                if a: vals[s] = forecast(EB[months[j]], a)
            cache[d] = vals
        v = cache[d]
        return sum(x < v[t["sym"]] for x in v.values()) / len(v) if t["sym"] in v else None
    rk = {(t["sym"], t["t"]): rank(t) for t in live if t["sym"] in stocks}
    base = [t for t in live if rk.get((t["sym"], t["t"])) is not None]
    print(f"  live stock signals with a forecast: {len(base)} | median rank {statistics.median(rk[(t['sym'], t['t'])] for t in base):.2f}")
    show("LIVE-like with a forecast", base)
    for nm, f in (("rank>=0.50", lambda r: r >= .5), ("rank<0.50", lambda r: r < .5), ("rank>=0.80", lambda r: r >= .8),
                  ("rank<0.80", lambda r: r < .8), ("rank>=0.20", lambda r: r >= .2), ("rank<0.20", lambda r: r < .2)):
        show(nm, [t for t in base if f(rk[(t["sym"], t["t"])])])

if __name__ == "__main__":
    main()
