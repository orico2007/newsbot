"""Lab run 224: SECTOR TRACK RECORD. Do champion dips pay more in the sectors where dips have been paying lately? Own idea.
Backtest only. For a signal on day d in sector s: record = average trade of the plain uptrend dips (close trigger + SPY>200d,
no other champion filter) of sector s that had CLOSED before d and within the window, minus the same average over all sectors.
Long sample first (498 S&P 500 stocks 1990-2015, run 208's close-only proxy, GICS sectors), then the price cache 2021-25
(2026 sealed; sectors = the live ETF buckets).
    python3 lab_sectorrec.py DATA     (DATA as in lab_oos_sp500.py, not committed)
Fixed before the first run: window 3 years, at least 30 closed trades in the sector (else neutral: size 1, never skipped).
P1 size 1.25x if record>0 else 0.75x; V2 skip record<0; V3 only record<0 (mirror); V4 skip if the sector's own average
(not relative) is <0; V5 = P1 with 5 years; V6 = P1 with 1 year. CONFIRMED only if on the unseen years (a) record>0 minus
record<0 average trade has the same sign in all 3 exit proxies, (b) that gap is larger than 90% of sector-label permutations
(each sector reads another sector's record) in at least 2, (c) P1 raises portfolio PF in at least 3 of 4 unseen periods."""
import bisect, datetime, os, random, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import market, lab
import lab_oos as O
import lab_oos_sp500 as W
from lab_washoos import MODES

YEARS, MIN_N, PERMS = 3, 30, 200

def ordinal(d): return datetime.date.fromisoformat(d[:10]).toordinal()

class Record:
    """closed past trades per sector, as prefix sums over exit date."""
    def __init__(self, trades, sector):
        by = {}
        for t in trades:
            x = (ordinal(t["te"]), t["pnl_pct"])
            by.setdefault(sector.get(t["sym"]), []).append(x); by.setdefault("*", []).append(x)
        self.ix = {}
        for k, v in by.items():
            v.sort(); cum = [0.0]
            for _, p in v: cum.append(cum[-1] + p)
            self.ix[k] = ([d for d, _ in v], cum)

    def stat(self, key, day, years):
        """(n, mean) of trades that exited strictly before `day` and no more than `years` earlier."""
        days, cum = self.ix.get(key, ([], [0.0]))
        hi = bisect.bisect_left(days, day); lo = bisect.bisect_left(days, day - int(365.25 * years))
        n = hi - lo
        return n, ((cum[hi] - cum[lo]) / n if n else None)

    def get(self, sec, date, years=YEARS, min_n=MIN_N):
        """(relative record, absolute record) or (None, None) when the sector has too few closed trades."""
        day = ordinal(date); n, m = self.stat(sec, day, years)
        if n < min_n: return None, None
        return m - self.stat("*", day, years)[1], m

def flag(T, R, sector, years=YEARS, remap=None):
    out = []
    for t in T:
        s = sector.get(t["sym"]); rel, ab = R.get(remap.get(s, s) if remap else s, t["t"], years)
        out.append(dict(t, rel=rel, ab=ab))
    return out

def tilt(T):
    f = lambda t: 1.0 if t["rel"] is None else 1.25 if t["rel"] > 0 else 0.75
    return [dict(t, pnl_pct=t["pnl_pct"] * f(t), R=t["R"] * f(t)) for t in T]

def gap(T):
    a = [t["pnl_pct"] for t in T if t["rel"] is not None and t["rel"] > 0]
    b = [t["pnl_pct"] for t in T if t["rel"] is not None and t["rel"] <= 0]
    return statistics.mean(a) - statistics.mean(b) if a and b else None

def perm_rank(T, R, sector, years=YEARS, draws=PERMS, seed=224):
    """(real gap, share of sector-label permutations with a smaller gap; one-sided: record is supposed to help)."""
    real = gap(flag(T, R, sector, years))
    secs = sorted({sector.get(t["sym"]) for t in T}, key=str); rng = random.Random(seed); null = []
    while len(null) < draws:
        p = secs[:]; rng.shuffle(p)
        if p == secs: continue
        g = gap(flag(T, R, sector, years, dict(zip(secs, p))))
        if g is not None: null.append(g)
    return real, sum(g < real for g in null) / len(null)

def books(T, R, sector, base_flat=None):
    F = flag(T, R, sector)
    flat = O.taken(F)["trades"] if base_flat is None else base_flat
    take = lambda keep: O.taken([t for t in F if keep(t)])["trades"]
    return {"flat (champion)": flat,
            "P1 1.25x rec>0 / 0.75x": tilt(flat),
            "V2 skip rec<0": take(lambda t: t["rel"] is None or t["rel"] > 0),
            "V3 only rec<0": take(lambda t: t["rel"] is not None and t["rel"] <= 0),
            "V4 skip sector avg<0": take(lambda t: t["ab"] is None or t["ab"] > 0),
            "V5 P1, 5 years": tilt(flag(flat, R, sector, 5)),
            "V6 P1, 1 year": tilt(flag(flat, R, sector, 1))}

def total(T): return round(sum(t["pnl_pct"] for t in T) * 0.10, 1)

def show(label, B, periods):
    print(f"\n--- {label}")
    for name, T in B.items():
        per = " ".join(f"{lab.research.stat(x)['pf_pct'] if x else '-'}/{len(x)}" for x in (O.span(T, a, b) for _, a, b in periods))
        print(f"  {name:24} {O.line(T)} sum={total(T):6} | {per}")

