"""Lab run 213: the VIX (implied volatility) as a state for the champion (web idea). Backtest only, live files untouched.
Nagel (2012, "Evaporating Liquidity"): short-term reversal returns are predictable from the VIX and rise when it is high.
Earlier runs used SPY REALIZED volatility and the VIXY ETF, never the VIX index itself.
Data (not committed): VIX daily 1990 on, https://raw.githubusercontent.com/datasets/finance-vix/main/data/vix-daily.csv ;
the 1990-2015 sample of run 208 (see lab_oos_sp500.py).   python3 lab_vix.py VIX.csv [QRM_DATA_DIR]
Rules fixed before the first run, all read at the signal day's close. "on" = the state expected to pay more:
  H    VIX >= median of its last 250 closes
  L20  VIX >= 20
  S    VIX >= 1.10 x its 10d average (CVR3 / Connors "stretch")
  Q    VIX NOT above 1.15 x its 15d average (Quantitativo sizes longs DOWN on a VIX spike)
  P    variance premium (VIX - 20d realized vol of the index, annualized) >= its 250d median
Each state: (a) skip signals when off, (b) size 1.25x on / 0.75x off. 10 variants."""
import csv, math, os, random, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

LOOK, MIN_HIST = 250, 120
STATES = ("H", "L20", "S", "Q", "P")

def load_vix(path):
    """sorted [(date, close)]."""
    with open(path, encoding="utf-8") as f:
        return sorted((r["DATE"], float(r["CLOSE"])) for r in csv.DictReader(f) if r["CLOSE"])

def over_median(x, k):
    past = x[max(0, k - LOOK + 1):k + 1]
    if len(past) < MIN_HIST: return None
    return x[k] >= statistics.median(past)

def realized(closes, n=20):
    """annualized n-day realized vol in percent, per index; None until n returns exist."""
    r = [0.0] + [closes[i] / closes[i - 1] - 1 for i in range(1, len(closes))]
    return [statistics.pstdev(r[i - n + 1:i + 1]) * math.sqrt(252) * 100 if i >= n else None for i in range(len(closes))]

def states(vix, idates, iclose):
    """{state: {date: True/False}}; a day without enough history is absent. Nothing after the day is used."""
    d = [t for t, _ in vix]; v = [x for _, x in vix]; out = {k: {} for k in STATES}
    for i, day in enumerate(d):
        h = over_median(v, i)
        if h is not None: out["H"][day] = h
        out["L20"][day] = v[i] >= 20
        if i >= 9: out["S"][day] = v[i] >= 1.10 * sum(v[i - 9:i + 1]) / 10
        if i >= 14: out["Q"][day] = not v[i] > 1.15 * sum(v[i - 14:i + 1]) / 15
    at = dict(vix); rv = realized(iclose)
    pdays = [t for t, r in zip(idates, rv) if r is not None and t in at]
    prem = [at[t] - r for t, r in zip(idates, rv) if r is not None and t in at]
    for k, day in enumerate(pdays):
        h = over_median(prem, k)
        if h is not None: out["P"][day] = h
    return out

def placebo(days, series, sig_days, pnl, draws=1000, seed=213):
    """real (mean on - mean off) and the share of circularly shifted state series that do at least as well."""
    at = {d: i for i, d in enumerate(days)}
    def gap(off):
        a, b = [], []
        for d, p in zip(sig_days, pnl):
            if d in at: (a if series[days[(at[d] + off) % len(days)]] else b).append(p)
        return statistics.mean(a) - statistics.mean(b) if a and b else 0.0
    real = gap(0); rng = random.Random(seed)
    return real, sum(gap(rng.randrange(60, len(days) - 60)) >= real for _ in range(draws)) / draws

