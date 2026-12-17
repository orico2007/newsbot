"""Lab run 239 (2026-12-17): "Daily Return Information" (web idea: Cakici, Fieberg, Neszveda, Bianchi & Zaremba 2026).
Sources (all SECONDARY; the paper itself was not read): https://alphaarchitect.com/daily-stock-returns/
https://paperswithbacktest.com/strategies/a-unified-framework-for-anomalies-based-on-daily-returns
https://www.cxoadvisory.com/technical-trading/applying-machine-learning-to-recent-daily-returns/   (paper: SSRN 6005614)
Published claim (unverified): US stocks 1937-2024, decile long-short about 1.57% a month GROSS, turnover about 93%.
Idea: the last 21 daily returns (each minus that day's cross-sectional mean), in time order and sorted by size, are two
feature vectors; an elastic net fitted on all past months (refit every December) forecasts next month's return.
Rules fixed before the first run: one net per vector, alpha 0.001, l1_ratio 0.5, standardised features, demeaned target;
DRI = mean of the two forecasts' cross-sectional z scores. First fit once 18 months of targets exist. Sleeve: top fifth, one month, 4 ATR stop.
The paper's penalties and weighting were not available, so these are ours. DEVIATIONS: about 125 large caps not CRSP,
quintiles not deciles, 2018-11 history only, signal and fill on the same close. Research only (needs numpy + scikit-learn,
which the live bot does not use). Usage: python3 lab_dri.py"""
import bisect, datetime, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from sweep import sim
from lab_52wh import row
from lab_stmom import NON_STOCKS, SLEEVE_PORT, month_ends
from lab_salience import spearman, periods, pick, excess, residual

N = 21

def day_means(AS, stocks):
    acc = {}
    for s in stocks:
        A = AS[s]
        for i in range(1, len(A["c"])): acc.setdefault(A["t"][i], []).append(A["c"][i] / A["c"][i - 1] - 1)
    return {d: sum(v) / len(v) for d, v in acc.items()}

def features(A, i, M, n=N):
    """(chronological, ranked) excess daily returns of the n sessions ending at i; chronological[0] is the latest."""
    if i < n: return None
    x = [A["c"][j] / A["c"][j - 1] - 1 - M[A["t"][j]] for j in range(i, i - n, -1)]
    return x, sorted(x, reverse=True)

def zscores(v):
    m = statistics.mean(v); s = statistics.pstdev(v)
    return [(x - m) / s if s > 1e-12 else 0.0 for x in v]

def months_data(AS, IX, stocks, ends, M):
    """[(d, nx, syms, features, demeaned next returns)] for each consecutive pair of rebalance dates."""
    out = []
    for d, nx in zip(ends, ends[1:]):
        syms, F, y = [], [], []
        for s in sorted(stocks):
            i, k = IX[s].get(d), IX[s].get(nx)
            f = features(AS[s], i, M) if i is not None and k is not None else None
            if f: syms.append(s); F.append(f); y.append(AS[s]["c"][k] / AS[s]["c"][i] - 1)
        if len(y) >= 40:
            m = sum(y) / len(y); out.append((d, nx, syms, F, [v - m for v in y]))
    return out

def train_rows(data, d):
    """months whose target return is fully known at the close of d."""
    return [m for m in data if m[1] <= d]

def fit(train, part, spec):
    """returns predict(rows) -> list. part 0 = chronological, 1 = ranked. spec = (kind, alpha)."""
    import numpy as np
    from sklearn.linear_model import ElasticNet, Ridge
    kind, alpha = spec
    def mats(ms):
        return np.array([f[part] for m in ms for f in m[3]]), np.array([v for m in ms for v in m[4]])
    def run(ms, a):
        X, y = mats(ms); mu = X.mean(0); sd = X.std(0) + 1e-12
        mod = Ridge(alpha=a * len(y)) if kind == "ridge" else ElasticNet(alpha=a, l1_ratio=.5, max_iter=20000)
        mod.fit((X - mu) / sd, y)
        return lambda rows: list(mod.predict((np.array([f[part] for f in rows]) - mu) / sd))
    if kind == "valid":          # penalty picked on the last 12 training months, then refit on everything
        head, tail = train[:-12], train[-12:]
        X, y = mats(tail)
        def err(a):
            p = run(head, a)([f for m in tail for f in m[3]])
            return float(((np.array(p) - y) ** 2).mean())
        alpha = min((.0001, .0003, .001, .003, .01), key=err)
    return run(train, alpha)

def forecasts(data, spec=("enet", .001), first="2020-12"):
    """{d: {sym: (dri, z chrono, z rank)}}; models refit at the first forecast and at every December rebalance."""
    out, models = {}, None
    for d, nx, syms, F, _ in data:
        if d[:7] < first: continue
        if models is None or d[5:7] == "12" and d[:4] != fitted:
            tr = train_rows(data, d)
            if len(tr) < 18: continue
            models = [fit(tr, p, spec) for p in (0, 1)]; fitted = d[:4]
        zc, zr = (zscores(m(F)) for m in models)
        out[d] = {s: ((a + b) / 2, a, b) for s, a, b in zip(syms, zc, zr)}
    return out

