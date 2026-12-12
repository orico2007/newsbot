"""Lab run 204: OUT-OF-PERIOD test of the live market-state SIZE TILT (dispersion / SPY IBS / SPY volume) on years before the
price cache. Runs 201-202 tested the entry filters there, never the tilt. Own idea. Backtest only; an audit, not a new variant.
Trades are run 201/202's close-only proxy, unchanged. Index OHLCV (S&P 500, 1999-2018) stands in for SPY:
    pip download --no-deps --only-binary=:all: arch -d DIR && unzip -j DIR/arch*.whl 'arch/data/sp500/sp500.csv.gz' -d DATA
    (the other files in DATA: see lab_oos.py and lab_oos_wide.py)          python3 lab_tiltoos.py DATA      (DATA is not committed)
Flags and multiplier are the live ones (mr.tilt_multiplier): on >= 0.5 / IBS < 0.3 / volume >= 1.1 x prior 20 days;
1.25x per flag on, 0.75x per flag off, clipped 0.5-1.5. Fixed before the first run."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import csv, gzip, random, statistics
from collections import defaultdict
import lab, challenger, market, research
import lab_oos as O
import lab_oos_wide as W

FLAGS = ("dispersion", "ibs", "volume")

def index_flags(bars):
    """bars [{'t','h','l','c','v'}] -> {date: (ibs flag, volume flag)}, same definitions as the live tilt."""
    out = {}
    for i, b in enumerate(bars):
        r = b["h"] - b["l"]; ibs = (b["c"] - b["l"]) / r if r else 0.5
        a = [x.get("v") for x in bars[max(0, i - 20):i]]
        vr = b["v"] / (sum(a) / 20) if len(a) == 20 and all(a) and b.get("v") else None
        out[b["t"][:10]] = (ibs < 0.3, vr is not None and vr >= 1.1)
    return out

def disp_flags(series, min_n, window=250):
    """series [(dates, closes)] -> {date: dispersion percentile >= 0.5}; percentile against strictly earlier days only."""
    R = defaultdict(list)
    for t, c in series:
        for i in range(1, len(c)): R[t[i]].append(c[i] / c[i - 1] - 1)
    D = {d: statistics.pstdev(v) for d, v in R.items() if len(v) >= min_n}
    ds = sorted(D); out = {}
    for i, d in enumerate(ds):
        w = [D[x] for x in ds[max(0, i - window):i]]
        out[d] = len(w) >= 60 and sum(x < D[d] for x in w) / len(w) >= 0.5
    return out

def mult(flags, hi=1.25, lo=0.75, clip=(0.5, 1.5)):
    m = 1.0
    for on in flags: m *= hi if on else lo
    return max(clip[0], min(clip[1], m))

def weighted(T, m):
    """(size-weighted avg trade %, size-weighted PF) for multipliers m[entry day]."""
    w = [(m[t["t"]], t["pnl_pct"]) for t in T]
    up = sum(a * p for a, p in w if p > 0); dn = -sum(a * p for a, p in w if p <= 0)
    return sum(a * p for a, p in w) / sum(a for a, _ in w), (up / dn if dn else float("inf"))

def shuffled_pct(T, m, value, draws=2000, seed=7):
    """percentile of value(T, m) against the same day values dealt to random entry days (trades of one day stay together)."""
    days = sorted({t["t"] for t in T}); vals = [m[d] for d in days]
    real = value(T, m); rng = random.Random(seed); beat = 0
    for _ in range(draws):
        rng.shuffle(vals); beat += value(T, dict(zip(days, vals))) < real
    return 100 * beat / draws

def diff(T, m):
    on = [t["pnl_pct"] for t in T if m[t["t"]]]; off = [t["pnl_pct"] for t in T if not m[t["t"]]]
    return statistics.mean(on) - statistics.mean(off) if on and off else 0.0

def study(label, T, F, names=FLAGS):
    """F {date: {flag name: bool}}. Per flag: on vs off; then the whole tilt vs flat sizing."""
    miss = sum(t["t"] not in F for t in T)
    T = [t for t in T if t["t"] in F]
    if not T: return
    flat = statistics.mean(t["pnl_pct"] for t in T)
    print(f"\n{label}: {O.line(T)}  ({miss} trades dropped, no index data)")
    for n in names:
        m = {t["t"]: F[t["t"]][n] for t in T}
        on = [t for t in T if m[t["t"]]]; off = [t for t in T if not m[t["t"]]]
        print(f"  {n:10} on  {O.line(on)} | off {O.line(off)} | on-off {diff(T, m):+.3f} | beats {shuffled_pct(T, m, diff):5.1f}% of shuffles")
    m = {t["t"]: mult([F[t["t"]][n] for n in names]) for t in T}
    avg, pf = weighted(T, m); s = research.stat(T)
    print(f"  TILT       avg {flat:.3f} -> {avg:.3f}; PF {s['pf_pct']} -> {pf:.2f}; mean size {statistics.mean(m[t['t']] for t in T):.2f}x; "
          f"avg beats {shuffled_pct(T, m, lambda a, b: weighted(a, b)[0]):.1f}% / PF beats {shuffled_pct(T, m, lambda a, b: weighted(a, b)[1]):.1f}% of shuffles")
    years = lab.by_year(T)
    gain = {y: weighted(v, m)[0] - statistics.mean(t["pnl_pct"] for t in v) for y, v in sorted(years.items())}
    print("  tilt minus flat avg by year: " + " ".join(f"{y}:{g:+.2f}/{len(years[y])}" for y, g in gain.items())
          + f"  (positive in {sum(g > 0 for g in gain.values())} of {len(gain)})")

def combine(idx, disp):
    return {d: {"ibs": idx[d][0], "volume": idx[d][1], "dispersion": disp.get(d, False)} for d in idx}

def load_index(data):
    with gzip.open(os.path.join(data, "sp500.csv.gz"), "rt") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        m, d, y = r["Date"].split("/") if "/" in r["Date"] else (r["Date"][5:7], r["Date"][8:10], r["Date"][:4])
        out.append(dict(t=f"{y}-{int(m):02d}-{int(d):02d}", h=float(r["High"]), l=float(r["Low"]), c=float(r["Close"]), v=float(r["Volume"])))
    return out

def pools(AS, gate, mode, a, b):
    raw = [s for s in O.signals(AS, gate, mode) if a <= s["t"][:4] <= b]
    return [(n, O.taken([s for s in raw if O.keep(s, f)])["trades"]) for n, f in (("base (uptrend + SPY>200d)", O.VARIANTS[0][1]), ("FULL champion filters", O.FULL))]

def main(data):
    k, AC, ctx = O.calibrate()
    index = load_index(data); idx = index_flags(index)
    _, idates, irows = O.load_csv(os.path.join(data, "sp500_index.csv.gz"))
    igate = O.gate_map(idates, [r[0] for r in irows])
    names, dates, rows = O.load_csv(os.path.join(data, "sp500_dataset.csv.gz"))
    A20 = {s: O.build(dates, [r[j] for r in rows], k) for j, s in enumerate(names)}
    d20 = disp_flags([(A["t"], A["c"]) for A in A20.values()], 15)

    spy = lab.load_bars()["SPY"]; real = index_flags(spy)
    dc = disp_flags([([x["t"][:10] for x in b], [x["c"] for x in b]) for b in lab.load_bars().values()], 30)
    print("FIDELITY of the stand-ins (the cache's SPY starts mid-2020, the index file ends 2018: no shared days, so only on-rates)")
    for i, n in enumerate(("IBS", "volume")):
        for label, F, lo, hi in (("index 1999-2018", idx, "1999", "2018"), ("SPY 2021-25", real, "2021", "2025")):
            v = [F[d][i] for d in F if lo <= d[:4] <= hi]
            print(f"  {n:6} flag on, {label}: {100 * sum(v) / len(v):.0f}% of days")
    both = [d for d in d20 if d in dc and "2021" <= d[:4] <= "2022"]
    print(f"  20-name vs live-universe dispersion flag: same on {100 * sum(d20[d] == dc[d] for d in both) / len(both):.0f}% of {len(both)} days (2021-22)")

    # exit proxy max2 fixed as primary; the other two are robustness
    wd, closes, sectors, _, _ = W.load(data)
    keep_sectors = dict(market.SECTOR_OF)
    adj = {s: W.adjust(c)[0] for s, c in closes.items()}
    AW = {s: O.build(wd, c, k) for s, c in adj.items()}
    dw = disp_flags([(wd, c) for c in adj.values()], 30)
    for mode in ("max2", "half_atr", "sma5"):
        print(f"\n################ exit proxy {mode} ################")
        market.SECTOR_OF.clear(); market.SECTOR_OF.update(sectors)
        for n, T in pools(AW, igate, mode, "2003", "2007"):
            study(f"UNSEEN WIDE 452 stocks 2003-07, {n}", T, combine(idx, dw))
        market.SECTOR_OF.clear(); market.SECTOR_OF.update(keep_sectors)
        for n, T in pools(A20, igate, mode, "1999", "2018"):
            study(f"UNSEEN LONG 20 stocks 1999-2018, {n}", T, combine(idx, d20))
        if mode != "max2": continue
        for n, T in pools(A20, igate, mode, "1991", "2019"):
            study(f"dispersion only, 20 stocks 1991-2019, {n}", T, {d: {"dispersion": v} for d, v in d20.items()}, ("dispersion",))
        AP = {s: O.build(A["t"], A["c"], k) for s, A in AC.items() if len(A["c"]) > 260}
        gs = O.gate_map([x["t"][:10] for x in spy], [x["c"] for x in spy])
        for n, T in pools(AP, gs, mode, "2021", "2025"):
            study(f"CONTROL in-sample: cache 2021-25, close proxy, {n}", T, combine(real, dc))
        import lab_breadth, lab_sector, lab_filteraudit as FA
        raw = FA.raw_signals(AC, ctx, lab_breadth.breadth_series(AC), lab_sector.feats(AC))
        T = O.taken(O.span(FA.build(AC, raw), "2021", "2025"))["trades"]
        study("CONTROL in-sample: cache 2021-25, REAL OHLC champion", T, combine(real, dc))

def followup(data):
    """Post-hoc checks, run after the first table: is the reversed dispersion flag a split-adjustment or a flag-building artefact,
    and what would the one consistent flag (IBS) do on its own?"""
    k = O.calibrate()[0]; idx = index_flags(load_index(data))
    _, idates, irows = O.load_csv(os.path.join(data, "sp500_index.csv.gz")); igate = O.gate_map(idates, [r[0] for r in irows])
    names, dates, rows = O.load_csv(os.path.join(data, "sp500_dataset.csv.gz"))
    A20 = {s: O.build(dates, [r[j] for r in rows], k) for j, s in enumerate(names)}
    d20 = disp_flags([(A["t"], A["c"]) for A in A20.values()], 15)
    wd, closes, sectors, _, _ = W.load(data)
    adj = {s: W.adjust(c) for s, c in closes.items()}
    AW = {s: O.build(wd, x[0], k) for s, x in adj.items()}
    clean = {s: AW[s] for s, x in adj.items() if not x[1]}
    dw = disp_flags([(wd, x[0]) for x in adj.values()], 30)
    dclean = disp_flags([(A["t"], A["c"]) for A in clean.values()], 30)
    one = lambda F: {d: {"dispersion": v} for d, v in F.items()}
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(sectors)
    full = pools(AW, igate, "max2", "2003", "2007")
    for n, T in pools(clean, igate, "max2", "2003", "2007"):
        study(f"no-split stocks only ({len(clean)}), {n}", T, one(dclean), ("dispersion",))
    for n, T in full:
        study(f"wide trades 2003-07 with the 20-NAME dispersion flag, {n}", T, one(d20), ("dispersion",))
        study(f"wide trades 2003-07, IBS flag only, {n}", T, combine(idx, dw), ("ibs",))
    market.SECTOR_OF.clear(); market.SECTOR_OF.update({s: sectors.get(s) for s in names})
    for n, T in pools(A20, igate, "max2", "2003", "2007"):
        study(f"20-name trades 2003-07 with the 452-name flag, {n}", T, one(dw), ("dispersion",))
        study(f"20-name trades 2003-07 with the 20-name flag, {n}", T, one(d20), ("dispersion",))
    for n, T in pools(A20, igate, "max2", "1999", "2018"):
        study(f"20 names 1999-2018, IBS flag only, {n}", T, combine(idx, d20), ("ibs",))

def table(data):
    """Portfolio view (10% x 12, exit max2) of the same trades: flat size vs the live tilt, with PF by year."""
    k, AC, ctx = O.calibrate(); idx = index_flags(load_index(data))
    _, idates, irows = O.load_csv(os.path.join(data, "sp500_index.csv.gz")); igate = O.gate_map(idates, [r[0] for r in irows])
    names, dates, rows = O.load_csv(os.path.join(data, "sp500_dataset.csv.gz"))
    A20 = {s: O.build(dates, [r[j] for r in rows], k) for j, s in enumerate(names)}
    wd, closes, sectors, _, _ = W.load(data)
    adj = {s: W.adjust(c)[0] for s, c in closes.items()}
    AW = {s: O.build(wd, c, k) for s, c in adj.items()}
    keep_sectors = dict(market.SECTOR_OF)
    def show(label, T, F):
        m = {t["t"]: mult([F[t["t"]][n] for n in FLAGS]) for t in T}
        for name, U in (("flat", T), ("tilt", [dict(t, pnl_pct=t["pnl_pct"] * m[t["t"]], R=t["R"] * m[t["t"]]) for t in T])):
            P = lab.portfolio(U, **dict(challenger.DEF_PORT, max_pos=10**6, per_day=10**6, sector_cap=0))
            s = research.stat(U)
            years = " ".join(f"{y}:{research.stat(v)['pf_pct']}" for y, v in sorted(lab.by_year(U).items()))
            print(f"| {label} {name} | {s['n']} | {s['win']} | {s['pf_pct']} | {P['ret_pct']} | {P['mdd']} | {years}")
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(sectors)
    for n, T in pools(AW, igate, "max2", "2003", "2007"):
        show(f"wide 2003-07 {n}", T, combine(idx, disp_flags([(wd, c) for c in adj.values()], 30)))
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(keep_sectors)
    for n, T in pools(A20, igate, "max2", "1999", "2018"):
        show(f"long 1999-2018 {n}", T, combine(idx, disp_flags([(A["t"], A["c"]) for A in A20.values()], 15)))
    import lab_breadth, lab_sector, lab_filteraudit as FA
    spy = lab.load_bars()["SPY"]
    dc = disp_flags([([x["t"][:10] for x in b], [x["c"] for x in b]) for b in lab.load_bars().values()], 30)
    raw = FA.raw_signals(AC, ctx, lab_breadth.breadth_series(AC), lab_sector.feats(AC))
    show("real champion 2021-25 (in-sample)", O.taken(O.span(FA.build(AC, raw), "2021", "2025"))["trades"], combine(index_flags(spy), dc))

if __name__ == "__main__":
    {"followup": followup, "table": table}.get((sys.argv[2:] or [""])[0], main)(sys.argv[1])
