"""Daily round 2026-12-15: SECTOR GATE WHEN THE INDEX GATE IS OFF. With the index at or below its 200-day average the champion
takes nothing. Do its other filters still work for stocks whose SECTOR is above its own 200-day average? Own idea. Backtest only.
Long sample first (498 S&P 500 stocks 1990-2015, run 208's close-only proxy; sector = equal-weight index of its GICS members,
which includes 2000-02 and 2008-09), then the price cache 2021-25 with the real sector ETFs (2026 sealed).
    python3 lab_secgate.py DATA      (DATA as in lab_oos_sp500.py, not committed)
Fixed before the first run. "added" = signals passing every champion filter except the index gate, on gate-off days.
P1 sector above its 200d; V2 P1 and sector 60d return above the index's; V3 mirror control: sector at or below its 200d.
PASS only if, on the unseen years and in all 3 exit proxies, (a) added P1 signals have PF >= 1.3 and a higher average trade than
added V3 signals and (b) the champion + P1 portfolio has PF >= the champion's and a larger trade sum."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import market, lab
import lab_oos as O
import lab_oos_sp500 as W
from lab_washoos import MODES

def ew_index(series, min_members=5):
    """(dates, closes) of an equal-weight daily-rebalanced index over [(dates, closes), ...]."""
    tot = {}
    for d, c in series:
        for i in range(1, len(c)):
            a = tot.get(d[i], (0.0, 0)); tot[d[i]] = (a[0] + c[i] / c[i - 1] - 1, a[1] + 1)
    dates, out, level = [], [], 100.0
    for day in sorted(tot):
        s, n = tot[day]
        if n < min_members: continue
        level *= 1 + s / n; dates.append(day); out.append(level)
    return dates, out

def states(dates, c, idx=None, n=200, rs=60):
    """date -> (above own n-day average, rs-day return above the index's). idx: date -> index close. Uses that day's close only."""
    out = {}
    for i, d in enumerate(dates):
        if i < n - 1: continue
        above = c[i] > sum(c[i - n + 1:i + 1]) / n
        strong = bool(idx) and d in idx and dates[i - rs] in idx and c[i] / c[i - rs] > idx[d] / idx[dates[i - rs]]
        out[d] = (above, strong)
    return out

PICK = {"P1 sector>200d": lambda s: s[0], "V2 sector>200d and stronger than index": lambda s: s[0] and s[1],
        "V3 sector<=200d (control)": lambda s: not s[0]}

def pick(off, S, sector, rule):
    """the gate-off trades whose sector state passes the rule; unknown sector state is never taken."""
    out = []
    for t in off:
        s = S.get(sector.get(t["sym"]), {}).get(t["t"])
        if s is not None and PICK[rule](s): out.append(t)
    return out

def books(champ, off, S, sector):
    B = {"champion (index gate)": O.taken(champ)["trades"], "no gate at all (reference)": O.taken(champ + off)["trades"]}
    for rule in PICK: B["champion + " + rule] = O.taken(champ + pick(off, S, sector, rule))["trades"]
    return B

def show(champ, off, S, sector, periods, only=lambda T: T):
    print(f"  added signals, no portfolio limits:\n    {'all gate-off':40} {O.line(only(off))}")
    for rule in PICK: print(f"    {rule:40} {O.line(only(pick(off, S, sector, rule)))}")
    print(f"  portfolios (10% x 12, 4/day); sum = summed 10% trades, %; then PF/n per period")
    for name, T in books(champ, off, S, sector).items():
        per = " ".join(f"{lab.research.stat(x)['pf_pct'] if x else '-'}/{len(x)}" for x in (O.span(T, a, b) for _, a, b in periods))
        U = only(T)
        print(f"    {name:48} {O.line(U)} sum={sum(t['pnl_pct'] for t in U) * 0.10:6.1f} | {per}")

def long_sample(data, k):
    closes, sectors, idates, ic = W.load(data)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(sectors)
    AS = {s: O.build(d, c, k) for s, (d, c) in closes.items() if len(c) > 210}
    gate = O.gate_map(idates, ic); peers = W.peer_scores(AS, sectors); idx = dict(zip(idates, ic))
    S = {sec: states(*ew_index([(A["t"], A["c"]) for s, A in AS.items() if sectors.get(s) == sec]), idx) for sec in set(sectors.values())}
    unseen = lambda T: [t for t in T if W.unseen(t)]
    for mode in MODES:
        raw = [dict(s, score=peers.get((s["sym"], s["t"]), -999)) for s in O.signals(AS, gate, mode) if s["t"] >= W.START]
        champ = [s for s in raw if O.keep(s, O.FULL)]
        off = [s for s in raw if not s["gate"] and O.keep(s, dict(O.FULL, gate=False))]
        print(f"\n=== long sample, exit proxy {mode}; lines are unseen years, the period columns all years: {' '.join(n for n, _, _ in W.PERIODS)}")
        show(champ, off, S, sectors, W.PERIODS, unseen)

def cache_sample():
    import sweep, lab_breadth, lab_sector, lab_filteraudit as FA
    AS, ctx = sweep.load_all(); bars = lab.load_bars()
    ser = lambda s: ([b["t"] for b in bars[s]], [b["c"] for b in bars[s]])
    idx = dict(zip(*ser("SPY")))
    S = {e: states(*ser(e), idx) for e in market.SECTORS if e in bars}
    S = {e: {d[:10]: v for d, v in m.items()} for e, m in S.items()}
    raw = FA.raw_signals(AS, ctx, lab_breadth.breadth_series(AS), lab_sector.feats(AS))
    day = lambda T: [dict(t, t=t["t"][:10]) for t in T]
    champ = day(O.span(FA.build(AS, raw), "2021", "2025"))
    off = day(O.span(FA.build(AS, [s for s in raw if not s["gate"]], gate=None), "2021", "2025"))
    years = [(y, y, y) for y in ("2021", "2022", "2023", "2024", "2025")]
    print(f"\n=== price cache 2021-25, flat size, real sector ETFs ({len(S)}); columns: 2021..2025")
    show(champ, off, S, market.SECTOR_OF, years)

def main(data):
    k, _, _ = O.calibrate()
    cache_sectors = dict(market.SECTOR_OF)
    long_sample(data, k)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(cache_sectors)
    cache_sample()

if __name__ == "__main__":
    main(sys.argv[1])
