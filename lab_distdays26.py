"""Lab run 135 (2026-12-04): the ONE-TIME 2026 check pre-registered by run 134 (skip live signals when SPY's
distribution-day count is >= 8; drop 0.2, window 25, expiry 5%, flat size). PASS only if 2026 has >= 15 skipped signals,
their average trade is below zero, and the kept list's portfolio PF beats the champion's. Fewer than 15 skipped =
inconclusive, closed. Do not re-use this to tune anything. Backtest only."""
import statistics
import lab, sweep, challenger
import lab_distdays as M
import portfolio_test as PT

K, MIN_SKIPPED = 8, 15

def verdict(n_skipped, avg_skipped, pf_kept, pf_champ):
    if n_skipped < MIN_SKIPPED: return "INCONCLUSIVE"
    return "PASS" if avg_skipped < 0 and pf_kept > pf_champ else "FAIL"

def main():
    AS, ctx = sweep.load_all(); PT.gate_ok = challenger.gate2
    spy = lab.load_bars()["SPY"]; DC = M.dist_count(spy)
    flat = challenger.live_like(AS, ctx, tilt=False)
    old = [t for t in flat if "2021" <= t["t"][:4] < "2026"]
    M.row("reproduction 2021-25 champion (flat)", old)
    M.row("reproduction 2021-25 skip>=8 (flat)", [t for t in old if DC.get(t["t"][:10], 0) < K])
    new = [t for t in flat if t["t"][:4] == "2026"]
    skipped = [t for t in new if DC.get(t["t"][:10], 0) >= K]
    kept = [t for t in new if DC.get(t["t"][:10], 0) < K]
    champ = lab.portfolio(new, **challenger.DEF_PORT)
    keep = lab.portfolio(kept, **challenger.DEF_PORT)
    avg = statistics.mean(t["pnl_pct"] for t in skipped) if skipped else 0.0
    print("data through", spy[-1]["t"][:10])
    for name, p in (("2026 champion (flat)", champ), ("2026 kept", keep)):
        print(f"{name}: n={p['n']} win={p['win']} pf={p['pf_pct']} ret={p['ret_pct']} dd={p['mdd']}")
    print(f"2026 skipped signals: {len(skipped)}, avg {avg:.2f}%")
    print("VERDICT", verdict(len(skipped), avg, keep["pf_pct"], champ["pf_pct"]))

if __name__ == "__main__":
    main()
