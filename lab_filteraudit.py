"""Lab run 99 (2026-11-29): AUDIT of every live filter on the live-like signal set (all filters first, no pre-filter cooldown; run 97).
Leave-one-out, threshold neighbours, choose-on-2021-23 / check-on-2024-25, and a random-thinning placebo. Own idea. Backtest only."""
import datetime, random
import lab, sweep, challenger, research
import portfolio_test as PT
from sweep import sim, trend_ok
from lab_52wh import row
from lab_breadth import breadth_series
from lab_sector import feats
from lab_zscore import zreg
from lab_trigabl import fires

LIVE = dict(trend="s50_200", gate="spy200", breadth=0.10, vol=1.75, z=-1.5, hold=7, stop=4.0)

def passes(f, trend_good, gate_good, breadth, vol, z):
    """f: filter settings (None switches a filter off); the rest are the facts of one raw signal."""
    if f["trend"] and not trend_good: return False
    if f["gate"] and not gate_good: return False
    if f["breadth"] is not None and breadth < f["breadth"]: return False
    if f["vol"] is not None and (vol is None or vol < f["vol"]): return False
    return f["z"] is None or z < f["z"]

def raw_signals(AS, ctx, B, F):
    """every A/E/F trigger day with its filter facts; the trigger rules themselves already sit on top of an uptrend in live."""
    out = []
    for sym, A in AS.items():
        for i in range(205, len(A["c"]) - 2):
            if not fires(A, i, "live:AEF"): continue
            d = A["t"][i]
            out.append(dict(sym=sym, i=i, d=d, s5200=trend_ok(A, i, "long", "s50_200"), s200=trend_ok(A, i, "long", "s200"),
                            gate=challenger.gate2(ctx, d, "long", "spy200"), breadth=B.get(d[:10], (0, 0))[0],
                            vol=challenger.vol60(A, i), z=zreg(A, i, 20), score=-F.get((sym, d), {}).get("m3", 0)))
    return out

def build(AS, raw, cache=None, **change):
    f = dict(LIVE, **change); out = []; cache = {} if cache is None else cache
    for s in raw:
        good = s["s200"] if f["trend"] == "s200" else s["s5200"]
        if not passes(f, good, s["gate"], s["breadth"], s["vol"], s["z"]): continue
        k = (s["sym"], s["i"], f["stop"], f["hold"])
        if k not in cache: cache[k] = sim(AS[s["sym"]], s["i"], "long", f["stop"], "prevhl", f["hold"])
        r = cache[k]
        if r: out.append(dict(r, sym=s["sym"], t_exit=r["te"], side="long", score=s["score"]))
    return out

def span(T, a, b): return [t for t in T if a <= t["t"][:4] <= b]

def port(T): return lab.portfolio(T, **challenger.DEF_PORT)

def draw(pool, n, by_day, rng):
    """random subset of about n signals: single signals, or whole entry days (signals cluster by day)."""
    if not by_day: return rng.sample(pool, min(n, len(pool)))
    days = {}
    for t in pool: days.setdefault(t["t"], []).append(t)
    keys = sorted(days); rng.shuffle(keys); out = []
    for k in keys:
        if len(out) >= n: break
        out += days[k]
    return out

def percentile(x, null): return round(100 * sum(v < x for v in null) / len(null), 1)

