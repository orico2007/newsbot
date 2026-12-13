"""Lab run 206: OUT-OF-PERIOD test of the champion's EXIT limits (max hold 7 days, stop 4 ATR) on years before the cache.
Runs 201/202/204 audited the entry filters and the size tilt; hold and stop were fixed in all of them. Own idea. Backtest only.
Data and close-only proxy are those of lab_oos.py / lab_oos_wide.py (see their docstrings; DATA is not committed).
    python3 -I lab_oosexit.py DATA
Variants, fixed before the first run: hold 3/5/10/15 (stop 4), stop 2/3/6/none (hold 7). Stops are checked on the CLOSE only."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import market, research, lab
import lab_oos as O
import lab_oos_wide as W

NONE = 1000.0                                       # "no stop": so far below the entry that it never triggers
VARIANTS = [("LIVE hold 7, stop 4", 7, 4.0), ("hold 3", 3, 4.0), ("hold 5", 5, 4.0), ("hold 10", 10, 4.0), ("hold 15", 15, 4.0),
            ("stop 2 ATR", 7, 2.0), ("stop 3 ATR", 7, 3.0), ("stop 6 ATR", 7, 6.0), ("no stop", 7, NONE)]
MODES = ("max2", "half_atr", "sma5")

def run(AS, gate, mode, hold, stop, filt, first, last):
    """champion portfolio on the proxy trades with this hold / stop (lab_oos globals are set, then restored)."""
    old = O.HOLD, O.STOP
    O.HOLD, O.STOP = hold, stop
    try:
        raw = [s for s in O.signals(AS, gate, mode) if first <= s["t"][:4] <= last and O.keep(s, filt)]
    finally:
        O.HOLD, O.STOP = old
    return O.taken(raw)

def stats(P):
    s = research.stat(P["trades"]); pnl = sorted(t["pnl_pct"] for t in P["trades"]); k = max(1, len(pnl) // 100)
    return dict(n=s["n"], win=s["win"], pf=s["pf_pct"], avg=s["avg_pct"], ret=P["ret_pct"], dd=P["mdd"], worst=pnl[0],
                tail=sum(pnl[:k]) / k, years={y: research.stat(v) for y, v in lab.by_year(P["trades"]).items()})

def table(label, AS, gate, filt, first, last):
    print(f"\n=== {label}")
    for mode in MODES:
        base = None
        for name, hold, stop in VARIANTS:
            r = stats(run(AS, gate, mode, hold, stop, filt, first, last)); base = base or r
            ys = [y for y in base["years"] if y in r["years"]]
            better = sum(r["years"][y]["avg_pct"] > base["years"][y]["avg_pct"] for y in ys)
            print(f"  {mode:8} {name:20} n={r['n']:5} win={r['win']:5} PF={r['pf']!s:>5} avg={r['avg']:6.3f} ret={r['ret']:6} "
                  f"DD={r['dd']:5} worst={r['worst']:6.1f} worst1%={r['tail']:6.1f} years better={better:2}/{len(ys)}")
        if mode == "max2":
            print("     PF by year, max2")
            for name, hold, stop in VARIANTS:
                y = stats(run(AS, gate, mode, hold, stop, filt, first, last))["years"]
                print(f"       {name:20} " + " ".join(f"{k[2:]}:{v['pf_pct']}" for k, v in sorted(y.items())))

def main(data):
    k, AS_c, _ = O.calibrate()
    BASE = O.VARIANTS[0][1]
    spy = lab.load_bars()["SPY"]; cgate = O.gate_map([b["t"][:10] for b in spy], [b["c"] for b in spy])
    cache = {s: O.build(A["t"], A["c"], k) for s, A in AS_c.items() if len(A["c"]) > 260}
    cache_sectors = dict(market.SECTOR_OF)
    names, dates, rows = O.load_csv(os.path.join(data, "sp500_dataset.csv.gz"))
    _, idates, irows = O.load_csv(os.path.join(data, "sp500_index.csv.gz"))
    igate = O.gate_map(idates, [r[0] for r in irows])
    long_ = {s: O.build(dates, [r[j] for r in rows], k) for j, s in enumerate(names)}
    wdates, closes, sectors, widates, wic = W.load(data)
    wide = {s: O.build(wdates, W.adjust(c)[0], k) for s, c in closes.items()}
    table("20 large caps 1991-2019, base signals (uptrend + SPY>200d)", long_, igate, BASE, "1991", "2019")
    table("20 large caps 1991-2019, FULL champion filters", long_, igate, O.FULL, "1991", "2019")
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(sectors)          # this process only
    table("452 stocks 2003-2007, base signals", wide, O.gate_map(widates, wic), BASE, "2003", "2007")
    table("452 stocks 2003-2007, FULL champion filters", wide, O.gate_map(widates, wic), O.FULL, "2003", "2007")
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(cache_sectors)
    table("price cache 2021-2025 (IN-SAMPLE, same proxy), FULL champion filters", cache, cgate, O.FULL, "2021", "2025")

if __name__ == "__main__":
    main(sys.argv[1])
