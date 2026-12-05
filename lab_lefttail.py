"""Lab run 145 (2026-12-05): left-tail momentum (web idea: Atilgan, Bali, Demirtas & Gunaydin, JFE 2020).
Sources: https://alphaarchitect.com/left-tail-risk-and-left-tail-momentum/ , https://research.sabanciuniv.edu/id/eprint/41624/
(summaries only; the paper itself was not read, and the VaR1 definition below is the usual one from memory). Published claim
(unverified): stocks with high left-tail risk earn lower next-month returns, the SHORT side drives it, and it is strongest after
recent large losses. Rules, fixed before the first run:
VaR1 = minus the 1st percentile of the last 250 daily returns (at least 120). TAILX = VaR1 / stdev of the same returns (tail
beyond ordinary volatility). RECENT = a daily loss worse than the VaR1 measured 42 sessions ago, in the last 21 sessions;
PERSIST = such a loss in BOTH the last 21 and the 21 before. Monthly sleeves: lowest decile of VaR1 / TAILX, hold to next
month-end, 4 ATR stop, SPY>200d. Conditioner on champion signals: rank of the stock among all stocks that day.
Entries/exits through 2025; 2026 sealed. Backtest only."""
import random, statistics

END = "2025-12-31"
LOOK, MIN_OBS, GAP = 250, 120, 21

def returns(c, i, n=LOOK):
    return [c[j] / c[j - 1] - 1 for j in range(max(1, i - n + 1), i + 1)]

def percentile(x, q):
    """linear-interpolation percentile, q in 0..1"""
    s = sorted(x); p = q * (len(s) - 1); lo = int(p); hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (p - lo)

def var1(c, i):
    if i is None or i < MIN_OBS: return None
    return -percentile(returns(c, i), 0.01)

def tailx(c, i):
    v = var1(c, i)
    if v is None: return None
    sd = statistics.pstdev(returns(c, i))
    return v / sd if sd > 0 else None

def recent_flags(c, i):
    """(a breach in the last 21 sessions, a breach in the 21 before) of the VaR1 known 42 sessions ago; None if too short."""
    if i is None or i - 2 * GAP < MIN_OBS: return None
    v = var1(c, i - 2 * GAP)
    hit = lambda a, b: any(c[j] / c[j - 1] - 1 < -v for j in range(a, b + 1))
    return hit(i - GAP + 1, i), hit(i - 2 * GAP + 1, i - GAP)

def rank_frac(x, others):
    """share of `others` strictly below x"""
    return sum(y < x for y in others) / len(others)

