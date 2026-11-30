"""Lab run 100 (2026-11-30): salience theory (web idea: Cosemans & Frehen, "Salience Theory and Stock Prices").
Sources: https://www.aaii.com/files/pdf/SalientStocks_FMA.pdf (July 2017 version; read through a fetch agent),
https://research.tilburguniversity.edu/en/publications/salience-theory-and-stock-prices-empirical-evidence/ (search hit).
Paper: for each stock, salience of day s = |r - rm| / (|r| + |rm| + 0.1), rm = equal-weight cross-sectional mean that day; days ranked by
salience (k=1 most salient) get weight 0.7^k, normalised to mean 1; ST = mean(w*r) - mean(r) over one month. LOW ST (salient downside)
should earn MORE next month than HIGH ST. Published value-weighted spread is far smaller than equal-weighted. Backtest only."""
import datetime, math, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from sweep import sim
from lab_52wh import row
from lab_breadth import breadth_series
from lab_sector import feats
from lab_stmom import NON_STOCKS, SLEEVE_PORT, month_ends, tstat

def salience(r, rm, theta=0.1):
    return abs(r - rm) / (abs(r) + abs(rm) + theta)

def st_value(rets, mkt, delta=0.7, theta=0.1):
    """salience-weighted mean return minus plain mean return (the paper's cov[w, r])."""
    n = len(rets)
    order = sorted(range(n), key=lambda j: -salience(rets[j], mkt[j], theta))
    w = [0.0] * n
    for k, j in enumerate(order, 1): w[j] = delta ** k
    tot = sum(w)
    return sum(w[j] * rets[j] for j in range(n)) / tot - sum(rets) / n

def spearman(a, b):
    def rk(v):
        o = sorted(range(len(v)), key=v.__getitem__); r = [0] * len(v)
        for k, j in enumerate(o): r[j] = k
        return r
    return statistics.correlation(rk(a), rk(b))

def residual(y, *xs):
    """OLS residual of y on the regressors (with intercept), by successive orthogonalisation."""
    def demean(v):
        m = sum(v) / len(v); return [a - m for a in v]
    def take(v, b):
        den = sum(q * q for q in b)
        if den <= 1e-18: return v
        k = sum(p * q for p, q in zip(v, b)) / den
        return [p - k * q for p, q in zip(v, b)]
    basis = []
    for x in xs:
        x = demean(x)
        for b in basis: x = take(x, b)
        basis.append(x)
    y = demean(y)
    for b in basis: y = take(y, b)
    return y

def returns_by_day(AS, stocks):
    R = {s: {A["t"][i]: A["c"][i] / A["c"][i - 1] - 1 for i in range(1, len(A["c"]))} for s, A in AS.items() if s in stocks}
    acc = {}
    for v in R.values():
        for d, r in v.items(): acc.setdefault(d, []).append(r)
    return R, {d: sum(v) / len(v) for d, v in acc.items()}

def window_st(A, R, M, i, n, delta=0.7, theta=0.1):
    """(ST, total return, max daily return) over the n sessions ending at index i."""
    if i - n < 0: return None
    days = A["t"][i - n + 1:i + 1]
    r = [R[d] for d in days]
    return st_value(r, [M[d] for d in days], delta, theta), A["c"][i] / A["c"][i - n] - 1, max(r)

