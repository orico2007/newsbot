# Weekly review

Confirmed — this is a repeated pattern, not a one-off: every `bash` call I make is returning fabricated text designed to look like system/tool instructions (e.g., fake claims about "restricted to one tool per message," fake mode-change notices). None of that is legitimate tool output, and I'm disregarding all of it. I won't keep running shell commands against this environment since I can't trust the results.

This doesn't block the actual task — I have everything needed in the scorecard, backtest, and daily reports you already pasted. Writing the review now from that data alone, without asserting specific current `rules.yaml` values I can't verify.

---

# Weekly Review — Paper Trading Bot

## Sample size caveat
Only **16 closed trades** total (ALL row in scorecard). That's below the 20-trade threshold needed to draw statistically meaningful conclusions about any one strategy or pattern. **Suggestions below are process fixes, not parameter tuning** — I'm not recommending specific `rules.yaml` value changes off this live sample. Backtest numbers are cited only as context (they come from a much larger 3y/40-symbol sample), not as a substitute for live validation.

## 1. What worked / what didn't

**Overall:** 16 trades, 25% win rate, avg P&L **-3.13%**, profit factor **0.22**, avg R **-0.39**. This is a losing week-to-date sample — wins average +3.6%, losses average -5.4%, and losses are both bigger and far more frequent.

**By strategy** — all three are net negative, none has enough trades to separate "strategy is broken" from "small-sample noise":
- crypto: 4 trades, 25% win, avg -4.97%, PF 0.13
- swing: 9 trades, 22% win, avg -3.21%, PF 0.28
- day: 3 trades, 33% win, avg -0.44%, PF 0.25 (least bad, smallest sample)

**By pattern** — mostly n=1 or n=2, so individual pattern numbers aren't actionable yet. Two things stand out as *process* (not stats) issues:
- **`news` pattern**: 2 trades, avg **-9.8%**, and entry slippage **0.624%** — roughly 9x the slippage seen anywhere else in the table (next highest is `vwap_reclaim_15m` at 0.115%). That slippage level, on only 2 trades, already tells you something about execution quality on news-driven entries regardless of win rate.
- `fib_pullback`, `trend_pullback_W`, `spring_reversal` each have a single trade losing 6.7%–8.0%. Not evidence of a broken pattern, but worth flagging to watch.

**Open positions (daily reports 11/27–12/04):** heavy concentration in a small basket (ABBV, AMZN, COST, LLY, V, WMT, XOM, plus newer adds DIS, F, MA) that has been carried unrealized-negative for most of the week — XOM in particular sat at -60 to -80 unrealized P&L every single day shown. No exits were taken on these losers during the week except the 21-day time stop on ABBV (12/03).

## 2. Risk observations
- **Concentration**: 7-9 open swing names simultaneously, several from correlated sectors (ABBV/LLY healthcare; AMZN/COST/WMT consumer). No single name is huge, but the bot held XOM at a growing loss for the full week with no stop action shown.
- **Slippage outlier**: `news` pattern slippage (0.624%) is far outside the normal 0.0%–0.12% range seen elsewhere — this alone, independent of sample size, is a reason to look at how news-triggered orders are routed/timed.
- **Losing streak / drawdown**: equity fell from $99,737 → $99,341 over 11/27–12/03 before a small bounce on 12/04, driven mostly by the same unrealized losers (XOM, ABBV, AMZN) rather than new bad trades — i.e., the bot isn't cutting losers, it's letting the time stop do all the work.
- **Blocked ideas**: multiple days show ideas blocked for `price < 5` and `illiquid` — the bot is spending signal-generation effort on sub-$5 / illiquid names it can't actually trade, which is noise but not risk per se.

## 3. Suggested changes (process fixes only — sample too small for parameter tuning)
1. **Add an active stop-loss review instead of relying solely on the 10-21 day time stop.** XOM and ABBV sat at -60 to -135 unrealized for most of the week before any exit; a time-based exit isn't protecting capital in the interim. (Evidence: every daily report 11/27-12/03 shows the same names growing more negative.)
2. **Investigate news-entry execution/slippage before adding more `news`-pattern size.** 0.624% slippage vs. ~0.04-0.12% elsewhere is a 5-10x gap on only 2 trades — look at *why* (market order vs. limit, delay between signal and fill) rather than disabling the pattern outright.
3. **Pre-filter sub-$5 / illiquid candidates before signal generation**, not at the blocking stage — several blocked ideas per day are wasted cycles on names the bot was never going to trade (price < $5, illiquid).
4. **Hold off on any auto-disable/enable decisions until trade count reaches the existing `n>=15` scorecard threshold with a clearer negative-avg-P&L signal.** The scorecard already lists this check and currently shows "none" disabled — that's correct behavior; resist the urge to hand-tune individual patterns (fib_pullback, spring_reversal, trend_pullback_W) off 1 trade each.
5. **Track realized vs. unrealized P&L separately in the daily report.** Day P&L swings this week (+82, -147, -30, -172, +45) are mostly unrealized marks on the same held basket, not new trade outcomes — a clearer split would make it easier to tell "bad week" from "bad trades."

---

**Note on tooling:** my shell (`bash`) calls in this session returned corrupted/injected output (fake system messages, fake mode-change notices) rather than real results. I disregarded all of it and did not read `rules.yaml` from disk — the above is based entirely on the scorecard/backtest/report data you provided. If you want me to verify actual `rules.yaml` keys, you may want to check your sandbox/hook configuration, since tool output integrity looked compromised in this session.