def main():
    import lab, sweep, challenger
    import portfolio_test as PT
    import lab_filteraudit as FA
    from sweep import sim
    from lab_52wh import row
    from lab_stmom import NON_STOCKS, SLEEVE_PORT, month_ends
    AS, ctx = sweep.load_all(); raw = lab.load_bars(); PT.gate_ok = challenger.gate2
    cal = sweep.build(raw["SPY"])["t"]; ends = [d for d in month_ends(cal) if d <= END]
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    stocks = sorted(s for s in AS if s not in NON_STOCKS)
    cache = {}
    def feat(s, d):
        k = (s, d)
        if k not in cache:
            i = IX[s].get(d); c = AS[s]["c"]
            cache[k] = None if var1(c, i) is None else (var1(c, i), tailx(c, i), recent_flags(c, i))
        return cache[k]

    months = []   # (month-end, {sym: (i, k, var1, tailx, flags)})
    for d, nx in zip(ends, ends[1:]):
        if d < "2021-01": continue
        v = {}
        for s in stocks:
            i, k = IX[s].get(d), IX[s].get(nx); f = feat(s, d)
            if i is None or k is None or f is None or f[1] is None: continue
            v[s] = (i, k) + f
        if len(v) >= 40: months.append((d, v))
    print("data through", cal[-1][:10], "| first formation", months[0][0][:10], "last", months[-1][0][:10], "months", len(months),
          "stocks/month", statistics.median(len(v) for _, v in months))

    pick = lambda v, key, frac, low: sorted(v, key=lambda s: (v[s][key] if low else -v[s][key], s))[:max(1, round(len(v) * frac))]
    ret = lambda v, s: (AS[s]["c"][v[s][1]] / AS[s]["c"][v[s][0]] - 1) * 100
    print("\n-- A. next-month return minus equal-weight universe, % per month (no gate)")
    def periods(d):
        f = lambda a, b: [x for m, x in d.items() if a <= m[:4] <= b]
        def s(x): return f"{statistics.fmean(x):+.2f} (t {statistics.fmean(x) / statistics.stdev(x) * len(x) ** .5:+.1f}, n {len(x)})" if len(x) > 2 else "-"
        return f"21-23 {s(f('2021', '2023'))} | 24-25 {s(f('2024', '2025'))} | " + " ".join(f"{y}:{statistics.fmean(f(y, y)):+.2f}" for y in ("2021", "2022", "2023", "2024", "2025") if f(y, y))
    def excess(names_of):
        out = {}
        for d, v in months:
            n = names_of(v)
            if n: out[d] = statistics.fmean(ret(v, s) for s in n) - statistics.fmean(ret(v, s) for s in v)
        return out
    for key, nm in ((2, "VaR1"), (3, "TAILX")):
        for frac, fl in ((0.1, "decile"), (0.2, "quintile")):
            for low in (True, False):
                print(f"  {nm:6} {'low ' if low else 'high'} {fl:8}", periods(excess(lambda v, k=key, f=frac, l=low: pick(v, k, f, l))))
    have = lambda v: [s for s in v if v[s][4] is not None]
    print(f"  {'RECENT breach':20}", periods(excess(lambda v: [s for s in have(v) if v[s][4][0]])))
    print(f"  {'PERSIST breach':20}", periods(excess(lambda v: [s for s in have(v) if all(v[s][4])])))

    def book(key, frac=0.1, low=True, rng=None):
        out = []
        for d, v in months:
            if not PT.gate_ok(ctx, d, "long", "spy200"): continue
            names = pick(v, key, frac, low)
            if rng is not None: names = rng.sample(sorted(v), len(names))
            for s in names:
                i, k = v[s][0], v[s][1]
                r = sim(AS[s], i, "long", 4.0, "none", k - i)
                if not r or r["te"][:10] > END: continue
                r.update(sym=s, t_exit=r["te"], side="long", rule="tail", i=i,
                         score=rng.random() if rng else (-v[s][key] if low else v[s][key]))
                out.append(r)
        return out

    live = [t for t in challenger.live_like(AS, ctx) if t["t"][:10] <= END and t["t_exit"][:10] <= END]
    def show(name, T, port=SLEEVE_PORT):
        if len(T) < 20 or not any(t["pnl_pct"] < 0 for t in T): print(f"{name:42} n={len(T)} too few trades: not reported"); return
        row(name, T, port, "2025-01-01")
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            Q = FA.span(T, a, b)
            if len(Q) >= 20 and any(t["pnl_pct"] < 0 for t in Q): row("   " + lbl, Q, port, "2025-01-01")
    S = book(2); start = min(t["t"] for t in S); live_w = [t for t in live if t["t"] >= start]
    print(f"\n-- B. sleeves (L12 = 2025); sleeve starts {start[:10]}")
    show("CHAMPION full history", live, challenger.DEF_PORT); show("CHAMPION sleeve window", live_w, challenger.DEF_PORT)
    show("S low VaR1 decile (primary)", S)
    show("V1 low TAILX decile", book(3))
    show("C high VaR1 decile (control)", book(2, low=False))
    show("C high TAILX decile (control)", book(3, low=False))
    show("CHAMPION + S (shared 12 slots)", live_w + S, challenger.DEF_PORT)
    real = lab.portfolio(S, **SLEEVE_PORT)
    res = [lab.portfolio(book(2, rng=random.Random(n)), **SLEEVE_PORT) for n in range(300)]
    print(f"  placebo 300 random books: S PF {real['pf_pct']} beats {sum(real['pf_pct'] > r['pf_pct'] for r in res) / 3:.0f}% (median {statistics.median(r['pf_pct'] for r in res):.2f}), "
          f"return {real['ret_pct']} beats {sum(real['ret_pct'] > r['ret_pct'] for r in res) / 3:.0f}% (median {statistics.median(r['ret_pct'] for r in res):.1f})")

    print("\n-- C. conditioner on champion signals (flat size)")
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if t["t"][:10] <= END and t["t_exit"][:10] <= END and t["sym"] in set(stocks)]
    info = {}
    for t in flat:
        d = t["t"]; f = feat(t["sym"], d)
        if f is None or f[2] is None: continue
        o = [x for x in (feat(s, d) for s in stocks if d in IX[s]) if x is not None]
        info[(t["sym"], d)] = (rank_frac(f[0], [x[0] for x in o]), rank_frac(f[1], [x[1] for x in o]), f[2])
    base = [t for t in flat if (t["sym"], t["t"]) in info]
    g = lambda t: info[(t["sym"], t["t"])]
    print("  champion signals with features:", len(base), "of", len(flat), "| first", min(t["t"] for t in base)[:10],
          "| median VaR1 rank", round(statistics.median(g(t)[0] for t in base), 2), "TAILX rank", round(statistics.median(g(t)[1] for t in base), 2))
    def line(name, f):
        Q = [t for t in base if f(*g(t))]
        show(name, Q, challenger.DEF_PORT)
        if Q: print(f"      all-signal avg {statistics.fmean(t['pnl_pct'] for t in Q):+.2f}% win {100 * sum(t['pnl_pct'] > 0 for t in Q) / len(Q):.1f} n={len(Q)}")
        return Q
    line("all with features", lambda a, b, r: True)
    cuts = (("skip VaR1 rank>=0.8", lambda a, b, r: a < .8), ("  the skipped", lambda a, b, r: a >= .8),
            ("skip TAILX rank>=0.8", lambda a, b, r: b < .8), ("  the skipped", lambda a, b, r: b >= .8),
            ("skip RECENT breach", lambda a, b, r: not r[0]), ("  the skipped", lambda a, b, r: r[0]),
            ("skip PERSIST breach", lambda a, b, r: not all(r)), ("  the skipped", lambda a, b, r: all(r)))
    for nm, f in cuts:
        Q = line(nm, f)
        if not nm.startswith(" ") and 0 < len(Q) < len(base):
            real = lab.portfolio(Q, **challenger.DEF_PORT)
            for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025"), ("all", "2021", "2025")):
                pool, kept = FA.span(base, a, b), FA.span(Q, a, b)
                if len(kept) >= len(pool) or len(kept) < 20: continue
                rp = lab.portfolio(kept, **challenger.DEF_PORT)
                sims = [lab.portfolio(random.Random(n).sample(pool, len(kept)), **challenger.DEF_PORT) for n in range(500)]
                print(f"      placebo {lbl}: PF beats {sum(rp['pf_pct'] > s['pf_pct'] for s in sims) / 5:.0f}% return beats {sum(rp['ret_pct'] > s['ret_pct'] for s in sims) / 5:.0f}% (kept {len(kept)}/{len(pool)})")

if __name__ == "__main__":
    main()
