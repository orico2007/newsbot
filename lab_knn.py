"""Lab run 148 (2026-12-05): nearest-neighbour "analog" matching of recent price shapes (own idea). Backtest only.
Rules, fixed before the first run: shape = the last 10 daily log returns divided by the stdev of the last 60. Target = next
5-session return minus the equal-weight mean of all stocks that day. At the start of each month the library holds every
(stock, day) whose target was already known; for each stock-day of the month the prediction is the mean target of the k=200
closest shapes. Sleeve P (primary): prediction >= +0.5%, buy at that close, rank by prediction, hold 5 sessions, 4 ATR stop,
SPY>200d, 10% x 12, 4/day. Entries/exits 2021-05..2025; 2026 sealed."""
import random, statistics
import numpy as np
from scipy.spatial import cKDTree

END = "2025-12-31"
START = "2021-05"
SHAPE, VOL, H, K, THR = 10, 60, 5, 200, 0.005

def shape(c, i, n=SHAPE, vol=VOL):
    """vol-scaled last n daily log returns ending at index i (uses closes up to i only), or None."""
    if i < vol: return None
    c = np.asarray(c[i - vol:i + 1], float)
    r = np.diff(np.log(c)); sd = r.std()
    return r[-n:] / sd if sd > 0 else None

def library_mask(end_dates, month):
    """usable library rows for a prediction month: the target's LAST date is strictly before the month starts."""
    return end_dates < month + "-01"

def samples(AS, stocks, n=SHAPE, h=H):
    """rows (date, sym, index, shape, target end date or '9999', excess target or nan)."""
    rows = []; fwd = {}
    for s in stocks:
        A = AS[s]; c, t = A["c"], A["t"]
        for i in range(VOL, len(c)):
            if t[i] > END: break
            x = shape(c, i, n)
            if x is None: continue
            known = i + h < len(c) and t[i + h] <= END
            y = c[i + h] / c[i] - 1 if known else np.nan
            rows.append((t[i], s, i, x, t[i + h] if known else "9999", y))
            if known: fwd.setdefault(t[i], []).append(y)
    mean = {d: statistics.fmean(v) for d, v in fwd.items()}
    return [r[:5] + (r[5] - mean[r[0]] if r[4] != "9999" else np.nan,) for r in rows]

def predict(rows, k=K):
    """walk-forward: {(date, sym): (prediction, index, realized excess)} for months >= START."""
    X = np.array([r[3] for r in rows]); y = np.array([r[5] for r in rows])
    d = np.array([r[0] for r in rows]); e = np.array([r[4] for r in rows])
    month = np.array([x[:7] for x in d]); out = {}; sizes = {}
    for m in sorted(set(month)):
        if m < START: continue
        lib = np.where(library_mask(e, m))[0]; q = np.where(month == m)[0]
        if len(lib) < 5 * k: continue
        _, nb = cKDTree(X[lib]).query(X[q], k=k)
        p = y[lib][nb].mean(axis=1); sizes[m] = len(lib)
        for j, v in zip(q, p): out[(rows[j][0], rows[j][1])] = (float(v), rows[j][2], float(y[j]))
    return out, sizes

