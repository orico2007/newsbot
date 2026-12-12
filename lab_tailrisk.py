"""Lab run 205: Kelly-Jiang cross-sectional TAIL RISK as a market-state conditioner / size flag of the live champion (web idea;
https://www.nber.org/system/files/working_papers/w19375/w19375.pdf). Hill estimator on the pooled daily returns of all stocks in
the trailing window below their 5th percentile: lambda = mean(ln(r / u)). Higher = fatter left tail. The paper says high tail
risk predicts HIGHER market returns (monthly and longer horizons), so the rule fixed before the first run is: flag on when
lambda is in the upper half of its own trailing 250 days. Backtest only. `python3 lab_tailrisk.py 2026` = one-time sealed look."""
import math, random, statistics, sys
import lab, sweep, challenger, market
import portfolio_test as PT
import lab_filteraudit as FA
from lab_52wh import row
from lab_breadth import breadth_series
from lab_sector import feats

def hill(rets, q=0.05):
    """Hill tail exponent of the lower q tail of pooled returns; None if the threshold is not negative or the tail is too thin."""
    s = sorted(rets); k = int(len(s) * q)
    if k < 20: return None
    u = s[k]
    if u >= 0: return None
    return sum(math.log(r / u) for r in s[:k]) / k

def daily_returns(bars_by_sym, demean=False):
    R = {}
    for bars in bars_by_sym.values():
        for i in range(1, len(bars)):
            R.setdefault(bars[i]["t"][:10], []).append(bars[i]["c"] / bars[i - 1]["c"] - 1)
    if demean:
        for d, v in R.items():
            m = statistics.median(v); R[d] = [x - m for x in v]
    return R

def series(R, window=21, q=0.05):
    """date -> lambda from the `window` sessions ending that day (known at the close)."""
    ds = sorted(d for d in R if len(R[d]) >= 30); out = {}
    for i in range(window - 1, len(ds)):
        v = hill([x for d in ds[i - window + 1:i + 1] for x in R[d]], q)
        if v is not None: out[ds[i]] = v
    return out

def rank(S, look=250, min_n=60):
    """date -> percentile of today's value against strictly earlier days."""
    ds = sorted(S); out = {}
    for i, d in enumerate(ds):
        w = [S[x] for x in ds[max(0, i - look):i]]
        if len(w) >= min_n: out[d] = sum(x < S[d] for x in w) / len(w)
    return out

def stats(T):
    if not T: return "n=0"
    up = sum(t["pnl_pct"] for t in T if t["pnl_pct"] > 0); dn = -sum(t["pnl_pct"] for t in T if t["pnl_pct"] <= 0)
    return (f"n={len(T):4} days={len({t['t'] for t in T}):3} win={100 * sum(t['pnl_pct'] > 0 for t in T) / len(T):4.1f} "
            f"PF={up / dn if dn else float('inf'):5.2f} avg={statistics.mean(t['pnl_pct'] for t in T):+.2f}")

