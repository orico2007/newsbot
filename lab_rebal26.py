"""Lab run 141: the ONE-TIME 2026 check pre-registered by run 140 (pension rebalancing pressure as a conditioner of the live
setup). Rule written by run 140: on 2026 champion trades compare "threshold < 0 at the signal close" on vs off, and the
x1.25/0.75 tilt, same-day and previous-close; DROP the idea unless same-day "on" beats "off" in average % per trade.
Surviving only keeps it a watch item (the previous-close and clipped forms failed on 2021-25). Do not re-use 2026 to tune
anything. Backtest only. Needs bars_cache/bars.json.gz and cross.json.gz."""
import random, statistics
import lab, sweep, challenger
import portfolio_test as PT
import lab_rebal as R

def mean(v): return statistics.fmean(v) if v else None

def verdict(on, off):
    """on / off: flat % per trade lists. An empty side cannot show that 'on' beats 'off'."""
    if not on or not off: return "DROP"
    return "SURVIVES" if mean(on) > mean(off) else "DROP"

def gap_bootstrap(trades, state, draws=4000, seed=0):
    """diagnostic (not part of the verdict): resample signal DAYS; return (gap, 5th, 95th pct, share of draws <= 0)."""
    D = {}
    for t in trades: D.setdefault(t["t"][:10], []).append(t["pnl_pct"])
    keys = sorted(D); rnd = random.Random(seed); G = []
    def gap(ks):
        on = [p for k in ks if state[k] for p in D[k]]; off = [p for k in ks if not state[k] for p in D[k]]
        return mean(on) - mean(off) if on and off else None
    for _ in range(draws):
        g = gap(rnd.choices(keys, k=len(keys)))
        if g is not None: G.append(g)
    G.sort()
    return gap(keys), G[len(G) // 20], G[-len(G) // 20 - 1], sum(g <= 0 for g in G) / len(G)

def states(days, th):
    """{day: stocks underweight at that close}, and the same read from the previous close."""
    same = {d: x < 0 for d, x in zip(days, th)}
    prev = {days[i]: th[i - 1] < 0 for i in range(1, len(days))}
    return same, prev

def tilt(trades, state):
    return [dict(t, pnl_pct=t["pnl_pct"] * (1.25 if state.get(t["t"][:10]) else 0.75)) for t in trades]

def main():
    days, rs, rb = R.load()
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    live = challenger.live_like(AS, ctx); flat = challenger.live_like(AS, ctx, tilt=False)
    same, prev = states(days, R.threshold_signal(rs, rb))
    pf = lambda v: lab.research.stat(v)["pf_pct"] if v else None
    flat_pnl = {(t["sym"], t["t"]): t["pnl_pct"] for t in flat}
    print("data through", days[-1])
    for label, a, b in (("reproduction 2021-25", "2021", "2026"), ("2026 CHECK", "2026", "2027")):
        T = [t for t in live if a <= t["t"][:4] < b]
        assert all(t["t"][:10] in same and t["t"][:10] in prev for t in T), "missing bond data on a signal day"
        P = lab.portfolio(T, **challenger.DEF_PORT); taken = P["trades"]
        raw = [dict(t, pnl_pct=flat_pnl[(t["sym"], t["t"])]) for t in taken]
        F = lab.portfolio([t for t in flat if a <= t["t"][:4] < b], **challenger.DEF_PORT)
        print(f"== {label}")
        print(f"  champion (live tilt) n={P['n']} win={P['win']} pf={P['pf_pct']} ret={P['ret_pct']} dd={P['mdd']}")
        print(f"  champion (flat)      n={F['n']} win={F['win']} pf={F['pf_pct']} ret={F['ret_pct']} dd={F['mdd']}")
        for name, st in (("same-day", same), ("previous close", prev)):
            on = [t for t in raw if st[t["t"][:10]]]; off = [t for t in raw if not st[t["t"][:10]]]
            for side, v in (("on", on), ("off", off)):
                x = [t["pnl_pct"] for t in v]
                print(f"  {name:14} {side:3} n={len(v):3} days={len({t['t'][:10] for t in v}):3} "
                      f"avg={mean(x) if x else float('nan'):+.2f}% win={100 * mean([p > 0 for p in x]) if x else float('nan'):.1f} pf={pf(v)}")
            Q = lab.portfolio(tilt(T, st), **challenger.DEF_PORT)
            mult = [1.25 if st[t["t"][:10]] else 0.75 for t in taken]
            print(f"  {name:14} tilt on champion: n={Q['n']} pf={Q['pf_pct']} ret={Q['ret_pct']} dd={Q['mdd']} avg size x{mean(mult):.2f}")
            if a == "2026" and name == "same-day":
                print("  PRE-REGISTERED VERDICT:", verdict([t["pnl_pct"] for t in on], [t["pnl_pct"] for t in off]))
        g, lo, hi, p0 = gap_bootstrap(raw, same)
        print(f"  day bootstrap of same-day on-off gap: {g:+.2f}% (5..95% {lo:+.2f}..{hi:+.2f}), share<=0 {p0:.2f}")
        if a == "2026":
            M = sorted({t["t"][:7] for t in raw})
            for m in M:
                v = [t for t in raw if t["t"][:7] == m]
                on = [t["pnl_pct"] for t in v if same[t["t"][:10]]]; off = [t["pnl_pct"] for t in v if not same[t["t"][:10]]]
                print(f"    {m}: on {len(on):2} avg {mean(on) if on else 0:+.2f} | off {len(off):2} avg {mean(off) if off else 0:+.2f}")

if __name__ == "__main__":
    main()
