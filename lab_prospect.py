"""Lab run 192 (2026-12-11): PROSPECT THEORY VALUE of a stock's past returns (web idea; Barberis, Mukherjee & Wang, RFS 2016).
Source (digest fetched, claims unverified): https://rpc.cfainstitute.org/en/research/cfa-digest/2017/05/prospect-theory-and-stock-returns-an-empirical-test-digest-summary
Claim: stocks whose past return distribution looks attractive to a prospect-theory investor (high value) are overpriced and
earn less afterwards. The digest gives no formula; the value function and weights are Tversky-Kahneman (1992) from memory.
The paper uses 60 monthly returns; the cache history starts 2020-07, so the primary here uses 104 weekly returns minus SPY
(values exist only from mid-2022; the 52-week and 250-day neighbours reach back to mid-2021).
Backtest only; 2026 sealed (dropped). `python3 lab_prospect.py`"""
import random, statistics
import lab, sweep, challenger
import portfolio_test as PT

def weigh(p, g):
    if p <= 0: return 0.0
    if p >= 1: return 1.0
    return p ** g / (p ** g + (1 - p) ** g) ** (1 / g)

def tk(rets, a=0.88, lam=2.25, gam=0.61, dlt=0.69):
    """cumulative prospect theory value of an equally likely sample of returns."""
    n = len(rets); x = sorted(rets); v = 0.0
    for j, r in enumerate(x):                      # losses: weights accumulate from the worst outcome
        if r >= 0: break
        v += -lam * (-r) ** a * (weigh((j + 1) / n, dlt) - weigh(j / n, dlt))
    for j, r in enumerate(reversed(x)):            # gains: weights accumulate from the best outcome
        if r < 0: break
        v += r ** a * (weigh((j + 1) / n, gam) - weigh(j / n, gam))
    return v

def block_rets(c, m, i, step, n, first=0):
    """n non-overlapping step-session returns ending at i, minus the market's over the same sessions; None if short."""
    if i - step * n < first: return None
    out = []
    for k in range(n):
        b, a = i - step * k, i - step * (k + 1)
        if m[a] is None or m[b] is None: return None
        out.append(c[b] / c[a] - m[b] / m[a])
    return out

START = "2020-07-01"  # the cache holds one stray 2018-11-01 bar before the real history; never span that gap

# name: (step in sessions, number of returns)
WINDOWS = {"104w": (5, 104), "52w": (5, 52), "250d": (1, 250), "24m": (21, 24)}

class TK:
    def __init__(self, AS, spy, skip, win):
        self.step, self.n = WINDOWS[win]
        M = dict(zip(spy["t"], spy["c"]))
        self.D = {s: (A["c"], [M.get(d) for d in A["t"]], {d: i for i, d in enumerate(A["t"])},
                      sum(d < START for d in A["t"])) for s, A in AS.items() if s not in skip}
        self.days = {}

    def day(self, d):
        """{symbol: (value, percentile 0..1 across stocks that day)}"""
        if d not in self.days:
            v = {}
            for s, (c, m, ix, first) in self.D.items():
                i = ix.get(d)
                r = None if i is None else block_rets(c, m, i, self.step, self.n, first)
                if r: v[s] = tk(r)
            order = sorted(v, key=lambda s: (v[s], s)); k = max(1, len(order) - 1)
            self.days[d] = {s: (v[s], j / k) for j, s in enumerate(order)} if len(order) >= 30 else {}
        return self.days[d]

