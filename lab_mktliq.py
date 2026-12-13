"""Lab run 211: MARKET-WIDE LIQUIDITY STATE as a conditioner of the champion (web idea). Backtest only.
Nagel (2012, "Evaporating Liquidity"): the return to short-term reversal is pay for supplying liquidity, so it is higher when
liquidity is scarce. Earlier runs used liquidity per STOCK (runs 36, 72, 161) and market VOLATILITY, never aggregate illiquidity.
Daily measures over the stock universe: I = median Amihud |return| / dollar volume; S = median 20d Abdi-Ranaldo (2017)
close-high-low spread. Each is divided by its own trailing 250-session median (volume from one feed drifts over time).
Rules fixed before the first run: thin = ratio >= 1 for I (5d mean), I (20d mean), S; for each, (a) skip signals when not thin,
(b) size 1.25x thin / 0.75x not thin, clipped to the live 0.5-1.5x. 6 variants. 2021-23 picks, 2024-25 confirms, 2026 unused."""
import math, random, statistics
import lab, sweep, challenger
from lab_52wh import row
from lab_dipthermo import clip_tilt

LOOK, MIN_HIST, MIN_NAMES = 250, 120, 50

def chl_spread(h, l, c, i, n=20):
    """Abdi-Ranaldo spread from the n day pairs ending at session i (uses nothing after i)."""
    if i < n or min(min(h[i - n:i + 1]), min(l[i - n:i + 1]), min(c[i - n:i + 1])) <= 0: return None
    eta = [(math.log(h[k]) + math.log(l[k])) / 2 for k in range(i - n, i + 1)]
    lc = [math.log(c[k]) for k in range(i - n, i + 1)]
    return math.sqrt(max(0.0, 4 * sum((lc[k] - eta[k]) * (lc[k] - eta[k + 1]) for k in range(n)) / n))

def amihud(c, v, i):
    if i < 1 or not v[i] or c[i] <= 0 or c[i - 1] <= 0: return None
    return abs(c[i] / c[i - 1] - 1) / (c[i] * v[i])

def relative(series, days, smooth=1):
    """day -> (mean of the last `smooth` values) / (median of the last LOOK daily values, this day included)."""
    out, x = {}, [series[d] for d in days]
    for k in range(len(x)):
        past = x[max(0, k - LOOK + 1):k + 1]
        if len(past) < MIN_HIST: continue
        med = statistics.median(past)
        if med > 0: out[days[k]] = sum(x[k - smooth + 1:k + 1]) / smooth / med
    return out

def states(bars, syms):
    I, S = {}, {}
    for s in syms:
        B = bars[s]; d = [b["t"][:10] for b in B]
        h, l, c, v = ([b[k] for b in B] for k in "hlcv")
        for i in range(20, len(B)):
            a = amihud(c, v, i)
            if a is not None: I.setdefault(d[i], []).append(a)
            x = chl_spread(h, l, c, i)
            if x is not None: S.setdefault(d[i], []).append(x)
    days = sorted(d for d in I if len(I[d]) >= MIN_NAMES)
    I = {d: statistics.median(I[d]) for d in days}; S = {d: statistics.mean(S[d]) for d in days}
    return {"I5": relative(I, days, 5), "I20": relative(I, days, 20), "S20": relative(S, days)}

def main():
    bars = lab.load_bars(); AS, ctx = sweep.load_all(); ST = states(bars, list(AS))
    spy = bars["SPY"]; sd = [b["t"][:10] for b in spy]; sc = [b["c"] for b in spy]
    rv = {sd[i]: statistics.pstdev([sc[k] / sc[k - 1] - 1 for k in range(i - 19, i + 1)]) for i in range(20, len(sc))}
    V = relative(rv, sorted(rv))
    T0 = challenger.live_like(AS, ctx); flat = challenger.live_like(AS, ctx, tilt=False)
    T = [dict(t, _flat=f["pnl_pct"], _v=V.get(t["t"][:10]), **{k: ST[k].get(t["t"][:10]) for k in ST})
         for t, f in zip(T0, flat) if t["t"][:4] <= "2025"]
    kw, cut = challenger.DEF_PORT, "2025-01-01"
    early = lambda t: t["t"][:4] <= "2023"; late = lambda t: t["t"][:4] >= "2024"
    print("signals to 2025:", len(T), "without a reading:", {k: sum(t[k] is None for t in T) for k in ST})
    row("CHAMPION", T, kw, cut); row("early ref", [t for t in T if early(t)], kw, cut); row("late ref", [t for t in T if late(t)], kw, cut)
    days = sorted(set(ST["I5"]) & set(V))
    days = [d for d in days if d <= "2025-12-31"]
    for k in ST:
        print(k, "share of days thin", round(statistics.mean(ST[k][d] >= 1 for d in days), 2), "| share of signals thin",
              round(statistics.mean(t[k] >= 1 for t in T if t[k] is not None), 2), "| corr with SPY 20d vol state",
              round(statistics.correlation([ST[k][d] for d in days], [V[d] for d in days]), 2))
    E, RULES = {}, {}
    for k in ST:
        thin = lambda t, k=k: None if t[k] is None else t[k] >= 1
        for nm, keep in (("thin", True), ("not thin", False)):
            for per, f in (("early", early), ("late", late), ("all", lambda t: True)):
                row(f"  bucket {k} {nm} {per}", [t for t in T if thin(t) is keep and f(t)], kw, cut)
        RULES[f"{k} skip not-thin"] = [t for t in T if thin(t) is not False]
        RULES[f"{k} tilt"] = [dict(t, pnl_pct=clip_tilt(t["pnl_pct"], t["_flat"], thin(t))) for t in T]
    for nm, R in RULES.items():
        E[nm] = row("early " + nm, [t for t in R if early(t)], kw, cut)["pf_pct"]
        row("late  " + nm, [t for t in R if late(t)], kw, cut); row("full  " + nm, R, kw, cut)
    print("EARLY PICK:", max(E, key=E.get), "| variants tried:", len(RULES))
    print("--- thin vs not, inside calm / stormy SPY volatility (mean flat pnl %, n)")
    for k in ST:
        for vn, vf in (("calm", lambda t: t["_v"] < 1), ("stormy", lambda t: t["_v"] >= 1)):
            for nm, keep in (("thin", True), ("not", False)):
                g = [t["_flat"] for t in T if t[k] is not None and t["_v"] is not None and vf(t) and (t[k] >= 1) is keep]
                print(f"  {k} {vn:6} {nm:4} n={len(g):3} mean={statistics.mean(g) if g else 0:.2f}")
    print("--- placebo: the same state series shifted in time, mean flat pnl (thin - not thin), 1000 draws")
    rng = random.Random(211); at = {d: i for i, d in enumerate(days)}
    def gap(vals):
        a = [t["_flat"] for t, x in zip(T, vals) if x is not None and x >= 1]; b = [t["_flat"] for t, x in zip(T, vals) if x is not None and x < 1]
        return statistics.mean(a) - statistics.mean(b) if a and b else 0
    for k in ST:
        series = [ST[k][d] for d in days]; real = gap([t[k] for t in T]); null = []
        for _ in range(1000):
            off = rng.randrange(60, len(days) - 60)
            null.append(gap([series[(at[t["t"][:10]] + off) % len(days)] if t["t"][:10] in at else None for t in T]))
        print(f"  {k} real gap {real:.2f} | share of shifted >= real {sum(n >= real for n in null) / 1000:.2f}")

if __name__ == "__main__":
    main()
