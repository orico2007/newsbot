"""Lab run 226: US PRESIDENTIAL-CYCLE YEAR as a calendar conditioner of the champion's dips (own idea, calendar only). Backtest only.
Long sample first (498 S&P 500 stocks 1990-2015, run 208's close-only proxy), then the price cache 2021-25 (2026 sealed).
    python3 lab_precycle.py DATA     (DATA as in lab_oos_sp500.py, not committed)
Fixed before the first run: cycle year = ((year - 1) % 4) + 1 with 1993, 1997, ..., 2021 = year 1 (inauguration year); year 2 = midterm.
Hypothesis from the literature (midterm year weakest, years 3-4 strongest): P1 = size 0.75x in year 2, 1.25x otherwise; V2 = skip year 2;
V3 = only years 3-4. Null: the same gap for each of the 4 cycle years taken as the 'weak' year (the real hypothesis is year 2).
CONFIRMED only if (a) year-2 vs other average trades differ in the same sign in all 3 exit proxies, (b) year 2 has the lowest average of
the 4 years in at least 2 proxies, (c) P1 raises portfolio PF in at least 3 of 4 unseen periods (proxy max2)."""
import datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import market, research, lab
import lab_oos as O
import lab_oos_sp500 as W
from lab_washoos import tilt, gap, MODES

def cyc(date, shift=0):
    return ((int(date[:4]) - 1 - shift) % 4) + 1

def in_season(date, offset=0):
    """True in the weak year (cycle year 2); `offset` shifts the cycle by years (0..3) for the null."""
    return cyc(date, offset) == 2

def flag(T, offset=0):
    return [dict(t, season=in_season(t["t"], offset)) for t in T]

def offset_rank(T):
    """(real gap in weak-year minus other, share of the 3 shifted cycles whose |gap| is smaller)."""
    real = gap(flag(T), "season")
    null = [gap(flag(T, k), "season") for k in range(1, 4)]
    null = [g for g in null if g is not None]
    return real, sum(abs(g) < abs(real) for g in null) / len(null)

def by_year(T):
    return {y: O.line([t for t in T if cyc(t["t"]) == y]) for y in (1, 2, 3, 4)}

def books(raw):
    """name -> portfolio trades (the size rules scale pnl of the flat book's trades, as challenger does)."""
    T = flag(raw)
    flat = O.taken(T)
    out = {"flat (champion)": flat["trades"],
           "P1 1.25x other / 0.75x yr2": tilt(flat["trades"], "season", 0.75, 1.25),
           "1.25x yr2 / 0.75x other": tilt(flat["trades"], "season", 1.25, 0.75),
           "V2 skip year 2": O.taken([t for t in T if not t["season"]])["trades"],
           "V3 only years 3-4": O.taken([t for t in T if cyc(t["t"]) in (3, 4)])["trades"]}
    return out

def total(T):
    """(compounded-free sum of pnl x 10%) as a size-only return proxy, so tilted and filtered books compare the same way."""
    return round(sum(t["pnl_pct"] for t in T) * 0.10, 1)

def show(label, raw, periods):
    print(f"\n--- {label}")
    for name, T in books(raw).items():
        per = " ".join(f"{research.stat(x)['pf_pct']}/{len(x)}" for x in (O.span(T, a, b) for _, a, b in periods))
        print(f"  {name:24} {O.line(T)} sum={total(T):6} | {per}")

def long_sample(data, k):
    closes, sectors, idates, ic = W.load(data)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(sectors)
    AS = {s: O.build(d, c, k) for s, (d, c) in closes.items() if len(c) > 210}
    gate = O.gate_map(idates, ic); peers = W.peer_scores(AS, sectors)
    for mode in MODES:
        raw = [dict(s, score=peers.get((s["sym"], s["t"]), -999)) for s in O.signals(AS, gate, mode) if s["t"] >= W.START]
        full = [s for s in raw if O.keep(s, O.FULL)]
        pool = [s for s in full if W.unseen(s)]
        g, r = offset_rank(pool)
        T = flag(pool)
        print(f"\n=== long sample, exit proxy {mode}: unseen signals {len(pool)}")
        print(f"  year 2      {O.line([t for t in T if t['season']])}\n  other years  {O.line([t for t in T if not t['season']])}")
        print(f"  gap in-off {g:+.3f} points; larger than {100 * r:.0f}% of shifted cycles")
        print("  by cycle year 1..4:", by_year(T))
        for n, a, b in W.PERIODS:
            x = O.span(T, a, b)
            print(f"    {n:8} in {O.line([t for t in x if t['season']])} | off {O.line([t for t in x if not t['season']])}")
        show(f"portfolio, {mode} (all years; PF/n per period)", full, W.PERIODS)

def cache_sample():
    import sweep, lab_breadth, lab_sector, lab_filteraudit as FA
    AS, ctx = sweep.load_all()
    raw = FA.raw_signals(AS, ctx, lab_breadth.breadth_series(AS), lab_sector.feats(AS))
    real = O.span(FA.build(AS, raw), "2021", "2025")
    g, r = offset_rank(real)
    T = flag(real)
    print(f"\n=== price cache 2021-25 (real OHLC champion signals, no size tilt): {len(real)}")
    print(f"  year 2      {O.line([t for t in T if t['season']])}\n  other years  {O.line([t for t in T if not t['season']])}")
    print(f"  gap in-off {g:+.3f} points; larger than {100 * r:.0f}% of shifted cycles")
    print("  by cycle year 1..4:", by_year(real))
    show("portfolio (PF/n per year)", real, [(y, y, y) for y in ("2021", "2022", "2023", "2024", "2025")])

def main(data):
    k, _, _ = O.calibrate()
    cache_sectors = dict(market.SECTOR_OF)
    long_sample(data, k)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(cache_sectors)
    cache_sample()

if __name__ == "__main__":
    main(sys.argv[1])