def placebo(live, pool, by_day, draws=1000, seed=7):
    """share of random thinnings of `pool` (to the size of `live`) that the real filter beats on PF, return and avg trade."""
    rng = random.Random(seed); real = port(live); N = []
    for _ in range(draws): N.append(port(draw(pool, len(live), by_day, rng)))
    return {k: percentile(real[k], [p[k] for p in N]) for k in ("pf_pct", "ret_pct", "avg_pct")} | {
        "null_med_pf": sorted(p["pf_pct"] for p in N)[draws // 2], "pf": real["pf_pct"]}

def flags_by_day():
    rank, ibs, vr = challenger.disp_rank(), challenger.spy_ibs(), challenger.spy_volratio()
    return lambda d: ((rank.get(d) or -1) >= .5, ibs.get(d, 1) < .3, vr.get(d, 0) >= 1.1)

def mult(flags, hi=1.25, lo=0.75):
    m = 1.0
    for on in flags: m *= hi if on else lo
    return max(.5, min(1.5, m))

def sized(T, mults):
    """size-weight pnl per trade (PF becomes size-weighted); mults: date -> multiplier."""
    return [dict(t, pnl_pct=t["pnl_pct"] * mults[t["t"]]) for t in T]

if __name__ == "__main__":
    AS, ctx = sweep.load_all(); last = lab.load_bars()["SPY"][-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    PT.gate_ok = challenger.gate2; B = breadth_series(AS); F = feats(AS)
    raw = raw_signals(AS, ctx, B, F); cache = {}
    print("data through", last, "raw A/E/F signals", len(raw))
    def show(name, T):
        row(name, T, challenger.DEF_PORT, cut)
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025")):
            if span(T, a, b): row("   " + lbl, span(T, a, b), challenger.DEF_PORT, cut)
            else: print("   " + lbl, "no trades")
    live = build(AS, raw, cache); show("LIVE-like", live)
    print("\n=== leave one filter out")
    LOO = [("no zreg", dict(z=None)), ("no vol60", dict(vol=None)), ("no breadth", dict(breadth=None)),
           ("no SPY>200d gate", dict(gate=None)), ("no stock trend filter", dict(trend=None)), ("trend: close>SMA200 only", dict(trend="s200"))]
    pools = {}
    for nm, ch in LOO:
        pools[nm] = build(AS, raw, cache, **ch); show(nm, pools[nm])
        keys = {(t["sym"], t["t"]) for t in live}
        X = [t for t in pools[nm] if (t["sym"], t["t"]) not in keys]
        if X: show("   removed-by-filter only", X)
    print("\n=== neighbours (one setting changed)")
    NB = [("z", [-1.0, -1.25, -1.75, -2.0]), ("vol", [1.25, 1.5, 2.0, 2.25]), ("breadth", [0.05, 0.15, 0.20]),
          ("hold", [5, 10]), ("stop", [3.0, 6.0])]
    for k, vals in NB:
        for v in vals: show(f"{k}={v}", build(AS, raw, cache, **{k: v}))
    print("\n=== same-day ranking: random order (500 draws) vs weakest-peer rank")
    rng = random.Random(3)
    for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025"), ("2021-25", "2021", "2025")):
        L = span(live, a, b); real = port(L); N = [port([dict(t, score=rng.random()) for t in L]) for _ in range(500)]
        print(lbl, {k: (real[k], sorted(p[k] for p in N)[250], percentile(real[k], [p[k] for p in N])) for k in ("pf_pct", "ret_pct")}, "(real, median random, percentile)")
    print("\n=== placebo: real filter vs random thinning of the pool without it (percentiles beaten)")
    for nm, ch in LOO[:5]:
        by_day = nm in ("no breadth", "no SPY>200d gate")
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025"), ("2021-25", "2021", "2025")):
            L, P = span(live, a, b), span(pools[nm], a, b)
            if len(P) <= len(L): print(nm, lbl, "pool adds nothing"); continue
            print(f"{nm:24} {lbl} live n={len(L)} pool n={len(P)}", "signals:", placebo(L, P, False), flush=True)
            if by_day: print(f"{'':24} {lbl} whole days:", placebo(L, P, True), flush=True)
    print("\n=== size tilt: each flag, all three, and day-shuffled multipliers")
    fl = flags_by_day(); days = sorted({t["t"] for t in live})
    show("flat", live)
    for nm, pick in (("dispersion only", (0,)), ("SPY IBS only", (1,)), ("SPY volume only", (2,)), ("all three (live)", (0, 1, 2))):
        M = {d: mult([fl(d[:10])[j] for j in pick]) for d in days}; show("tilt " + nm, sized(live, M))
        for lbl, a, b in (("2021-23", "2021", "2023"), ("2024-25", "2024", "2025"), ("2021-25", "2021", "2025")):
            L = span(live, a, b); ds = sorted({t["t"] for t in L}); real = port(sized(L, M)); rg = random.Random(11); N = []
            for _ in range(1000):
                v = [M[d] for d in ds]; rg.shuffle(v); N.append(port(sized(L, dict(zip(ds, v)))))
            # return per unit of average size, so a tilt cannot win just by betting more
            avg = sum(M[t["t"]] for t in L) / len(L)
            print(f"   shuffle {lbl}: avg size {avg:.2f}  beats PF {percentile(real['pf_pct'], [p['pf_pct'] for p in N])}%  ret {percentile(real['ret_pct'], [p['ret_pct'] for p in N])}%")
