"""Lab run 115 (2026-12-01): MARKET FRAGILITY measures - absorption ratio, average correlation, financial turbulence (web idea).
Sources (see data/lab_log.md): https://portfoliooptimizer.io/blog/the-absorption-ratio-measuring-financial-risk/ (Kritzman et al.),
https://econpapers.repec.org/RePEc:eee:jfinec:v:96:y:2010:i:3:p:364-380 (Pollet & Wilson, abstract),
https://alphaarchitect.com/2020/05/skulls-financial-turbulence-and-risk-management (Kritzman & Li, summary only).
All values are known at the day's close. DEVIATIONS: short windows (cache starts 2020-07). Needs numpy (lab only).
Backtest only. Usage: python3 lab_fragility.py [checks]"""
import bisect, math, random, statistics
import numpy as np

SECTORS = ["XLB", "XLC", "XLE", "XLF", "XLI", "XLK", "XLP", "XLRE", "XLU", "XLV", "XLY"]

def absorption(X, k=2):
    """share of total variance in the k largest principal components of the return rows X (days x assets)."""
    e = np.linalg.eigvalsh(np.cov(X, rowvar=False))
    return float(e[-k:].sum() / e.sum())

def avg_corr(X):
    """mean off-diagonal pairwise correlation of the columns of X."""
    C = np.corrcoef(X, rowvar=False); n = len(C)
    return float((C.sum() - n) / (n * (n - 1)))

def turbulence(hist, today):
    """Mahalanobis distance (per asset) of today's returns from the history rows (today excluded)."""
    d = today - hist.mean(axis=0)
    return float(d @ np.linalg.solve(np.cov(hist, rowvar=False), d) / len(today))

def trail_rank(s, look=250, need=60):
    """{date: share of the previous `look` values below today's}."""
    ds = sorted(s); out = {}
    for i, d in enumerate(ds):
        w = [s[x] for x in ds[max(0, i - look):i]]
        if len(w) >= need: out[d] = sum(x < s[d] for x in w) / len(w)
    return out

def std_shift(s, short=15, look=250, need=60):
    """(mean of last `short` values - mean of last `look`) / sd of last `look` (Kritzman's standardized shift)."""
    ds = sorted(s); out = {}
    for i, d in enumerate(ds):
        w = [s[x] for x in ds[max(0, i - look + 1):i + 1]]
        if len(w) >= need and (sd := statistics.stdev(w)) > 0: out[d] = (statistics.mean(w[-short:]) - statistics.mean(w)) / sd
    return out

def matrix(bars, syms, days):
    """returns aligned on `days` (nan when the symbol lacks that day or the previous one)."""
    M = np.full((len(days), len(syms)), np.nan)
    for j, s in enumerate(syms):
        c = {b["t"][:10]: b["c"] for b in bars[s]}
        for i in range(1, len(days)):
            a, b = c.get(days[i - 1]), c.get(days[i])
            if a and b: M[i, j] = b / a - 1
    return M

def measures(bars, stocks, ar_win=120, ar_k=2, corr_win=60, turb_win=250):
    """daily raw series: ar (sector ETFs), corr (stocks), turb (sector ETFs)."""
    days = [b["t"][:10] for b in bars["SPY"] if b["t"][:10] >= "2020-07"]
    E = matrix(bars, SECTORS, days); S = matrix(bars, sorted(stocks), days)
    ar, co, tu = {}, {}, {}
    for i, d in enumerate(days):
        if i >= ar_win:
            X = E[i - ar_win + 1:i + 1]
            if not np.isnan(X).any(): ar[d] = absorption(X, ar_k)
        if i >= corr_win:
            X = S[i - corr_win + 1:i + 1]; X = X[:, ~np.isnan(X).any(axis=0)]
            if X.shape[1] >= 50: co[d] = avg_corr(X)
        H = E[max(0, i - turb_win):i]; H = H[~np.isnan(H).any(axis=1)]
        if len(H) >= 120 and not np.isnan(E[i]).any(): tu[d] = turbulence(H, E[i])
    return days, ar, co, tu

