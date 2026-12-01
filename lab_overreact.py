"""Lab run 113 (2026-12-01): CONTINUING OVERREACTION, recency-weighted signed monthly volume (web idea).
Source (read through a fetch agent): Byun, Lim & Yun, "Continuing Overreaction and Stock Return Predictability" (JFQA 2016; 2012
working paper read in part) https://qiniu-images.datayes.com/MC20_92_p17e48oa301ctn1k8f20uqq1i031.pdf
Paper: SV = +vol / 0 / -vol by the sign of the MONTHLY return; CO = sum(w_j * SV_{t-j}, j=1..12) / mean(vol over the same months),
w_j = 12-j+1 (latest heaviest), dollar volume, month t itself skipped; deciles, long high / short low, held 3-12 months.
DEVIATIONS: long-only, 126 current large caps, SPY>200d gate, top QUINTILE, one-month hold with a 4 ATR stop, IEX-cache volume.
Backtest only. Usage: python3 lab_overreact.py [final]"""
import datetime, statistics
import challenger
from lab_52wh import row
from lab_stmom import SLEEVE_PORT, tstat
from lab_salience import spearman, residual, pick, periods
from lab_cgo import setup, live_signals, show, book, upto, random_beats, controls
from sweep import sim

def monthly(A):
    """{month 'YYYY-MM': (return vs the previous month-end close, dollar volume)}; the first month in the data has no return."""
    last, dv = {}, {}
    for d, c, v in zip(A["t"], A["c"], A["v"]):
        m = d[:7]; last[m] = c; dv[m] = dv.get(m, 0) + c * v
    ms = sorted(last)
    return {m: (last[m] / last[p] - 1, dv[m]) for p, m in zip(ms, ms[1:])}

def month_back(month, k):
    y, m = int(month[:4]), int(month[5:7])
    n = y * 12 + m - 1 - k
    return f"{n // 12:04d}-{n % 12 + 1:02d}"

def overreaction(M, month, J=12, skip=1, volume=True):
    """CO at the end of `month`: months month-skip-J+1 .. month-skip, latest weighted J. None if any month is missing.
    volume=False is the control: every month's volume set to 1, so only the weighted return signs remain."""
    v = [M.get(month_back(month, skip + j)) for j in range(J)]       # v[0] = latest formation month
    if any(x is None for x in v): return None
    sign = lambda r: (r > 0) - (r < 0)
    vols = [x[1] if volume else 1 for x in v]
    mean = sum(vols) / J
    return sum((J - j) * sign(x[0]) * q for j, (x, q) in enumerate(zip(v, vols))) / mean if mean > 0 else None

def measures(M, month):
    m = dict(co=overreaction(M, month), co_noskip=overreaction(M, month, skip=0), co9=overreaction(M, month, J=9),
             sgn=overreaction(M, month, volume=False))
    return None if m["co"] is None or m["co9"] is None or m["sgn"] is None else m

KEYS = ("co", "co_noskip", "co9")

def panel(AS, IX, MS, stocks, ends, ctx=None, hold=1, start="2021-01"):
    """ends = indices-free month-end DATES; each cross-section is entered at a month-end and left `hold` month-ends later."""
    import portfolio_test as PT
    out = {}
    for d, nx in zip(ends, ends[hold:]):
        if d < start or (ctx is not None and not PT.gate_ok(ctx, d, "long", "spy200")): continue
        c = []
        for s in sorted(stocks):
            A = AS[s]; i, k = IX[s].get(d), IX[s].get(nx)
            if i is None or k is None or i < 252: continue
            x = measures(MS[s], d[:7])
            r = sim(A, i, "long", 4.0, "none", k - i) if x else None
            if not r: continue
            r.update(sym=s, t_exit=r["te"], side="long", rule="overreact", i=i, next_cc=(A["c"][k] / A["c"][i] - 1) * 100, **x, **controls(A, i))
            c.append(r)
        if len(c) < 20: continue
        for key in ("co", "co_noskip", "sgn"):
            for t, v in zip(c, residual([t[key] for t in c], *[[t[z] for t in c] for z in ("mom", "ret1", "sd")])): t[key + "_res"] = v
        out[(d, nx)] = c
    return out

def ranker(IX, MS, stocks):
    """cross-sectional rank at the signal close, using only months that had finished BEFORE the signal's month."""
    cache = {}
    def rank(t, key):
        m = month_back(t["t"][:7], 1)           # last completed month before the signal month
        if m not in cache:
            cache[m] = {s: x for s in stocks if (x := measures(MS[s], m))}
        v = cache[m]
        if t["sym"] not in v or len(v) < 20: return None
        return sum(x[key] < v[t["sym"]][key] for x in v.values()) / len(v)
    return rank

FILTERS = [(f"{key} rank{op}{q}", key, (lambda r, q=q, op=op: r >= q if op == ">=" else r < q))
           for key in ("co",) for op, q in ((">=", .5), ("<", .5), (">=", .75), ("<", .25))]

