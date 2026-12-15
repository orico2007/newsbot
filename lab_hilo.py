"""Lab run 223: NEW 52-WEEK HIGHS vs NEW 52-WEEK LOWS (StockCharts "High-Low Index") as a market state for the champion's dips.
Web idea: https://chartschool.stockcharts.com/table-of-contents/market-indicators/high-low-index
RHP = new highs / (new highs + new lows) x 100, HLI = 10-day average. The page: above 50 = bullish bias, favour oversold
signals; below 30 = strong downtrend; also HLI above / below its 20-day average. Backtest only.
Here a "new high" is a close at or above the previous 252 closes (same for lows), counted over the tested universe.
Long sample first (498 S&P 500 stocks 1990-2015, run 208's close-only proxy), then the price cache 2021-25 (2026 sealed).
    python3 lab_hilo.py DATA     (DATA as in lab_oos_sp500.py, not committed)
Fixed before the first run: P1 size 1.25x if HLI>=50 else 0.75x; V2 skip HLI<50; V3 skip HLI<30; V4 only HLI<50;
V5 size 1.25x if HLI > its 20-day average else 0.75x. Flags "bull" (HLI>=50) and "rising" (HLI>SMA20) are CONFIRMED only if on
the unseen years (run 208) (a) flagged minus unflagged average trade has the same sign in all 3 exit proxies, (b) that gap is
larger than 90% of circularly shifted copies of the state in at least 2, (c) the tilt towards the better side raises portfolio
PF in at least 3 of 4 unseen periods (proxy max2)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import market, research, lab
import lab_oos as O
import lab_oos_sp500 as W
from lab_washoos import tilt, gap, MODES

LOOK, SMOOTH, SIGNAL, SHIFTS = 252, 10, 20, 200

def extremes(c, look=LOOK):
    """per bar: +1 new high (close >= every one of the previous `look` closes), -1 new low, 0 neither / not enough history."""
    out = [0] * len(c)
    for i in range(look, len(c)):
        w = c[i - look:i]
        if c[i] >= max(w): out[i] = 1
        elif c[i] <= min(w): out[i] = -1
    return out

def hl_index(AS, smooth=SMOOTH, look=LOOK):
    """date -> HLI. A day with no new high and no new low repeats the previous reading. Uses no later days."""
    hi, lo, days = {}, {}, set()
    for A in AS.values():
        for i, (d, x) in enumerate(zip(A["t"], extremes(A["c"], look))):
            if i < look: continue
            days.add(d)
            if x == 1: hi[d] = hi.get(d, 0) + 1
            elif x == -1: lo[d] = lo.get(d, 0) + 1
    out, prev, recent = {}, None, []
    for d in sorted(days):
        n = hi.get(d, 0) + lo.get(d, 0)
        if n: prev = 100 * hi.get(d, 0) / n
        if prev is None: continue
        recent = (recent + [prev])[-smooth:]
        if len(recent) == smooth: out[d] = sum(recent) / smooth
    return out

def states(hli, signal=SIGNAL):
    """date -> dict(bull, weak, rising)."""
    days, out = sorted(hli), {}
    for i in range(signal - 1, len(days)):
        v = hli[days[i]]; avg = sum(hli[days[j]] for j in range(i - signal + 1, i + 1)) / signal
        out[days[i]] = dict(bull=v >= 50, weak=v < 30, rising=v > avg)
    return out

def flag(T, S):
    return [dict(t, **S[t["t"]]) for t in T if t["t"] in S]

def shift_rank(T, S, key, shifts=SHIFTS):
    """(real gap, share of circular shifts of the daily state series whose |gap| is smaller). Keeps the state's persistence."""
    days = sorted(S); vals = [S[d][key] for d in days]; pos = {d: i for i, d in enumerate(days)}
    real = gap([dict(t, f=S[t["t"]][key]) for t in T], "f")
    if real is None: return None, None                              # one side has no trades
    null, step = [], max(1, (len(days) - 120) // shifts)
    for k in range(60, len(days) - 60, step):
        g = gap([dict(t, f=vals[(pos[t["t"]] + k) % len(days)]) for t in T], "f")
        if g is not None: null.append(g)
    return real, sum(abs(g) < abs(real) for g in null) / len(null)

def books(T):
    flat = O.taken(T)["trades"]
    return {"flat (champion)": flat,
            "P1 1.25x HLI>=50 / 0.75x": tilt(flat, "bull"),
            "1.25x HLI<50 / 0.75x (mirror)": tilt(flat, "bull", 0.75, 1.25),
            "V2 skip HLI<50": O.taken([t for t in T if t["bull"]])["trades"],
            "V3 skip HLI<30": O.taken([t for t in T if not t["weak"]])["trades"],
            "V4 only HLI<50": O.taken([t for t in T if not t["bull"]])["trades"],
            "V5 1.25x HLI>SMA20 / 0.75x": tilt(flat, "rising")}

def total(T): return round(sum(t["pnl_pct"] for t in T) * 0.10, 1)

def show(label, T, periods):
    print(f"\n--- {label}")
    for name, B in books(T).items():
        per = " ".join(f"{research.stat(x)['pf_pct'] if x else '-'}/{len(x)}" for x in (O.span(B, a, b) for _, a, b in periods))
        print(f"  {name:30} {O.line(B)} sum={total(B):6} | {per}")

def report(T, S):
    for key in ("bull", "rising", "weak"):
        g, r = shift_rank(T, S, key)
        F = flag(T, S)
        if g is None:
            print(f"  {key:6}: on n={sum(t[key] for t in F)} of {len(F)}, one side empty"); continue
        print(f"  {key:6}: on {O.line([t for t in F if t[key]])} | off {O.line([t for t in F if not t[key]])} | gap {g:+.3f}, beats {100 * r:.0f}% of shifts")

def long_sample(data, k):
    closes, sectors, idates, ic = W.load(data)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(sectors)
    AS = {s: O.build(d, c, k) for s, (d, c) in closes.items() if len(c) > 210}
    gate = O.gate_map(idates, ic); peers = W.peer_scores(AS, sectors)
    S = states(hl_index(AS))
    S = {d: v for d, v in S.items() if W.START <= d <= "2015-12-31"}
    days = sorted(S)
    print(f"long sample days {len(days)}: HLI>=50 {sum(S[d]['bull'] for d in days)}, HLI<30 {sum(S[d]['weak'] for d in days)}, rising {sum(S[d]['rising'] for d in days)}")
    for mode in MODES:
        full = [dict(s, score=peers.get((s["sym"], s["t"]), -999)) for s in O.signals(AS, gate, mode) if s["t"] >= W.START]
        full = [s for s in full if O.keep(s, O.FULL) and s["t"] in S]
        pool = [s for s in full if W.unseen(s)]
        print(f"\n=== long sample, exit proxy {mode}: unseen signals {len(pool)}")
        report(pool, S)
        T = flag(full, S)
        for n, a, b in W.PERIODS:
            x = O.span(T, a, b)
            print(f"    {n:8} bull {O.line([t for t in x if t['bull']])} | not {O.line([t for t in x if not t['bull']])}")
        show(f"portfolio, {mode} (PF/n per period)", T, W.PERIODS)

def cache_sample():
    import sweep, challenger, lab_breadth, lab_sector, lab_filteraudit as FA
    AS, ctx = sweep.load_all()
    S = states(hl_index(AS))
    raw = FA.raw_signals(AS, ctx, lab_breadth.breadth_series(AS), lab_sector.feats(AS))
    real = O.span(FA.build(AS, raw), "2021", "2025")
    S = {d: v for d, v in S.items() if "2021" <= d[:4] <= "2025"}
    n = len(real); real = [t for t in real if t["t"] in S]    # most cached symbols start 2020-07: first state is 2021-09
    print(f"\nchampion signals {n}, of which {n - len(real)} fall before the first state ({min(S)}) and are left out of every row")
    print(f"\n=== price cache 2021-25 (real OHLC champion signals): {len(real)}")
    report(real, S)
    years = [(y, y, y) for y in ("2021", "2022", "2023", "2024", "2025")]
    show("portfolio, flat size (PF/n per year)", flag(real, S), years)
    live = flag(challenger.stack3cap(real), S)
    show("portfolio, on top of the live size tilt (PF/n per year; multipliers multiply, not re-clipped)", live, years)

def main(data):
    k, _, _ = O.calibrate()
    cache_sectors = dict(market.SECTOR_OF)
    long_sample(data, k)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(cache_sectors)
    cache_sample()

if __name__ == "__main__":
    main(sys.argv[1])