def panel(AS, IX, data, FC, ctx=None):
    out = {}
    for d, nx, syms, F, _ in data:
        if d not in FC or (ctx is not None and not PT.gate_ok(ctx, d, "long", "spy200")): continue
        c = []
        for s in syms:
            A = AS[s]; i, k = IX[s][d], IX[s][nx]
            if i < 205: continue
            r = sim(A, i, "long", 4.0, "none", k - i)
            if not r: continue
            dri, zc, zr = FC[d][s]
            r.update(sym=s, t_exit=r["te"], side="long", rule="dri", i=i, er=dri, zc=zc, zr=zr,
                     vol=statistics.pstdev([A["c"][j] / A["c"][j - 1] - 1 for j in range(i - 59, i + 1)]),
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
    from lab_retrace import tilt
    AS, ctx = sweep.load_all(); raw = lab.load_bars(); last = raw["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    PT.gate_ok = challenger.gate2
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    stocks = {s for s in AS if s not in NON_STOCKS}
    M = day_means(AS, stocks)
    cal = sweep.build(raw["SPY"])["t"]; ends = month_ends(cal)
    data = months_data(AS, IX, stocks, ends, M)
    FC = forecasts(data); NG = panel(AS, IX, data, FC); G = panel(AS, IX, data, FC, ctx)
    print("data through", last, "| stocks", len(stocks), "| training months", len(data), "| forecast months", len(NG), "gated", len(G),
          "| first", min(NG)[0][:10])

    def spread(P, key="er"):
        hi, lo = excess(P, key, True), excess(P, key, False)
        return hi, lo, {d: hi[d] - lo[d] for d in hi}
    print("\n-- A. next-month return, % per month vs equal-weight stocks (paper: HIGH DRI wins)")
    print("  rank IC     ", periods({d: spearman([t["er"] for t in c], [t["next_cc"] for t in c]) for (d, _), c in NG.items()}, 3))
    for nm, v in zip(("HIGH excess", "LOW excess", "HIGH-LOW"), spread(NG)): print(f"  {nm:12}", periods(v))
    print("  chrono only H-L", periods(spread(NG, "zc")[2]))
    print("  rank only   H-L", periods(spread(NG, "zr")[2]))
    print("  1m losers - winners", periods({d: -v for d, v in spread(NG, "ret1")[2].items()}))
    print("  rank corr DRI vs same-month return",
          round(statistics.mean(spearman([t["er"] for t in c], [t["ret1"] for t in c]) for c in NG.values()), 2))

    print("\n-- A2. robustness of HIGH-LOW (diagnostics only, never used to pick)")
    V = [("alpha 0.0003", dict(spec=("enet", .0003))), ("alpha 0.003", dict(spec=("enet", .003))),
         ("ridge 0.01", dict(spec=("ridge", .01))), ("alpha chosen on last 12 months", dict(spec=("valid", 0)))]
    for lbl, kw in V:
        print(f"  {lbl:32} {periods(spread(panel(AS, IX, data, forecasts(data, **kw)))[2])}")
    for o in (0, 7, 14):
        d2 = months_data(AS, IX, stocks, cal[o::21], M)
        print(f"  {'every 21 sessions, offset ' + str(o):32} {periods(spread(panel(AS, IX, d2, forecasts(d2)))[2])}")

    print("\n-- A3. is it just volatility? (added after seeing A/B: diagnostic only)")
    print("  rank corr DRI vs 60d vol", round(statistics.mean(spearman([t["er"] for t in c], [t["vol"] for t in c]) for c in NG.values()), 2))
    print("  high-vol minus low-vol fifth", periods(spread(NG, "vol")[2]))
    for c in NG.values():
        for t, v in zip(c, residual([t["er"] for t in c], [t["vol"] for t in c])): t["er_nv"] = v
    print("  DRI net of vol H-L          ", periods(spread(NG, "er_nv")[2]))
    for c in G.values():
        for t, v in zip(c, residual([t["er"] for t in c], [t["vol"] for t in c])): t["er_nv"] = v
    for nm, key in (("high 60d vol fifth", "vol"), ("DRI net of vol fifth", "er_nv")):
        row(nm, book(G, key), SLEEVE_PORT, cut)

    live = challenger.live_like(AS, ctx); flat = challenger.live_like(AS, ctx, tilt=False)
    start = min(G)[0]
    live_w = [t for t in live if t["t"] > start]
    def show(name, T, port=challenger.DEF_PORT):
        if len(T) < 20 or not any(t["pnl_pct"] < 0 for t in T):
            print(f"{name:42} n={len(T)} too few trades or no losers: not reported"); return None
        P = row(name, T, port, cut)
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            Q = FA.span(T, a, b)
            if len(Q) >= 20 and any(t["pnl_pct"] < 0 for t in Q): row("   " + lbl, Q, port, cut)
        return P
    print(f"\n-- B. monthly sleeve, SPY>200d, 10% x 10, 4 ATR stop; first gated month {start[:10]}")
    S = book(G)
    show("CHAMPION, full history", live); show("CHAMPION, sleeve window", live_w)
    show("S top fifth DRI", S, SLEEVE_PORT)
    show("C bottom fifth DRI", book(G, high=False), SLEEVE_PORT)
    show("R 1m losers fifth (plain reversal)", book(G, "ret1", False), SLEEVE_PORT)
    show("CHAMPION + S (shared 12 slots)", live_w + S)
    real = lab.portfolio(S, **SLEEVE_PORT); res = []
    for n in range(1000):
        rng = random.Random(n)
        Q = [dict(t, score=rng.random()) for _, v in sorted(G.items()) for t in rng.sample(v, len(pick(v, "er", True)))]
        x = lab.portfolio(Q, **SLEEVE_PORT); res.append((x["pf_pct"], x["ret_pct"]))
    print(f"  placebo: S PF {real['pf_pct']} beats {sum(real['pf_pct'] > a for a, _ in res)/10:.0f}% (median {sorted(a for a, _ in res)[500]}) | "
          f"return {real['ret_pct']} beats {sum(real['ret_pct'] > b for _, b in res)/10:.0f}% (median {sorted(b for _, b in res)[500]})")
    closes = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    days = [d for d in cal if d > start]
    def mtm(name, T, **k):
        r = simulate([dict(t, px=closes[t["sym"]][t["t"]]) for t in T], closes, days, cash0=1e5, whole=False, **k); s = stats(r, cut)
        print(f"  {name:32} n={s['n']} PF={s['pf']} ret={s['ret']} mtmDD={s['mdd']} L12={s['l12']} years={s['years']}")
        me = {}
        for d, v in r["curve"]: me[d[:7]] = v
        vals = [1e5] + [me[m] for m in sorted(me)]
        return [y / x - 1 for x, y in zip(vals, vals[1:])]
    print("  dollar simulator, daily mark-to-market (same window)")
    a = mtm("CHAMPION", live_w, size_pct=10, max_pos=12, per_day=4, gross_pct=100)
    b = mtm("S alone", S, size_pct=10, max_pos=10, per_day=10, gross_pct=100)
    mtm("CHAMPION + S", live_w + S, size_pct=10, max_pos=12, per_day=4, gross_pct=100)
    print("  monthly corr with champion:", round(statistics.correlation(a, b), 2))
    spy = dict(zip(cal, sweep.build(raw["SPY"])["c"]))
    print("  SPY return same window %:", round((spy[cal[-1]] / spy[start] - 1) * 100, 1))

    print("\n-- C. conditioner on champion trades: DRI rank across stocks, coefficients and features both as of the signal day")
    months = sorted(FC); cache = {}
    models = {}
    def rank(t):
        d = t["t"]; j = bisect.bisect_right(months, d) - 1
        if j < 0 or t["sym"] not in stocks: return None
        if d not in cache:
            dec = max((m for m in months[:j + 1] if m[5:7] == "12"), default=months[0])
            if dec not in models:
                tr = train_rows(data, dec); models[dec] = [fit(tr, p, ("enet", .001)) for p in (0, 1)]
            syms, F = [], []
            for s in sorted(stocks):
                i = IX[s].get(d)
                f = features(AS[s], i, M) if i is not None else None
                if f: syms.append(s); F.append(f)
            zc, zr = (zscores(m(F)) for m in models[dec])
            cache[d] = {s: a + b for s, a, b in zip(syms, zc, zr)}
        v = cache[d]
        return sum(x < v[t["sym"]] for x in v.values()) / len(v) if t["sym"] in v else None
    rows = [(f, t, rank(t)) for f, t in zip(flat, live)]
    F = [f for f, t, r in rows if r is not None]; T = [dict(t, _k=r) for f, t, r in rows if r is not None]
    print(f"  champion stock trades with a forecast: {len(T)} | median DRI rank {statistics.median(t['_k'] for t in T):.2f}")
    show("champion with a forecast", T)
    RULES = [("rank>=0.50", lambda t: t["_k"] >= .5), ("rank<0.50", lambda t: t["_k"] < .5),
             ("rank>=0.20", lambda t: t["_k"] >= .2), ("rank<0.80", lambda t: t["_k"] < .8)]
    E = {}
    for nm, k in RULES:
        Q = [t for t in T if k(t)]
        show("keep " + nm, Q)
        E[nm] = lab.portfolio(FA.span(Q, "2021", "2023"), **challenger.DEF_PORT)["pf_pct"]
    best = max(E, key=E.get)
    print("  EARLY PICK:", best, E[best])
    show("TILT 1.25/0.75 on early pick", tilt(F, T, dict(RULES)[best]))
    print("variants: 1 sleeve + 4 skip rules + 1 tilt = 6 decisions; 7 robustness + 2 volatility diagnostics (run239)")

if __name__ == "__main__":
    main()