def flags(bars, stocks, **kw):
    """{name: {date: bool}} - True = the condition is on."""
    days, ar, co, tu = measures(bars, stocks, **kw)
    sh, cr, tr = std_shift(ar), trail_rank(co), trail_rank(tu)
    return days, {"AR shift>1 (fragile)": {d: v > 1 for d, v in sh.items()},
                  "AR shift<0": {d: v < 0 for d, v in sh.items()},
                  "avgcorr pct>=0.5": {d: v >= .5 for d, v in cr.items()},
                  "avgcorr pct>=0.75": {d: v >= .75 for d, v in cr.items()},
                  "turb pct>=0.75": {d: v >= .75 for d, v in tr.items()},
                  "turb pct>=0.9": {d: v >= .9 for d, v in tr.items()}}, {"ar_shift": sh, "corr": cr, "turb": tr}

# pre-set size tilts, each in its paper's direction: flag -> (multiplier when on, when off)
TILTS = {"T1 AR: fragile 0.75x else 1.25x": ("AR shift>1 (fragile)", .75, 1.25),
         "T2 avgcorr>=0.5: 1.25x else 0.75x": ("avgcorr pct>=0.5", 1.25, .75),
         "T3 turb>=0.75: 0.75x else 1.25x": ("turb pct>=0.75", .75, 1.25)}

def tilt(T, F, on, off):
    """multiply trade size (PF becomes size-weighted); days without a value keep size 1."""
    return [dict(t, pnl_pct=t["pnl_pct"] * (1.0 if t["t"] not in F else on if F[t["t"]] else off)) for t in T]

def shifted(F, k):
    """circular time shift of a daily flag series: same share on and same clustering, wrong dates."""
    ds = sorted(F); v = [F[d] for d in ds]; k %= len(v)
    return dict(zip(ds, v[k:] + v[:k]))

def shift_null(fn, F, draws=500, seed=7, gap=20):
    n = len(F); rng = random.Random(seed)
    return [fn(shifted(F, rng.randrange(gap, n - gap))) for _ in range(draws)]

def beats(x, null):
    """share (%) of null values below x; a profit factor of None means no losing trade (treated as infinite)."""
    f = lambda v: math.inf if v is None else v
    return round(100 * sum(f(v) < f(x) for v in null) / len(null))