if __name__ == "__main__":
    sealed = sys.argv[1:] == ["2026"]
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2; kw = challenger.DEF_PORT
    bars = {s: b for s, b in lab.load_bars().items() if s in AS and s not in market.SECTORS and s not in ("SPY", "QQQ")}
    print("stocks used for tail risk:", len(bars))
    raw = FA.raw_signals(AS, ctx, breadth_series(AS), feats(AS)); cache = {}
    flat = FA.build(AS, raw, cache); base = FA.build(AS, raw, cache, z=None, vol=None)
    live = challenger.stack3cap(flat); fl = FA.flags_by_day()
    R = daily_returns(bars); Rm = daily_returns(bars, demean=True)
    V = {"PRIMARY w21 q5 raw": rank(series(R)), "w63 q5 raw": rank(series(R, 63)),
         "w21 q10 raw": rank(series(R, 21, .10)), "w21 q5 minus day median": rank(series(Rm))}
    cut = "2026-01-01" if sealed else "2025-01-01"
    keep = (lambda t: t["t"][:4] == "2026") if sealed else (lambda t: "2021" <= t["t"][:4] <= "2025")
    spans = (("2026", "2026", "2026"),) if sealed else (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025"))
    on = lambda P, d: P.get(d, -1) >= .5

    def sized(P):
        """live three-flag tilt plus tail risk as a fourth 1.25x/0.75x flag, same 0.5-1.5 clip."""
        return [dict(t, pnl_pct=t["pnl_pct"] * FA.mult(fl(t["t"]) + (on(P, t["t"]),))) for t in flat]

    if sealed: V = {k: V[k] for k in list(V)[:1]}
    for name, P in V.items():
        print(f"\n===== {name}")
        for lbl, T in (("champion (flat size)", flat), ("base: no zreg, no vol", base)):
            T = [t for t in T if keep(t)]
            for s, a, b in spans:
                x = FA.span(T, a, b)
                print(f"  {lbl:22} {s}  high {stats([t for t in x if on(P, t['t'])])} | low {stats([t for t in x if not on(P, t['t'])])}")
            for y in sorted({t["t"][:4] for t in T}):
                x = FA.span(T, y, y)
                print(f"      {y} high {stats([t for t in x if on(P, t['t'])])} | low {stats([t for t in x if not on(P, t['t'])])}")
        row("champion (live tilt)", [t for t in live if keep(t)], kw, cut)
        row("  + tail-risk 4th flag", [t for t in sized(P) if keep(t)], kw, cut)
        row("  only tail high (flat)", [t for t in flat if keep(t) and on(P, t["t"])], kw, cut)
        row("  only tail low (flat)", [t for t in flat if keep(t) and not on(P, t["t"])], kw, cut)
        for s, a, b in spans:
            row(f"  champion {s}", FA.span([t for t in live if keep(t)], a, b), kw, cut)
            row(f"  +4th flag {s}", FA.span([t for t in sized(P) if keep(t)], a, b), kw, cut)

    P = V["PRIMARY w21 q5 raw"]
    print("\n== placebo (flat champion): tail-high-minus-low avg trade against the day flags shuffled over entry days")
    T = [t for t in flat if keep(t)]; days = sorted({t["t"] for t in T}); vals = [on(P, d) for d in days]
    def diff(m):
        a = [t["pnl_pct"] for t in T if m[t["t"]]]; b = [t["pnl_pct"] for t in T if not m[t["t"]]]
        return (statistics.mean(a) - statistics.mean(b)) if a and b else 0.0
    real = diff(dict(zip(days, vals))); rng = random.Random(7); beat = 0
    for _ in range(2000):
        rng.shuffle(vals); beat += diff(dict(zip(days, vals))) < real
    print(f"  difference {real:+.2f}%, beats {beat / 20:.1f}% of shuffles")
    print("\n== market check: next-5 and next-21 session SPY return (%) by tail state, all days")
    spy = lab.load_bars()["SPY"]; fd = FA.flags_by_day()
    for h in (5, 21):
        for y0, y1 in ((("2026", "2026"),) if sealed else (("2020", "2023"), ("2024", "2025"))):
            g = {True: [], False: []}
            for i in range(len(spy) - h):
                d = spy[i]["t"][:10]
                key = next((k for k in (d, spy[i]["t"]) if k in P), None)
                if key and y0 <= d[:4] <= y1 and (sealed or spy[i + h]["t"][:4] <= "2025"):
                    g[P[key] >= .5].append((spy[i + h]["c"] / spy[i]["c"] - 1) * 100)
            print(f"  h={h:2} {y0}-{y1}: " + "  ".join(f"{'high' if k else 'low'} n={len(v)} mean={statistics.mean(v):+.2f}" for k, v in g.items() if v))
    ds = [t["t"] for t in flat if keep(t)]
    for i, n in enumerate(("dispersion", "SPY IBS", "SPY volume")):
        print(f"  agreement with live {n} flag on entry days: {100 * statistics.mean(on(P, d) == fd(d)[i] for d in ds):.0f}%")
