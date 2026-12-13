"""Lab run 208: the live filters on a WIDE, LONG unseen sample: S&P 500 constituents, daily adjusted closes 1962-2015,
which includes the 2000-02 and 2008-09 bear markets that runs 201/202 lacked on a wide universe. Own idea. Audit, backtest only.
Data: `SP500_const` / `SP500` from the R package qrmdata, taken from the conda `r` package registry (not committed):
    curl -O https://conda.anaconda.org/r/noarch/r-qrmdata-2016_01_03_1-r36h6115d3f_0.tar.bz2
    tar -xjf r-qrmdata-*.tar.bz2 && cp lib/R/library/qrmdata/data/SP500*.rda DATA/
    pip install rdata && python3 lab_oos_sp500.py DATA
Rules are lab_oos.py's close-only proxy, unchanged. Universe is the end-2015 membership (survivors): levels are flattered,
so only the with / without comparisons mean anything."""
import datetime, os, sys, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import market, research
import lab_oos as O

# all fixed before the first backtest
START = "1990-01-01"      # before this the adjusted closes (2 decimals) are too coarse
PERIODS = [("1990-94", "1990", "1994"), ("1995-99", "1995", "1999"), ("2000-02", "2000", "2002"),
           ("2003-07", "2003", "2007"), ("2008-09", "2008", "2009"), ("2010-15", "2010", "2015")]
UNSEEN = ("1995-99", "2000-02", "2008-09", "2010-15")     # 2003-07 was run 202; 1990-94 is coarse and extra survivor-biased
FILTERS = (("zreg", "z"), ("breadth", "breadth"), ("vol60", "vol"), ("SPY gate", "gate"))

def unseen(t):
    return any(a <= t["t"][:4] <= b for n, a, b in PERIODS if n in UNSEEN)

def series(dates, column):
    """a symbol's own history: the days that have a price."""
    d, c = [], []
    for t, v in zip(dates, column):
        if v == v and v > 0: d.append(t); c.append(float(v))
    return d, c

def peer_scores(AS, sectors):
    """live ranking: (sym, date) -> minus the mean 3d return of the other stocks in the sector (weakest peers rank first)."""
    tot, own = {}, {}
    for s, A in AS.items():
        c, sec = A["c"], sectors.get(s)
        for i in range(25, len(c)):
            r = (c[i] / c[i - 3] - 1) * 100; key = (sec, A["t"][i])
            a = tot.get(key, (0.0, 0)); tot[key] = (a[0] + r, a[1] + 1); own[(s, A["t"][i])] = r
    out = {}
    for (s, d), r in own.items():
        total, n = tot[(sectors.get(s), d)]
        if n >= 3: out[(s, d)] = -(total - r) / (n - 1)
    return out

def load(data):
    import rdata
    from rdata.conversion import DEFAULT_CLASS_MAP, convert
    keep_index = lambda obj, attrs: (obj, attrs.get("index"))
    cm = dict(DEFAULT_CLASS_MAP, xts=keep_index, zoo=keep_index)

    def read(name):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return convert(rdata.parser.parse_file(os.path.join(data, name + ".rda")), constructor_dict=cm)

    def days(ix):
        epoch = datetime.date(1970, 1, 1)
        return [str(epoch + datetime.timedelta(days=int(x // 86400))) for x in ix]

    d = read("SP500_const")
    X, ix = d["SP500_const"]; X = getattr(X, "values", X)
    info = d["SP500_const_info"]
    sectors = {str(t): str(s) for t, s in zip(info["Ticker"], info["Sector"])}
    syms = [str(t) for t in info["Ticker"]]
    assert X.shape[1] == len(syms)
    I, iix = read("SP500")["SP500"]; I = getattr(I, "values", I)
    dates = days(ix)
    closes = {s: series(dates, X[:, j].tolist()) for j, s in enumerate(syms)}
    return closes, sectors, days(iix), [float(v) for v in I[:, 0]]

def period_pf(T):
    return " ".join(f"{research.stat(x)['pf_pct']}/{len(x)}" for x in (O.span(T, a, b) for _, a, b in PERIODS))

def run(AS, gate, mode, peers, detail):
    raw = [s for s in O.signals(AS, gate, mode) if s["t"] >= START]
    ranked = [dict(s, score=peers.get((s["sym"], s["t"]), -999)) for s in raw]
    print(f"\n=== exit proxy {mode}: {len(raw)} raw trigger days from {min(s['t'] for s in raw)}")
    variants = [(n, f, raw) for n, f in O.VARIANTS] + [("FULL + weakest-peer rank", O.FULL, ranked), ("base + weakest-peer rank", O.VARIANTS[0][1], ranked)]
    print(f"  {'portfolio':26} | unseen years pooled | ret% / maxDD% 1990-2015 | PF/n: " + " ".join(n for n, _, _ in PERIODS))
    for name, f, src in variants:
        P = O.taken([s for s in src if O.keep(s, f)])
        print(f"  {name:26} | {O.line([t for t in P['trades'] if unseen(t)])} | {P['ret_pct']:7} / {P['mdd']:4} | {period_pf(P['trades'])}")
    pool_all = [s for s in raw if unseen(s)]
    full = [s for s in pool_all if O.keep(s, O.FULL)]
    print(f"  all signals, unseen years (no portfolio limits)\n    {'FULL':10} {O.line(full)}")
    for name, key in FILTERS:
        pool = [s for s in pool_all if O.keep(s, dict(O.FULL, **{key: False if key == "gate" else None}))]
        out = [s for s in pool if not O.keep(s, O.FULL)]
        years = sorted({s["t"][:4] for s in full} & {s["t"][:4] for s in out})
        mean = lambda T, y: sum(s["pnl_pct"] for s in T if s["t"][:4] == y) / sum(1 for s in T if s["t"][:4] == y)
        wins = sum(mean(full, y) > mean(out, y) for y in years)
        print(f"    no {name:9} {O.line(pool)} | rejected: {O.line(out)} | placebo {O.day_placebo(full, pool):5.1f}% | kept > rejected in {wins}/{len(years)} years")
        print(f"      rejected PF by period {period_pf(out)}")
    print(f"      kept     PF by period {period_pf([s for s in raw if O.keep(s, O.FULL)])}")
    if detail:
        print("  robustness, entry close >= 5 only (coarse-price check), unseen years:")
        for name, f in [("FULL champion filters", O.FULL)] + [(f"full - {n}", dict(O.FULL, **{k: False if k == "gate" else None})) for n, k in FILTERS]:
            hi = [s for s in pool_all if s["px"] >= 5 and O.keep(s, f)]
            print(f"    {name:26} {O.line(hi)}")

def main(data):
    k, _, _ = O.calibrate()
    closes, sectors, idates, ic = load(data)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(sectors)          # this process only: GICS sectors for the cap and peers
    AS = {s: O.build(d, c, k) for s, (d, c) in closes.items() if len(c) > 210}
    print(f"{len(AS)} stocks, index {idates[0]}..{idates[-1]}, ATR proxy K={k:.3f}")
    gate = O.gate_map(idates, ic); peers = peer_scores(AS, sectors)
    price = {(s, d): c for s, A in AS.items() for d, c in zip(A["t"], A["c"])}
    sim = O.sim

    def sim_px(A, i, mode):
        r = sim(A, i, mode)
        if r: r["px"] = A["c"][i]
        return r
    O.sim = sim_px
    try:
        for mode in ("max2", "half_atr", "sma5"):
            run(AS, gate, mode, peers, mode == "max2")
    finally:
        O.sim = sim

if __name__ == "__main__":
    main(sys.argv[1])
