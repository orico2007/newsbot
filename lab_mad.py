"""Lab run 144 (2026-12-05): "moving average distance" MAD = MA21/MA200 (web idea: Avramov, Kaplanski & Subrahmanyam).
Sources: https://anderson-review.ucla.edu/wp-content/uploads/2021/03/Avramov-Kaplanski-Subra_2018_SSRN-id3111334.pdf (first 100k
characters) and https://alphaarchitect.com/moving-average-distance/ . Published claim (unverified, US 1977-2018, long-short, gross):
stocks in the top MAD decile with MAD at least one cross-sectional sigma above 1 beat the bottom ones; the long side is stronger.
Rules, fixed before the first run: at each month-end, MAD for every stock; primary sleeve S = top decile AND MAD >= 1+sigma,
hold to the next month-end, 4 ATR stop, SPY>200d, 10% x 10. Entries/exits through 2025 only; 2026 sealed. Backtest only."""
import random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from sweep import sim
from lab_52wh import row
from lab_stmom import NON_STOCKS, SLEEVE_PORT, month_ends

END = "2025-12-31"

def mad(c, i, short=21, long=200):
    if i < long - 1: return None
    return (sum(c[i - short + 1:i + 1]) / short) / (sum(c[i - long + 1:i + 1]) / long)

def select(vals, frac=0.1, sigma_mult=1.0, high=True):
    """vals {sym: MAD}. Names in the top (bottom) `frac` whose distance above (below) 1 is >= sigma_mult x cross-sectional stdev."""
    if len(vals) < 2: return []
    sd = statistics.pstdev(vals.values()); k = max(1, round(len(vals) * frac))
    order = sorted(vals, key=lambda s: (-vals[s] if high else vals[s], s))[:k]
    if sigma_mult is None: return order
    return [s for s in order if (vals[s] - 1 if high else 1 - vals[s]) >= sigma_mult * sd]

