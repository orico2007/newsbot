"""Lab run 141 (2026-12-06): the ONE-TIME 2026 check pre-registered by run 140 for the "rebalancing pressure" conditioner.
Rule frozen in run 140: state = threshold signal (60/40 SPY/IEF book, bands 0..2.5%) < 0 at the signal day's close ("on").
PASS only if, on 2026 champion trades, same-day "on" beats "off" in average % per trade. Also reported: x1.25/0.75 tilt PF,
and the previous-close state. Do not re-use to tune. Backtest only."""
import statistics
import lab, sweep, challenger
import portfolio_test as PT
import lab_rebal as R

def pf(v): return lab.research.stat(v)["pf_pct"] if v else None
def avg(v): return round(statistics.fmean(t["pnl_pct"] for t in v), 3) if v else None

def main():
    days, rs, rb = R.load(); print("data through", days[-1])
    th = R.threshold_signal(rs, rb)
    st = {d: x < 0 for d, x in zip(days, th)}
    lag = {days[i]: th[i - 1] < 0 for i in range(1, len(days))}
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    live = [t for t in challenger.live_like(AS, ctx) if t["t"][:4] == "2026"]
    flat = [t for t in challenger.live_like(AS, ctx, tilt=False) if t["t"][:4] == "2026"]
    P = lab.portfolio(live, **challenger.DEF_PORT); taken = P["trades"]
    print(f"2026 champion: n={P['n']} win={P['win']} pf={P['pf_pct']} ret={P['ret_pct']} dd={P['mdd']}; entries {min(t['t'] for t in taken)[:10]}..{max(t['t'] for t in taken)[:10]}")
    for nm, s in (("same-day", st), ("previous close", lag)):
        for lbl, T in (("all signals", flat), ("taken trades", taken)):
            on = [t for t in T if s.get(t["t"][:10])]; off = [t for t in T if s.get(t["t"][:10]) is False]
            print(f"{nm:15} {lbl:13} on n={len(on)} avg={avg(on)} pf={pf(on)} | off n={len(off)} avg={avg(off)} pf={pf(off)}")
        tilt = [dict(t, pnl_pct=t["pnl_pct"] * (1.25 if s.get(t["t"][:10]) else 0.75)) for t in taken]
        print(f"{nm:15} tilt 1.25/0.75: pf={pf(tilt)} (champion {pf(taken)})")
    print("share of 2026 signal days with state on:", round(100 * statistics.fmean(v for d, v in st.items() if d[:4] == "2026"), 1), "%")
    on = [t for t in taken if st.get(t["t"][:10])]; off = [t for t in taken if st.get(t["t"][:10]) is False]
    passed = bool(on and off and avg(on) > avg(off))
    print("VERDICT:", "PASS" if passed else "FAIL")

if __name__ == "__main__": main()