def per(d): return periods(d).replace("2021-26", "").split(" | all ")[0] + " | yrs " + periods(d).split(" | {")[1].rstrip("}")

def main():
    """screen: nothing dated 2026 is printed."""
    AS, ctx, last, IX, stocks, cal, ends = setup()
    MS = {s: monthly(AS[s]) for s in stocks}
    cut = "2025-01-01"   # 'L12' on the screen = calendar 2025
    NG = upto(panel(AS, IX, MS, stocks, ends), "2025"); G = upto(panel(AS, IX, MS, stocks, ends, ctx), "2025")
    print("data through", last, "| stocks", len(stocks), "| months", len(NG), "gated", len(G), "| first", min(NG)[0][:10], "| stocks/month", statistics.median(len(c) for c in NG.values()))
    print("\n-- A. top quintile minus bottom quintile, % per holding period (t); positive = paper direction (no market gate)")
    for hold in (1, 3):
        P = NG if hold == 1 else upto(panel(AS, IX, MS, stocks, ends, hold=3), "2025")
        print(f" [hold {hold} month(s){'; overlapping, t overstated' if hold > 1 else ''}]")
        for key in KEYS + ("co_res", "co_noskip_res", "sgn", "sgn_res", "mom"):
            hi = {d: statistics.mean(t["next_cc"] for t in pick(c, key, True)) - statistics.mean(t["next_cc"] for t in pick(c, key, False)) for (d, _), c in sorted(P.items())}
            top = {d: statistics.mean(t["next_cc"] for t in pick(c, key, True)) - statistics.mean(t["next_cc"] for t in c) for (d, _), c in sorted(P.items())}
            ic = {d: spearman([t[key] for t in c], [t["next_cc"] for t in c]) for (d, _), c in P.items()}
            print(f"  {key:13} H-L {per(hi)} | top-EW {statistics.mean(top.values()):+.2f} (t={tstat(list(top.values())):+.1f}) | IC {statistics.mean(ic.values()):+.3f} (t={tstat(list(ic.values())):+.1f})")
    for z in ("mom", "ret1", "sd", "sgn"):
        print(f"  rank corr co vs {z:5}", round(statistics.mean(spearman([t['co'] for t in c], [t[z] for t in c]) for c in NG.values()), 2))

    import lab_filteraudit as FA
    live = FA.span(live_signals(AS, ctx), "2021", "2025")
    print("\n-- B. monthly sleeves, SPY>200d, 10% x 10, 4 ATR stop (2021-25; first sleeve entry is limited by 13 months of history)")
    show("LIVE-like", live, cut)
    for nm, key, high in (("S1 high CO 12m skip 1 (paper, primary)", "co", True), ("S2 high CO no skip", "co_noskip", True),
                          ("S3 high CO residual", "co_res", True), ("S4 high CO 9m skip 1", "co9", True),
                          ("C0 high weighted SIGN only (no volume)", "sgn", True), ("C1 high 12-1 momentum", "mom", True), ("C2 low CO", "co", False)):
        T = book(G, key, high); show(nm, T, cut, SLEEVE_PORT)
        print("   random picks:", random_beats(T, G, key, high))
        if nm.startswith("S1"): show("LIVE + S1", live + T, cut)

    print("\n-- C. conditioner on LIVE-like stock trades 2021-25 (rank at the last completed month before the signal)")
    rank = ranker(IX, MS, stocks)
    base = [t for t in live if t["sym"] in stocks]
    show("LIVE-like, stocks only", base, cut)
    covered = [t for t in base if rank(t, "co") is not None]
    print(f"  measure available for {len(covered)} of {len(base)} signals")
    show("CONTROL: LIVE-like, measure available", covered, cut)
    print("  median co rank of live signals", round(statistics.median(rank(t, "co") for t in covered), 2))
    for nm, key, f in FILTERS:
        show(nm, [t for t in base if (r := rank(t, key)) is not None and f(r)], cut)

def final():
    """opens 2026 only for the champion and the pre-set primary sleeve (S1)."""
    from lab_smallacct import simulate, stats
    AS, ctx, last, IX, stocks, cal, ends = setup()
    MS = {s: monthly(AS[s]) for s in stocks}
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    S1 = book(panel(AS, IX, MS, stocks, ends, ctx), "co", True)
    champ = challenger.live_like(AS, ctx); flat = challenger.live_like(AS, ctx, tilt=False)
    for nm, T, port in (("CHAMPION (tilted)", champ, challenger.DEF_PORT), ("LIVE-like flat", flat, challenger.DEF_PORT),
                        ("S1 high CO", S1, SLEEVE_PORT), ("CHAMPION + S1", champ + S1, challenger.DEF_PORT), ("flat + S1", flat + S1, challenger.DEF_PORT)):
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
