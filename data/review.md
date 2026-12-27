# Weekly review

# Weekly review: Dec 18–24, 2026

## 1. What worked and what did not

**This week:** equity went from $99,127 to $99,362 (+$235, +0.24%). There were no entries, exits or errors, so the gain came from the three open longs (DIS, MA, META), now up $170 unrealized combined. It says nothing yet about the Dec 21 rule changes.

**All closed trades (28):** 25% win rate, average -2.65% per trade, profit factor (PF) 0.19, average -0.35R. The average loss (-4.39%) is much larger than the average win (+2.56%).

| Strategy | Trades | Win % | Avg P&L % | PF | Status |
|---|---|---|---|---|---|
| Swing | 16 | 18.8 | -3.33 | 0.20 | On |
| Crypto | 4 | 25.0 | -4.97 | 0.13 | Off since Dec 21 |
| Day | 8 | 37.5 | -0.13 | 0.59 | Off since Dec 21 |

- **Worked:** `avwap_reclaim` (+3.54%), `donchian55_W` (+2.41%) and `vwap_bounce` (+0.67%) won, but each is a single trade.
- **Did not work:** `news` (0 of 2, -9.80%), `fib_pullback` (0 of 2, -4.98%), `higher_low_breakout` (0 of 2, -3.02%) and `trend_pullback` (1 of 4, -2.26%).
- **Mean reversion is largely untested live:** only 1 trade is labelled `mr_E`.

## 2. Suggested changes to rules.yaml

The total passes 20 trades, but each signal has only 1–6. These are cautious risk reductions, not proven fixes.

| # | Key and value | Live trades | Other evidence and caveats |
|---|---|---|---|
| 1 | `signals.swing.detectors: {higher_low_breakout: false, fib_pullback: false}` | 4 (0 wins) | Backtest PF 0.70 (291 trades) and 0.89 (329 trades). This is the best-supported change. |
| 2 | `swing.scan.new_per_day: 1` (from 2) | 4 `trend_pullback` (1 win) | Backtest PF is 1.08 (534 trades), so throttle rather than disable. Check that these trades came from this scan. |
| 3 | `swing.catalyst_min_score: 9` (from 8) | 2 `news` (0 wins) | Weak evidence. I can't tell whether both were swing entries or whether their scores were 8. |
| 4 | `swing.mr.size_mult: 1.25` (from 2.5), until about 20 closed mean-reversion trades | 1 | A risk precaution, not a performance finding. It halves position size to 5% of equity, and also halves gains if the edge holds. |

**Process checks:**
- `scan_watchlist_patterns` is off, but `signals.swing.use_actives` is still true. Confirm whether chart-pattern trades can still enter through it.
- Log strategy, exit reason and news score for each closed trade.

## 3. Risks

- **Stop size on mean reversion:** `max_stop_pct: 40` at 10% position size allows a loss of up to 4% of equity on one trade. That is twice `max_daily_loss_pct`, which only stops new activity and does not cap open losses. Gaps can make it worse.
- **Correlated entries:** mean reversion buys when many stocks are oversold together, up to 4 new positions a day. Several could hit stops at once.
- **Exposure limits:** 12 positions at 10% would be 120%, so the 90% gross cap binds first. The comment on that line says 60%, but the value is 90; confirm which you intend.
- **Concentration now:** DIS and META are both communication services, which fills `sector_cap: 2` for that sector.
- **Slippage:** the average is 0.132%, against 0.05% per side in the backtest. It is much higher for `fib_pullback` (0.669%), `news` (0.624%) and `higher_low_breakout` (0.521%).
- **Losing streaks:** the data has no trade order, so I can't measure them. A 25% win rate makes long streaks likely.
- **Regime:** it flipped from bear to bull on Dec 24. One day is not a confirmed trend, so watch the next entries closely.
