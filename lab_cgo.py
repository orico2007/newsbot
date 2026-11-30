"""Lab run 104 (2026-11-30): capital gains overhang / V-shaped disposition effect (web idea: Grinblatt & Han 2005; An, RFS 2016).
Sources (read through a fetch agent): https://rpc.cfainstitute.org/research/cfa-digest/2016/07/asset-pricing-when-traders-sell-extreme-winners-and-losers-digest-summary ,
https://www.pbcsf.tsinghua.edu.cn/__local/7/F2/46/2791B196CF976B77FC540000D33_75631A61_77521.pdf?e=.pdf (first part verbatim), https://nber.org/papers/w8734 (abstract).
An: weight of day t-n = V(t-n) * prod of (1-V) on the later days before t, normalised to 1 (V = turnover); gain = weighted sum of
max((P_t-P_{t-n})/P_t, 0), loss = same with min (<=0); CGO = gain + loss; VNSP = gain - 0.23*loss. High VNSP should earn more next month.
DEVIATIONS: the cache has no shares outstanding, so V = assumed annual turnover/252 * volume / mean volume of the window; window 504
sessions (paper 5 years; min 300); 126 large caps (the paper says the effect is weak or absent there). Backtest only."""
import datetime, random, statistics
import lab, sweep, challenger
import portfolio_test as PT
from sweep import sim
from lab_52wh import row
from lab_breadth import breadth_series
from lab_sector import feats
from lab_stmom import NON_STOCKS, SLEEVE_PORT, month_ends, tstat
from lab_salience import spearman, residual, pick, periods

LOSS_W = 0.23

def turnover(vols, annual):
    """proxy daily turnover: relative volume scaled so the window average is annual/252; capped at 0.5."""
    m = sum(vols) / len(vols)
    return [min(0.5, annual / 252 * v / m) if m else 0.0 for v in vols]

def overhang(prices, V, now):
    """(gain, loss) for current price `now`; prices and V cover the earlier sessions, oldest first."""
    surv = 1.0; tot = gain = loss = 0.0
    for p, v in zip(reversed(prices), reversed(V)):
        w = v * surv; surv *= 1 - v
        x = (now - p) / now
        tot += w
        if x >= 0: gain += w * x
        else: loss += w * x
    return (gain / tot, loss / tot) if tot else (0.0, 0.0)

def measures(A, i, annual=1.0, look=504, min_n=300):
    a = max(0, i - look)
    if i - a < min(min_n, look): return None
    g, l = overhang(A["c"][a:i], turnover(A["v"][a:i], annual), A["c"][i])
    return dict(gain=g, loss=l, cgo=g + l, vnsp=g - LOSS_W * l)

def controls(A, i):
    c = A["c"]
    r = [c[k] / c[k - 1] - 1 for k in range(i - 20, i + 1)]
    return dict(mom=c[i - 21] / c[i - 252] - 1, ret1=c[i] / c[i - 21] - 1, sd=statistics.pstdev(r))

def panel(AS, IX, stocks, ends, ctx=None, annual=1.0, look=504, start="2021-01"):
    out = {}
    for d, nx in zip(ends, ends[1:]):
        if d < start or (ctx is not None and not PT.gate_ok(ctx, d, "long", "spy200")): continue
        c = []
        for s in sorted(stocks):
            A = AS[s]; i, k = IX[s].get(d), IX[s].get(nx)
            if i is None or k is None or i < 252: continue
            x = measures(A, i, annual, look)
            r = sim(A, i, "long", 4.0, "none", k - i) if x else None
            if not r: continue
            r.update(sym=s, t_exit=r["te"], side="long", rule="cgo", i=i, next_cc=(A["c"][k] / A["c"][i] - 1) * 100, **x, **controls(A, i))
            c.append(r)
        if len(c) < 20: continue
        for key in ("vnsp", "cgo"):
            for t, v in zip(c, residual([t[key] for t in c], *[[t[z] for t in c] for z in ("mom", "ret1", "sd")])): t[key + "_res"] = v
        out[(d, nx)] = c
    return out

def book(P, key, high=True):
    return [dict(t, score=t[key] if high else -t[key]) for _, c in sorted(P.items()) for t in pick(c, key, high)]

