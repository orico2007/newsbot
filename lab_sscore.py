"""Lab run 138 (2026-12-04): Avellaneda & Lee (2008/2010) ETF-residual "s-score" statistical arbitrage (web idea).
https://math.nyu.edu/~avellane/AvellanedaLeeStatArb071008.pdf
Per stock: 60-day OLS of daily returns on its sector ETF, cumulative residual X, AR(1) fit (X' = a + bX), keep
0 < b < 0.9672 (reversion faster than 30 days), s = -(m - mean m of the day)/sigma_eq with m = a/(1-b).
PRIMARY (fixed before the first run): paper's rules - long stock / short beta x ETF at s < -1.25, close at s > -0.50;
short stock / long ETF at s > +1.25, close at s < +0.75; trade at the close; 0.05% slip per side on each leg; 30
trading-day safety cap (ours, not in the paper). 10% x 12, 4/day, entries 2021-2025, 2026 sealed. Borrow fees,
dividends ignored. Backtest only."""
import statistics
from collections import defaultdict
import numpy as np
import lab, sweep, challenger, research, market
import portfolio_test as PT

START, END, WIN, CAP = "2021-01-01", "2026-01-01", 60, 30
BMAX = 0.9672   # paper: kappa > 252/30, i.e. characteristic reversion time under 30 trading days
YEARS = ("2021", "2022", "2023", "2024", "2025")

def fit(r, x):
    """r, x: 60 stock / ETF daily returns -> (beta, b, m, sigma_eq) or None."""
    xm = x - x.mean()
    v = float(xm @ xm)
    if v <= 0: return None
    beta = float(xm @ (r - r.mean())) / v
    eps = (r - r.mean()) - beta * xm
    X = np.cumsum(eps)
    p, q = X[:-1] - X[:-1].mean(), X[1:] - X[1:].mean()
    d = float(p @ p)
    if d <= 0: return None
    b = float(p @ q) / d
    if not 0 < b < 0.9999: return None
    a = X[1:].mean() - b * X[:-1].mean()
    z = X[1:] - a - b * X[:-1]
    seq = float(np.sqrt(z.var() / (1 - b * b)))
    if seq <= 0: return None
    return beta, b, float(a / (1 - b)), seq

def scores(raw, vol_time=False, win=WIN, bmax=BMAX):
    """{sym: {date: (s, beta, kappa_ok)}} using only data up to and including that date."""
    etfs = {e: {x["t"][:10]: x["c"] for x in raw[e]} for e in market.SECTORS if e in raw}
    per_day = defaultdict(list)
    for sym, etf in market.SECTOR_OF.items():
        if sym not in raw or etf not in etfs: continue
        E = etfs[etf]
        rows = [x for x in raw[sym] if x["t"][:10] in E]
        t = [x["t"][:10] for x in rows]
        c = np.array([x["c"] for x in rows]); e = np.array([E[d] for d in t]); v = np.array([x["v"] for x in rows], float)
        r = np.r_[0.0, c[1:] / c[:-1] - 1]; x = np.r_[0.0, e[1:] / e[:-1] - 1]
        if vol_time:   # paper's "trading time": r * trailing mean volume / that day's volume
            cs = np.r_[0.0, np.cumsum(v)]
            av = np.array([(cs[i + 1] - cs[max(0, i - 9)]) / (i + 1 - max(0, i - 9)) for i in range(len(v))])
            r = r * np.clip(av / np.maximum(v, 1), 0.2, 5)
        for i in range(win, len(t)):
            if t[i] < "2020-10-01": continue
            f = fit(r[i - win + 1:i + 1], x[i - win + 1:i + 1])
            if f: per_day[t[i]].append((sym, f))
    out = defaultdict(dict)
    for d, L in per_day.items():
        ok = [f[2] for _, f in L if f[1] < bmax]
        mbar = sum(ok) / len(ok) if ok else 0.0
        for sym, (beta, b, m, seq) in L:
            out[sym][d] = (-(m - mbar) / seq, beta, b < bmax)
    return out

