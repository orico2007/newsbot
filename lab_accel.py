"""Lab run 111 (2026-12-01): momentum ACCELERATION and price-path CONVEXITY (web idea).
Sources (read through a fetch agent): https://cxoadvisory.com/momentum-investing/return-acceleration-more-effective-than-momentum and
https://ideas.repec.org/p/chf/rpseri/rp1530.html (Ardila, Forro, Sornette 2015: last 6 months' return minus the preceding 6 months',
long/short deciles, gross), https://www.cxoadvisory.com/momentum-investing/stock-price-acceleration-as-a-momentum-investing-enhancement/
(Chen & Yu 2013: curvature of the 12-month path, long convex winners), https://rpc.cfainstitute.org/blogs/enterprising-investor/2016/dumb-alpha-accelerating-momentum
DEVIATIONS: long-only, 126 current large caps, SPY>200d gate, top quintile, one-month hold with a 4 ATR stop (the paper's best was a
6-month hold); curvature = the t^2 coefficient of LOG price on t and t^2 over 231 sessions ending 21 sessions ago (the summary page is
loose on the exact regression). Backtest only. Usage: python3 lab_accel.py [final]"""
import datetime, math, statistics
import challenger
import portfolio_test as PT
from sweep import sim
from lab_52wh import row
from lab_stmom import SLEEVE_PORT, tstat
from lab_salience import spearman, residual, pick, periods
from lab_cgo import setup, live_signals, show, book, upto, random_beats, controls

WINNERS = 0.3

def acceleration(c, i, half=126):
    """return over the last `half` sessions minus the return over the `half` sessions before them."""
    if i < 2 * half: return None
    return (c[i] / c[i - half] - 1) - (c[i - half] / c[i - 2 * half] - 1)

def curvature(c, i, look=252, skip=21):
    """t^2 coefficient of log close on (1, t, t^2) over closes i-look..i-skip, t scaled to -1..1; positive = convex."""
    if i < look: return None
    y = [math.log(x) for x in c[i - look:i - skip + 1]]; n = len(y)
    t = [2 * k / (n - 1) - 1 for k in range(n)]
    m2 = sum(x * x for x in t) / n
    # t is symmetric, so (t^2 - mean) is orthogonal to both the intercept and t
    q = [x * x - m2 for x in t]
    return sum(a * b for a, b in zip(q, y)) / sum(a * a for a in q)

def measures(A, i, half=126):
    a, g = acceleration(A["c"], i, half), curvature(A["c"], i)
    return None if a is None or g is None else dict(acc=a, curv=g)

def panel(AS, IX, stocks, ends, ctx=None, half=126, start="2021-01"):
    out = {}
    for d, nx in zip(ends, ends[1:]):
        if d < start or (ctx is not None and not PT.gate_ok(ctx, d, "long", "spy200")): continue
        c = []
        for s in sorted(stocks):
            A = AS[s]; i, k = IX[s].get(d), IX[s].get(nx)
            if i is None or k is None or i < max(252, 2 * half): continue
            x = measures(A, i, half)
            r = sim(A, i, "long", 4.0, "none", k - i) if x else None
            if not r: continue
            r.update(sym=s, t_exit=r["te"], side="long", rule="accel", i=i, next_cc=(A["c"][k] / A["c"][i] - 1) * 100, **x, **controls(A, i))
            c.append(r)
        if len(c) < 20: continue
        for key in ("acc", "curv"):
            for t, v in zip(c, residual([t[key] for t in c], *[[t[z] for t in c] for z in ("mom", "ret1", "sd")])): t[key + "_res"] = v
        out[(d, nx)] = c
    return out

def convex_winners(c, frac=WINNERS):
    """Chen-Yu long leg: the top `frac` by 12-1 momentum, then the more convex half of those."""
    return pick(pick(c, "mom", True, frac), "curv", True, 0.5)

def cw_book(P):
    return [dict(t, score=t["curv"]) for _, c in sorted(P.items()) for t in convex_winners(c)]

def ranker(AS, IX, stocks, half=126):
    cache = {}
    def rank(t, key):
        d = t["t"]
        if d not in cache:
            cache[d] = {}
            for s in stocks:
                i = IX[s].get(d)
                x = measures(AS[s], i, half) if i is not None else None
                if x: cache[d][s] = x
        v = cache[d]
        return sum(x[key] < v[t["sym"]][key] for x in v.values()) / len(v) if t["sym"] in v else None
    return rank

FILTERS = [(f"{key} rank{op}{q}", key, (lambda r, q=q, op=op: r >= q if op == ">=" else r < q))
           for key in ("acc", "curv") for op, q in ((">=", .5), ("<", .5), (">=", .75), ("<", .25))]

def per(d): return periods(d).replace("2021-26", "").split(" | all ")[0] + " | yrs " + periods(d).split(" | {")[1].rstrip("}")