def upto(P, last_year):
    """months formed and finished no later than last_year."""
    return {k: v for k, v in P.items() if k[1][:4] <= last_year}

def show(name, T, cut, port=challenger.DEF_PORT):
    import lab_filteraudit as FA
    if len(T) < 20 or not any(t["pnl_pct"] < 0 for t in T):
        print(f"{name:42} n={len(T)} too few trades or no losers: not reported"); return
    row(name, T, port, cut)
    for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
        Q = FA.span(T, a, b)
        if len(Q) >= 20 and any(t["pnl_pct"] < 0 for t in Q): row("   " + lbl, Q, port, cut)
        else: print(f"   {lbl}: n={len(Q)} too few")

def random_beats(T, G, key, high, draws=1000):
    real = lab.portfolio(T, **SLEEVE_PORT); res = []
    for n in range(draws):
        rng = random.Random(n)
        Q = [dict(t, score=rng.random()) for _, v in sorted(G.items()) for t in rng.sample(v, len(pick(v, key, high)))]
        x = lab.portfolio(Q, **SLEEVE_PORT); res.append((x["pf_pct"], x["ret_pct"]))
    return (f"PF beats {sum(real['pf_pct'] > a for a, _ in res)*100/draws:.0f}% (median {sorted(a for a, _ in res)[draws//2]}) | "
            f"return beats {sum(real['ret_pct'] > b for _, b in res)*100/draws:.0f}% (median {sorted(b for _, b in res)[draws//2]})")

def setup():
    AS, ctx = sweep.load_all(); raw = lab.load_bars(); last = raw["SPY"][-1]["t"][:10]
    PT.gate_ok = challenger.gate2
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    stocks = {s for s in AS if s not in NON_STOCKS}
    cal = sweep.build(raw["SPY"])["t"]
    return AS, ctx, last, IX, stocks, cal, month_ends(cal)

def live_signals(AS, ctx):
    import lab_filteraudit as FA
    return FA.build(AS, FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS)))

def ranker(AS, IX, stocks):
    cache = {}
    def rank(t, key, annual=1.0, look=504):
        d = t["t"]; k = (d, annual, look)
        if k not in cache:
            cache[k] = {}
            for s in stocks:
                i = IX[s].get(d)
                x = measures(AS[s], i, annual, look) if i is not None else None
                if x: cache[k][s] = x
        v = cache[k]
        return sum(x[key] < v[t["sym"]][key] for x in v.values()) / len(v) if t["sym"] in v else None
    return rank

FILTERS = [(f"{key} rank{op}{q}", key, (lambda r, q=q, op=op: r >= q if op == ">=" else r < q))
           for key in ("vnsp", "cgo") for op, q in ((">=", .5), ("<", .5), (">=", .75), ("<", .25))]

