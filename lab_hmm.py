"""Lab run 194 (2026-12-11): HIDDEN MARKOV MODEL MARKET REGIMES (web idea: Quantpedia "Does More History Help?").
A Gaussian HMM on SPY volatility, volatility term structure, drawdown and defensive-vs-cyclical momentum, refit walk-forward
each month, filtered (never smoothed) probabilities. Does the "stress" state tell the champion which dips to skip?
Backtest only. `python3 lab_hmm.py` uses 2021-25; `python3 lab_hmm.py 2026` is the one-time look at the frozen primary."""
import math, statistics, sys
import numpy as np

DEF_ETF, CYC_ETF = ("XLP", "XLU", "XLV"), ("XLY", "XLI", "XLB", "XLF")
MIN_TRAIN = 250  # daily observations before the first fit

def log_emit(X, mu, var):
    return -0.5 * (np.log(2 * np.pi * var)[None] + (X[:, None, :] - mu[None]) ** 2 / var[None]).sum(axis=2)

def forward(le, pi, A):
    """filtered state probabilities (each row uses only rows up to itself) and the log likelihood."""
    top = le.max(axis=1); B = np.exp(le - top[:, None]); P = np.zeros_like(B); ll = 0.0; p = pi
    for t in range(len(B)):
        if t: p = P[t - 1] @ A
        a = p * B[t]; s = a.sum()
        if s <= 0: a, s = np.ones_like(a) / len(a), 1e-300
        P[t] = a / s; ll += math.log(s) + top[t]
    return P, ll

def fit(X, k, seed=0, iters=60):
    """diagonal-covariance Gaussian HMM by Baum-Welch, one start. Returns (loglik, pi, A, mu, var)."""
    rng = np.random.default_rng(seed); n = len(X)
    order = np.argsort(X[:, 0]); mu = np.array([X[c].mean(axis=0) for c in np.array_split(order, k)])
    if seed: mu = mu + rng.normal(0, 0.5, mu.shape)
    var = np.tile(X.var(axis=0), (k, 1)); pi = np.ones(k) / k
    A = np.full((k, k), 0.05 / max(1, k - 1)); np.fill_diagonal(A, 0.95); last = -np.inf
    for _ in range(iters):
        le = log_emit(X, mu, var); B = np.exp(le - le.max(axis=1)[:, None])
        F, ll = forward(le, pi, A); back = np.ones((n, k))
        for t in range(n - 2, -1, -1):
            b = A @ (B[t + 1] * back[t + 1]); back[t] = b / max(b.sum(), 1e-300)
        G = F * back; G /= G.sum(axis=1)[:, None]
        Z = F[:-1, :, None] * A[None] * (B[1:] * back[1:])[:, None, :]; Z /= Z.sum(axis=(1, 2))[:, None, None]
        pi = G[0]; A = Z.sum(axis=0) + 1e-6; A /= A.sum(axis=1)[:, None]
        w = G.sum(axis=0) + 1e-9; mu = (G.T @ X) / w[:, None]
        var = np.maximum((G.T @ (X ** 2)) / w[:, None] - mu ** 2, 0.05)
        if ll - last < 1e-4: break
        last = ll
    return forward(log_emit(X, mu, var), pi, A)[1], pi, A, mu, var

def best_fit(X, k, starts=4):
    return max((fit(X, k, s) for s in range(starts)), key=lambda m: m[0])

def walk_forward(dates, X, k=2, min_train=MIN_TRAIN, starts=4):
    """date -> filtered probability of the highest-volatility state (column 0 = log volatility). Each calendar month is
    scored by a model fit only on observations before that month."""
    out = {}; X = np.asarray(X, float); first = {}
    for i, d in enumerate(dates): first.setdefault(d[:7], i)
    months = sorted(first)
    for j, m in enumerate(months):
        a = first[m]; b = first[months[j + 1]] if j + 1 < len(months) else len(dates)
        if a < min_train: continue
        mean, sd = X[:a].mean(axis=0), X[:a].std(axis=0) + 1e-12
        Z = (X[:b] - mean) / sd
        _, pi, A, mu, var = best_fit(Z[:a], k, starts)
        P, _ = forward(log_emit(Z, mu, var), pi, A); s = int(np.argmax(mu[:, 0]))
        for i in range(a, b): out[dates[i]] = float(P[i, s])
    return out

def features(bars, warm=63):
    """(dates, rows): log rv21, log rv21/rv63, SPY drawdown from its trailing (up to 252d) high, defensive minus cyclical 63d return."""
    C = {s: {b["t"][:10]: b["c"] for b in bars[s]} for s in ("SPY",) + DEF_ETF + CYC_ETF}
    cal = sorted(set.intersection(*(set(v) for v in C.values())))
    cal = [d for d in cal if d >= "2020-07"]   # SPY has one stray 2018 bar in the cache
    spy = [C["SPY"][d] for d in cal]; r = [0.0] + [math.log(spy[i] / spy[i - 1]) for i in range(1, len(spy))]
    dates, rows = [], []
    for i in range(warm + 1, len(cal)):
        s21, s63 = statistics.pstdev(r[i - 20:i + 1]), statistics.pstdev(r[i - 62:i + 1])
        mom = lambda grp: statistics.mean(C[s][cal[i]] / C[s][cal[i - 63]] - 1 for s in grp)
        dates.append(cal[i])
        rows.append((math.log(s21), math.log(s21 / s63), spy[i] / max(spy[max(0, i - 251):i + 1]) - 1, mom(DEF_ETF) - mom(CYC_ETF)))
    return dates, rows