def trades(raw, S, side="long", hedge=True, entry=1.25, exit_long=0.5, exit_short=0.75, cap=CAP, slip=sweep.SLIP,
           trend=False, start=START, end=END):
    """one open trade per stock and side. pnl_pct is % of the stock leg's notional; ETF leg is beta x that."""
    out = []; sg = 1 if side == "long" else -1
    for sym, sc in S.items():
        etf = market.SECTOR_OF[sym]
        E = {x["t"][:10]: x["c"] for x in raw[etf]}
        rows = [x for x in raw[sym] if x["t"][:10] in E]
        t = [x["t"][:10] for x in rows]; c = [x["c"] for x in rows]
        i, n = 0, len(t)
        while i < n - 1:
            d = t[i]; v = sc.get(d)
            if not (v and start <= d < end and v[2] and sg * v[0] < -entry): i += 1; continue
            if trend and not (i >= 199 and c[i] > sum(c[i - 199:i + 1]) / 200): i += 1; continue
            beta = v[1] if hedge else 0.0
            j = i
            while j < n - 1 and j - i < cap:
                j += 1
                w = sc.get(t[j])
                if w and (w[0] > -exit_long if side == "long" else w[0] < exit_short): break
            else:
                if j - i < cap: break   # data ended with the trade open: drop it
            k = slip / 100
            path = {t[m]: sg * ((c[m] / c[i] - 1) - beta * (E[t[m]] / E[d] - 1)) * 100 for m in range(i, j + 1)}
            cost = (2 * k + abs(beta) * 2 * k) * 100
            pnl = path[t[j]] - cost
            out.append(dict(sym=sym, t=d, t_exit=t[j], held=j - i, pnl_pct=pnl, R=pnl, score=-sg * v[0], side=side,
                            beta=beta, path=path, cost=cost))
            i = j + 1 if j > i else i + 1
    return out

def placebo(raw, T, draws=500, seed=7):
    """unhedged long trades vs a random mapped stock bought on the same day and sold on the same day."""
    import random
    rng = random.Random(seed)
    C = {s: {x["t"][:10]: x["c"] for x in raw[s]} for s in market.SECTOR_OF if s in raw}
    pools = [[(C[s][t["t_exit"]] / C[s][t["t"]] - 1) * 100 - t["cost"] for s in C if t["t"] in C[s] and t["t_exit"] in C[s]] for t in T]
    real = statistics.mean(t["pnl_pct"] for t in T)
    null = [statistics.mean(rng.choice(p) for p in pools) for _ in range(draws)]
    return real, statistics.median(null), 100 * sum(x < real for x in null) / draws

def pf(T): return research.stat(T)["pf_pct"] if T else None

def take(T): return lab.portfolio(T, **challenger.DEF_PORT)

def row(name, T):
    P = take(T); tt = P["trades"]
    a = [t for t in tt if t["t"][:4] <= "2023"]; b = [t for t in tt if t["t"][:4] >= "2024"]
    yrs = " ".join(f"{pf([t for t in tt if t['t'][:4] == y])}" for y in YEARS)
    held = round(statistics.mean(t["held"] for t in tt), 1) if tt and "held" in tt[0] else "-"
    print(f"{name:44} n={P['n']:5} win={P['win']:5} pf={P['pf_pct']:5} avg={P['avg_pct']:6} ret={P['ret_pct']:6} dd={P['mdd']:4} held={held} | "
          f"{pf(a)} / {pf(b)} | L12 {pf([t for t in tt if t['t'][:4] == '2025'])} | {yrs}", flush=True)
    return P

def mtm(tt, cal, size=0.10):
    """daily mark-to-market (non-compounding): account % P&L per day from the taken trades' paths."""
    day = defaultdict(float)
    for t in tt:
        prev = 0.0
        ds = sorted(t["path"])
        for d in ds:
            v = t["path"][d]
            if d == ds[-1]: v -= t["cost"]
            day[d] += size * (v - prev); prev = t["path"][d]
    return [day.get(d, 0.0) for d in cal]

def maxdd(x):
    s = peak = dd = 0.0
    for v in x:
        s += v; peak = max(peak, s); dd = max(dd, peak - s)
    return round(dd, 1)

def monthly(tt):
    m = defaultdict(float)
    for t in tt: m[t["t_exit"][:7]] += 0.10 * t["pnl_pct"]
    return m