def main():
    """screen: nothing dated 2026 is printed."""
    AS, ctx, last, IX, stocks, cal, ends = setup()
    cut = "2025-01-01"   # 'L12' on the screen = calendar 2025
    NG = upto(panel(AS, IX, stocks, ends), "2025"); G = upto(panel(AS, IX, stocks, ends, ctx), "2025")
    print("data through", last, "| stocks", len(stocks), "| months", len(NG), "gated", len(G), "| first", min(NG)[0][:10], "| stocks/month", statistics.median(len(c) for c in NG.values()))
    def per(d): return periods(d).replace("2021-26", "").split(" | all ")[0] + " | yrs " + periods(d).split(" | {")[1].rstrip("}")
    print("\n-- A. next month, top quintile minus bottom quintile, % per month (t); positive = paper direction for vnsp/cgo")
    for lbl, kw in (("turnover 100% look 504 (primary)", {}), ("turnover 250% look 504", dict(annual=2.5)), ("turnover 100% look 252", dict(look=252))):
        P = NG if not kw else upto(panel(AS, IX, stocks, ends, **kw), "2025")
        print(" [" + lbl + "]")
        for key in ("vnsp", "cgo", "gain", "loss", "vnsp_res", "cgo_res", "mom"):
            hi = {d: statistics.mean(t["next_cc"] for t in pick(c, key, True)) - statistics.mean(t["next_cc"] for t in pick(c, key, False)) for (d, _), c in sorted(P.items())}
            ic = {d: spearman([t[key] for t in c], [t["next_cc"] for t in c]) for (d, _), c in P.items()}
            print(f"  {key:9} H-L {per(hi)} | IC {statistics.mean(ic.values()):+.3f} (t={tstat(list(ic.values())):+.1f})")
    for z in ("mom", "ret1", "sd", "cgo"):
        print(f"  rank corr vnsp vs {z:5}", round(statistics.mean(spearman([t['vnsp'] for t in c], [t[z] for t in c]) for c in NG.values()), 2))

    import lab_filteraudit as FA
    live = FA.span(live_signals(AS, ctx), "2021", "2025")
    print("\n-- B. monthly sleeves, SPY>200d, top quintile, 10% x 10, 4 ATR stop (2021-25)")
    show("LIVE-like", live, cut)
    for nm, key, high in (("S1 high VNSP (primary)", "vnsp", True), ("S2 high CGO", "cgo", True), ("S3 high VNSP residual", "vnsp_res", True),
                          ("C1 high 12-1 momentum", "mom", True), ("C2 low VNSP", "vnsp", False)):
        T = book(G, key, high); show(nm, T, cut, SLEEVE_PORT)
        print("   random picks:", random_beats(T, G, key, high))
        if nm.startswith("S1"): show("LIVE + S1", live + T, cut)

    print("\n-- C. conditioner on LIVE-like stock trades 2021-25 (cross-sectional rank at the signal close)")
    rank = ranker(AS, IX, stocks)
    base = [t for t in live if t["sym"] in stocks]
    show("LIVE-like, stocks only", base, cut)
    covered = [t for t in base if rank(t, "vnsp") is not None]
    print(f"  measure available for {len(covered)} of {len(base)} signals, first {min(t['t'] for t in covered)[:10]}")
    show("CONTROL: LIVE-like, measure available", covered, cut)
    for key in ("vnsp", "cgo"):
        print(f"  median {key} rank of live signals", round(statistics.median(r for r in (rank(t, key) for t in base) if r is not None), 2))
    for nm, key, f in FILTERS:
        show(nm, [t for t in base if (r := rank(t, key)) is not None and f(r)], cut)

def final():
    """opens 2026 only for the champion and the pre-set primary sleeve (S1); no filter passed the 2021-23 rule."""
    from lab_smallacct import simulate, stats
    AS, ctx, last, IX, stocks, cal, ends = setup()
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    S1 = book(panel(AS, IX, stocks, ends, ctx), "vnsp")
    champ = challenger.live_like(AS, ctx); flat = challenger.live_like(AS, ctx, tilt=False)
    for nm, T, port in (("CHAMPION (tilted)", champ, challenger.DEF_PORT), ("LIVE-like flat", flat, challenger.DEF_PORT),
                        ("S1 high VNSP", S1, SLEEVE_PORT), ("CHAMPION + S1", champ + S1, challenger.DEF_PORT), ("flat + S1", flat + S1, challenger.DEF_PORT)):
        row(nm, T, port, cut)
    closes = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    days = [d for d in cal if d >= "2021-01"]; M = {}
    for nm, T, n, k in (("flat", flat, 12, 4), ("S1", S1, 10, 10), ("flat + S1", flat + S1, 12, 4)):
        res = simulate([dict(t, px=closes[t["sym"]][t["t"]]) for t in T], closes, days, cash0=1e5, whole=False, size_pct=10, max_pos=n, per_day=k, gross_pct=100)
        x = stats(res, cut); print(f"  mark-to-market {nm:10} n={x['n']} PF={x['pf']} ret={x['ret']} DD={x['mdd']} L12={x['l12']}")
        me = {}
        for d, v in res["curve"]: me[d[:7]] = v
        vals = [1e5] + [me[m] for m in sorted(me)]; M[nm] = [b / a - 1 for a, b in zip(vals, vals[1:])]
    print("  monthly correlation flat vs S1:", round(statistics.correlation(M["flat"], M["S1"]), 2))

if __name__ == "__main__":
    import sys
    final() if "final" in sys.argv else main()