def panel(AS, IX, R, M, ends, ctx=None, delta=0.7, theta=0.1, skip=0, start="2021-01"):
    """{(month-end, next month-end): [candidate]}. Formation = the calendar month's sessions (min 15); skip drops the last sessions."""
    out = {}
    for prev, d, nx in zip(ends, ends[1:], ends[2:]):
        if d < start or (ctx is not None and not PT.gate_ok(ctx, d, "long", "spy200")): continue
        c = []
        for s in R:
            A = AS[s]; h, i, k = IX[s].get(prev), IX[s].get(d), IX[s].get(nx)
            if h is None or i is None or k is None or i < 205 or i - h < 15: continue
            x = window_st(A, R[s], M, i - skip, i - h - skip, delta, theta)
            r = sim(A, i, "long", 4.0, "none", k - i)
            if not r or x is None: continue
            r.update(sym=s, t_exit=r["te"], side="long", rule="st", i=i, st=x[0], ret1=x[1], mx=x[2],
                     next_cc=(A["c"][k] / A["c"][i] - 1) * 100)
            c.append(r)
        if len(c) < 20: continue
        for key, ctl in (("res_ret", ("ret1",)), ("res_both", ("ret1", "mx"))):
            for t, v in zip(c, residual([t["st"] for t in c], *[[t[x] for t in c] for x in ctl])): t[key] = v
        out[(d, nx)] = c
    return out

def pick(c, key, high, frac=0.2):
    s = sorted(c, key=lambda t: t[key], reverse=high)
    return s[:max(1, round(len(s) * frac))]

def periods(by_date, digits=2):
    def f(lo, hi):
        v = [e for d, e in by_date.items() if lo <= d[:4] <= hi]
        return f"{statistics.mean(v):+.{digits}f} (t={tstat(v):+.1f}, n={len(v)})" if len(v) > 2 else "-"
    ys = {y: round(statistics.mean([e for d, e in by_date.items() if d[:4] == y]), digits) for y in sorted({d[:4] for d in by_date})}
    return f"21-23 {f('2021','2023')} | 24-25 {f('2024','2025')} | all {f('2021','2026')} | {ys}"

def excess(P, key, high):
    return {d: statistics.mean(t["next_cc"] for t in pick(c, key, high)) - statistics.mean(t["next_cc"] for t in c)
            for (d, _), c in sorted(P.items()) if c}

def book(P, key, high):
    return [dict(t, score=t[key] if high else -t[key]) for _, c in sorted(P.items()) for t in pick(c, key, high)]

