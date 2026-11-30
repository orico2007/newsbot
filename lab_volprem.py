"""Lab run 106 (2026-11-30): the high-volume return premium (web idea: Gervais, Kaniel & Mingelgrin, J. of Finance 2001).
Source (read through a fetch agent; 1998 working-paper version, first part verbatim, the rest summarised):
https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2014/04/9901.pdf
Paper: a day is HIGH volume if its dollar volume is in the top 5 of the last 50 days (itself included), LOW if in the bottom 5;
price >= $5; high minus low volume stocks earn more over the next 20 days; stronger without extreme formation returns; for large
firms small and not clearly there after costs. DEVIATIONS: every session is a formation day (paper: one per 50 days); "normal
return" = same-day return in the middle 40% of that day's cross-section; no earnings/dividend exclusion (no dates cached);
126 current large caps. Backtest only. Usage: python3 lab_volprem.py [checks|final]"""
import datetime, random, statistics
from collections import defaultdict
import lab, challenger
import lab_filteraudit as FA
from sweep import sim
from lab_52wh import row
from lab_stmom import tstat
from lab_cgo import setup, live_signals, show

WIN = 50
PORT = challenger.DEF_PORT   # 10% x 12, 4/day

def vclass(dv):
    """dv = 50 dollar volumes, formation day last. 'H' = top 5, 'L' = bottom 5, else 'N'."""
    below = sum(x < dv[-1] for x in dv[:-1])
    return "H" if below >= len(dv) - 5 else "L" if below <= 4 else "N"

def features(A, i):
    if i < WIN or min(A["c"][i - WIN + 1:i + 1]) < 5: return None
    dv = [A["c"][k] * A["v"][k] for k in range(i - WIN + 1, i + 1)]
    base = sum(dv[:-1]) / (WIN - 1)
    if base <= 0 or dv[-1] <= 0: return None
    return dict(cls=vclass(dv), vr=dv[-1] / base, r1=A["c"][i] / A["c"][i - 1] - 1)

def mid_return(day, lo=.3, hi=.7):
    """mark each stock of one day's cross-section with normal=True if its day return rank is in [lo, hi)."""
    order = sorted(day, key=lambda x: (x["r1"], x["sym"]))
    for k, x in enumerate(order): x["normal"] = lo <= k / len(order) < hi
    return day

def panel(AS, IX, stocks, cal, start="2021-01-01"):
    out = {}
    for d in cal:
        if d < start: continue
        day = []
        for s in sorted(stocks):
            i = IX[s].get(d)
            f = features(AS[s], i) if i is not None else None
            if f: day.append(dict(f, sym=s, i=i, d=d))
        if len(day) >= 40: out[d] = mid_return(day)
    return out

GROUPS = {"H": lambda x: x["cls"] == "H", "L": lambda x: x["cls"] == "L",
          "H normal": lambda x: x["cls"] == "H" and x["normal"], "L normal": lambda x: x["cls"] == "L" and x["normal"],
          "H up top30%": lambda x: x["cls"] == "H" and x["up"], "H down bot30%": lambda x: x["cls"] == "H" and x["down"]}

def mark_extremes(P):
    for day in P.values():
        order = sorted(day, key=lambda x: (x["r1"], x["sym"]))
        for k, x in enumerate(order): x["up"], x["down"] = k / len(order) >= .7, k / len(order) < .3

def event(AS, P, h, lag, last_end):
    """per formation day: mean market-adjusted forward return (close lag -> close lag+h) of each group, %.
    Windows ending after last_end are dropped."""
    res = {g: {} for g in GROUPS}; res["H-L"] = {}; res["H-L normal"] = {}
    for d, day in P.items():
        fw = []
        for x in day:
            A = AS[x["sym"]]; a, b = x["i"] + lag, x["i"] + lag + h
            if b < len(A["c"]) and A["t"][b] <= last_end: fw.append((x, (A["c"][b] / A["c"][a] - 1) * 100))
        if len(fw) < 40: continue
        mkt = statistics.mean(r for _, r in fw)
        for g, f in GROUPS.items():
            v = [r - mkt for x, r in fw if f(x)]
            if v: res[g][d] = statistics.mean(v)
        for nm, hi, lo in (("H-L", "H", "L"), ("H-L normal", "H normal", "L normal")):
            if d in res[hi] and d in res[lo]: res[nm][d] = res[hi][d] - res[lo][d]
    return res

