# Research (walk-forward, 3 periods) - 6y daily, 40 symbols

Signals: 70678. **A** (before 2024-03-08) = choose, **B** (2024-03-08 to 2025-07-30) = confirm, **C** (after 2025-07-30) = holdout: never used for choosing, so it is the honest estimate. Past results do not guarantee future results.

## Honest result: holdout period C (never used to choose anything)

| Set | Trades | Win % | Avg R | Avg % | Profit factor |
|---|---|---|---|---|---|
| baseline longs | 4669 | 47.3 | -0.006 | 0.06 | 0.99 |
| baseline shorts | 6405 | 42.0 | -0.103 | -0.613 | 0.81 |
| + filters longs | 820 | 47.1 | -0.021 | 0.162 | 0.95 |
| + filters shorts | 6405 | 42.0 | -0.103 | -0.613 | 0.81 |
| **FINAL: filters + validated patterns** | 391 | 48.6 | 0.024 | 0.391 | 1.06 |
| FINAL longs | 347 | 50.1 | 0.039 | 0.558 | 1.1 |
| FINAL shorts | 44 | 36.4 | -0.088 | -0.929 | 0.87 |

## Same sets on earlier periods (selection bias makes A and B look better than reality)

| Set | Trades | Win % | Avg R | Avg % | Profit factor |
|---|---|---|---|---|---|
| FINAL on A (chosen on this) | 907 | 58.2 | 0.26 | 1.281 | 1.81 |
| FINAL on B (confirmation) | 429 | 55.5 | 0.148 | 0.529 | 1.42 |

## Variants compared on the holdout (alpha = trade return minus what SPY did over the same days; positive = beats just holding the market)

| Variant | Trades | Win % | Avg R | Avg % | Alpha % | Profit factor |
|---|---|---|---|---|---|---|
| all longs | 4669 | 47.3 | -0.006 | 0.06 | -0.137 | 0.99 |
| all shorts | 6405 | 42.0 | -0.103 | -0.613 | -0.285 | 0.81 |
| longs, market not bearish | 4360 | 46.7 | -0.017 | -0.001 | -0.096 | 0.97 |
| longs, market bullish only | 2906 | 47.6 | -0.006 | 0.077 | -0.117 | 0.99 |
| longs minus blacklisted patterns | 4256 | 48.1 | 0.002 | 0.09 | -0.113 | 1.0 |
| longs minus blacklist, market not bearish | 3968 | 47.5 | -0.01 | 0.02 | -0.072 | 0.98 |
| longs, high-volume only (rvol>=1.26) | 1840 | 49.7 | 0.042 | 0.397 | 0.04 | 1.09 |
| whitelist (validated patterns) longs | 347 | 50.1 | 0.039 | 0.558 | 0.348 | 1.1 |

Blacklist (lost on both A and B): adx_pullback:short, avwap_reclaim:short, base_breakout:short, bb_lower_bounce:short, bb_upper_fade:short, bear_divergence:short, bear_flag:short, bearish_engulfing_top:short, blowoff_top:short, bollinger_squeeze:short, breakdown_support:short, breakout_retest:short, bullish_engulfing_support:short, bullish_harami_support:short, channel_bounce:short, cup_handle:short, death_cross:short, donchian20:short, donchian55:short, double_bottom:short, down_trendline_break:short, ema21_rejection:short, evening_star:short, gap_up_hold:long, gap_up_hold:short, golden_cross:short, higher_low_breakout:short, ibs_reversion:short, ichimoku_breakout:short, inside_bar_breakout:short, keltner_thrust:short, level_bounce:short, low52_breakdown:short, lower_low_breakdown:short, macd_bear_cross:short, morning_star:short, nr7_breakout:long, nr7_breakout:short, outside_day_reversal:short, oversold_atr_stretch:short, piercing_line:short, pullback_reversal_day:short, range_breakdown:short, rising_wedge:short, rsi2_overbought:short, rsi2_reversion:short, rsi_divergence:short, rsi_oversold_uptrend:short, runaway_gap:short, sma200_reclaim:short, sma50_bounce:long, sma50_bounce:short, sma50_rejection:short, spring_reversal:short, three_inside_up:short, three_line_strike_bull:short, tight_closes_breakout:short, trend_pullback:long, triple_bottom:short, ttm_squeeze:short, tweezer_bottom:short, upthrust:short

## Feature filters chosen (improve A and confirmed on B)

- long: ret5 >= -0.097, rvol <= 1.574, rvol >= 1.072
- short: none

## Validated patterns (15) - good on A and confirmed on B

| Pattern:side | A n | A PF | B n | B PF | B win % | B avg R | Regimes | Size x |
|---|---|---|---|---|---|---|---|---|
| bollinger_squeeze:long | 38 | 1.93 | 10 | 3.47 | 70.0 | 0.542 | bull | 1.25 |
| spring_reversal:long | 44 | 1.25 | 15 | 3.31 | 80.0 | 0.466 | bull,bear,neutral | 1.25 |
| keltner_thrust:long | 28 | 1.36 | 12 | 2.4 | 66.7 | 0.401 | bull | 1.25 |
| down_trendline_break:long | 36 | 1.71 | 14 | 1.93 | 64.3 | 0.347 | bull,bear,neutral | 1.25 |
| avwap_reclaim:long | 31 | 1.47 | 10 | 1.64 | 50.0 | 0.286 | bull,bear | 1.25 |
| ema21_bounce:long | 21 | 2.97 | 16 | 1.46 | 56.2 | 0.214 | bull | 1.0 |
| ttm_squeeze:long | 26 | 1.46 | 10 | 2.03 | 50.0 | 0.2 | bull | 1.25 |
| double_bottom:long | 66 | 1.3 | 27 | 2.13 | 74.1 | 0.14 | bull | 1.25 |
| flag:long | 49 | 1.54 | 30 | 1.43 | 63.3 | 0.118 | bull | 1.0 |
| base_breakout:long | 60 | 2.23 | 26 | 1.41 | 61.5 | 0.101 | bull,neutral | 1.0 |
| pocket_pivot:long | 122 | 2.22 | 79 | 1.19 | 49.4 | 0.097 | bull,bear,neutral | 0.75 |
| cup_handle:long | 35 | 1.94 | 15 | 1.22 | 40.0 | 0.087 | bull,neutral | 1.0 |
| pocket_pivot:short | 193 | 1.21 | 75 | 1.14 | 41.3 | 0.075 | bear,neutral | 0.75 |
| donchian55:long | 121 | 2.44 | 64 | 1.22 | 56.2 | 0.07 | bull,neutral | 1.0 |
| donchian20:long | 163 | 2.48 | 87 | 1.08 | 51.7 | 0.025 | bull,bear,neutral | 0.75 |

## Exit tuning

Best on A: stop=atr3.0, target=none, hold=20d, scale=off
- avg % per trade: A 2.503 | B 0.804 vs default 0.529 | holdout C 1.233 vs default 0.391
- adopted by the bot: yes