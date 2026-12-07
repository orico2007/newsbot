"""Lab run 162 (2026-12-07): PCA-eigenportfolio residual reversion (Avellaneda & Lee 2010 PCA variant), long-only sleeve
and as champion ranker/conditioner. Per day t: standardise 252d returns of the universe, top-K PCs (K=10) as factors,
regress each stock's last 60d returns on the factor returns (loadings from PCA, OLS), residual 3-day sum / (resid daily
sd * sqrt3) = z. PRIMARY (fixed before run): long when z < -2.0, stock > SMA200, exit at close after 5 sessions
(fixed hold) or close > prior day high, entry at signal close, slip 0.05%/side, entries 2021-2025, 2026 sealed."""
import statistics, sys
import numpy as np
import lab, sweep, challenger, research
import lab_sscore as SS
import portfolio_test as PT

START, END = "2021-01-01", "2026-01-01"; K = 10; YEARS = SS.YEARS

def zscores(raw, K=K, L=252, W=60, h=3, start="2020-12-01"):
    syms = [s for s in raw if s not in ("SPY",) and len(raw[s]) > 1000 and s in SS.market.SECTOR_OF]
    dates = [x["t"][:10] for x in raw["SPY"]]
    idx = {d: i for i, d in enumerate(dates)}
    R = np.full((len(dates), len(syms)), np.nan)
    for j, s in enumerate(syms):
        c = {x["t"][:10]: x["c"] for x in raw[s]}
        prev = None
        for i, d in enumerate(dates):
            v = c.get(d)
            if v is not None and prev is not None: R[i, j] = v / prev - 1
            if v is not None: prev = v
    out = {}
    for i in range(L, len(dates)):
        if dates[i] < start or dates[i] >= "2026-12-03": continue
        win = R[i - L + 1:i + 1]
        ok = ~np.isnan(win).any(0)
        if ok.sum() < 40: continue
        X = win[:, ok]; mu = X.mean(0); sd = X.std(0); sd[sd == 0] = 1
        Z = (X - mu) / sd
        u, s_, vt = np.linalg.svd(Z, full_matrices=False)
        F = u[:, :K] * s_[:K]            # factor returns (L x K)
        Fw = F[-W:]; Fw = np.c_[np.ones(W), Fw]
        Y = X[-W:]
        beta, *_ = np.linalg.lstsq(Fw, Y, rcond=None)
        res = Y - Fw @ beta
        rs = res.std(0, ddof=K + 1); rs[rs == 0] = np.nan
        z = res[-h:].sum(0) / (rs * np.sqrt(h))
        for jj, j in enumerate(np.where(ok)[0]): out.setdefault(syms[j], {})[dates[i]] = float(z[jj])
    return out

def trades(raw, Zs, thr=-2.0, hold=5, trend=True, exit_ph=True, start=START, end=END, slip=sweep.SLIP):
    out = []
    for sym, zz in Zs.items():
        rows = raw[sym]; t = [x["t"][:10] for x in rows]; c = [x["c"] for x in rows]; hi = [x["h"] for x in rows]
        i, n = 200, len(t)
        while i < n - 1:
            d = t[i]; z = zz.get(d)
            if z is None or not (start <= d < end and z < thr): i += 1; continue
            if trend and not c[i] > sum(c[i - 199:i + 1]) / 200: i += 1; continue
            j = i
            while j < n - 1 and j - i < hold:
                j += 1
                if exit_ph and c[j] > hi[j - 1]: break
            k = slip / 100
            pnl = ((c[j] * (1 - k)) / (c[i] * (1 + k)) - 1) * 100
            out.append(dict(sym=sym, t=d, t_exit=t[j], held=j - i, pnl_pct=pnl, R=pnl, score=-z))
            i = j + 1
    return out

if __name__ == "__main__":
    raw = lab.load_bars()
    Zs = zscores(raw)
    print("scored syms", len(Zs), flush=True)
    V = 0
    def r(nm, T):
        global V; V += 1
        return SS.row(nm, T)
    P = r("PRIMARY z<-2, >SMA200, hold5/prior-high", trades(raw, Zs))
    r("z<-2.5", trades(raw, Zs, thr=-2.5))
    r("z<-1.5", trades(raw, Zs, thr=-1.5))
    r("no trend filter", trades(raw, Zs, trend=False))
    r("hold 3", trades(raw, Zs, hold=3))
    r("hold 10 no prior-high", trades(raw, Zs, hold=10, exit_ph=False))
    T0 = trades(raw, Zs)
    print("avg % per signal (all, no portfolio):", round(statistics.mean(t["pnl_pct"] for t in T0), 3), "n", len(T0))
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    champ = [t for t in challenger.live_like(AS, ctx) if START <= t["t"][:10] < END]
    C = r("champion (tilted)", champ)
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if START <= t["t"][:10] < END]
    r("champion flat", flat)
    have = [t for t in flat if t["t"][:10] in Zs.get(t["sym"], {})]
    zf = lambda t: Zs[t["sym"]][t["t"][:10]]
    r("champion flat, signals with z", have)
    r("  keep z<-1", [t for t in have if zf(t) < -1]); r("  complement z>=-1", [t for t in have if zf(t) >= -1])
    r("  rank by lowest z", [dict(t, score=-zf(t)) for t in have])
    comb = [dict(t, score=t["score"] + 1000) for t in champ]
    r("champion + PCA sleeve", comb + T0)
    cm = SS.monthly(C["trades"]); ms = [f"{y}-{m:02}" for y in range(2021, 2026) for m in range(1, 13)]
    a = SS.monthly(SS.take(T0)["trades"])
    print("monthly corr champion vs sleeve:", round(statistics.correlation([cm.get(m, 0) for m in ms], [a.get(m, 0) for m in ms]), 2))
    print("variants this run:", V)