def main():
    import lab, sweep, challenger
    import portfolio_test as PT
    import lab_filteraudit as FA
    from sweep import sim
    from lab_52wh import row
    from lab_stmom import NON_STOCKS
    from lab_smallacct import simulate, stats
    AS, ctx = sweep.load_all(); raw = lab.load_bars(); PT.gate_ok = challenger.gate2
    stocks = sorted(s for s in AS if s not in NON_STOCKS)
    PORT = challenger.DEF_PORT
    PR = {}
    for nm, n, h, k in (("P", 10, 5, 200), ("k50", 10, 5, 50), ("shape5", 5, 5, 200)):
        PR[nm], sizes = predict(samples(AS, stocks, n, h), k)
        if nm == "P": print("stocks", len(stocks), "| library size first/last month", sizes[min(sizes)], sizes[max(sizes)], "| months", min(sizes), max(sizes))

    print("\n-- A. daily rank correlation of prediction with realized 5d excess return (t from every 5th day)")
    from scipy.stats import spearmanr
    for nm, pr in PR.items():
        byday = {}
        for (d, s), (p, i, y) in pr.items():
            if y == y: byday.setdefault(d, []).append((p, y))
        ic = {d: spearmanr(*zip(*v)).statistic for d, v in sorted(byday.items()) if len(v) >= 40}
        def f(a, b):
            v = [x for d, x in ic.items() if a <= d[:4] <= b]; w = v[::5]
            return f"{statistics.fmean(v):+.3f} (t {statistics.fmean(w) / statistics.stdev(w) * len(w) ** .5:+.1f})"
        print(f"  {nm:7} 21-23 {f('2021', '2023')} | 24-25 {f('2024', '2025')} | " + " ".join(f"{y}:{statistics.fmean([x for d, x in ic.items() if d[:4] == y]):+.3f}" for y in ("2021", "2022", "2023", "2024", "2025")))
    ps = sorted(p for p, _, _ in PR["P"].values())
    print("  P prediction quantiles %: ", {q: round(ps[int(q * (len(ps) - 1))] * 100, 2) for q in (.5, .9, .98, .999)}, f"| share >= {THR * 100}%: {sum(p >= THR for p in ps) / len(ps) * 100:.2f}%")

    cache = {}
    def trade(d, s, i, score):
        if (s, i) not in cache: cache[(s, i)] = sim(AS[s], i, "long", 4.0, "none", H)
        r = cache[(s, i)]
        if not r or r["te"][:10] > END or i + H >= len(AS[s]["c"]): return None
        return dict(r, sym=s, i=i, t_exit=r["te"], side="long", rule="knn", score=score)
    gate = {}
    ok = lambda d: gate.setdefault(d, PT.gate_ok(ctx, d, "long", "spy200"))
    def book(pr, thr=THR, gated=True, trend=False):
        out = []
        for (d, s), (p, i, _) in pr.items():
            if p < thr or (gated and not ok(d)): continue
            A = AS[s]
            if trend and not (A["s200"][i] and A["c"][i] > A["s50"][i] > A["s200"][i]): continue
            t = trade(d, s, i, p)
            if t: out.append(t)
        return out
    def show(name, T):
        if len(T) < 20 or not any(t["pnl_pct"] < 0 for t in T): print(f"{name:42} n={len(T)} too few trades: not reported"); return
        P = row(name, T, PORT, "2025-01-01")
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            Q = FA.span(T, a, b)
            if len(Q) >= 20 and any(t["pnl_pct"] < 0 for t in Q): row("   " + lbl, Q, PORT, "2025-01-01")
        print(f"      all signals n={len(T)} avg {statistics.fmean(t['pnl_pct'] for t in T):+.2f}%")
        return P

    live = [t for t in challenger.live_like(AS, ctx) if t["t"][:10] <= END and t["t_exit"][:10] <= END]
    S = book(PR["P"]); start = START + "-01"
    live_w = [t for t in live if t["t"] >= start]
    print("\n-- B. sleeves (L12 = 2025)")
    show("CHAMPION full history", live); show("CHAMPION from 2021-05", live_w)
    show("P kNN pred>=0.5%, SPY>200d (primary)", S)
    show("V1 pred>=1.0%", book(PR["P"], thr=0.01))
    show("V2 k=50", book(PR["k50"]))
    show("V3 shape of 5 days", book(PR["shape5"]))
    show("V4 P + close>SMA50>SMA200", book(PR["P"], trend=True))
    show("V5 P without SPY gate", book(PR["P"], gated=False))

    # controls with the same number of signals per day as P
    count = {}
    for t in S: count[t["t"]] = count.get(t["t"], 0) + 1
    day = {}
    for (d, s), (p, i, _) in PR["P"].items(): day.setdefault(d, []).append((s, i))
    def control(key):
        out = []
        for d, n in sorted(count.items()):
            for s, i in sorted(day[d], key=lambda x: key(*x))[:n]:
                t = trade(d, s, i, -key(s, i))
                if t: out.append(t)
        return out
    show("C plain 5d reversal, same count", control(lambda s, i: (AS[s]["c"][i] / AS[s]["c"][i - 5] - 1) / (np.diff(np.log(AS[s]["c"][i - VOL:i + 1])).std())))
    def rand(seed):
        rng = random.Random(seed); z = {}
        return control(lambda s, i: z.setdefault((s, i), rng.random()))
    real = lab.portfolio(S, **PORT)
    res = [lab.portfolio(rand(n), **PORT) for n in range(300)]
    print(f"  placebo 300 random books (same days/counts): P PF {real['pf_pct']} beats {sum(real['pf_pct'] > r['pf_pct'] for r in res) / 3:.0f}% (median {statistics.median(r['pf_pct'] for r in res):.2f}), "
          f"return {real['ret_pct']} beats {sum(real['ret_pct'] > r['ret_pct'] for r in res) / 3:.0f}% (median {statistics.median(r['ret_pct'] for r in res):.1f})")

    show("CHAMPION + P (shared 12 slots)", live_w + S)
    cal = sweep.build(raw["SPY"])["t"]
    closes = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    days = [d for d in cal if start <= d <= END]
    def mtm(name, T):
        r = simulate([dict(t, px=closes[t["sym"]][t["t"]]) for t in T], closes, days, cash0=1e5, whole=False, size_pct=10, max_pos=12, per_day=4, gross_pct=100); s = stats(r, "2025-01-01")
        print(f"  {name:20} n={s['n']} PF={s['pf']} ret={s['ret']} mtmDD={s['mdd']} L12={s['l12']} years={s['years']}")
        me = {}
        for d, v in r["curve"]: me[d[:7]] = v
        vals = [1e5] + [me[m] for m in sorted(me)]
        return [y / x - 1 for x, y in zip(vals, vals[1:])]
    print("  dollar simulator, daily mark-to-market")
    a = mtm("CHAMPION", live_w); b = mtm("P alone", S); mtm("CHAMPION + P", live_w + S)
    print(f"  monthly corr champion~P {statistics.correlation(a, b):.2f}")

    print("\n-- C. conditioner on champion signals (flat size)")
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if t["t_exit"][:10] <= END and t["t"][:10] <= END]
    base = [t for t in flat if (t["t"][:10], t["sym"]) in PR["P"]]
    byday = {}
    for (d, s), (p, _, _) in PR["P"].items(): byday.setdefault(d, []).append(p)
    pred = lambda t: PR["P"][(t["t"][:10], t["sym"])][0]
    rank = lambda t: sum(x < pred(t) for x in byday[t["t"][:10]]) / len(byday[t["t"][:10]])
    print("  signals with a prediction:", len(base), "of", len(flat), "| median pred %", round(statistics.median(map(pred, base)) * 100, 2), "| median rank", round(statistics.median(map(rank, base)), 2))
    show("all with prediction", base)
    for nm, f in (("keep pred>0", lambda t: pred(t) > 0), ("  skipped (pred<=0)", lambda t: pred(t) <= 0),
                  ("keep rank>=0.5", lambda t: rank(t) >= .5), ("  skipped (rank<0.5)", lambda t: rank(t) < .5)):
        Q = [t for t in base if f(t)]; show(nm, Q)
        if nm.startswith(" "): continue
        for lbl, a_, b_ in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025"), ("all", "2021", "2025")):
            pool, kept = FA.span(base, a_, b_), FA.span(Q, a_, b_)
            if len(kept) >= len(pool) or len(kept) < 20: continue
            rp = lab.portfolio(kept, **PORT)
            sims = [lab.portfolio(random.Random(n).sample(pool, len(kept)), **PORT) for n in range(500)]
            print(f"      placebo {lbl}: PF beats {sum(rp['pf_pct'] > s['pf_pct'] for s in sims) / 5:.0f}% return beats {sum(rp['ret_pct'] > s['ret_pct'] for s in sims) / 5:.0f}% (kept {len(kept)}/{len(pool)})")

if __name__ == "__main__":
    main()