def monthly(series):
    m = defaultdict(list)
    for d, v in series.items(): m[d[:7]].append(v)
    return {k: statistics.mean(v) for k, v in sorted(m.items())}

def summary(series, years):
    """mean of monthly means, t over months (overlap across month ends makes t somewhat generous), per-year means."""
    M = monthly(series); v = list(M.values())
    ys = " ".join(f"{y[2:]}:{statistics.mean([x for k, x in M.items() if k[:4] == y]):+.2f}" for y in years if any(k[:4] == y for k in M))
    return f"{statistics.mean(v):+.2f} (t={tstat(v):+.1f}, {len(v)} mo) | {ys}"

def candidates(AS, ctx, P, pred, hold, gate=True):
    import portfolio_test as PT
    G = {}
    for d, day in P.items():
        if gate and not PT.gate_ok(ctx, d, "long", "spy200"): continue
        c = [x for x in day if pred(x)]
        if c: G[d] = c
    return G

def trades(AS, G, hold, lag=0, score=lambda x: x["vr"]):
    out = []
    for d, c in sorted(G.items()):
        for x in c:
            A = AS[x["sym"]]; j = x["i"] + lag
            # only finished trades: the full holding window must exist in the data
            if j + hold >= len(A["c"]): continue
            r = sim(A, j, "long", 4.0, "none", hold)
            if r: out.append(dict(r, sym=x["sym"], t_exit=r["te"], side="long", rule="volprem", score=score(x)))
    return out

def finished(T, year): return [t for t in T if t["t_exit"][:4] <= year]

def random_control(AS, P, G, T, hold, draws=300, lag=0):
    """same days, same number of candidates per day, stocks drawn at random from that day's cross-section."""
    real = lab.portfolio(T, **PORT)
    cache = {}
    def tr(x):
        k = (x["sym"], x["i"])
        if k not in cache: cache[k] = trades(AS, {x["d"]: [x]}, hold, lag)
        return cache[k]
    res = []
    for n in range(draws):
        rng = random.Random(n)
        Q = [dict(t, score=rng.random()) for d, c in sorted(G.items()) for x in rng.sample(P[d], len(c)) for t in tr(x)]
        Q = finished(Q, max(t["t_exit"][:4] for t in T))
        r = lab.portfolio(Q, **PORT); res.append((r["pf_pct"], r["ret_pct"]))
    return (f"PF beats {sum(real['pf_pct'] > a for a, _ in res) * 100 / draws:.0f}% (median {sorted(a for a, _ in res)[draws // 2]}) | "
            f"return beats {sum(real['ret_pct'] > b for _, b in res) * 100 / draws:.0f}% (median {sorted(b for _, b in res)[draws // 2]})")

SLEEVES = [("S1 H normal-return, hold 20 (primary)", GROUPS["H normal"], 20, 0),
           ("S2 H any return, hold 20", GROUPS["H"], 20, 0),
           ("S3 H up top30%, hold 20", GROUPS["H up top30%"], 20, 0),
           ("S4 H normal-return, hold 10", GROUPS["H normal"], 10, 0),
           ("S5 S1 entered next close", GROUPS["H normal"], 20, 1),
           ("C1 control: L normal-return, hold 20", GROUPS["L normal"], 20, 0)]

def recent(A, i, cls, a, b):
    """any session i-b..i-a (a=0 is the signal day) of class cls."""
    for j in range(i - b, i - a + 1):
        f = features(A, j)
        if f and f["cls"] == cls: return True
    return False