SPANS = (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025"), ("2021-25", "2021", "2025"))

def forward(bars, F, h, a="2021", b="2025"):
    """non-overlapping SPY h-day forward return (%) and realised daily sd, flag on vs off."""
    S = [(x["t"][:10], x["c"]) for x in bars["SPY"]]; res = {True: [], False: []}; sd = {True: [], False: []}; i = 0
    while i + h < len(S):
        d = S[i][0]
        if a <= d[:4] <= b and d in F:
            res[F[d]].append((S[i + h][1] / S[i][1] - 1) * 100)
            sd[F[d]].append(statistics.pstdev([(S[j][1] / S[j - 1][1] - 1) * 100 for j in range(i + 1, i + h + 1)])); i += h
        else: i += 1
    if min(len(res[True]), len(res[False])) < 3: return f"on n={len(res[True])} off n={len(res[False])}: too few"
    se = math.sqrt(sum(statistics.variance(v) / len(v) for v in res.values()))
    return (f"on n={len(res[True]):3} ret {statistics.mean(res[True]):+.2f} sd {statistics.mean(sd[True]):.2f} | off n={len(res[False]):3} "
            f"ret {statistics.mean(res[False]):+.2f} sd {statistics.mean(sd[False]):.2f} | t(ret diff) {(statistics.mean(res[True]) - statistics.mean(res[False])) / se:+.1f}")

def main():
    """screen: nothing dated 2026 is printed."""
    import challenger, lab, lab_filteraudit as FA
    from lab_cgo import setup, live_signals, show
    AS, ctx, last, IX, stocks, cal, ends = setup(); bars = lab.load_bars()
    days, F, raw = flags(bars, stocks)
    print("data through", last, "| first value:", {k: min(v) for k, v in raw.items()})
    for nm, f in F.items():
        print(f"{nm:22} share of 2021-25 days on {statistics.mean(v for d, v in f.items() if '2021' <= d[:4] <= '2025'):.2f}")
        for h in (7, 21): print(f"   SPY next {h:2}d: {forward(bars, f, h)}")
    flat = FA.span(live_signals(AS, ctx), "2021", "2025")
    champ = FA.span(challenger.live_like(AS, ctx), "2021", "2025")
    cut = "2025-01-01"
    print("\n-- filters on LIVE-like flat signals (control = signals with a value)")
    for nm, f in F.items():
        cov = [t for t in flat if t["t"] in f]
        for lbl, keep in (("keep on", True), ("keep off", False)):
            Q = [t for t in cov if f[t["t"]] == keep]
            print(f" [{nm} | {lbl}] covered {len(cov)} of {len(flat)}")
            show("  " + lbl, Q, cut)
            for sl, a, b in SPANS:
                x = FA.port(FA.span(Q, a, b)) if len(FA.span(Q, a, b)) >= 10 else None
                if not x: continue
                def one(g):
                    R = FA.span([t for t in cov if g.get(t["t"]) == keep], a, b)
                    return FA.port(R) if len(R) >= 10 else {"pf_pct": 0, "ret_pct": 0, "n": len(R)}   # a null with <10 trades counts as 0
                null = shift_null(one, f, draws=300)
                print(f"    {sl} PF {x['pf_pct']} ret {x['ret_pct']} n={x['n']} vs time-shifted flags: PF beats {beats(x['pf_pct'], [u['pf_pct'] for u in null])}% "
                      f"ret beats {beats(x['ret_pct'], [u['ret_pct'] for u in null])}% (null median n={sorted(u['n'] for u in null)[150]})")
        show("  control", cov, cut)
    print("\n-- size tilts on top of the champion (already tilted); beats = share of 500 time-shifted flag series")
    show("CHAMPION", champ, cut)
    for nm, (key, on, off) in TILTS.items():
        f = F[key]; T = tilt(champ, f, on, off); show(nm, T, cut)
        for sl, a, b in SPANS:
            B = FA.span(champ, a, b); y = FA.port(FA.span(T, a, b)); x = FA.port(B)
            null = shift_null(lambda g: FA.port(tilt(B, g, on, off)), f)
            print(f"    {sl} champ PF {x['pf_pct']} ret {x['ret_pct']} DD {x['mdd']} -> PF {y['pf_pct']} ret {y['ret_pct']} DD {y['mdd']} | "
                  f"PF beats {beats(y['pf_pct'], [u['pf_pct'] for u in null])}% ret beats {beats(y['ret_pct'], [u['ret_pct'] for u in null])}%")

def rescale(T, B):
    """T (a re-sized copy of B, same order) scaled so its average size multiple over B equals 1."""
    m = [a["pnl_pct"] / b["pnl_pct"] for a, b in zip(T, B) if b["pnl_pct"]]
    k = len(m) / sum(m)
    return [dict(t, pnl_pct=t["pnl_pct"] * k) for t in T]

def checks():
    """POST-HOC diagnostics (2021-25 only): the tilts at the champion's average size, and AR parameter neighbours."""
    import challenger, lab, lab_filteraudit as FA
    from lab_cgo import setup
    AS, ctx, last, IX, stocks, cal, ends = setup(); bars = lab.load_bars()
    champ = FA.span(challenger.live_like(AS, ctx), "2021", "2025")
    def report(nm, f, on, off):
        for sl, a, b in SPANS:
            B = FA.span(champ, a, b); x = FA.port(B)
            def one(g): return FA.port(rescale(tilt(B, g, on, off), B))
            y = one(f); null = shift_null(one, f)
            print(f"  {nm:34} {sl} trades on {sum(f.get(t['t'], False) for t in B):3}/{len(B)} | champ PF {x['pf_pct']} ret {x['ret_pct']} -> PF {y['pf_pct']} ret {y['ret_pct']} DD {y['mdd']} "
                  f"| beats {beats(y['pf_pct'], [u['pf_pct'] for u in null])}% / {beats(y['ret_pct'], [u['ret_pct'] for u in null])}%")
    _, F, _ = flags(bars, stocks)
    print("same average size as the champion:")
    for nm, (key, on, off) in TILTS.items(): report(nm, F[key], on, off)
    print("AR neighbours (T1 direction):")
    for nm, kw in (("window 120, 2 components (primary)", {}), ("window 120, 1 component", dict(ar_k=1)),
                   ("window 60, 2 components", dict(ar_win=60)), ("window 250, 2 components", dict(ar_win=250))):
        _, G, raw = flags(bars, stocks, **kw)
        print("  first AR shift", min(raw["ar_shift"])); report(nm, G["AR shift>1 (fragile)"], .75, 1.25)

if __name__ == "__main__":
    import sys
    checks() if "checks" in sys.argv else main()