def main():
    import lab_filteraudit as FA
    from lab_smallacct import simulate, stats
    AS, ctx = sweep.load_all(); raw = lab.load_bars(); last = raw["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    PT.gate_ok = challenger.gate2
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    stocks = {s for s in AS if s not in NON_STOCKS}
    R, M = returns_by_day(AS, stocks)
    cal = sweep.build(raw["SPY"])["t"]; ends = month_ends(cal)
    NG = panel(AS, IX, R, M, ends); G = panel(AS, IX, R, M, ends, ctx)
    print("data through", last, "| stocks", len(stocks), "| months", len(NG), "gated", len(G), "| first", min(NG)[0][:10], "| stocks/month", statistics.median(len(c) for c in NG.values()))

    def decomposition(label, P):
        print(f"  [{label}]")
        for key in ("st", "res_ret", "res_both", "ret1", "mx"):
            ic = {d: spearman([t[key] for t in c], [t["next_cc"] for t in c]) for (d, _), c in P.items()}
            print(f"  IC {key:8} {periods(ic, 3)}")
        for key in ("st", "res_ret", "res_both", "ret1"):
            lo, hi = excess(P, key, False), excess(P, key, True)
            print(f"  {key:8} LOW  excess {periods(lo)}")
            print(f"  {key:8} HIGH excess {periods(hi)}")
            print(f"  {key:8} LOW-HIGH    {periods({d: lo[d] - hi[d] for d in lo})}")
    print("\n-- A. next-month return, % per month vs equal-weight universe (paper: LOW > HIGH, IC < 0)")
    decomposition("all months", NG)
    c = [t for v in NG.values() for t in v]
    print("  rank corr ST vs same-month return", round(statistics.mean(spearman([t["st"] for t in v], [t["ret1"] for t in v]) for v in NG.values()), 2),
          "| ST vs MAX", round(statistics.mean(spearman([t["st"] for t in v], [t["mx"] for t in v]) for v in NG.values()), 2))

    print("\n-- A2. robustness of the LOW-HIGH ST spread (diagnostics, never used to pick)")
    for lbl, kw in (("delta 0.5", dict(delta=0.5)), ("delta 0.9", dict(delta=0.9)), ("theta 0.01", dict(theta=0.01)), ("skip 1 session", dict(skip=1))):
        P = panel(AS, IX, R, M, ends, **kw); lo, hi = excess(P, "st", False), excess(P, "st", True)
        print(f"  {lbl:15} {periods({d: lo[d] - hi[d] for d in lo})}")

    B = breadth_series(AS); F = feats(AS)
    sig = FA.raw_signals(AS, ctx, B, F); live = FA.build(AS, sig)
    from lab_cooldown import tilted
    def show(name, T, port=challenger.DEF_PORT):
        if len(T) < 20 or not any(t["pnl_pct"] < 0 for t in T):
            print(f"{name:42} n={len(T)} too few trades or no losers: not reported"); return
        row(name, T, port, cut)
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            Q = FA.span(T, a, b)
            if len(Q) >= 20 and any(t["pnl_pct"] < 0 for t in Q): row("   " + lbl, Q, port, cut)

    print("\n-- B. monthly sleeves, SPY>200d, 10% x 10, 4 ATR stop")
    show("LIVE-like", live)
    S = {}
    for nm, key, high in (("S1 low ST (paper long side)", "st", False), ("S2 low ST|ret1,MAX", "res_both", False),
                          ("C1 high ST (paper short side)", "st", True), ("C2 low 1m return (plain reversal)", "ret1", False)):
        S[nm] = (book(G, key, high), key, high); show(nm, S[nm][0], SLEEVE_PORT)
    for nm in list(S)[:2]:
        show("LIVE + " + nm, live + S[nm][0])
    print("  random-pick placebo, 1000 draws (same months and counts)")
    for nm, (T, key, high) in S.items():
        real = lab.portfolio(T, **SLEEVE_PORT); res = []
        for n in range(1000):
            rng = random.Random(n)
            Q = [dict(t, score=rng.random()) for _, v in sorted(G.items()) for t in rng.sample(v, len(pick(v, key, high)))]
            x = lab.portfolio(Q, **SLEEVE_PORT); res.append((x["pf_pct"], x["ret_pct"]))
        print(f"  {nm:34} PF beats {sum(real['pf_pct'] > a for a, _ in res)/10:.0f}% (median {sorted(a for a, _ in res)[500]}) | return beats {sum(real['ret_pct'] > b for _, b in res)/10:.0f}% (median {sorted(b for _, b in res)[500]})")
    closes = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    days = [d for d in cal if d >= "2021-01"]
    def mtm(name, T, **k):
        res = simulate([dict(t, px=closes[t["sym"]][t["t"]]) for t in T], closes, days, cash0=1e5, whole=False, **k); s = stats(res, cut)
        print(f"  {name:40} n={s['n']} PF={s['pf']} ret={s['ret']} mtmDD={s['mdd']} L12={s['l12']} years={s['years']}")
        me = {}
        for d, v in res["curve"]: me[d[:7]] = v
        vals = [1e5] + [me[m] for m in sorted(me)]
        return [y / x - 1 for x, y in zip(vals, vals[1:])]
    print("  dollar simulator, daily mark-to-market")
    a = mtm("LIVE-like", live, size_pct=10, max_pos=12, per_day=4, gross_pct=100)
    for nm in list(S)[:2]:
        b = mtm(nm + " alone", S[nm][0], size_pct=10, max_pos=10, per_day=10, gross_pct=100)
        mtm("LIVE + " + nm, live + S[nm][0], size_pct=10, max_pos=12, per_day=4, gross_pct=100)
        print("  monthly corr with LIVE:", round(statistics.correlation(a, b), 2))
    spy = {d[:7]: v for d, v in zip(sweep.build(raw["SPY"])["t"], sweep.build(raw["SPY"])["c"]) if d >= "2020-12"}
    sv = [spy[m] for m in sorted(spy)]; sr = [y / x - 1 for x, y in zip(sv, sv[1:])]
    print("  SPY return same months %:", round((sv[-1] / sv[0] - 1) * 100, 1))

    print("\n-- C. conditioner on LIVE-like trades: rolling ST rank across stocks, known at the signal close")
    cache = {}
    def rank(t, n):
        d = t["t"]
        if (d, n) not in cache:
            vals = {}
            for s in stocks:
                i = IX[s].get(d)
                x = window_st(AS[s], R[s], M, i, n) if i is not None else None
                if x: vals[s] = x[0]
            cache[(d, n)] = vals
        v = cache[(d, n)]
        return sum(x < v[t["sym"]] for x in v.values()) / len(v) if t["sym"] in v else None
    base = [t for t in live if t["sym"] in stocks]
    show("LIVE-like, stocks only", base)
    for n in (21, 10, 63):
        rk = {(t["sym"], t["t"]): rank(t, n) for t in base}
        print(f"  window {n}d: median ST rank of live signals {statistics.median(v for v in rk.values() if v is not None):.2f}")
        for nm, f in (("rank<0.10", lambda r: r < .10), ("rank<0.25", lambda r: r < .25), ("rank>=0.25", lambda r: r >= .25), ("rank>=0.50", lambda r: r >= .50)):
            T = [t for t in base if rk[(t["sym"], t["t"])] is not None and f(rk[(t["sym"], t["t"])])]
            if T: show(f"ST{n} {nm}", T)

# --- A3: robustness of the residual spread. Added AFTER seeing A (post hoc); diagnostics only, nothing is picked from it.
def residual_spread(P, controls):
    """monthly LOW-minus-HIGH quintile next return of ST after removing the named controls cross-sectionally."""
    out = {}
    for (d, _), c in sorted(P.items()):
        res = residual([t["st"] for t in c], *[[t[x] for t in c] for x in controls])
        q = [dict(t, z=v) for t, v in zip(c, res)]
        out[d] = (statistics.mean(t["next_cc"] for t in pick(q, "z", False)) - statistics.mean(t["next_cc"] for t in pick(q, "z", True)))
    return out

def robust():
    AS, ctx = sweep.load_all(); raw = lab.load_bars()
    PT.gate_ok = challenger.gate2
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    stocks = {s for s in AS if s not in NON_STOCKS}
    R, M = returns_by_day(AS, stocks)
    cal = sweep.build(raw["SPY"])["t"]; ends = month_ends(cal)
    def add_vol(P):
        for c in P.values():
            for t in c:
                r = [R[t["sym"]][x] for x in AS[t["sym"]]["t"][t["i"] - 20:t["i"] + 1]]
                t["sd"] = statistics.pstdev(r); t["mn"] = min(r)
        return P
    sets = (("ret1", ("ret1",)), ("ret1+MAX", ("ret1", "mx")), ("ret1+MAX+sd21", ("ret1", "mx", "sd")),
            ("ret1+MAX+sd21+MIN", ("ret1", "mx", "sd", "mn")))
    V = [("base", ends, {}), ("delta 0.5", ends, dict(delta=0.5)), ("delta 0.9", ends, dict(delta=0.9)), ("theta 0.01", ends, dict(theta=0.01)),
         ("skip 1", ends, dict(skip=1))] + [(f"every 21 sessions, offset {o}", cal[o::21], {}) for o in range(0, 21, 3)]
    for lbl, e, kw in V:
        P = add_vol(panel(AS, IX, R, M, e, **kw))
        for nm, ctl in sets:
            print(f"  {lbl:30} | {nm:18} {periods(residual_spread(P, ctl)).split(' | {')[0]}")

if __name__ == "__main__":
    import sys
    robust() if "robust" in sys.argv else main()
