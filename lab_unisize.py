"""Lab run 245: does a BIGGER UNIVERSE help the champion? The book is only about 4% invested, so more names could mean more
dips at the same quality. Run 208 ran 498 S&P 500 stocks but never compared that with a universe the size of the live one.
Own idea. Backtest only.
Data and rules are run 208's (lab_oos_sp500.py): close-only champion proxy, 1990-2015, survivors (end-2015 members), so only
the comparison BETWEEN universe sizes means anything. Portfolio and drawdown are lab_sizestress.simulate (marked to market,
10% a trade, 12 slots, 4 a day, sector cap 2, 90% gross cap, 2% daily-loss halt). Breadth and peer rank are recomputed inside
each universe. Sizes below the full list are random draws with the full list's sector mix.
    python3 lab_unisize.py DATA     (DATA = folder with SP500*.rda)"""
import random, statistics, sys
from collections import defaultdict
import market, lab_sizestress as Z
import lab_oos as O, lab_oos_sp500 as S

# all fixed before the first run
SIZES, DRAWS, SEED = (60, 125, 250), 40, 245
MODES = ("max2", "half_atr", "sma5")            # max2 is primary
CAPACITY = (("all names, 8 a day", dict(per_day=8), 10), ("all names, 20 slots x 6%, 8 a day", dict(slots=20, per_day=8), 6))

def draw(sectors, syms, n, rng):
    """n symbols with the sector mix of `syms` (largest remainders get the leftover places)."""
    groups = defaultdict(list)
    for s in sorted(syms): groups[sectors.get(s)].append(s)
    quota = {g: n * len(v) / len(syms) for g, v in groups.items()}
    take = {g: int(q) for g, q in quota.items()}
    for g in sorted(quota, key=lambda g: (-(quota[g] - take[g]), str(g)))[:n - sum(take.values())]: take[g] += 1
    return [s for g in sorted(groups, key=str) for s in rng.sample(groups[g], take[g])]

def universe(AS, sectors, gate, mode):
    """full-filter champion signals of one universe, ranked by weakest peers."""
    peers = S.peer_scores(AS, sectors)
    return [dict(s, score=peers.get((s["sym"], s["t"]), -999), px=AS[s["sym"]]["px"][s["t"]])
            for s in O.signals(AS, gate, mode) if s["t"] >= S.START and O.keep(s, O.FULL)]

def measure(T, price, cal, size=10, **kw):
    R = Z.simulate(T, price, cal, size, **kw); s = Z.stats(R); Y = Z.by_year(R)
    s["per_year"] = s["n"] / (len(cal) / 252); s["signals"] = len(T)
    s["years"] = Y
    s["green"] = sum(r > 0 for r, _ in Y.values()); s["worst_year"] = min(r for r, _ in Y.values())
    s["pf_periods"] = [Z.pf([t for t in R["taken"] if a <= t["t"][:4] <= b]) for _, a, b in S.PERIODS]
    s["ret_periods"] = []
    end = R["curve"][0]
    for _, a, b in S.PERIODS:
        v = [x for d, x in zip(R["days"], R["curve"][1:]) if a <= d[:4] <= b]
        s["ret_periods"].append((v[-1] / end - 1) * 100); end = v[-1]
    s["last"] = Y[max(Y)]
    return s

KEYS = ("per_year", "win", "pf", "cagr", "mdd", "ratio", "inv", "day", "green", "worst_year")

def row(name, runs):
    med = lambda k: statistics.median(r[k] for r in runs)
    q = lambda k, p: sorted(r[k] for r in runs)[int(p * (len(runs) - 1))]
    extra = f"  [PF {q('pf', .05):.2f}-{q('pf', .95):.2f}, CAGR {q('cagr', .05):.1f}-{q('cagr', .95):.1f}]" if len(runs) > 1 else ""
    per = " ".join(f"{statistics.median(r['pf_periods'][i] for r in runs):.2f}" for i in range(len(S.PERIODS)))
    ret = " ".join(f"{statistics.median(r['ret_periods'][i] for r in runs):.0f}" for i in range(len(S.PERIODS)))
    last = f"{statistics.median(r['last'][0] for r in runs):.1f}%/{statistics.median(r['last'][1] for r in runs):.2f}"
    print(f"  {name:34} | {med('per_year'):6.1f} {med('win'):5.1f} {med('pf'):5.2f} {med('cagr'):5.2f} {med('mdd'):5.1f} {med('ratio'):5.2f} "
          f"{med('inv'):5.1f} {med('day'):5.1f} {med('green'):4.0f} {med('worst_year'):6.1f} | {per} | {ret} | {last}{extra}", flush=True)

def main(data):
    k, _, _ = O.calibrate()
    closes, sectors, idates, ic = S.load(data)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(sectors)
    AS = {s: O.build(d, c, k) for s, (d, c) in closes.items() if len(c) > 210}
    price = {s: dict(zip(A["t"], A["c"])) for s, A in AS.items()}
    for s, A in AS.items(): A["px"] = price[s]
    gate = O.gate_map(idates, ic); cal = [d for d in idates if d >= S.START]
    print(f"{len(AS)} stocks, {cal[0]}..{cal[-1]} ({len(cal) / 252:.0f} years); periods {' '.join(n for n, _, _ in S.PERIODS)}")
    for mode in MODES:
        print(f"\n=== exit proxy {mode} (medians over draws; [5th-95th percentile])")
        print(f"  {'universe':34} | tr/yr  win%    PF  CAGR mtmDD  C/DD  inv% worstD green worstYr | PF by period | return % by period | 2015 ret/PF")
        for n in SIZES:
            rng = random.Random(SEED + n); runs = []
            for _ in range(DRAWS):
                sub = {s: AS[s] for s in draw(sectors, AS, n, rng)}
                runs.append(measure(universe(sub, sectors, gate, mode), price, cal))
            row(f"{n} names ({DRAWS} draws)", runs)
        T = universe(AS, sectors, gate, mode)
        full = measure(T, price, cal)
        row(f"all {len(AS)} names", [full])
        if mode == "max2":
            for name, kw, size in CAPACITY: row(name, [measure(T, price, cal, size, **kw)])
            print("  year: equity return % / PF, all names: " + "  ".join(f"{y} {r}/{p}" for y, (r, p) in full["years"].items()))
            rng = random.Random(SEED + 125)
            runs = [measure(universe({s: AS[s] for s in draw(sectors, AS, 125, rng)}, sectors, gate, mode), price, cal) for _ in range(DRAWS)]
            print("  year: median return % / PF, 125 names:  " + "  ".join(
                f"{y} {statistics.median(r['years'][y][0] for r in runs):.1f}/{statistics.median(r['years'][y][1] for r in runs):.2f}" for y in full["years"]))
            print(f"  draws of 125 with a higher PF than all names: {sum(r['pf'] > full['pf'] for r in runs)}/{DRAWS}; higher CAGR: {sum(r['cagr'] > full['cagr'] for r in runs)}/{DRAWS}")

if __name__ == "__main__":
    main(sys.argv[1])