def main(win="104w", full=True):
    import lab_filteraudit as FA
    from lab_breadth import breadth_series
    from lab_sector import feats
    from lab_52wh import row
    from lab_dipthermo import clip_tilt
    from lab_stmom import month_ends, NON_STOCKS, tstat, SLEEVE_PORT
    from sweep import sim
    AS, ctx = sweep.load_all(); bars = lab.load_bars(); spy = sweep.build(bars["SPY"])
    kw = challenger.DEF_PORT; PT.gate_ok = challenger.gate2; cut = "2025-01-01"
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    V = TK(AS, spy, NON_STOCKS, win)
    raw = FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS))
    sealed = lambda T: [t for t in T if t["t"][:4] <= "2025"]
    flat = sealed(FA.build(AS, raw)); T = challenger.stack3cap(flat)
    out = []
    for t, f in zip(T, flat):
        i = IX[t["sym"]][t["t"]]; got = V.day(AS[t["sym"]]["t"][i - 1]).get(t["sym"])  # known the day BEFORE the signal
        out.append(dict(t, _flat=f["pnl_pct"], p=None if got is None else got[1], vol=challenger.vol60(AS[t["sym"]], i)))
    T = out
    print(f"window {win}: data to {bars['SPY'][-1]['t'][:10]} signals 2021-25: {len(T)} without a value: {sum(t['p'] is None for t in T)}")
    print("first signal with a value:", min(t["t"] for t in T if t["p"] is not None)[:10])
    early = lambda X: [t for t in X if t["t"][:4] <= "2023"]; late = lambda X: [t for t in X if t["t"][:4] >= "2024"]
    def show(name, X):
        f = row(name, X, kw, cut); e = row("   2021-23", early(X), kw, cut); row("   2024-25", late(X), kw, cut)
        return f, e
    show("CHAMPION (tilted)", T)
    third = lambda p: None if p is None else 0 if p < 1 / 3 else 1 if p < 2 / 3 else 2
    print("== flat avg per signal by value third (0 = least attractive)")
    for k in (0, 1, 2):
        for lbl, fn in (("2021-23", early), ("2024-25", late)):
            v = [t for t in fn(T) if third(t["p"]) == k]
            if v: print(f"  third {k} {lbl}: n={len(v):3} avg={statistics.mean(t['_flat'] for t in v):+.2f} "
                        f"win={100 * sum(t['_flat'] > 0 for t in v) / len(v):.0f} vol60={statistics.mean(t['vol'] for t in v):.2f}")
    KEEP = {"skip HIGH third (PRIMARY)": lambda t: third(t["p"]) != 2,
            "skip low third": lambda t: third(t["p"]) != 0,
            "skip middle third": lambda t: third(t["p"]) != 1,
            "control: only HIGH third": lambda t: third(t["p"]) == 2}
    E = {}
    for nm, keep in KEEP.items():
        _, e = show(nm, [t for t in T if keep(t)])
        if not nm.startswith("control"): E[nm] = e["pf_pct"]
    pick = max(E, key=E.get); print("EARLY PICK:", pick, E)
    def tilt(keep): return [dict(t, pnl_pct=t["pnl_pct"] if t["p"] is None else clip_tilt(t["pnl_pct"], t["_flat"], keep(t))) for t in T]
    show("TILT primary 1.25/0.75, clipped", tilt(KEEP["skip HIGH third (PRIMARY)"]))
    if pick != "skip HIGH third (PRIMARY)": show("TILT on early pick", tilt(KEEP[pick]))
    for nm in sorted({"skip HIGH third (PRIMARY)", pick}):
        print("placebo (whole days)", nm, FA.placebo([t for t in T if KEEP[nm](t)], T, True))
    for nm, sg in (("rank lowest value first", -1), ("rank highest value first", 1)):
        show(nm, [dict(t, score=sg * (.5 if t["p"] is None else t["p"])) for t in T])
    if not full: return

    print("== monthly sleeves: value third at month end, held to next month end, 4 ATR stop, SPY>200d")
    ends = [d for d in month_ends(spy["t"]) if "2020-12" <= d[:7] <= "2025-12"]
    rng = random.Random(192); P = {}
    for d, nx in zip(ends, ends[1:]):
        if not PT.gate_ok(ctx, d, "long", "spy200"): continue
        got = V.day(d); c = []
        for s, (_, p) in got.items():
            A = AS[s]; i, k = IX[s].get(d), IX[s].get(nx)
            if k is None: continue
            r = sim(A, i, "long", 4.0, "none", k - i)
            if not r: continue
            r.update(sym=s, t_exit=r["te"], side="long", rule="tk", g=third(p), vol=challenger.vol60(A, i), score=rng.random())
            c.append(r)
        if c:
            v = sorted(x["vol"] for x in c); q = (v[len(v) // 3], v[2 * len(v) // 3])
            for x in c: x["vt"] = sum(x["vol"] > y for y in q)
            P[d] = c
    S = {}
    for g, nm in ((0, "low value (paper's long)"), (2, "high value (paper's short)")):
        X = [t for c in P.values() for t in c if t["g"] == g]; S[g] = X
        row(f"sleeve {nm}", X, SLEEVE_PORT, cut)
        ex, vn = {}, {}
        for d, c in P.items():
            m = [t for t in c if t["g"] == g]
            if not m: continue
            ex[d] = statistics.mean(t["pnl_pct"] for t in m) - statistics.mean(t["pnl_pct"] for t in c)
            base = {k: statistics.mean(t["pnl_pct"] for t in c if t["vt"] == k) for k in {t["vt"] for t in c}}
            vn[d] = statistics.mean(t["pnl_pct"] - base[t["vt"]] for t in m)
        for lbl, e in (("vs equal-weight", ex), ("vs same-vol third", vn)):
            f = lambda a, b: [x for d, x in e.items() if a <= d[:4] <= b]
            print(f"   {lbl} %/month (t):", {s: (round(statistics.mean(f(a, b)), 2), round(tstat(f(a, b)), 2))
                  for s, a, b in (("all", "2020", "2025"), ("early", "2020", "2023"), ("late", "2024", "2025"))})
    show("champion + low-value sleeve (shared slots)", [dict(t) for t in T] + [dict(t, score=-1e9 + t["score"]) for t in S[0]])
    def monthly(X, k):
        m = {}
        for t in lab.portfolio(X, **k)["trades"]: m[t["t_exit"][:7]] = m.get(t["t_exit"][:7], 0) + t["pnl_pct"]
        return m
    a = monthly(T, kw); b = monthly(S[0], SLEEVE_PORT)
    months = sorted({d[:7] for d in spy["t"] if "2021" <= d[:4] <= "2025"})
    print("monthly corr with champion:", round(statistics.correlation([a.get(m, 0) for m in months], [b.get(m, 0) for m in months]), 2))

if __name__ == "__main__":
    main()
    for w in ("52w", "250d", "24m"):
        print(f"\n######## neighbour window {w}"); main(w, full=False)