FILTERS = [("signal day is H", "H", 0, 0, True), ("signal day not H", "H", 0, 0, False), ("signal day is L", "L", 0, 0, True),
           ("an H day in prior 1-20", "H", 1, 20, True), ("no H day in prior 1-20", "H", 1, 20, False),
           ("an H day in prior 1-5", "H", 1, 5, True), ("an L day in prior 1-20", "L", 1, 20, True)]

def load():
    AS, ctx, lastd, IX, stocks, cal, _ = setup()
    P = panel(AS, IX, stocks, cal); mark_extremes(P)
    return AS, ctx, lastd, IX, stocks, cal, P

def main():
    """screen: nothing dated 2026 is printed (forward windows and trades must end by 2025-12-31)."""
    AS, ctx, lastd, IX, stocks, cal, P = load()
    P = {d: v for d, v in P.items() if d <= "2025-12-31"}
    years = [str(y) for y in range(2021, 2026)]
    counts = defaultdict(int)
    for day in P.values():
        for g, f in GROUPS.items(): counts[g] += sum(map(f, day))
    n = sum(map(len, P.values()))
    print("data through", lastd, "| stocks", len(stocks), "| formation days", len(P), "| share of stock-days:", {g: f"{c / n:.1%}" for g, c in counts.items()})
    print("\n-- A. event study 2021-25: market-adjusted forward return %, mean of monthly means")
    for h, lag in ((1, 0), (5, 0), (10, 0), (20, 0), (20, 1)):
        R = event(AS, P, h, lag, "2025-12-31")
        print(f" [h={h}d, entry close t+{lag}]")
        for g in R: print(f"  {g:13} {summary(R[g], years)}")
    cut = "2025-01-01"   # 'L12' on the screen = calendar 2025
    live = FA.span(live_signals(AS, ctx), "2021", "2025")
    print("\n-- B. sleeves, SPY>200d, 4 ATR stop, ranked by volume ratio, 10% x 12, 4/day")
    show("LIVE-like", live, cut)
    for nm, f, hold, lag in SLEEVES:
        G = candidates(AS, ctx, P, f, hold)
        T = finished(trades(AS, G, hold, lag), "2025")
        show(nm, T, cut, PORT)
        print("   random picks:", random_control(AS, P, G, T, hold, lag=lag))
        if nm.startswith("S1"): show("LIVE + S1 (shared slots)", live + T, cut)
    print("\n-- C. conditioner on LIVE-like stock trades 2021-25")
    base = [t for t in live if t["sym"] in stocks]
    show("LIVE-like, stocks only", base, cut)
    for nm, cls, a, b, want in FILTERS:
        show(nm, [t for t in base if recent(AS[t["sym"]], IX[t["sym"]][t["t"]], cls, a, b) == want], cut)

