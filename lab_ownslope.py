"""Lab run 203: does a stock's OWN long-history reversal tendency pick better dips? (web idea). Backtest only.
Source: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7374320 (Bandyopadhyay, "Stock-Specific Reversal": a stock's ten-year
reversal slope predicts its out-of-sample reversal; abstract only, unverified). Lab runs 45/52/158 tried 1-year versions only.
Data: lab_oos.py's 20 large caps 1990-2022 (closes) and, for information, the price cache 2021-25. 2026 sealed.
    python3 -I lab_ownslope.py DATA        (DATA as in lab_oos.py; not committed)
Fixed before the first run. Per stock and month, using only the prior 10 years (at least 5; cache: at least 2), returns net of
the index:  w = slope of next-5-session return on past-5 (PRIMARY, matches the champion's hold)
            m = the same with 21 sessions (the paper's horizon)
            dip = mean 5-session return after the stock's own RSI2<10 closes
"Reverser" half = slope below (dip: above) the median of all stocks that month."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bisect, random, statistics
from collections import defaultdict
import lab, sweep, challenger
import lab_oos as O
from sweep import rsi_wilder

LOOK, MIN_N = 2520, 1260
MEASURES = ("w", "m", "dip")
# added after the first run, to explain `dip`: drift = the same 5-session net return after ALL days, dipx = dip - drift,
# vol = daily volatility over the window. "Good" = above the median.
CONTROLS = ("drift", "dipx", "vol")

def pairs(x, i0, i1, h):
    """non-overlapping (past h-session, next h-session) net returns whose future part ends at or before i1.
    x = relative price (stock / index). Block ends are multiples of h; no return starts before i0."""
    k = -(-(i0 + h) // h) * h
    return [(x[j] / x[j - h] - 1, x[j + h] / x[j] - 1) for j in range(k, i1 - h + 1, h)]

def slope(P):
    if len(P) < 30: return None
    mx = sum(a for a, _ in P) / len(P); my = sum(b for _, b in P) / len(P)
    v = sum((a - mx) ** 2 for a, _ in P)
    return sum((a - mx) * (b - my) for a, b in P) / v if v else None

def dip_response(x, r2, i0, i1, h=5):
    g = [x[j + h] / x[j] - 1 for j in range(i0, i1 - h + 1) if r2[j] is not None and r2[j] < 10]
    return statistics.mean(g) if len(g) >= 20 else None

def table(AS, index, look=LOOK, min_n=MIN_N):
    """{measure: {month: {sym: value}}}; the value for a month uses closes strictly before its first session.
    AS = {sym: {t, c}}, index = {date: close}."""
    out = {k: defaultdict(dict) for k in MEASURES + CONTROLS}
    for sym, A in AS.items():
        t, c = A["t"], A["c"]
        x, last = [], None
        for d, p in zip(t, c):
            last = index.get(d, last)
            x.append(p / last if last else None)
        start = next((i for i, v in enumerate(x) if v is not None), len(x))
        r2 = rsi_wilder(c, 2)
        for i in range(1, len(t)):
            if t[i][:7] == t[i - 1][:7]: continue
            i1 = i - 1; i0 = max(start, i1 - look)
            if i1 - i0 < min_n: continue
            mo = t[i][:7]
            vals = {"w": slope(pairs(x, i0, i1, 5)), "m": slope(pairs(x, i0, i1, 21)), "dip": dip_response(x, r2, i0, i1)}
            vals["drift"] = statistics.mean(x[j + 5] / x[j] - 1 for j in range(i0, i1 - 4))
            vals["dipx"] = None if vals["dip"] is None else vals["dip"] - vals["drift"]
            vals["vol"] = statistics.pstdev(c[j] / c[j - 1] - 1 for j in range(i0 + 1, i1 + 1))
            for k, v in vals.items():
                if v is not None: out[k][mo][sym] = v
    return out

def good(tab, k, mo, sym, names=None):
    """True = reverser half, False = other half, None = unknown. `names` relabels whose history a stock gets (placebo)."""
    row = tab[k].get(mo)
    if not row: return None
    v = row.get(names.get(sym, sym) if names else sym)
    if v is None: return None
    med = statistics.median(row.values())
    return v < med if k in ("w", "m") else v > med

def split(T, tab, k, names=None):
    a, b = [], []
    for t in T:
        g = good(tab, k, t["t"][:7], t["sym"], names)
        if g is not None: (a if g else b).append(t)
    return a, b

def spread(a, b):
    return statistics.mean(t["pnl_pct"] for t in a) - statistics.mean(t["pnl_pct"] for t in b) if a and b else None

def placebo(T, tab, k, syms, draws=1000, seed=7):
    """share of random stock relabellings (each stock gets another stock's history) with a smaller good-minus-other spread."""
    real = spread(*split(T, tab, k)); rng = random.Random(seed); beat = n = 0
    for _ in range(draws):
        p = syms[:]; rng.shuffle(p)
        s = spread(*split(T, tab, k, dict(zip(syms, p))))
        if s is not None: n += 1; beat += s < real
    return real, 100 * beat / n

def persistence(tab, AS, index, k, h):
    """rank correlation, over calendar years, of the January value with the same slope measured inside that year."""
    X, Y = [], []
    for mo, row in sorted(tab[k].items()):
        if not mo.endswith("-01"): continue
        now = {}
        for sym in row:
            A = AS[sym]; i0 = bisect.bisect_left(A["t"], mo); i1 = bisect.bisect_left(A["t"], str(int(mo[:4]) + 1))
            x = [c / index[d] for d, c in zip(A["t"][i0:i1], A["c"][i0:i1]) if d in index]
            s = slope([(x[j] / x[j - h] - 1, x[j + h] / x[j] - 1) for j in range(h, len(x) - h, h)])
            if s is not None: now[sym] = s
        if len(now) < 10: continue
        keys = sorted(now)
        for src, dst in ((row, X), (now, Y)):
            order = sorted(keys, key=lambda s: src[s])
            dst += [order.index(s) / (len(keys) - 1) for s in keys]
    return (statistics.correlation(X, Y), len(X)) if len(X) > 2 else (None, 0)

def report(T, tab, syms, periods, draws=1000, measures=MEASURES + CONTROLS):
    for k in measures:
        a, b = split(T, tab, k)
        if not a or not b: print(f"  {k:4} not enough history"); continue
        real, p = placebo(T, tab, k, syms, draws)
        print(f"  {k:4} reverser {O.line(a)}\n       other    {O.line(b)}\n       spread {real:+.3f}%  beats {p:.0f}% of relabellings")
        for label, lo, hi in periods:
            x, y = O.span(a, lo, hi), O.span(b, lo, hi)
            if x and y: print(f"       {label:8} {O.line(x)}  |  {O.line(y)}")

def long_history(data, k):
    names, dates, rows = O.load_csv(os.path.join(data, "sp500_dataset.csv.gz"))
    _, idates, irows = O.load_csv(os.path.join(data, "sp500_index.csv.gz"))
    index = {d: r[0] for d, r in zip(idates, irows)}
    AS = {s: O.build(dates, [r[j] for r in rows], k) for j, s in enumerate(names)}
    tab = table(AS, index)
    gate = O.gate_map(idates, [r[0] for r in irows])
    raw = [s for s in O.signals(AS, gate, "max2") if "1995" <= s["t"][:4] <= "2019"]
    periods = [("1995-99", "1995", "1999"), ("2000-09", "2000", "2009"), ("2010-19", "2010", "2019")]
    r, n = persistence(tab, AS, index, "w", 5)      # one year holds too few 21-session pairs to measure m this way
    print(f"persistence of the w slope ranking into the next year: rank corr {r:+.2f} (n={n} stock-years)")
    for name, f in (("base: uptrend + SPY>200d", O.VARIANTS[0][1]), ("FULL champion filters", O.FULL)):
        T = [s for s in raw if O.keep(s, f)]
        print(f"\nLONG HISTORY 1995-2019, raw signals, {name}: {O.line(T)}")
        report(T, tab, names, periods)
    base = [s for s in raw if O.keep(s, O.VARIANTS[0][1])]
    robustness(base, [s for s in raw if O.keep(s, O.FULL)], tab, names)
    print("\nportfolio (base filters, 10% x 12, 4/day), sealed out years 2020-22 not included")
    for label, T in [("all", base)] + [(f"{m} reverser half only", split(base, tab, m)[0]) for m in MEASURES]:
        P = O.taken(T)
        print(f"  {label:24} {O.line(P['trades'])} ret={P['ret_pct']}% maxDD={P['mdd']}%")

def robustness(base, full, tab, names):
    """is `dip` one or two stocks, a lucky cut, or volatility?"""
    print("\nROBUSTNESS of dip")
    for label, T in (("base", base), ("full", full)):
        drop = {s: spread(*split([t for t in T if t["sym"] != s], tab, "dip")) for s in names}
        lo = sorted(drop, key=drop.get)
        print(f"  {label}: spread without one stock ranges {drop[lo[0]]:+.3f} (no {lo[0]}) to {drop[lo[-1]]:+.3f} (no {lo[-1]})")
        drop2 = spread(*split([t for t in T if t["sym"] not in lo[:2]], tab, "dip"))
        print(f"  {label}: without the two most helpful stocks ({lo[0]}, {lo[1]}): {drop2:+.3f}")
        share = {s: sum(bool(good(tab, "dip", t["t"][:7], s)) for t in T if t["sym"] == s) / max(1, sum(t["sym"] == s for t in T)) for s in names}
        print(f"  {label}: mostly-good stocks {sorted(s for s in names if share[s] > .5)}")
        for c in ("vol", "drift"):          # spread of dip inside each half of the control
            for hv, T2 in zip(("high", "low"), split(T, tab, c)):
                x, y = split(T2, tab, "dip")
                if x and y: print(f"  {label}: within {hv}-{c}: good {O.line(x)} | other {O.line(y)} | spread {spread(x, y):+.3f}")

def cache_dip_by_name(T, tab):
    a, b = split(T, tab, "dip")
    P = O.taken(a)
    print(f"  portfolio, dip-good half only: {O.line(P['trades'])} ret={P['ret_pct']}% maxDD={P['mdd']}%")
    Q = O.taken(T)
    print(f"  portfolio, all:                {O.line(Q['trades'])} ret={Q['ret_pct']}% maxDD={Q['mdd']}%")

def cache():
    import lab_breadth, lab_sector, lab_filteraudit as FA
    AS, ctx = sweep.load_all(); spy = lab.load_bars()["SPY"]
    index = {b["t"][:10]: b["c"] for b in spy}
    D = {s: {"t": [d[:10] for d in A["t"]], "c": A["c"]} for s, A in AS.items()}
    tab = table(D, index, look=LOOK, min_n=504)
    raw = O.span(FA.build(AS, FA.raw_signals(AS, ctx, lab_breadth.breadth_series(AS), lab_sector.feats(AS))), "2023", "2025")
    print(f"\nCACHE 2023-25 (at least 2 years of history, {len(D)} names, real OHLC champion signals, information only): {O.line(raw)}")
    report(raw, tab, sorted(D), [(y, y, y) for y in ("2023", "2024", "2025")])
    cache_dip_by_name(raw, tab)
    base = O.span(O.signals({s: O.build(A["t"], A["c"], O.calibrate()[0]) for s, A in AS.items() if len(A["c"]) > 260},
                            O.gate_map([b["t"][:10] for b in spy], [b["c"] for b in spy]), "max2"), "2023", "2025")
    base = [s for s in base if O.keep(s, O.VARIANTS[0][1])]
    print(f"\nCACHE 2023-25, base filters only (close proxy): {O.line(base)}")
    report(base, tab, sorted(D), [(y, y, y) for y in ("2023", "2024", "2025")], measures=("dip", "drift"))

if __name__ == "__main__":
    k = O.calibrate()[0]
    long_history(sys.argv[1], k)
    cache()
