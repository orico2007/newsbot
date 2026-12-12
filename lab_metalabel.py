"""Lab run 200 (2026-12-12): META-LABELING - a walk-forward model that predicts which champion dips will win.
Idea: Lopez de Prado's meta-labeling; test design is ours. The model learns from EVERY past A/E/F signal in an uptrend
above the SPY>200d gate (no breadth / vol / z filter, so it has far more examples than the champion trades), is refit at
the start of each month on trades already CLOSED, and then skips or sizes the champion's signals. Features are all known
at the signal close. numpy only. Backtest only; 2026 sealed (dropped). `python3 lab_metalabel.py [followup]`"""
import random, statistics, sys
import numpy as np
from sweep import sim

FEATURES = ("zreg20", "vol60", "rsi2", "ibs", "breadth", "peer3", "peer20", "drop3_vol", "volratio", "dist200", "spy5", "gap")
MIN_TRAIN = 300

def features(A, i, breadth, peers, spy5, zreg, vol60):
    """the 12 numbers known at the close of bar i; peers = lab_sector.feats row or None."""
    c = A["c"]; v = vol60(A, i)
    if v is None or not A["s200"][i]: return None
    return [zreg(A, i, 20), v, A["r2"][i], A["ibs"][i], breadth, (peers or {}).get("m3", 0.0), (peers or {}).get("m20", 0.0),
            A["ret3"][i] / v, A["v"][i] / A["vavg"][i] if A["vavg"][i] else 1.0, (c[i] / A["s200"][i] - 1) * 100, spy5,
            (A["o"][i] / c[i - 1] - 1) * 100]

def scale(X):
    X = np.asarray(X, float); m = X.mean(0); s = X.std(0); s[s == 0] = 1.0
    return m, s

def design(X, m, s):
    Z = np.clip((np.asarray(X, float) - m) / s, -4, 4)
    return np.hstack([np.ones((len(Z), 1)), Z])

def fit_logistic(X, y, lam, iters=30):
    """ridge logistic regression by Newton steps; the intercept is not penalised."""
    D = lam * np.eye(X.shape[1]); D[0, 0] = 0.0; w = np.zeros(X.shape[1]); y = np.asarray(y, float)
    for _ in range(iters):
        p = 1 / (1 + np.exp(-np.clip(X @ w, -30, 30)))
        step = np.linalg.solve(X.T @ (X * (p * (1 - p))[:, None]) + D + 1e-9 * np.eye(len(w)), X.T @ (p - y) + D @ w)
        w -= step
        if np.abs(step).max() < 1e-8: break
    return w

def fit_ridge(X, y, lam):
    D = lam * np.eye(X.shape[1]); D[0, 0] = 0.0
    return np.linalg.solve(X.T @ X + D + 1e-9 * np.eye(X.shape[1]), X.T @ np.asarray(y, float))

def walk_forward(pool, targets, lam=10.0, kind="logistic", min_train=MIN_TRAIN):
    """pool: rows with x, pnl_pct, t_exit. targets: rows with x, t. For each target month the model sees only pool trades
    that closed before the month began. Returns one (score, q33, q50) per target, None while the pool is too small."""
    out, cache = [], {}
    for r in targets:
        month = r["t"][:7]
        if month not in cache:
            tr = [p for p in pool if p["t_exit"][:10] < month + "-01"]
            if len(tr) < min_train: cache[month] = None
            else:
                m, s = scale([p["x"] for p in tr]); X = design([p["x"] for p in tr], m, s)
                if kind == "logistic": w = fit_logistic(X, [p["pnl_pct"] > 0 for p in tr], lam)
                else: w = fit_ridge(X, np.clip([p["pnl_pct"] for p in tr], -10, 10), lam)
                pred = X @ w
                cache[month] = (m, s, w, float(np.quantile(pred, 1 / 3)), float(np.quantile(pred, 0.5)))
        c = cache[month]
        out.append(None if c is None else (float((design([r["x"]], c[0], c[1]) @ c[2])[0]), c[3], c[4]))
    return out