def main():
    """screen: nothing dated 2026 is printed."""
    AS, ctx, last, IX, stocks, cal, ends = setup()
    cut = "2025-01-01"   # 'L12' on the screen = calendar 2025
    NG = upto(panel(AS, IX, stocks, ends), "2025"); G = upto(panel(AS, IX, stocks, ends, ctx), "2025")
    print("data through", last, "| stocks", len(stocks), "| months", len(NG), "gated", len(G), "| first", min(NG)[0][:10], "| stocks/month", statistics.median(len(c) for c in NG.values()))
    print("\n-- A. next month, top quintile minus bottom quintile, % per month (t); positive = paper direction")
    for lbl, half in (("6 vs 6 months (primary)", 126), ("3 vs 3 months", 63)):
        P = NG if half == 126 else upto(panel(AS, IX, stocks, ends, half=half), "2025")
        print(" [" + lbl + "]")
        for key in ("acc", "curv", "acc_res", "curv_res", "mom"):
            if half != 126 and key not in ("acc", "acc_res"): continue
            hi = {d: statistics.mean(t["next_cc"] for t in pick(c, key, True)) - statistics.mean(t["next_cc"] for t in pick(c, key, False)) for (d, _), c in sorted(P.items())}
            ic = {d: spearman([t[key] for t in c], [t["next_cc"] for t in c]) for (d, _), c in P.items()}
            print(f"  {key:9} H-L {per(hi)} | IC {statistics.mean(ic.values()):+.3f} (t={tstat(list(ic.values())):+.1f})")
    cw = {d: statistics.mean(t["next_cc"] for t in convex_winners(c)) - statistics.mean(t["next_cc"] for t in pick(c, "mom", True, WINNERS))
          for (d, _), c in sorted(NG.items())}
    print("  convex winners minus all momentum winners:", per(cw))
    for z in ("mom", "ret1", "sd", "curv"):
        print(f"  rank corr acc vs {z:5}", round(statistics.mean(spearman([t['acc'] for t in c], [t[z] for t in c]) for c in NG.values()), 2))

    import lab_filteraudit as FA
    live = FA.span(live_signals(AS, ctx), "2021", "2025")
    print("\n-- B. monthly sleeves, SPY>200d, 10% x 10, 4 ATR stop (2021-25)")
    show("LIVE-like", live, cut)
    for nm, key, high in (("S1 high acceleration 6v6 (primary)", "acc", True), ("S3 high acceleration residual", "acc_res", True),
                          ("C1 high 12-1 momentum", "mom", True), ("C2 low acceleration", "acc", False)):
        T = book(G, key, high); show(nm, T, cut, SLEEVE_PORT)
        print("   random picks:", random_beats(T, G, key, high))
        if nm.startswith("S1"): show("LIVE + S1", live + T, cut)
    G3 = upto(panel(AS, IX, stocks, ends, ctx, half=63), "2025")
    show("S4 high acceleration 3v3", book(G3, "acc", True), cut, SLEEVE_PORT)
    show("S2 convex momentum winners", cw_book(G), cut, SLEEVE_PORT)
    show("LIVE + S2", live + cw_book(G), cut)

    print("\n-- C. conditioner on LIVE-like stock trades 2021-25 (cross-sectional rank at the signal close)")
    rank = ranker(AS, IX, stocks)
    base = [t for t in live if t["sym"] in stocks]
    show("LIVE-like, stocks only", base, cut)
    covered = [t for t in base if rank(t, "acc") is not None]
    print(f"  measure available for {len(covered)} of {len(base)} signals")
    show("CONTROL: LIVE-like, measure available", covered, cut)
    for key in ("acc", "curv"):
        print(f"  median {key} rank of live signals", round(statistics.median(r for r in (rank(t, key) for t in base) if r is not None), 2))
    for nm, key, f in FILTERS:
        show(nm, [t for t in base if (r := rank(t, key)) is not None and f(r)], cut)

def final():
    """opens 2026 only for the champion and the pre-set primary sleeve (S1)."""
    import lab_filteraudit as FA
    from lab_smallacct import simulate, stats
    AS, ctx, last, IX, stocks, cal, ends = setup()
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    S1 = book(panel(AS, IX, stocks, ends, ctx), "acc", True)
    champ = challenger.live_like(AS, ctx); flat = challenger.live_like(AS, ctx, tilt=False)
    for nm, T, port in (("CHAMPION (tilted)", champ, challenger.DEF_PORT), ("LIVE-like flat", flat, challenger.DEF_PORT),
                        ("S1 high acceleration", S1, SLEEVE_PORT), ("CHAMPION + S1", champ + S1, challenger.DEF_PORT), ("flat + S1", flat + S1, challenger.DEF_PORT)):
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
