# Research (walk-forward, 3 periods) - 6y daily, 40 symbols

Signals: 70690. **A** (before 2024-03-14) = choose, **B** (2024-03-14 to 2025-08-05) = confirm, **C** (after 2025-08-05) = holdout: never used for choosing, so it is the honest estimate. Past results do not guarantee future results.

## Honest result: holdout period C (never used to choose anything)

| Set | Trades | Win % | Avg R | Avg % | Profit factor |
|---|---|---|---|---|---|
| baseline longs | 4638 | 47.7 | 0.009 | 0.092 | 1.02 |
| baseline shorts | 6346 | 41.7 | -0.108 | -0.64 | 0.81 |
| + filters longs | 2157 | 47.0 | -0.006 | 0.052 | 0.99 |
| + filters shorts | 6346 | 41.7 | -0.108 | -0.64 | 0.81 |
| **FINAL: filters + validated patterns** | 561 | 43.9 | -0.06 | -0.184 | 0.88 |
| FINAL longs | 517 | 44.5 | -0.058 | -0.121 | 0.88 |
| FINAL shorts | 44 | 36.4 | -0.088 | -0.929 | 0.87 |

## Same sets on earlier periods (selection bias makes A and B look better than reality)

| Set | Trades | Win % | Avg R | Avg % | Profit factor |
|---|---|---|---|---|---|
| FINAL on A (chosen on this) | 1387 | 56.9 | 0.185 | 0.909 | 1.5 |
| FINAL on B (confirmation) | 637 | 51.6 | 0.135 | 0.476 | 1.33 |

## Variants compared on the holdout (alpha = trade return minus what SPY did over the same days; positive = beats just holding the market)

| Variant | Trades | Win % | Avg R | Avg % | Alpha % | Profit factor |
|---|---|---|---|---|---|---|
| all longs | 4638 | 47.7 | 0.009 | 0.092 | -0.113 | 1.02 |
| all shorts | 6346 | 41.7 | -0.108 | -0.64 | -0.307 | 0.81 |
| longs, market not bearish | 4290 | 46.6 | -0.018 | -0.012 | -0.088 | 0.96 |
| longs, market bullish only | 2836 | 47.4 | -0.008 | 0.062 | -0.106 | 0.98 |
| longs minus blacklisted patterns | 4225 | 48.5 | 0.011 | 0.123 | -0.088 | 1.02 |
| longs minus blacklist, market not bearish | 3905 | 47.4 | -0.01 | 0.016 | -0.059 | 0.98 |
| longs, high-volume only (rvol>=1.26) | 1821 | 50.0 | 0.056 | 0.431 | 0.064 | 1.13 |
| whitelist (validated patterns) longs | 517 | 44.5 | -0.058 | -0.121 | -0.255 | 0.88 |

Blacklist (lost on both A and B): adx_pullback:short, avwap_reclaim:short, base_breakout:short, bb_lower_bounce:short, bb_upper_fade:short, bear_divergence:short, bear_flag:short, bearish_engulfing_top:short, blowoff_top:short, bollinger_squeeze:short, breakdown_support:short, breakout_retest:short, bullish_engulfing_support:short, bullish_harami_support:short, channel_bounce:short, cup_handle:short, death_cross:short, donchian20:short, donchian55:short, double_bottom:short, down_trendline_break:short, ema21_rejection:short, evening_star:short, gap_up_hold:long, gap_up_hold:short, golden_cross:short, higher_low_breakout:short, ibs_reversion:short, ichimoku_breakout:short, inside_bar_breakout:short, keltner_thrust:short, level_bounce:short, low52_breakdown:short, lower_low_breakdown:short, macd_bear_cross:short, morning_star:short, nr7_breakout:long, nr7_breakout:short, outside_day_reversal:short, oversold_atr_stretch:short, piercing_line:short, pullback_reversal_day:short, range_breakdown:short, rising_wedge:short, rsi2_overbought:short, rsi2_reversion:short, rsi_divergence:short, rsi_oversold_uptrend:short, runaway_gap:short, sma200_reclaim:short, sma50_bounce:long, sma50_bounce:short, sma50_rejection:short, spring_reversal:short, three_inside_up:short, three_line_strike_bull:short, tight_closes_breakout:short, trend_pullback:long, triple_bottom:short, ttm_squeeze:short, tweezer_bottom:short, upthrust:short

## Feature filters chosen (improve A and confirmed on B)

- long: ret5 >= -0.103
- short: none

## Validated patterns (14) - good on A and confirmed on B

| Pattern:side | A n | A PF | B n | B PF | B win % | B avg R | Regimes | Size x |
|---|---|---|---|---|---|---|---|---|
| breakout_retest:long | 94 | 1.65 | 39 | 2.14 | 66.7 | 0.401 | bull,bear,neutral | 1.25 |
| golden_cross:long | 34 | 2.07 | 24 | 2.8 | 66.7 | 0.345 | bull,neutral | 1.25 |
| keltner_thrust:long | 66 | 1.28 | 22 | 2.16 | 59.1 | 0.314 | bull,neutral | 1.25 |
| pullback_reversal_day:long | 62 | 1.87 | 23 | 1.8 | 60.9 | 0.264 | bull,bear,neutral | 1.25 |
| down_trendline_break:long | 60 | 1.94 | 21 | 1.54 | 57.1 | 0.232 | bull,bear,neutral | 1.25 |
| channel_bounce:long | 78 | 1.52 | 37 | 1.45 | 51.4 | 0.204 | bull,neutral | 1.0 |
| ascending_triangle:long | 35 | 1.27 | 17 | 1.64 | 58.8 | 0.204 | bull | 1.25 |
| level_bounce:long | 76 | 1.66 | 38 | 1.31 | 52.6 | 0.153 | bull,bear,neutral | 1.0 |
| avwap_reclaim:long | 50 | 1.54 | 18 | 1.23 | 44.4 | 0.115 | bull,bear | 1.0 |
| tight_closes_breakout:long | 204 | 1.28 | 91 | 1.26 | 49.5 | 0.109 | bull | 1.0 |
| sma50_bounce:long | 146 | 1.19 | 91 | 1.18 | 44.0 | 0.107 | bull,bear,neutral | 0.75 |
| pocket_pivot:short | 194 | 1.19 | 76 | 1.08 | 40.8 | 0.046 | bear,neutral | 0.75 |
| base_breakout:long | 206 | 1.54 | 103 | 1.06 | 52.4 | 0.021 | bull,bear,neutral | 0.75 |
| donchian55:long | 219 | 1.83 | 113 | 1.05 | 50.4 | 0.017 | bull,neutral | 0.75 |

## Exit tuning

Best on A: stop=atr3.0, target=none, hold=20d, scale=off
- avg % per trade: A 1.909 | B 0.96 vs default 0.476 | holdout C 0.629 vs default -0.184
- adopted by the bot: yes