"""Lab run 141 (2026-12-06): the ONE-TIME 2026 check pre-registered by run 140 (rebalancing-pressure state: SPY/IEF 60/40 book,
threshold signal averaged over bands 0..2.5%, "on" = stock weight < 60% at the signal day's close). Rule fixed in run 140:
drop the idea unless same-day "on" beats "off" in average % per trade on 2026 champion trades. Do not re-use to tune anything.
Backtest only. Needs bars_cache/bars.json.gz and cross.json.gz."""
import statistics
import lab, sweep, challenger
import portfolio_test as PT
import lab_rebal as R

def avg(v): return statistics.fmean(t["pnl_pct"] for t in v) if v else float("nan")
def pf(v): return lab.research.stat(v)["pf_pct"] if v else None

def main():
    days, rs, rb = R.load()
    th = R.threshold_signal(rs, rb)
    st = {d: x < 0 for d, x in zip(days, th)}
    lag = {days[i]: th[i - 1] < 0 for i in range(1, len(days))}
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    live = challenger.live_like(AS, ctx); flat = challenger.live_like(AS, ctx, tilt=False)
    print("data through", days[-1])
    for yr_a, yr_b, label in (("2021", "2026", "2021-25 (reproduction)"), ("2026", "2027", "2026 (sealed until now)")):
        F = [t for t in flat if yr_a <= t["t"][:4] < yr_b]; L = [t for t in live if yr_a <= t["t"][:4] < yr_b]
        P = lab.portfolio(L, **challenger.DEF_PORT); tk = P["trades"]
        print(f"== {label}: champion n={P['n']} win={P['win']} pf={P['pf_pct']} ret={P['ret_pct']} dd={P['mdd']}")
        for nm, state in (("same-day", st), ("previous close", lag)):
            for sn, T in (("all signals (flat)", F), ("taken by portfolio", tk)):
                on = [t for t in T if state.get(t["t"][:10])]; off = [t for t in T if state.get(t["t"][:10]) is False]
                print(f"  {nm:14} {sn:20} on n={len(on):3} avg={avg(on):6.2f}% pf={pf(on)} | off n={len(off):3} avg={avg(off):6.2f}% pf={pf(off)}")
            T2 = [dict(t, pnl_pct=t["pnl_pct"] * (1.25 if state.get(t["t"][:10]) else 0.75)) for t in tk]
            print(f"  {nm:14} tilt 1.25/0.75 on taken trades: PF {pf(T2)} (champion {pf(tk)}), size-weighted ret% {sum(t['pnl_pct'] for t in T2)/10:.1f} vs {sum(t['pnl_pct'] for t in tk)/10:.1f}")
    T = [t for t in flat if t["t"][:4] == "2026"]
    by = {}
    for t in T: by.setdefault(t["t"][:7], []).append(t)
    for m in sorted(by):
        on = [t for t in by[m] if st.get(t["t"][:10])]; off = [t for t in by[m] if st.get(t["t"][:10]) is False]
        print(f"  {m}: on n={len(on)} avg={avg(on):.2f} | off n={len(off)} avg={avg(off):.2f}")
    on = [t for t in T if st.get(t["t"][:10])]; off = [t for t in T if st.get(t["t"][:10]) is False]
    print("VERDICT", "PASS" if on and off and avg(on) > avg(off) else "FAIL (drop)", f"(n_on={len(on)}, n_off={len(off)})")

if __name__ == "__main__":
    main()