if __name__ == "__main__":
    raw = lab.load_bars()
    S = scores(raw)
    L = trades(raw, S, "long"); Sh = trades(raw, S, "short")
    print("== sleeves (PF 21-23 / 24-25 | 2025 | by year)")
    P1 = row("PRIMARY long+short, ETF hedged", L + Sh)
    row("long side hedged", L)
    row("short side hedged", Sh)
    U = trades(raw, S, "long", hedge=False)
    row("long stock only, no hedge", U)
    row("long stock only, no hedge, >SMA200", trades(raw, S, "long", hedge=False, trend=True))
    row("long+short hedged, zero slippage", trades(raw, S, "long", slip=0) + trades(raw, S, "short", slip=0))
    row("long+short hedged, entry 2.0", trades(raw, S, "long", entry=2.0) + trades(raw, S, "short", entry=2.0))
    row("long hedged, entry 2.0", trades(raw, S, "long", entry=2.0))
    row("long+short hedged, cap 10 days", trades(raw, S, "long", cap=10) + trades(raw, S, "short", cap=10))
    V = scores(raw, vol_time=True)
    row("long+short hedged, volume time", trades(raw, V, "long") + trades(raw, V, "short"))
    W = scores(raw, win=120)
    row("long+short hedged, window 120", trades(raw, W, "long") + trades(raw, W, "short"))
    print("== all signals, no portfolio (avg % per trade after costs)")
    for nm, T in (("long hedged", L), ("short hedged", Sh), ("long unhedged", U)):
        print(f"  {nm}: n={len(T)} avg={statistics.mean(t['pnl_pct'] for t in T):.3f} pf={pf(T)} by year " +
              " ".join(f"{statistics.mean(t['pnl_pct'] for t in T if t['t'][:4] == y):.2f}" for y in YEARS))
    for lbl, a, b in (("all", "2021", "2025"), ("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
        real, med, pct = placebo(raw, [t for t in U if a <= t["t"][:4] <= b])
        print(f"placebo unhedged long {lbl}: avg {real:.3f} vs random stock, same dates {med:.3f}; beats {pct:.0f}%")
    cal = [x["t"][:10] for x in raw["SPY"] if START <= x["t"][:10] <= "2026-03-01"]
    spy = {x["t"][:10]: x["c"] for x in raw["SPY"]}
    full = [x["t"][:10] for x in raw["SPY"]]
    sr = [(spy[d] / spy[full[full.index(d) - 1]] - 1) * 100 for d in cal]
    d1 = mtm(P1["trades"], cal)
    print(f"primary daily MTM: sum {sum(d1):.1f}% dd {maxdd(d1)} corr with SPY daily {statistics.correlation(d1, sr):.2f}")

    print("== champion (live-like, tilted; PF size-weighted)")
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    champ = [t for t in challenger.live_like(AS, ctx) if START <= t["t"][:10] < END]
    C = row("champion", champ)
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if START <= t["t"][:10] < END]
    row("champion flat", flat)
    def sv(t):
        v = S.get(t["sym"], {}).get(t["t"][:10]); return v
    have = [t for t in flat if sv(t)]
    row("champion flat, signals with s-score", have)
    for thr in (-1.25, -0.5):
        row(f"  keep s < {thr}", [t for t in have if sv(t)[0] < thr])
        row(f"  complement s >= {thr}", [t for t in have if sv(t)[0] >= thr])
    row("champion flat, rank by lowest s", [dict(t, score=-sv(t)[0] if sv(t) else 0) for t in flat])
    comb = [dict(t, score=t["score"] + 1000) for t in champ]
    for nm, T in (("champion + primary", L + Sh), ("champion + long hedged", L)):
        row(nm, comb + T)
    cm = monthly(C["trades"])
    ms = [f"{y}-{m:02}" for y in range(2021, 2026) for m in range(1, 13)]
    for nm, T in (("primary", L + Sh), ("long hedged", L), ("long unhedged", U)):
        a = monthly(take(T)["trades"])
        print(f"monthly corr champion vs {nm}: {statistics.correlation([cm.get(m, 0) for m in ms], [a.get(m, 0) for m in ms]):.2f}")