def keep_above(T, P, which):
    """skip signals scored below the training pool's cut (which: 1 = lower third, 2 = median); unscored signals stay."""
    return [t for t, p in zip(T, P) if p is None or p[0] >= p[which]]

def tilt(T, P, hi=1.25, lo=0.75):
    """size by score above/below the pool median, total multiplier with the live tilt kept inside 0.5-1.5x."""
    out = []
    for t, p in zip(T, P):
        if p is None: out.append(t); continue
        m = min(1.5, max(0.5, t["_m"] * (hi if p[0] >= p[2] else lo))) / t["_m"]
        out.append(dict(t, pnl_pct=t["pnl_pct"] * m, R=t["R"] * m))
    return out

def rank_by(T, P):
    return [t if p is None else dict(t, score=p[0]) for t, p in zip(T, P)]

def auc(scores, wins):
    a = [s for s, w in zip(scores, wins) if w]; b = [s for s, w in zip(scores, wins) if not w]
    return sum((x > y) + 0.5 * (x == y) for x in a for y in b) / (len(a) * len(b)) if a and b else None

def followup(T, pool, row, FA, kw, cut):
    """post-hoc checks on the one better row (rank by score): model settings, random order, no-model rankings, limits."""
    for lam, kind in ((0.1, "logistic"), (1, "logistic"), (100, "logistic"), (1000, "logistic"), (10, "ridge"), (100, "ridge")):
        row(f"rank {kind} {lam}", rank_by(T, walk_forward(pool, T, lam=lam, kind=kind)), kw, cut)
    P = walk_forward(pool, T); Y = rank_by(T, P); real = FA.port(Y); rng = random.Random(1)
    null = [FA.port([t if p is None else dict(t, score=rng.random()) for t, p in zip(T, P)]) for _ in range(1000)]
    for k in ("pf_pct", "ret_pct"):
        v = [x[k] for x in null]; print("random order", k, real[k], "beats %", FA.percentile(real[k], v), "median", statistics.median(v), "max", max(v))
    j = FEATURES.index
    for name, key in (("vol60 high first", lambda x: x[j("vol60")]), ("deepest z first", lambda x: -x[j("zreg20")]),
                      ("lowest rsi2 first", lambda x: -x[j("rsi2")]), ("biggest drop/vol first", lambda x: -x[j("drop3_vol")]),
                      ("furthest above sma200", lambda x: x[j("dist200")])):
        row(name, [t if p is None else dict(t, score=key(t["x"])) for t, p in zip(T, P)], kw, cut)
    for mp, pdy in ((12, 2), (12, 3), (8, 4), (6, 4)):
        k = dict(size_pct=10, max_pos=mp, per_day=pdy); row(f"champion {mp}/{pdy}", T, k, cut); row(f"score rank {mp}/{pdy}", Y, k, cut)

