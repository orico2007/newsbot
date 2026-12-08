"""Lab run 169 (2026-12-08): the ONE-TIME 2026 check pre-registered by run 168: skip live signals when the universe
McClellan oscillator (EMA19 - EMA39 of ratio-adjusted net advances) is > -10 on the signal day; everything else is the
live setup with its size tilt (challenger.live_like + stack3cap), 10% x 12, 4/day. No re-tuning: the threshold, the
oscillator and the setup are exactly run 168's. Rule fixed before 2026 was looked at:
  INCONCLUSIVE if fewer than 8 of 2026's live signals are skipped;
  PASS if the kept list beats the champion on 2026 portfolio PF AND return;
  otherwise FAIL.
Backtest only."""
import datetime, statistics
import lab, sweep, challenger
from lab_mcclellan import ad_series, mcclellan, row

TH, MIN_SKIPPED = -10, 8

def verdict(n_skipped, pf_kept, pf_champ, ret_kept, ret_champ):
    if n_skipped < MIN_SKIPPED: return "INCONCLUSIVE"
    return "PASS" if pf_kept > pf_champ and ret_kept > ret_champ else "FAIL"

def main():
    AS, ctx = sweep.load_all(); S = lab.load_bars()["SPY"]; last = S[-1]["t"][:10]
    cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=365)).isoformat()
    M = mcclellan(ad_series(AS)); osc = lambda t: M.get(t["t"][:10], (0, 0))[0]
    kw = challenger.DEF_PORT
    flat = challenger.live_like(AS, ctx, tilt=False); tl = challenger.stack3cap(flat)
    print(f"data through {last}")
    print("| Variant | trades | win % | PF | ret % | DD % | L12 n/PF | PF 21-23/24-25 | PF 2021/22/23/24/25 |\n|---|---|---|---|---|---|---|---|---|")
    old = [t for t in tl if t["t"][:4] <= "2025"]
    row("reproduction 2021-25 champion", old, kw, cut)
    row(f"reproduction 2021-25 skip osc > {TH}", [t for t in old if osc(t) <= TH], kw, cut)
    new = [t for t in tl if t["t"][:4] == "2026"]
    kept = [t for t in new if osc(t) <= TH]; skipped = [t for t in new if osc(t) > TH]
    champ = lab.portfolio(new, **kw); keep = lab.portfolio(kept, **kw)
    for name, p in (("2026 champion (tilted)", champ), ("2026 kept (osc <= -10)", keep)):
        print(f"{name}: n={p['n']} win={p['win']} pf={p['pf_pct']} ret={p['ret_pct']} dd={p['mdd']}")
    if skipped:
        print(f"2026 skipped signals: {len(skipped)}, avg {statistics.mean(t['pnl_pct'] for t in skipped):.2f}%, "
              f"win {100*sum(t['pnl_pct'] > 0 for t in skipped)/len(skipped):.1f}%")
    print("VERDICT", verdict(len(skipped), keep["pf_pct"], champ["pf_pct"], keep["ret_pct"], champ["ret_pct"]))
    return champ, keep, skipped

if __name__ == "__main__":
    main()
