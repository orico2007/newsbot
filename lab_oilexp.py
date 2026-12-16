"""Lab run 235 (2026-12-16): WTI CRUDE FUTURES EXPIRY days: SPY / energy sleeve and conditioner of champion dips (web idea; grep
for crude / futures expiration found nothing). Backtest only.
Source: https://quantpedia.com/crude-oil-futures-expiration/ (short USO and SPY on expiry day D and D+1; marketed, gross of costs;
its SPY sample starts 1998). Expiry D = 3 sessions before the last session on or before the 25th (CME rule; sessions stand in for
business days).
Rules fixed before the first run, 2026 sealed for every choice:
  sleeve : short from the close of D-1 to the close of D+1, 0.05% per side: SPY, XLE, equal-weight energy stocks. Control: the same
           two-session window moved by every offset -10..+10; report where D ranks. S&P 500 index 1990-2018 (skfolio wheel) with
           1990-97 unseen by the paper.
  champion: entries at the close of D-1 or D hold through D..D+1. Three rules: skip them; size 1.25x other / 0.75x them (clipped
           with the live tilt); skip only the energy-sector ones.
Usage: python3 lab_oilexp.py [DATA_DIR]   (DATA_DIR holds sp500_index.csv.gz, see lab_oos.py)"""
import datetime, gzip, csv, statistics, sys

ENERGY = ("XOM", "CVX", "COP", "EOG", "SLB", "OXY", "MPC", "PSX")
COST = 0.05

def expiries(dates):
    """indices of the expiry session D, one per month whose 25th has been passed in `dates`."""
    out = []
    for i in range(len(dates) - 1):
        d, n = dates[i], dates[i + 1]
        ym = d[:7]; t = ym + "-25"
        if d <= t and (n > t or n[:7] != ym) and i >= 3: out.append(i - 3)
    return out

def short_trades(dates, c, E, off=0):
    """[(entry date, % pnl)] shorting close[D-1+off] -> close[D+1+off]."""
    out = []
    for e in E:
        a, b = e - 1 + off, e + 1 + off
        if a >= 0 and b < len(c): out.append((dates[a], (1 - c[b] / c[a]) * 100 - 2 * COST))
    return out

def line(x):
    if not x: return "n=0"
    w = sum(v for v in x if v > 0); l = -sum(v for v in x if v < 0)
    return f"n={len(x):4} win={100 * sum(v > 0 for v in x) / len(x):4.1f} PF={w / l if l else 99:5.2f} avg={statistics.fmean(x):+.3f}% sum={sum(x):+7.1f}%"

def report(name, dates, c, periods, years=False):
    E = expiries(dates)
    for lo, hi in periods:
        f = lambda T: [p for d, p in T if lo <= d[:4] <= hi]
        real = f(short_trades(dates, c, E))
        others = [statistics.fmean(f(short_trades(dates, c, E, o))) for o in range(-10, 11) if o]
        rank = 1 + sum(m > statistics.fmean(real) for m in others)
        print(f"  {name:14} short D..D+1 {lo}-{hi}: {line(real)} | rank {rank}/21 among offsets")
    if years:
        T = short_trades(dates, c, E)
        ys = sorted({d[:4] for d, _ in T})
        print("      avg % by year:", {y: round(statistics.fmean(p for d, p in T if d[:4] == y), 2) for y in ys})

if __name__ == "__main__":
    import lab, sweep, challenger, research
    import portfolio_test as PT
    from lab_52wh import row
    from lab_retrace import tilt
    bars = lab.load_bars(); spy = bars["SPY"]; last = spy[-1]["t"][:10]
    D = [x["t"][:10] for x in spy]
    print("data through", last)
    if len(sys.argv) > 1:
        with gzip.open(sys.argv[1] + "/sp500_index.csv.gz", "rt") as f: R = list(csv.reader(f))[1:]
        report("S&P index", [r[0][:10] for r in R], [float(r[1]) for r in R], [("1990", "1997"), ("1998", "2009"), ("2010", "2018")])
    per = [("2019", "2023"), ("2024", "2025"), ("2026", "2026")]
    report("SPY", D, [x["c"] for x in spy], per, True)
    x = bars["XLE"]; report("XLE", [v["t"][:10] for v in x], [v["c"] for v in x], per, True)
    # equal-weight energy stocks, on the SPY calendar
    M = {s: {v["t"][:10]: v["c"] for v in bars[s]} for s in ENERGY if s in bars}
    idx = [100.0]
    for p, d in zip(D, D[1:]):
        r = [m[d] / m[p] - 1 for m in M.values() if d in m and p in m]
        idx.append(idx[-1] * (1 + (statistics.fmean(r) if r else 0)))
    report("energy stocks", D, idx, per)

    E = expiries(D)
    BAD = {D[i] for e in E for i in (e - 1, e)}
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat(); kw = challenger.DEF_PORT
    F = challenger.live_like(AS, ctx, tilt=False); T = challenger.live_like(AS, ctx)
    print("champion signals", len(T))
    row("CHAMPION (tilted)", T, kw, cut)
    hit = lambda t: t["t"][:10] in BAD
    for nm, U in (("entries D-1/D only", [t for t in T if hit(t)]), ("RULE skip D-1/D entries", [t for t in T if not hit(t)]),
                  ("RULE tilt: 0.75x D-1/D, 1.25x else", tilt(F, T, lambda t: not hit(t))),
                  ("RULE skip energy D-1/D entries", [t for t in T if not (hit(t) and t["sym"] in ENERGY)])):
        row(nm, U, kw, cut)
    for nm, k in (("D-1/D", hit), ("other", lambda t: not hit(t))):
        u = [f["pnl_pct"] for f in F if k(f) and f["t"][:4] <= "2025"]
        print(f"   per signal 2021-25 flat, {nm}: {line(u)}")
    print("energy signals on D-1/D:", sum(1 for t in T if hit(t) and t["sym"] in ENERGY))
    print("variants: 3 sleeves + 3 champion rules = 6 (run235)")