def report(pool, R, sector):
    F = flag(pool, R, sector)
    have = [t for t in F if t["rel"] is not None]
    print(f"  signals {len(F)}, with a record {len(have)}\n  rec>0  {O.line([t for t in have if t['rel'] > 0])}\n  rec<=0 {O.line([t for t in have if t['rel'] <= 0])}")
    for y in (3, 5, 1):
        g, r = perm_rank(pool, R, sector, y)
        print(f"  {y}y window: gap {g:+.3f} points, larger than {100 * r:.0f}% of sector permutations")

def persistence(T, sector, min_n=15):
    """correlation, over (sector, year) pairs, of this year's sector-minus-all average with next year's."""
    by, yr = {}, {}
    for t in T:
        y = int(t["t"][:4]); by.setdefault((sector.get(t["sym"]), y), []).append(t["pnl_pct"]); yr.setdefault(y, []).append(t["pnl_pct"])
    rel = {k: statistics.mean(v) - statistics.mean(yr[k[1]]) for k, v in by.items() if len(v) >= min_n}
    pairs = [(v, rel[(s, y + 1)]) for (s, y), v in rel.items() if (s, y + 1) in rel]
    if len(pairs) > 5:
        print(f"  year-to-year persistence of a sector's relative dip result: corr {statistics.correlation(*zip(*pairs)):+.2f} over {len(pairs)} sector-years")

def long_sample(data, k):
    closes, sectors, idates, ic = W.load(data)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(sectors)
    AS = {s: O.build(d, c, k) for s, (d, c) in closes.items() if len(c) > 210}
    gate = O.gate_map(idates, ic); peers = W.peer_scores(AS, sectors)
    for mode in MODES:
        raw = [dict(s, score=peers.get((s["sym"], s["t"]), -999)) for s in O.signals(AS, gate, mode)]
        base = [s for s in raw if O.keep(s, O.VARIANTS[0][1])]
        R = Record(base, sectors)
        full = [s for s in raw if O.keep(s, O.FULL) and s["t"] >= W.START]
        pool = [s for s in full if W.unseen(s)]
        print(f"\n=== long sample, exit proxy {mode}: record trades {len(base)}, unseen champion signals {len(pool)}")
        persistence([s for s in base if s["t"] >= W.START], sectors)
        report(pool, R, sectors)
        show(f"portfolio, {mode} (all years; PF/n per period)", books(full, R, sectors), W.PERIODS)

def cache_sample():
    import sweep, challenger, lab_breadth, lab_sector, lab_filteraudit as FA
    AS, ctx = sweep.load_all()
    raw = FA.raw_signals(AS, ctx, lab_breadth.breadth_series(AS), lab_sector.feats(AS))
    base = FA.build(AS, raw, breadth=None, vol=None, z=None)
    R = Record(base, market.SECTOR_OF)
    real = O.span(FA.build(AS, raw), "2021", "2025")
    print(f"\n=== price cache 2021-25: record trades {len(base)}, champion signals {len(real)}")
    report(real, R, market.SECTOR_OF)
    years = [(y, y, y) for y in ("2021", "2022", "2023", "2024", "2025")]
    show("portfolio, flat size (PF/n per year)", books(real, R, market.SECTOR_OF), years)
    live = O.taken(flag(challenger.stack3cap(real), R, market.SECTOR_OF))["trades"]
    show("portfolio, on top of the live size tilt (multipliers multiply, not re-clipped)", books(real, R, market.SECTOR_OF, live), years)

def clipped(T):
    """P1 on top of the live size tilt, total multiplier clipped to 0.5-1.5x as live does. T: live-tilted trades with _flat and rel."""
    from lab_dipthermo import clip_tilt
    return [t if t["rel"] is None else dict(t, pnl_pct=clip_tilt(t["pnl_pct"], t["_flat"], t["rel"] > 0)) for t in T]

def live_trades(AS, ctx):
    import challenger, lab_breadth, lab_sector, lab_filteraudit as FA
    raw = FA.raw_signals(AS, ctx, lab_breadth.breadth_series(AS), lab_sector.feats(AS))
    R = Record(FA.build(AS, raw, breadth=None, vol=None, z=None), market.SECTOR_OF)
    flat = FA.build(AS, raw)
    live = [dict(t, _flat=f["pnl_pct"]) for t, f in zip(challenger.stack3cap(flat), flat)]
    return flag(live, R, market.SECTOR_OF)

def variant(AS, ctx):
    """challenger.py row (frozen): 3-year sector record, 1.25x if above all sectors else 0.75x, clipped with the live tilt."""
    return clipped(live_trades(AS, ctx))

def check_2026():
    """one-time look at the frozen P1 on the sealed year."""
    import sweep
    AS, ctx = sweep.load_all()
    T = live_trades(AS, ctx)
    for label, a in (("2021-25", ("2021", "2025")), ("2026", ("2026", "2026")), ("2021-26", ("2021", "2026"))):
        X = O.span(T, *a)
        for name, V in (("champion", X), ("P1 clipped", clipped(X))):
            P = O.taken(V)
            print(f"{label:8} {name:11} {O.line(P['trades'])} ret={P['ret_pct']} mdd={P['mdd']}")
    X = O.span(T, "2026", "2026")
    for name, v in (("rec>0", [t for t in X if t["rel"] is not None and t["rel"] > 0]), ("rec<=0", [t for t in X if t["rel"] is not None and t["rel"] <= 0])):
        print(f"2026 flat size {name:7} {O.line([dict(t, pnl_pct=t['_flat']) for t in v])}")

def main(data):
    if data == "2026": return check_2026()
    k, _, _ = O.calibrate()
    cache_sectors = dict(market.SECTOR_OF)
    long_sample(data, k)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(cache_sectors)
    cache_sample()

if __name__ == "__main__":
    main(sys.argv[1])
