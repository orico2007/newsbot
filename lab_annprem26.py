"""Lab run 133 (2026-12-04): the ONE-TIME 2026 check pre-registered by run 132 for the "day+63" window (buy 5 sessions
before announcement-like day + 63, hold 10, 4 ATR stop, 10% x 12, 4/day). Rules frozen. PASS only if the 2026 average per
trade (all signals, as in run 132's placebo) beats >= 90% of same-stock same-year random-entry draws AND the portfolio PF is
above 1.3. Fixed before 2026 was looked at. Do not re-use this to tune anything. Backtest only."""
import random, statistics
import lab, sweep, challenger, research
import lab_annprem as M

HOLD, STOP, YEAR_TEST = 10, 4.0, "2026"

def complete(A, i, r, hold=HOLD):
    """a trade counts only if it hit its stop or the cache holds all `hold` sessions (no truncated exits)."""
    return i + hold <= len(A["c"]) - 1 or r["held"] < len(A["c"]) - 1 - i

def verdict(beats_pct, pf):
    return beats_pct >= 90 and pf > 1.3

def trades(AS, EV, end):
    """run-132 window trades with the sealed boundary moved to `end` (same one-position-per-stock bookkeeping)."""
    keep, M.END = M.END, end
    try: return M.window_trades(AS, EV, lag=M.QTR)
    finally: M.END = keep

def pools(AS, year):
    out = {}
    for s, A in AS.items():
        for i in range(200, len(A["c"]) - HOLD):   # full holding window available for every random entry
            if A["t"][i][:4] == year:
                out.setdefault(s, []).append(sweep.sim(A, i, "long", STOP, "time", HOLD)["pnl_pct"])
    return out

def main():
    AS, ctx = sweep.load_all(); EV = {s: M.events(A) for s, A in AS.items()}
    old = trades(AS, EV, "2026"); P = lab.portfolio(old, **challenger.DEF_PORT)
    print(f"reproduction 2021-25: signals {len(old)} portfolio n={P['n']} PF={P['pf_pct']} ret={P['ret_pct']} mdd={P['mdd']} (run 132: 1073, 1.46, 190.8, 21.8)")
    spy = lab.load_bars()["SPY"]; print("stocks", len(AS), "data through", spy[-1]["t"][:10])
    new = [t for t in trades(AS, EV, "2027") if t["t"][:4] == YEAR_TEST]
    T = [t for t in new if i_ok(AS, t)]
    print(f"2026 signals {len(new)}, complete {len(T)}, entries {min(t['t'] for t in T)[:10]}..{max(t['t'] for t in T)[:10]}")
    P = lab.portfolio(T, **challenger.DEF_PORT); tt = P["trades"]
    avg = statistics.mean(t["pnl_pct"] for t in T)
    PL = pools(AS, YEAR_TEST); rng = random.Random(7)
    T0 = [t for t in T if t["sym"] in PL]
    null = [statistics.mean(rng.choice(PL[t["sym"]]) for t in T0) for _ in range(2000)]
    beats = 100 * sum(x < avg for x in null) / len(null)
    print(f"all signals: n={len(T)} win={100*sum(t['pnl_pct']>0 for t in T)/len(T):.1f} avg={avg:.3f}% PF={research.stat(T)['pf_pct']}")
    print(f"portfolio: n={P['n']} win={P['win']} PF={P['pf_pct']} avg={P['avg_pct']} ret={P['ret_pct']} mdd={P['mdd']}")
    print(f"placebo same stock/year random day: null median {statistics.median(null):.3f}%, 5-95% [{sorted(null)[100]:.3f}, {sorted(null)[1899]:.3f}], real beats {beats:.1f}%")
    last12 = [t for t in trades(AS, EV, "2027") if t["t"][:10] >= "2025-12-01" and i_ok(AS, t)]
    P12 = lab.portfolio(last12, **challenger.DEF_PORT)
    print(f"last 12 months (entries from 2025-12-01): n={P12['n']} PF={P12['pf_pct']} ret={P12['ret_pct']} mdd={P12['mdd']}")
    months = sorted({t["t"][:7] for t in tt})
    print("by entry month (n, avg%):", {m: (sum(t["t"][:7] == m for t in tt), round(statistics.mean(t["pnl_pct"] for t in tt if t["t"][:7] == m), 2)) for m in months})
    print("VERDICT:", "PASS" if verdict(beats, P["pf_pct"]) else "FAIL")

def i_ok(AS, t):
    return complete(AS[t["sym"]], t["i"], t)

if __name__ == "__main__":
    main()