def checks():
    """post-hoc controls (2021-25 only) for the two rows of the screen that looked better: S3, and the filter 'signal day not H'."""
    AS, ctx, lastd, IX, stocks, cal, P = load()
    P = {d: v for d, v in P.items() if d <= "2025-12-31"}
    up = lambda x: x["up"]
    G3 = candidates(AS, ctx, P, GROUPS["H up top30%"], 20)
    print("-- S3 controls (2021-25)")
    for nm, pred, score in (("S3 as screened (ranked by volume ratio)", GROUPS["H up top30%"], lambda x: x["vr"]),
                            ("up top30%, volume NOT H, ranked by vr", lambda x: up(x) and x["cls"] != "H", lambda x: x["vr"]),
                            ("up top30%, any volume, ranked by return", up, lambda x: x["r1"])):
        T = finished(trades(AS, candidates(AS, ctx, P, pred, 20), 20, score=score), "2025"); row(nm, T, PORT, "2025-01-01")
    for nm, pred in (("S3 random ranking", GROUPS["H up top30%"]), ("up top30% not H, random ranking", lambda x: up(x) and x["cls"] != "H")):
        res = []; base = trades(AS, candidates(AS, ctx, P, pred, 20), 20)
        for n in range(300):
            rng = random.Random(n); r = lab.portfolio(finished([dict(t, score=rng.random()) for t in base], "2025"), **PORT)
            res.append((r["pf_pct"], r["ret_pct"], r["mdd"]))
        print(f"{nm}: median PF {statistics.median(a for a, _, _ in res):.2f} ret {statistics.median(b for _, b, _ in res):.1f} DD {statistics.median(c for _, _, c in res):.1f}")
    T = finished(trades(AS, G3, 20), "2025")
    for a, b in (("2021", "2023"), ("2024", "2025")):
        sub = {d: v for d, v in G3.items() if a <= d[:4] <= b}
        S = finished(trades(AS, sub, 20), b)
        print(f"S3 vs random stocks {a}-{b}:", random_control(AS, P, sub, S, 20))
    print("-- 'signal day not H' against dropping the same number of signals at random")
    live = FA.span(live_signals(AS, ctx), "2021", "2025")
    keep = [t for t in live if t["sym"] not in stocks or not recent(AS[t["sym"]], IX[t["sym"]][t["t"]], "H", 0, 0)]
    drop = len(live) - len(keep)
    for a, b in (("2021", "2023"), ("2024", "2025"), ("2021", "2025")):
        base = FA.span(live, a, b); K = FA.span(keep, a, b); real = lab.portfolio(K, **PORT); res = []
        for n in range(1000):
            r = lab.portfolio(random.Random(n).sample(base, len(K)), **PORT); res.append((r["pf_pct"] or 99, r["ret_pct"]))
        print(f"{a}-{b}: base PF {lab.portfolio(base, **PORT)['pf_pct']} -> not H PF {real['pf_pct']} ret {real['ret_pct']} (signals dropped {len(base) - len(K)}) | "
              f"PF beats {sum(real['pf_pct'] > x for x, _ in res) / 10:.0f}% | return beats {sum(real['ret_pct'] > y for _, y in res) / 10:.0f}%")

def final():
    """opens 2026 only for the champion and the pre-set primary sleeve (S1)."""
    from lab_smallacct import simulate, stats
    AS, ctx, lastd, IX, stocks, cal, P = load()
    cut = (datetime.date.fromisoformat(lastd) - datetime.timedelta(days=365)).isoformat()
    S1 = trades(AS, candidates(AS, ctx, P, GROUPS["H normal"], 20), 20)
    champ = challenger.live_like(AS, ctx); flat = challenger.live_like(AS, ctx, tilt=False)
    print("data through", lastd, "(S1 counts only trades whose 20-session window is complete)")
    for nm, T in (("CHAMPION (tilted)", champ), ("LIVE-like flat", flat), ("S1", S1), ("CHAMPION + S1", champ + S1), ("flat + S1", flat + S1)):
        row(nm, T, PORT, cut)
    closes = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    days = [d for d in cal if d >= "2021-01"]; M = {}
    for nm, T in (("flat", flat), ("S1", S1), ("flat + S1", flat + S1)):
        res = simulate([dict(t, px=closes[t["sym"]][t["t"]]) for t in T], closes, days, cash0=1e5, whole=False, size_pct=10, max_pos=12, per_day=4, gross_pct=100)
        x = stats(res, cut); print(f"  mark-to-market {nm:10} n={x['n']} PF={x['pf']} ret={x['ret']} DD={x['mdd']} L12={x['l12']}")
        me = {}
        for d, v in res["curve"]: me[d[:7]] = v
        vals = [1e5] + [me[m] for m in sorted(me)]; M[nm] = [b / a - 1 for a, b in zip(vals, vals[1:])]
    print("  monthly correlation flat vs S1:", round(statistics.correlation(M["flat"], M["S1"]), 2))

if __name__ == "__main__":
    import sys
    final() if "final" in sys.argv else checks() if "checks" in sys.argv else main()
