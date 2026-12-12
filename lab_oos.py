"""Lab run 201: OUT-OF-PERIOD test of the champion's filters on 1991-2019, years no lab run has ever touched. Own idea. Backtest only.
Data: the S&P 500 sample bundled in the skfolio wheel (20 large caps, adjusted CLOSES only, 1990-2022, plus the index).
    pip download --no-deps --only-binary=:all: skfolio==1.16.0 -d DIR && unzip -j DIR/skfolio*.whl 'skfolio/datasets/data/sp500_*' -d DATA
    python3 -I lab_oos.py DATA [controls]      (DATA is not committed)
Closes only, so the champion is approximated: ATR = K x Wilder mean of |close change|, triggers E and F (IBS-based A is left out),
exit on a close proxy for "close above the prior day's high", stop checked at the close. `fidelity` compares the proxy with the
real OHLC champion on the price cache. Universe is 20 survivors, so levels are flattered; the question is only whether each
filter still helps against the SAME universe without it."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import csv, gzip, random, statistics
from collections import defaultdict
import lab, sweep, challenger, market, research
from sweep import rsi_wilder, sma_arr
from lab_zscore import zreg

SLIP, HOLD, STOP = 0.05, 7, 4.0
PERIODS = [("1991-99", "1991", "1999"), ("2000-09", "2000", "2009"), ("2010-19", "2010", "2019"), ("2020", "2020", "2020"), ("2021-22", "2021", "2022")]
FULL = dict(gate=True, breadth=0.10, vol=1.75, z=-1.5)
VARIANTS = [  # name, filter settings (None / False switches a filter off); fixed before the first run
    ("base: uptrend + SPY>200d", dict(gate=True, breadth=None, vol=None, z=None)),
    ("base + breadth>=10%", dict(gate=True, breadth=0.10, vol=None, z=None)),
    ("base + vol60>=1.75%", dict(gate=True, breadth=None, vol=1.75, z=None)),
    ("base + zreg20<-1.5", dict(gate=True, breadth=None, vol=None, z=-1.5)),
    ("FULL champion filters", FULL),
    ("full - breadth", dict(FULL, breadth=None)),
    ("full - vol60", dict(FULL, vol=None)),
    ("full - zreg", dict(FULL, z=None)),
    ("full - SPY gate", dict(FULL, gate=False)),
    ("base - SPY gate", dict(gate=False, breadth=None, vol=None, z=None)),
]

def load_csv(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    return rows[0][1:], [r[0] for r in rows[1:]], [[float(x) if x else None for x in r[1:]] for r in rows[1:]]

def atr_proxy(c, k, n=14):
    out = [None] * len(c)
    d = [abs(c[i] - c[i - 1]) for i in range(1, len(c))]
    if len(d) < n: return out
    a = sum(d[:n]) / n; out[n] = k * a
    for i in range(n + 1, len(c)):
        a = (a * (n - 1) + d[i - 1]) / n; out[i] = k * a
    return out

def build(dates, c, k):
    return {"t": dates, "c": c, "atr": atr_proxy(c, k), "r2": rsi_wilder(c, 2), "s5": sma_arr(c, 5), "s20": sma_arr(c, 20),
            "s50": sma_arr(c, 50), "s200": sma_arr(c, 200)}

def trigger(A, i):
    """'E' / 'F' / None: the live close-only rules on top of close > SMA50 > SMA200."""
    c, r2, atr, s200 = A["c"][i], A["r2"][i], A["atr"][i], A["s200"][i]
    if s200 is None or r2 is None or not atr or not (c > A["s50"][i] > s200): return None
    if r2 < 10 and c < A["s20"][i] - 1.5 * atr: return "E"
    if r2 < 5 and (c / A["c"][i - 3] - 1) * 100 > -12: return "F"
    return None

def exit_hit(A, j, mode):
    c = A["c"]
    if mode == "half_atr": return c[j] > c[j - 1] + 0.5 * A["atr"][j - 1]
    if mode == "max2": return c[j] > max(c[j - 1], c[j - 2])
    return c[j] > A["s5"][j]

def sim(A, i, mode):
    """close-only trade: buy the signal close, leave on the exit proxy, a closing stop 4 ATR down, or after HOLD sessions."""
    c = A["c"]; last = min(len(c) - 1, i + HOLD)
    if last <= i: return None
    entry = c[i] * (1 + SLIP / 100); stop = entry - STOP * A["atr"][i]; j = i
    for j in range(i + 1, last + 1):
        if c[j] <= stop or exit_hit(A, j, mode): break
    pnl = (c[j] * (1 - SLIP / 100) / entry - 1) * 100
    return {"t": A["t"][i], "te": A["t"][j], "t_exit": A["t"][j], "pnl_pct": pnl, "R": pnl / (STOP * A["atr"][i] / entry * 100)}

def breadth_of(AS, min_n=15):
    n, a = defaultdict(int), defaultdict(int)
    for A in AS.values():
        for i, d in enumerate(A["t"]):
            if A["r2"][i] is None: continue
            n[d] += 1; a[d] += A["r2"][i] < 10
    return {d: a[d] / n[d] for d in n if n[d] >= min_n}

def signals(AS, gate, mode):
    """every trigger day with its filter facts and its trade (no pre-filter cooldown, like live)."""
    B = breadth_of(AS); out = []
    for sym, A in AS.items():
        for i in range(205, len(A["c"]) - 2):
            k = trigger(A, i)
            if not k: continue
            r = sim(A, i, mode)
            if not r: continue
            d = A["t"][i]
            out.append(dict(r, sym=sym, side="long", score=65 if k == "E" else 60, gate=gate.get(d, False), breadth=B.get(d, 0.0),
                            vol=challenger.vol60(A, i), z=zreg(A, i, 20)))
    return out

def keep(s, f):
    if f["gate"] and not s["gate"]: return False
    if f["breadth"] is not None and s["breadth"] < f["breadth"]: return False
    if f["vol"] is not None and (s["vol"] is None or s["vol"] < f["vol"]): return False
    return f["z"] is None or (s["z"] is not None and s["z"] < f["z"])

def taken(T):
    """the champion portfolio: 10% x 12, 4 per day, sector cap 2 (also drops repeat signals in a held symbol)."""
    return lab.portfolio(T, **challenger.DEF_PORT)

def span(T, a, b): return [t for t in T if a <= t["t"][:4] <= b]

def line(T):
    if not T: return "n=0"
    s = research.stat(T)
    return f"n={s['n']:5} win={s['win']:5} PF={s['pf_pct']!s:>5} avg={s['avg_pct']:6.3f}"

def day_placebo(real, pool, draws=1000, seed=7):
    """share of random whole-entry-day subsets of `pool`, at the size of `real`, that the real filter beats on avg trade."""
    days = defaultdict(list)
    for t in pool: days[t["t"]].append(t["pnl_pct"])
    rng = random.Random(seed); keys = sorted(days); avg = statistics.mean(t["pnl_pct"] for t in real); beat = 0
    for _ in range(draws):
        rng.shuffle(keys); got = []
        for k in keys:
            if len(got) >= len(real): break
            got += days[k]
        beat += statistics.mean(got) < avg
    return 100 * beat / draws

def gate_map(dates, c):
    s = sma_arr(c, 200)
    return {d: s[i] is not None and c[i] > s[i] for i, d in enumerate(dates)}

def calibrate():
    """K = median ATR14 / Wilder mean |close change| on the price cache (2021-25, live universe)."""
    AS, ctx = sweep.load_all(); r = []
    for A in AS.values():
        p = atr_proxy(A["c"], 1.0)
        r += [A["atr"][i] / p[i] for i in range(20, len(p)) if p[i] and A["atr"][i] and "2021" <= A["t"][i][:4] <= "2025"]
    return statistics.median(r), AS, ctx

def fidelity(k, AS, ctx):
    """proxy vs real OHLC champion on the cache, 2021-2025 (2026 stays sealed)."""
    spy = lab.load_bars()["SPY"]; gate = gate_map([b["t"][:10] for b in spy], [b["c"] for b in spy])
    P = {s: build(A["t"], A["c"], k) for s, A in AS.items() if len(A["c"]) > 260}
    import lab_breadth, lab_sector, lab_filteraudit as FA
    raw = FA.raw_signals(AS, ctx, lab_breadth.breadth_series(AS), lab_sector.feats(AS))
    real = span(FA.build(AS, raw), "2021", "2025")
    rk = {(t["sym"], t["t"]): t for t in real}
    print(f"ATR K={k:.3f}; real OHLC champion 2021-25: {line(taken(real)['trades'])}")
    for mode in ("half_atr", "max2", "sma5"):
        px = span([s for s in signals(P, gate, mode) if keep(s, FULL)], "2021", "2025")
        both = [(rk[(t["sym"], t["t"])], t) for t in px if (t["sym"], t["t"]) in rk]
        same = 100 * sum(a["te"] == b["te"] for a, b in both) / len(both)
        corr = statistics.correlation([a["pnl_pct"] for a, _ in both], [b["pnl_pct"] for _, b in both])
        print(f"  {mode:9} signals real {len(rk)} proxy {len(px)} shared {len(both)}; same exit day {same:.0f}%, pnl corr {corr:.2f}; {line(taken(px)['trades'])}")

def main(data):
    k, AS20, ctx = calibrate(); fidelity(k, AS20, ctx)
    names, dates, rows = load_csv(os.path.join(data, "sp500_dataset.csv.gz"))
    _, idates, irows = load_csv(os.path.join(data, "sp500_index.csv.gz"))
    gate = gate_map(idates, [r[0] for r in irows])
    AS = {s: build(dates, [r[j] for r in rows], k) for j, s in enumerate(names)}
    mode = "max2"                   # fixed before the first run; the other two are checked in `controls`
    raw = [s for s in signals(AS, gate, mode) if s["t"] >= "1991"]
    print(f"\nOUT OF PERIOD: {len(names)} stocks, {dates[0]} to {dates[-1]}, exit proxy {mode}, {len(raw)} raw trigger days")
    res = {}
    for name, f in VARIANTS:
        P = taken([s for s in raw if keep(s, f)]); res[name] = P["trades"]
        u = [t for t in P["trades"] if t["t"] < "2020"]
        print(f"\n{name}\n  1991-2019 {line(u)}   (all years: return {P['ret_pct']}%, maxDD {P['mdd']}%)")
        for label, a, b in PERIODS: print(f"  {label:9} {line(span(P['trades'], a, b))}")
    full, base = span(res["FULL champion filters"], "1991", "2019"), span(res["base: uptrend + SPY>200d"], "1991", "2019")
    print("\nPF by year (full | base | n full)")
    F, B = lab.by_year(res["FULL champion filters"]), lab.by_year(res["base: uptrend + SPY>200d"])
    for y in sorted(B):
        f, b = research.stat(F.get(y, [])), research.stat(B[y])
        print(f"  {y}: {f['pf_pct']!s:>6} | {b['pf_pct']!s:>5} | {f['n']:3}   avg {f['avg_pct']:6.2f} | {b['avg_pct']:6.2f}")
    ys = [y for y in B if y < "2020" and F.get(y)]
    print(f"full beats base on avg trade in {sum(research.stat(F[y])['avg_pct'] > research.stat(B[y])['avg_pct'] for y in ys)} of {len(ys)} years (1991-2019)")
    print("\nday-placebo, 1991-2019: share of random day subsets the filter beats on avg trade")
    pool = span([s for s in raw if keep(s, VARIANTS[0][1])], "1991", "2019")
    for name, f in VARIANTS[1:5]:
        print(f"  {name:28} {day_placebo(span([s for s in raw if keep(s, f)], '1991', '2019'), pool):5.1f}%  (raw signals, against base)")
    months = defaultdict(list)
    for t in full: months[t["t"][:7]].append(t["pnl_pct"])
    rng = random.Random(1); keys = sorted(months); boot = []
    for _ in range(2000):
        got = [x for m in rng.choices(keys, k=len(keys)) for x in months[m]]
        boot.append(statistics.mean(got))
    boot.sort()
    print(f"\nfull, 1991-2019, month-block bootstrap of avg trade: 5%={boot[100]:.3f} median={boot[1000]:.3f} 95%={boot[1900]:.3f}")


def controls(data):
    """(1) does the close-only proxy reproduce each filter's effect on the cache 2021-25, where the OHLC answer is known?
    (2) do the other two exit proxies agree out of period? (3) how often does 20-stock breadth agree with live-universe breadth?"""
    k, AS, ctx = calibrate()
    spy = lab.load_bars()["SPY"]; gate = gate_map([b["t"][:10] for b in spy], [b["c"] for b in spy])
    P = {s: build(A["t"], A["c"], k) for s, A in AS.items() if len(A["c"]) > 260}
    names, dates, rows = load_csv(os.path.join(data, "sp500_dataset.csv.gz"))
    _, idates, irows = load_csv(os.path.join(data, "sp500_index.csv.gz"))
    igate = gate_map(idates, [r[0] for r in irows])
    O = {s: build(dates, [r[j] for r in rows], k) for j, s in enumerate(names)}
    cache = signals(P, gate, "max2")
    some = signals({s: P[s] for s in names if s in P}, gate, "max2")   # breadth needs 15+ names; 18 are cached
    print("control: the proxy on the price cache, 2021-25 (all live stocks | the 20-stock names that are cached)")
    for name, f in VARIANTS:
        print(f"  {name:28} {line(span(taken([s for s in cache if keep(s, f)])['trades'], '2021', '2025'))}  |  "
              f"{line(span(taken([s for s in some if keep(s, f)])['trades'], '2021', '2025'))}")
    for mode in ("half_atr", "sma5"):
        raw = [s for s in signals(O, igate, mode) if s["t"] >= "1991"]
        print(f"\nout of period 1991-2019, exit proxy {mode}")
        for name, f in VARIANTS:
            print(f"  {name:28} {line(span(taken([s for s in raw if keep(s, f)])['trades'], '1991', '2019'))}")
    big, small = breadth_of(P), breadth_of({s: P[s] for s in names if s in P})
    days = [d for d in small if d in big and "2021" <= d[:4] <= "2025"]
    for label, ds in (("all days", days), ("days with a signal", sorted({s["t"] for s in span(cache, "2021", "2025")} & set(days)))):
        print(f"\nbreadth>=10% flag, small vs live universe, {label}: agree {100 * sum((big[d] >= .1) == (small[d] >= .1) for d in ds) / len(ds):.0f}% of {len(ds)}")

if __name__ == "__main__":
    controls(sys.argv[1]) if sys.argv[2:] == ["controls"] else main(sys.argv[1])