def main():
    import lab_filteraudit as FA
    from lab_smallacct import simulate, stats
    AS, ctx = sweep.load_all(); raw = lab.load_bars(); PT.gate_ok = challenger.gate2
    cal = [d for d in sweep.build(raw["SPY"])["t"]]; ends = [d for d in month_ends(cal) if d <= END]
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    stocks = sorted(s for s in AS if s not in NON_STOCKS)

    months = []   # (month-end, {sym: (i, k, mad, mom, prox)})
    for d, nx in zip(ends, ends[1:]):
        v = {}
        for s in stocks:
            i, k = IX[s].get(d), IX[s].get(nx)
            if i is None or k is None or i < 205: continue
            c = AS[s]["c"]
            mom = c[i - 21] / c[i - 252] - 1 if i >= 252 else None
            prox = c[i] / max(c[max(0, i - 251):i + 1])
            v[s] = (i, k, mad(c, i), mom, prox)
        if len(v) >= 40: months.append((d, v))
    print("first formation", months[0][0][:10], "last", months[-1][0][:10], "months", len(months), "stocks/month", statistics.median(len(v) for _, v in months))

    def trade(d, s, v, score):
        i, k = v[s][0], v[s][1]
        r = sim(AS[s], i, "long", 4.0, "none", k - i)
        if not r: return None
        r.update(sym=s, t_exit=r["te"], side="long", rule="mad", i=i, score=score,
                 next_cc=(AS[s]["c"][k] / AS[s]["c"][i] - 1) * 100)
        return r

    def book(frac=0.1, sm=1.0, high=True, gate=True, key=2, count_like=False, rng=None):
        out = []
        for d, v in months:
            if gate and not PT.gate_ok(ctx, d, "long", "spy200"): continue
            vals = {s: x[2] for s, x in v.items()}
            if rng is not None or count_like:
                n = len(select(vals, frac, sm, high))
                if rng is not None: names = rng.sample(sorted(v), n)
                else:
                    pool = [s for s in v if v[s][key] is not None]
                    names = sorted(pool, key=lambda s: (-v[s][key], s))[:n]
            else: names = select(vals, frac, sm, high)
            for s in names:
                t = trade(d, s, v, rng.random() if rng else (v[s][key] if high else -v[s][key]) or 0)
                if t and t["t_exit"][:10] <= END: out.append(t)
        return out

    print("\n-- A. next-month close-to-close return minus equal-weight universe, % per month (no gate)")
    def periods(d):
        f = lambda a, b: [x for m, x in d.items() if a <= m[:4] <= b]
        def s(x): return f"{statistics.fmean(x):+.2f} (t {statistics.fmean(x) / statistics.stdev(x) * len(x) ** .5:+.1f}, n {len(x)})" if len(x) > 2 else "-"
        return f"21-23 {s(f('2021', '2023'))} | 24-25 {s(f('2024', '2025'))} | " + " ".join(f"{y}:{statistics.fmean(f(y, y)):+.2f}" for y in ("2021", "2022", "2023", "2024", "2025") if f(y, y))
    ret = lambda v, s: (AS[s]["c"][v[s][1]] / AS[s]["c"][v[s][0]] - 1) * 100
    def excess(frac, sm, high, key=None):
        out = {}
        for d, v in months:
            vals = {s: x[2] for s, x in v.items()}; names = select(vals, frac, sm, high)
            if key is not None: names = sorted((s for s in v if v[s][key] is not None), key=lambda s: (-v[s][key], s))[:len(names)]
            if names: out[d] = statistics.fmean(ret(v, s) for s in names) - statistics.fmean(ret(v, s) for s in v)
        return out
    for nm, a in (("S top decile + sigma", (0.1, 1.0, True)), ("top decile", (0.1, None, True)), ("top quintile + sigma", (0.2, 1.0, True)),
                  ("bottom decile + sigma", (0.1, 1.0, False)), ("bottom decile", (0.1, None, False))):
        print(f"  {nm:24}", periods(excess(*a)))
    print(f"  {'12-1m momentum, same n':24}", periods(excess(0.1, 1.0, True, 3)))
    print(f"  {'52w-high proximity, same n':24}", periods(excess(0.1, 1.0, True, 4)))
    n_s = [len(select({s: x[2] for s, x in v.items()}, 0.1, 1.0)) for _, v in months]
    print("  names per month in S: median", statistics.median(n_s), "min", min(n_s))

    live = challenger.live_like(AS, ctx)
    S = book(); start = min(t["t"] for t in S)
    live = [t for t in live if t["t"][:10] <= END and t["t_exit"][:10] <= END]
    live_w = [t for t in live if t["t"] >= start]
    def show(name, T, port=SLEEVE_PORT):
        if len(T) < 20 or not any(t["pnl_pct"] < 0 for t in T): print(f"{name:42} n={len(T)} too few trades: not reported"); return
        row(name, T, port, "2025-01-01")
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            Q = FA.span(T, a, b)
            if len(Q) >= 20 and any(t["pnl_pct"] < 0 for t in Q): row("   " + lbl, Q, port, "2025-01-01")
    print(f"\n-- B. sleeves (L12 = calendar 2025); sleeve starts {start[:10]}")
    show("CHAMPION full history", live, challenger.DEF_PORT); show("CHAMPION sleeve window", live_w, challenger.DEF_PORT)
    show("S top decile + sigma, SPY>200d", S)
    show("V1 top decile, no sigma", book(sm=None))
    show("V2 top quintile + sigma", book(frac=0.2))
    show("V3 S without SPY gate", book(gate=False))
    show("C bottom decile (control)", book(sm=None, high=False))
    show("momentum 12-1m, same n (control)", book(key=3, count_like=True))
    show("52w-high proximity, same n (control)", book(key=4, count_like=True))
    show("CHAMPION + S (shared 12 slots)", live_w + S, challenger.DEF_PORT)

    real = lab.portfolio(S, **SLEEVE_PORT)
    res = [lab.portfolio(book(rng=random.Random(n)), **SLEEVE_PORT) for n in range(500)]
    print(f"  placebo 500 random books: S PF {real['pf_pct']} beats {sum(real['pf_pct'] > r['pf_pct'] for r in res) / 5:.0f}% (median {statistics.median(r['pf_pct'] for r in res):.2f}), "
          f"return {real['ret_pct']} beats {sum(real['ret_pct'] > r['ret_pct'] for r in res) / 5:.0f}% (median {statistics.median(r['ret_pct'] for r in res):.1f})")

    closes = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    days = [d for d in cal if start <= d[:10] <= END]
    def mtm(name, T, **k):
        r = simulate([dict(t, px=closes[t["sym"]][t["t"]]) for t in T], closes, days, cash0=1e5, whole=False, **k); s = stats(r, "2025-01-01")
        print(f"  {name:20} n={s['n']} PF={s['pf']} ret={s['ret']} mtmDD={s['mdd']} L12={s['l12']} years={s['years']}")
        me = {}
        for d, v in r["curve"]: me[d[:7]] = v
        vals = [1e5] + [me[m] for m in sorted(me)]
        return [y / x - 1 for x, y in zip(vals, vals[1:])]
    print("  dollar simulator, daily mark-to-market, sleeve window")
    a = mtm("CHAMPION", live_w, size_pct=10, max_pos=12, per_day=4, gross_pct=100)
    b = mtm("S alone", S, size_pct=10, max_pos=10, per_day=10, gross_pct=100)
    mtm("CHAMPION + S", live_w + S, size_pct=10, max_pos=12, per_day=4, gross_pct=100)
    spy = dict(zip(cal, sweep.build(raw["SPY"])["c"]))
    m = {}
    for d in days: m[d[:7]] = spy[d]
    sv = [spy[days[0]]] + [m[x] for x in sorted(m)]; sr = [y / x - 1 for x, y in zip(sv, sv[1:])]
    print(f"  monthly corr: champion~S {statistics.correlation(a, b):.2f} | S~SPY {statistics.correlation(b, sr):.2f} | SPY return % {(spy[days[-1]] / spy[days[0]] - 1) * 100:.1f}")

    print("\n-- C. conditioner on champion trades (flat size so PF is not tilt-weighted)")
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if t["t_exit"][:10] <= END and t["sym"] in set(stocks)]
    info = {}
    for t in flat:
        i = IX[t["sym"]].get(t["t"]); x = mad(AS[t["sym"]]["c"], i) if i is not None else None
        if x is None: continue
        others = [y for y in (mad(AS[s]["c"], IX[s][t["t"]]) for s in stocks if t["t"] in IX[s]) if y is not None]
        info[(t["sym"], t["t"])] = (x, sum(y < x for y in others) / len(others))
    base = [t for t in flat if (t["sym"], t["t"]) in info]
    g = lambda t: info[(t["sym"], t["t"])]
    print("  champion stock signals with MAD:", len(base), "| median MAD", round(statistics.median(g(t)[0] for t in base), 3))
    show("all with MAD", base, challenger.DEF_PORT)
    for nm, f in (("MAD>=1.0", lambda x, r: x >= 1.0), ("MAD<1.0", lambda x, r: x < 1.0), ("MAD>=1.1", lambda x, r: x >= 1.1),
                  ("MAD<1.1", lambda x, r: x < 1.1), ("rank>=0.5", lambda x, r: r >= .5), ("rank<0.5", lambda x, r: r < .5)):
        Q = [t for t in base if f(*g(t))]
        show(nm, Q, challenger.DEF_PORT)
        if Q: print(f"      all-signal avg {statistics.fmean(t['pnl_pct'] for t in Q):+.2f}% n={len(Q)}")

if __name__ == "__main__":
    main()
