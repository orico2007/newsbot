"""Lab run 202: run 201's out-of-period filter test on a WIDE universe: 452 S&P 500 stocks, 2003-2007 (before the cache
and before any lab run). Settles run 201's open points (zreg, breadth: 20 names were too few). Backtest only.
Data: `stockdata` from the R package huge (closes NOT split-adjusted, GICS sectors, no dates/volume/OHLC), taken from the
conda-forge package registry; dates and the index come from the skfolio wheel (as lab_oos.py). Nothing is committed.
    curl -O https://conda.anaconda.org/conda-forge/linux-64/r-huge-2.0.1-r45h3697838_0.conda
    unzip it, then extract lib/R/library/huge/data/stockdata.rda from pkg-*.tar.zst into DATA
    pip download --no-deps --only-binary=:all: skfolio==1.16.0 -d DIR && unzip -j DIR/skfolio*.whl 'skfolio/datasets/data/sp500_index.csv.gz' -d DATA
    pip install rdata && python3 -I lab_oos_wide.py DATA
Rules are lab_oos.py's close-only proxy, unchanged. Universe is the late-2007 membership (survivors): levels are flattered."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import statistics, warnings
from collections import defaultdict
import lab, challenger, market, research
import lab_oos as O

# split bands on the one-day price ratio, fixed before the first backtest
BANDS = ((0.465, 0.540, 0.5), (0.647, 0.687, 2 / 3), (0.315, 0.350, 1 / 3), (0.230, 0.270, 0.25))

def split_factor(q):
    """price ratio today / yesterday -> the split ratio to remove (1.0 = a real move)."""
    for lo, hi, f in BANDS:
        if lo <= q <= hi: return f
    return float(round(q)) if q >= 1.8 else 1.0      # reverse split: nearest whole number

def adjust(c):
    """back-adjust a close series for splits; returns (adjusted closes, number of splits found)."""
    out, m, n = list(c), 1.0, 0
    for i in range(len(c) - 1, 0, -1):
        f = split_factor(c[i] / c[i - 1])
        if f != 1.0: m *= f; n += 1
        out[i - 1] = c[i - 1] * m
    return out, n

def load(data):
    import rdata
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        d = rdata.read_rda(os.path.join(data, "stockdata.rda"))["stockdata"]
    X = d["data"]; X = getattr(X, "values", X)
    I = getattr(d["info"], "values", d["info"])
    if I.ndim == 1: I = I.reshape((X.shape[1], 3), order="F")
    _, idates, irows = O.load_csv(os.path.join(data, "sp500_index.csv.gz"))
    dates = [x for x in idates if "2003" <= x[:4] <= "2007"]
    assert len(dates) == X.shape[0], (len(dates), X.shape[0])
    closes = {str(I[j][0]): [float(v) for v in X[:, j]] for j in range(X.shape[1])}
    return dates, closes, {str(I[j][0]): str(I[j][1]) for j in range(len(I))}, idates, [r[0] for r in irows]

def alignment(dates, closes, idates, ic):
    """correlation of the equal-weight daily return with the index: ~0.9+ only if the dates are lined up."""
    ix = dict(zip(idates, ic)); a, b = [], []
    for i in range(1, len(dates)):
        a.append(statistics.mean(c[i] / c[i - 1] - 1 for c in closes.values())); b.append(ix[dates[i]] / ix[dates[i - 1]] - 1)
    return statistics.correlation(a, b)

def peer_rank(raw, AS):
    """live ranking: weakest sector peers (3d return, self excluded) first."""
    import lab_sector
    F = lab_sector.feats(AS)
    return [dict(s, score=-F[(s["sym"], s["t"])]["m3"] if (s["sym"], s["t"]) in F else -999) for s in raw]

def report(AS, gate, mode, full_detail):
    raw = O.signals(AS, gate, mode)
    print(f"\n=== exit proxy {mode}: {len(AS)} stocks, {len(raw)} raw trigger days, first signal {min(s['t'] for s in raw)}")
    res = {}
    variants = [(n, f, raw) for n, f in O.VARIANTS] + [("FULL + weakest-peer rank", O.FULL, peer_rank(raw, AS))]
    for name, f, src in variants:
        P = O.taken([s for s in src if O.keep(s, f)]); res[name] = P
        years = " ".join(f"{research.stat(v)['pf_pct']}/{len(v)}" for _, v in sorted(lab.by_year(P["trades"]).items()))
        print(f"  {name:28} {O.line(P['trades'])} ret={P['ret_pct']:6}% DD={P['mdd']:4}% | PF/n by year {years}")
    if not full_detail: return
    print("\n  all signals (no portfolio limits), and day placebo: does adding the filter beat dropping the same share of days?")
    full = [s for s in raw if O.keep(s, O.FULL)]
    print(f"    {'FULL':22} {O.line(full)}")
    for name, key in (("zreg", "z"), ("breadth", "breadth"), ("vol60", "vol"), ("SPY gate", "gate")):
        pool = [s for s in raw if O.keep(s, dict(O.FULL, **{key: False if key == "gate" else None}))]
        out = [s for s in pool if not O.keep(s, O.FULL)]
        print(f"    without {name:14} {O.line(pool)} | the {name}-rejected: {O.line(out)} | placebo {O.day_placebo(full, pool):5.1f}%")

def main(data):
    dates, closes, sectors, idates, ic = load(data)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(sectors)          # this process only: GICS sectors for cap and peers
    k = O.calibrate()[0]; gate = O.gate_map(idates, ic)
    adj = {s: adjust(c) for s, c in closes.items()}
    n = sum(x[1] for x in adj.values()); hit = sum(x[1] > 0 for x in adj.values())
    print(f"ATR K={k:.3f}; splits adjusted: {n} in {hit} of {len(adj)} stocks; index correlation {alignment(dates, {s: x[0] for s, x in adj.items()}, idates, ic):.3f}")
    AS = {s: O.build(dates, x[0], k) for s, x in adj.items()}
    for mode in ("max2", "half_atr", "sma5"):
        report(AS, gate, mode, True)
    print("\n\n##### robustness: only stocks with NO adjustment (no split rule involved)")
    report({s: O.build(dates, x[0], k) for s, x in adj.items() if not x[1]}, gate, "max2", True)

if __name__ == "__main__":
    main(sys.argv[1])
