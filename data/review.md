# Weekly review

# Weekly Review (week ending 2026-12-11)

## Sample size
23 closed trades overall, so the 20-trade threshold is met. Every strategy and pattern bucket is far below it (swing 14, day 5, crypto 4, and most patterns 1–4). Per-pattern conclusions are anecdotal, and the suggestions below stay at strategy level or fix process.

## 1. What worked and what did not

**Overall:** Win rate 21.7%, average P&L -2.84%, profit factor 0.21, average R -0.44. Average win is 3.37% against an average loss of -4.57%, so the bot loses on both hit rate and payoff.

**By strategy**
- **Swing (14 trades):** Win rate 21.4%, PF 0.24, average P&L -3.11%. Average loss (-5.18%) is bigger than the average win (4.5%), and 3 wins from 14 trades is too few to offset that.
- **Crypto (4 trades):** PF 0.13, average P&L -4.97%, one win. The average loss of -7.61% is the largest of any strategy.
- **Day (5 trades):** Win rate 20%, but the losses are small (avg -0.58%), so the drag is limited. Average P&L is -0.38%, PF 0.19.

**Worked (anecdotal, 1 trade each):** avwap_reclaim (+3.54%, 1.59R), donchian55_W (+2.41%). cum_rsi2 was 1 win in 2 and trend_pullback 1 in 3, both roughly flat in R terms.

**Did not work:**
- news: 2 trades, both losses, avg -9.8%, with 0.62% entry slippage.
- adx_pullback_W: 1 trade, -9.68%.
- trend_pullback_W: 1 trade, -8.02%.
- spring_reversal: 1 trade, -6.68%.
- fib_pullback: 2 trades, both losses, avg -4.98%, with 0.67% slippage.
- higher_low_breakout: 2 trades, both losses, avg -3.02%, with 0.52% slippage.

**This week's reports:**
- Equity moved from $99,385 on Dec 4 to $99,203 on Dec 11, about -$182.
- The Dec 11 XOM swing stop-out cost -9.68%, which is the same figure as the adx_pullback_W loss in the scorecard, so that is probably the same trade.
- Two NVDA day shorts (ema9_pullback_5m) both lost small (-0.36%, -0.23%).
- Time stops closed V, AMZN, COST and WMT after 21 days.
- A new COST swing long (cum_rsi2, half size) opened on Dec 11.
- Entries were sparse: 3 in the week.

## 2. Suggested changes (evidence is thin; read as hypotheses)

1. **Day shorts: set `day.short.position_pct` to 1.5 (from 3), or pause shorts until more data.** Evidence: 2 NVDA day shorts this week, both stopped for small losses, inside a 5-trade day sample with 1 win. This is a low-confidence size reduction, not a conclusion about the pattern.
2. **Crypto: lower `crypto.max_stop_pct` to 6 (from 10) or set `crypto.position_pct` to 2.** Evidence: 4 trades, avg loss -7.61% against avg win 2.92%. The sample is too small to judge the signals, but loss size is the clear problem.
3. **Swing: set `swing.long.max_stop_pct` to 8 (from 12).** Evidence: 14 swing trades with avg loss -5.18% and several losses of -8% to -9.7% (trend_pullback_W, adx_pullback_W). Caveat: a tighter cap will skip some signals, and mr uses its own cap (`swing.mr.max_stop_pct`), which I would leave alone.
4. **News trades: set `news.max_chase_pct` to 3 (from 6).** Evidence: 2 news trades, both lost about -9.8% on average with 0.62% entry slippage. This is a process-level guard against chasing, and the support is only 2 trades.
5. **Process fix: investigate the recurring "not shortable / hard to borrow" blocks.** They appeared in 4 of 5 reports (4x, 1x, 3x). This is a code or filter fix rather than a `rules.yaml` change: check shortability before generating ideas, so slots and scan effort are not wasted. The "price 0.853 < 5" block is working as intended.

Not recommended yet: disabling any pattern. The auto-disable rule needs n>=15 per bucket, and none comes close.

## 3. Risks

- **Regime mismatch:** The market regime is "bear" all week, while the swing book is long-only (shorts are disabled by config), with `mr` gated on SPY above its 200-day average. The backtest shows longs at PF ~1.05 and shorts at 0.76, so longs-only is defensible, but expect few entries and a drifting equity curve in bear conditions.
- **Concentration:** The open book (DIS, LLY, MA, COST) is long-only, with the large-cap financials, health and consumer names correlated to the same market. `sector_cap: 2` helps, but the net exposure is one-directional.
- **Losing streak and payoff:** PF 0.21 and 21.7% win rate over 23 trades. Break-even at the current payoff (3.37 / -4.57) would need roughly a 58% win rate, so the current stat is a long way from that.
- **Slippage:** Average entry slippage is 0.167%, but it is concentrated in news (0.62%), fib_pullback (0.67%), and higher_low_breakout (0.52%), all of which lost on every trade. Slippage is a minor contributor to the losses, but it is higher exactly where entries chase moves.
- **Operational:** 2 errors were logged on Dec 4 (details not in the reports). Worth checking the logs.
- **Kill switch:** It fired on Dec 7 (SPY -2.0%). That is working as designed, but it is another sign of a volatile tape.
- **Backtest context:** The 3-year backtest shows ALL at PF 0.87 and avg R -0.065, so the base signal set has no edge without filters. The backtest table shown here is truncated, so I did not compare the live patterns to it beyond that.