def expanding_high_vol(dates, rows, min_train=MIN_TRAIN):
    """cheap twin of the HMM: 1.0 when log rv21 is above the median of all earlier days, else 0.0."""
    v = [x[0] for x in rows]
    return {dates[i]: float(v[i] > statistics.median(v[:i])) for i in range(min_train, len(v))}

def spy_timing(bars, P, end="2025-12-31"):
    """SPY long only in calm (P<=0.5, applied to the NEXT day's return) against a constant-exposure twin."""
    c = {b["t"][:10]: b["c"] for b in bars["SPY"]}; d = [x for x in sorted(P) if x <= end]
    r = [c[d[i + 1]] / c[d[i]] - 1 for i in range(len(d) - 1)]; w = [float(P[x] <= 0.5) for x in d[:-1]]
    share = statistics.mean(w)
    def stats(rr):
        eq = pk = 1.0; dd = 0.0
        for x in rr: eq *= 1 + x; pk = max(pk, eq); dd = max(dd, 1 - eq / pk)
        return dict(ret=round((eq - 1) * 100, 1), dd=round(dd * 100, 1), sharpe=round(statistics.mean(rr) / statistics.pstdev(rr) * math.sqrt(252), 2))
    return dict(calm_share=round(share, 2), timed=stats([a * b for a, b in zip(w, r)]), static=stats([share * x for x in r]), hold=stats(r))

def main():
    import lab, sweep, challenger
    import portfolio_test as PT
    import lab_filteraudit as FA
    from lab_breadth import breadth_series
    from lab_sector import feats
    from lab_52wh import row
    from lab_dipthermo import clip_tilt
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2; kw = challenger.DEF_PORT; bars = lab.load_bars()
    raw = FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS))
    flat = FA.build(AS, raw)
    ALL = [dict(t, _flat=f["pnl_pct"]) for t, f in zip(challenger.stack3cap(flat), flat)]
    dates, rows = features(bars)
    P = {k: walk_forward(dates, rows, k) for k in (2, 3, 4)}
    stress = lambda p, d: None if d[:10] not in p else p[d[:10]] > 0.5
    year = sys.argv[1:] == ["2026"]
    T = [t for t in ALL if (t["t"][:4] == "2026") == year]
    skip = lambda p, X: [t for t in X if not stress(p, t["t"])]
    if year:
        row("2026 champion", T, kw, "2026-01-01"); row("2026 primary: skip HMM2 stress", skip(P[2], T), kw, "2026-01-01")
        return
    cut = "2025-01-01"
    def show(name, X):
        row(name, X, kw, cut)
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            if FA.span(X, a, b): row("   " + lbl, FA.span(X, a, b), kw, cut)
    d25 = [d for d in sorted(P[2]) if d <= "2025-12-31"]
    print("first scored day", d25[0], "| share of days in stress by year (k=2,3,4):")
    for y in sorted({d[:4] for d in d25}):
        v = [d for d in d25 if d[:4] == y]
        print("  ", y, [round(statistics.mean(P[k][d] > 0.5 for d in v), 2) for k in (2, 3, 4)], "days", len(v))
    show("champion", T)
    for k in (2, 3, 4):
        show(f"skip stress k={k}" + (" PRIMARY" if k == 2 else ""), skip(P[k], T))
        v = [t for t in T if stress(P[k], t["t"])]
        if v: row(f"   control: ONLY stress k={k}", v, kw, cut)
        print("   signals in stress:", len(v), "calm:", sum(stress(P[k], t["t"]) is False for t in T), "no model:", sum(stress(P[k], t["t"]) is None for t in T))
    for nm, calm_up in (("tilt: bigger when calm", True), ("tilt: bigger in stress", False)):
        show(nm, [dict(t, pnl_pct=clip_tilt(t["pnl_pct"], t["_flat"], None if stress(P[2], t["t"]) is None else stress(P[2], t["t"]) != calm_up)) for t in T])
    hv = expanding_high_vol(dates, rows)
    show("twin: skip rv21 above its expanding median", skip(hv, T))
    for nm, on in (("gate: HMM2 calm INSTEAD of SPY>200d", lambda s, st: s["gate"] if st is None else not st),
                   ("gate: SPY>200d OR HMM2 calm", lambda s, st: s["gate"] or st is False)):
        f2 = FA.build(AS, [dict(s, gate=on(s, stress(P[2], s["d"]))) for s in raw])
        show(nm, [t for t in challenger.stack3cap(f2) if t["t"][:4] != "2026"])
    keep = skip(P[2], T)
    print("\nplacebo primary (random whole days removed, same size):", FA.placebo(keep, T, True))
    for k in (2, 3, 4): print("SPY timing k=%d:" % k, spy_timing(bars, P[k]))

if __name__ == "__main__":
    main()
