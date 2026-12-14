"""Lab run 222: does it matter whether a champion dip falls in EARNINGS SEASON? Own idea, calendar only (no earnings dates),
so it is knowable in advance. Backtest only.
Long sample first (498 S&P 500 stocks 1990-2015, run 208's close-only proxy), then the price cache 2021-25 (2026 sealed).
    python3 lab_eseason.py DATA     (DATA as in lab_oos_sp500.py, not committed)
Fixed before the first run: season = Jan/Apr/Jul/Oct 11th to the 20th of the next month. P1 = size 1.25x outside the season,
0.75x inside (guess: in-season dips are more often news and keep falling). V2 = skip in-season, V3 = only in-season.
A difference is CONFIRMED only if on the unseen years (run 208) (a) in- and off-season average trades differ with the same sign
in all 3 exit proxies, (b) the real calendar offset gives a larger gap than 90% of the 91 shifted calendars in at least 2,
(c) the tilt towards the better half raises portfolio PF in at least 3 of 4 unseen periods (proxy max2)."""
import datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import market, research, lab
import lab_oos as O
import lab_oos_sp500 as W
from lab_washoos import tilt, gap, MODES

SEASON_MONTHS = (1, 4, 7, 10)
START_DAY, END_DAY = 11, 20
CYCLE = 91                                          # days in a quarter: shifted calendars 1..90 are the null

def in_season(date, offset=0):
    """True from the 11th of Jan/Apr/Jul/Oct to the 20th of the next month; `offset` shifts the calendar later by days."""
    d = datetime.date.fromisoformat(date[:10]) - datetime.timedelta(days=offset)
    if d.month in SEASON_MONTHS: return d.day >= START_DAY
    return d.month - 1 in SEASON_MONTHS and d.day <= END_DAY

def flag(T, offset=0):
    return [dict(t, season=in_season(t["t"], offset)) for t in T]

def offset_rank(T):
    """(real gap in-season minus off-season, share of shifted calendars whose |gap| is smaller)."""
    real = gap(flag(T), "season")
    null = [gap(flag(T, k), "season") for k in range(1, CYCLE)]
    null = [g for g in null if g is not None]
    return real, sum(abs(g) < abs(real) for g in null) / len(null)

def books(raw):
    """name -> portfolio trades (the size rules scale pnl of the flat book's trades, as challenger does)."""
    T = flag(raw)
    flat = O.taken(T)
    out = {"flat (champion)": flat["trades"],
           "P1 1.25x off / 0.75x in": tilt(flat["trades"], "season", 0.75, 1.25),
           "1.25x in / 0.75x off": tilt(flat["trades"], "season", 1.25, 0.75),
           "V2 skip in-season": O.taken([t for t in T if not t["season"]])["trades"],
           "V3 only in-season": O.taken([t for t in T if t["season"]])["trades"]}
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
        print(f"  in season    {O.line([t for t in T if t['season']])}\n  off season   {O.line([t for t in T if not t['season']])}")
        print(f"  gap in-off {g:+.3f} points; larger than {100 * r:.0f}% of shifted calendars")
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
    print(f"  in season    {O.line([t for t in T if t['season']])}\n  off season   {O.line([t for t in T if not t['season']])}")
    print(f"  gap in-off {g:+.3f} points; larger than {100 * r:.0f}% of shifted calendars")
    show("portfolio (PF/n per year)", real, [(y, y, y) for y in ("2021", "2022", "2023", "2024", "2025")])

def main(data):
    k, _, _ = O.calibrate()
    cache_sectors = dict(market.SECTOR_OF)
    long_sample(data, k)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(cache_sectors)
    cache_sample()

if __name__ == "__main__":
    main(sys.argv[1])