def main(followup_only=False):
    import lab, sweep, challenger
    import portfolio_test as PT
    import lab_filteraudit as FA
    from lab_breadth import breadth_series
    from lab_sector import feats
    from lab_zscore import zreg
    from lab_52wh import row
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2; kw = challenger.DEF_PORT; cut = "2025-01-01"
    B = breadth_series(AS); F = feats(AS); raw = FA.raw_signals(AS, ctx, B, F)
    spy = lab.load_bars()["SPY"]; spy5 = {spy[i]["t"][:10]: (spy[i]["c"] / spy[i - 5]["c"] - 1) * 100 for i in range(5, len(spy))}
    IX = {s: {d: i for i, d in enumerate(A["t"])} for s, A in AS.items()}
    X = lambda sym, i: features(AS[sym], i, B.get(AS[sym]["t"][i], (0, 0))[0], F.get((sym, AS[sym]["t"][i])), spy5.get(AS[sym]["t"][i], 0.0), zreg, challenger.vol60)
    pool = []
    for s in raw:
        if not (s["gate"] and s["s5200"]) or s["d"][:4] > "2025": continue
        r = sim(AS[s["sym"]], s["i"], "long", 4.0, "prevhl", 7); x = X(s["sym"], s["i"])
        if r and x and r["te"][:4] <= "2025": pool.append(dict(x=x, pnl_pct=r["pnl_pct"], t=r["t"], t_exit=r["te"], breadth=s["breadth"]))
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if t["t"][:4] <= "2025"]
    tilted = challenger.stack3cap(flat)
    T = []
    for t, f in zip(tilted, flat):
        x = X(t["sym"], IX[t["sym"]][t["t"]])
        T.append(dict(t, x=x, _m=(t["pnl_pct"] / f["pnl_pct"]) if f["pnl_pct"] else 1.0))
    assert all(t["x"] for t in T)
    if followup_only:
        return followup(T, pool, row, FA, kw, cut)
    def show(name, Y):
        row(name, Y, kw, cut)
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")): row("   " + lbl, FA.span(Y, a, b), kw, cut)
    print("training pool", len(pool), "win %.1f%%" % (100 * sum(p["pnl_pct"] > 0 for p in pool) / len(pool)), "| champion signals", len(T))
    show("champion", T)
    P = walk_forward(pool, T); scored = [(p, t) for p, t in zip(P, T) if p]
    print("scored champion signals", len(scored), "first", min(t["t"] for _, t in scored))
    washed = [p for p in pool if p["breadth"] >= 0.10]
    variants = (("PRIMARY skip lower third (logistic, lam 10)", keep_above(T, P, 1)),
                ("skip below median", keep_above(T, P, 2)),
                ("size 1.25x/0.75x at median", tilt(T, P)),
                ("rank same day by score", rank_by(T, P)),
                ("skip lower third, lam 1", keep_above(T, walk_forward(pool, T, lam=1.0), 1)),
                ("skip lower third, lam 100", keep_above(T, walk_forward(pool, T, lam=100.0), 1)),
                ("skip lower third, ridge on pnl %", keep_above(T, walk_forward(pool, T, kind="ridge"), 1)),
                ("skip lower third, trained on breadth>=10% only", keep_above(T, walk_forward(washed, T), 1)))
    for name, Y in variants: show(name, Y)
    # does the score order outcomes at all, out of sample?
    print("\nAUC champion signals", round(auc([p[0] for p, _ in scored], [t["pnl_pct"] > 0 for _, t in scored]), 3))
    PP = walk_forward(pool, pool); S = [(p[0], r) for p, r in zip(PP, pool) if p]
    print("AUC whole pool (out of sample)", round(auc([s for s, _ in S], [r["pnl_pct"] > 0 for _, r in S]), 3), "n", len(S))
    for y in sorted({r["t"][:4] for _, r in S}):
        Z = [(s, r) for s, r in S if r["t"][:4] == y]
        print("  ", y, "AUC", auc([s for s, _ in Z], [r["pnl_pct"] > 0 for _, r in Z]), "n", len(Z))
    # placebo: skip the same number of scored signals at random
    kept = variants[0][1]; skipped = len(T) - len(kept); real = FA.port(kept); rng = random.Random(200); null = []
    ids = [k for k, p in enumerate(P) if p]
    for _ in range(1000):
        drop = set(rng.sample(ids, skipped)); null.append(FA.port([t for k, t in enumerate(T) if k not in drop]))
    out = [t for t, p in zip(T, P) if p and p[0] < p[1]]
    print("skipped", skipped, "their win %.1f avg %.2f" % (100 * sum(t["pnl_pct"] > 0 for t in out) / max(1, len(out)), sum(t["pnl_pct"] for t in out) / max(1, len(out))))
    for k in ("pf_pct", "ret_pct", "avg_pct"):
        v = [p[k] for p in null]
        print("placebo", k, "primary", real[k], "beats %", FA.percentile(real[k], v), "null median", statistics.median(v))

if __name__ == "__main__":
    main("followup" in sys.argv[1:])
