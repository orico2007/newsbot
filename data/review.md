# Weekly review

# Weekly Review (week ending 2026-12-18)

## 1. What worked and what did not

**Sample:** 28 closed trades, which clears the 20-trade bar. Per-pattern and per-strategy cells are still tiny (mostly 1–6 trades), so I treat them as hints rather than proof.

**Overall:** win rate 25.0%, avg P&L -2.65%, profit factor 0.19, avg R -0.35. Avg win is +2.56% against avg loss -4.39%. That combination of a low win rate and losses larger than wins is what drives the damage.

**By strategy**
- **Day (8 trades):** the least bad. Win rate 37.5%, avg P&L -0.13%, PF 0.59, avg R +0.08, slippage 0.017%. It is roughly breakeven. This week's NVDA shorts closed at +0.67% (vwap_bounce), +0.38% and -0.19% (ema9_pullback_5m).
- **Swing (16 trades):** the main drag. Win rate 18.8%, avg P&L -3.33%, PF 0.20, avg R -0.49, slippage 0.19%.
- **Crypto (4 trades):** win rate 25%, avg P&L -4.97%, PF 0.13, avg R -0.66. The avg loss of -7.61% is large for a 3% position with a 10% max stop.

**By pattern (very small n)**
- Winners were single trades: avwap_reclaim (+3.54%), donchian55_W (+2.41%), vwap_bounce (+0.67%).
- ema9_pullback_5m (6 trades): PF 0.70, avg -0.06%. It is a scratch strategy.
- trend_pullback (4 trades): 25% win rate, avg -2.26%, PF 0.45.
- cum_rsi2 (3 trades): avg -1.96%, PF 0.33.
- Worst: news (2 trades, avg -9.80%, slippage 0.62%), adx_pullback_W (1 trade, -9.68%), trend_pullback_W (1 trade, -8.02%), spring_reversal (1 trade, -6.68%), fib_pullback (2 trades, -4.98%, slippage 0.67%) and higher_low_breakout (2 trades, -3.02%, slippage 0.52%).

**Week's equity:** from $99,201 to $99,127 over the five daily reports, a change of about -$74. Closed swing losses this week were COST (-3.47%) and LLY (-6.26%). Open swing positions DIS (-$38.78) and MA (-$39.97) are both still under water, and META is +$14.31.

**Backtest context:** the backtest's own numbers are weak. Across all 20,914 trades the profit factor is 0.87. Longs are slightly positive (PF 1.05) and shorts clearly negative (PF 0.76). The regime has been bear all week.

## 2. Suggested rules.yaml changes

1. **`swing.pattern_size_mult`: 0.5 → 0.25.**
   - Supported by 16 swing trades (PF 0.20, avg -3.33%).
   - The comment cites a holdout PF of about 1.2, while live is nowhere near that. Cutting size limits the damage while the evidence builds, and it can be restored if live PF recovers.

2. **`swing.long.max_stop_pct`: 12 → 8.**
   - Supported by 16 swing trades (avg loss -5.13%) and by the individual losses of -9.68%, -8.02% and -6.26%, which are well beyond the planned risk.
   - This is a process fix. It is only worth adopting if the tighter stop is actually enforced at the fill. Check why single losses reach -8% to -10% when the stop is capped at 12%.

3. **`news.max_chase_pct`: 6 → 3, and consider a stricter `news.max_news_age_minutes` (15 → 10).**
   - Supported by 2 news trades (avg -9.80%, slippage 0.62%).
   - n=2 is thin, so treat this as a process fix for chasing, not a statistical conclusion.

4. **`crypto.max_stop_pct`: 10 → 6, or `crypto.enabled: false` until fixed.**
   - Supported by 4 trades (PF 0.13, avg loss -7.61%).
   - The realized loss is far above what a 3% position should cost, so audit the stop and fill logic first. Entry slippage is reported as None for crypto, which means it is not being measured.

5. **`signals.swing.min_confluence`: 45 → 55.**
   - Supported by 16 swing trades. The META entry at confluence 52.8 would have been filtered, and it is currently slightly positive, so this is a weak change.
   - The case rests on the backtest, where "3+ chart tools" is not better than ALL (PF 0.87 for both). I'd treat this as the lowest-confidence item and test it before relying on it.

I have not suggested disabling any pattern. No pattern has the 15+ trades needed for the auto-disable rule, and no cell has enough data to justify a pattern-level change.

## 3. Risks

- **Regime mismatch:** the market has been in a bear regime all week, yet the bot opened a long swing (META, conf 52.8, size x0.39) and holds DIS and MA longs. Swing shorts are off because of their poor backtest, so in a bear tape the bot has no sensible edge except day shorts. Consider whether `market.veto_against` is being applied consistently to swing longs.
- **Losing streak / loss asymmetry:** at a 25% win rate with a 1.7:1 loss-to-win ratio, expected value is strongly negative. Equity is down only about 0.9% from $100k, so position sizing is holding, but the trend is clear.
- **Concentration:** NVDA was the day short on three consecutive days (12/14, 12/15, 12/16). It is one name, one direction and a falling-leader theme. The `cooldown_minutes: 90` rule does not limit repeated entries across days.
- **Slippage:** it is low on day trades (0.017%) but high on higher_low_breakout (0.52%), fib_pullback (0.67%) and news (0.62%). That is a meaningful share of a 2–4% target, though those are 2 trades each.
- **Data gaps:** the backtest table was cut off mid-row (channel_bounce), and crypto slippage is not recorded. I could not check the rest of the backtest or the crypto fill quality.
- **Blocked ideas:** most blocks this week were "not shortable / hard to borrow". Day shorts are the only strategy near breakeven, so that constraint is capping the one thing that works.