def cache_part(ST, vix):
    import lab, sweep, challenger
    from lab_52wh import row
    from lab_dipthermo import clip_tilt
    AS, ctx = sweep.load_all()
    T0 = challenger.live_like(AS, ctx); flat = challenger.live_like(AS, ctx, tilt=False)
    T = [dict(t, _flat=f["pnl_pct"], **{k: ST[k].get(t["t"][:10]) for k in STATES}) for t, f in zip(T0, flat) if t["t"][:4] <= "2025"]
    kw, cut = challenger.DEF_PORT, "2025-01-01"
    early = lambda t: t["t"][:4] <= "2023"; late = lambda t: t["t"][:4] >= "2024"
    print(f"=== price cache, champion signals to 2025: {len(T)}; VIX to {vix[-1][0]}")
    row("CHAMPION", T, kw, cut); row("early ref", [t for t in T if early(t)], kw, cut); row("late ref", [t for t in T if late(t)], kw, cut)
    days = sorted(d for d, _ in vix if "2021" <= d[:4] <= "2025")
    for k in STATES:
        kd = [d for d in days if d in ST[k]]; seen = [t[k] for t in T if t[k] is not None]
        print(f"{k}: share of days on {statistics.mean(ST[k][d] for d in kd):.2f}, of signals {statistics.mean(seen):.2f} (no reading: {len(T) - len(seen)})")
        for nm, on in (("on", True), ("off", False)):
            for per, f in (("early", early), ("late", late)):
                g = [t["_flat"] for t in T if t[k] is on and f(t)]
                print(f"   {per:5} {nm:3} n={len(g):3} mean flat pnl={statistics.mean(g) if g else 0:.2f}")
        real, p = placebo(kd, ST[k], [t["t"][:10] for t in T], [t["_flat"] for t in T])
        print(f"   gap on-off {real:.2f} | share of shifted >= real {p:.2f}")
    E, RULES = {}, {}
    for k in STATES:
        RULES[f"{k} skip off"] = [t for t in T if t[k] is not False]
        RULES[f"{k} tilt"] = [dict(t, pnl_pct=clip_tilt(t["pnl_pct"], t["_flat"], t[k])) for t in T]
    for nm, R in RULES.items():
        E[nm] = row("early " + nm, [t for t in R if early(t)], kw, cut)["pf_pct"]
        row("late  " + nm, [t for t in R if late(t)], kw, cut); row("full  " + nm, R, kw, cut)
    print("EARLY PICK:", max(E, key=E.get), "| variants tried:", len(RULES))

def long_part(vix, data):
    import market, research
    import lab_oos as O, lab_oos_sp500 as W
    k, _, _ = O.calibrate()
    closes, sectors, idates, ic = W.load(data)
    market.SECTOR_OF.clear(); market.SECTOR_OF.update(sectors)          # this process only
    AS = {s: O.build(d, c, k) for s, (d, c) in closes.items() if len(c) > 210}
    gate = O.gate_map(idates, ic); ST = states(vix, idates, ic)
    days = sorted(d for d, _ in vix if "1991" <= d[:4] <= "2015")
    for mode in ("max2", "half_atr", "sma5"):
        S = [s for s in O.signals(AS, gate, mode) if s["t"] >= "1991" and O.keep(s, O.FULL)]
        print(f"\n=== 1991-2015, exit proxy {mode}: {len(S)} FULL signals")
        ref = O.taken(S); print(f"  {'champion filters':12} {O.line(ref['trades'])} ret={ref['ret_pct']} mdd={ref['mdd']}")
        for key in STATES:
            have = [s for s in S if s["t"] in ST[key]]
            on = [s for s in have if ST[key][s["t"]]]; off = [s for s in have if not ST[key][s["t"]]]
            per = []
            for n, a, b in W.PERIODS:
                x, y = O.span(on, a, b), O.span(off, a, b)
                per.append(f"{n} {statistics.mean(t['pnl_pct'] for t in x) if x else 0:.2f}({len(x)})/{statistics.mean(t['pnl_pct'] for t in y) if y else 0:.2f}({len(y)})")
            real, p = placebo([d for d in days if d in ST[key]], ST[key], [s["t"] for s in S], [s["pnl_pct"] for s in S])
            P = O.taken([s for s in S if ST[key].get(s["t"]) is not False])
            tilt = O.taken([dict(s, pnl_pct=s["pnl_pct"] * (1.0 if s["t"] not in ST[key] else 1.25 if ST[key][s["t"]] else 0.75)) for s in S])
            print(f"  {key:3} on  {O.line(on)}\n      off {O.line(off)}\n      gap {real:.2f} shifted>=real {p:.2f} | avg on/off by period: " + "; ".join(per))
            for nm, R in (("skip off", P), ("tilt", tilt)):
                print(f"      {nm:8} {O.line(R['trades'])} ret={R['ret_pct']} mdd={R['mdd']} | PF/n by period {W.period_pf(R['trades'])}")

def main(argv):
    vix = load_vix(argv[0])
    import lab
    spy = [b for b in lab.load_bars()["SPY"] if b["t"][:4] >= "2020"]      # drop the stray 2018 bar (run 207)
    cache_part(states(vix, [b["t"][:10] for b in spy], [b["c"] for b in spy]), vix)
    if argv[1:]: long_part(vix, argv[1])

if __name__ == "__main__":
    main(sys.argv[1:])
