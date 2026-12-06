# Research (walk-forward, 3 periods) - 6y daily, 40 symbols

Signals: 70724. **A** (before 2024-02-23) = choose, **B** (2024-02-23 to 2025-07-16) = confirm, **C** (after 2025-07-16) = holdout: never used for choosing, so it is the honest estimate. Past results do not guarantee future results.

## Honest result: holdout period C (never used to choose anything)

| Set | Trades | Win % | Avg R | Avg % | Profit factor |
|---|---|---|---|---|---|
| baseline longs | 4735 | 47.3 | -0.01 | 0.045 | 0.98 |
| baseline shorts | 6401 | 42.1 | -0.108 | -0.587 | 0.81 |
| + filters longs | 2231 | 47.0 | -0.005 | 0.047 | 0.99 |
| + filters shorts | 6401 | 42.1 | -0.108 | -0.587 | 0.81 |
| **FINAL: filters + validated patterns** | 539 | 45.1 | 0.013 | 0.116 | 1.03 |
| FINAL longs | 496 | 46.0 | 0.027 | 0.225 | 1.06 |
| FINAL shorts | 43 | 34.9 | -0.145 | -1.147 | 0.79 |

## Same sets on earlier periods (selection bias makes A and B look better than reality)

| Set | Trades | Win % | Avg R | Avg % | Profit factor |
|---|---|---|---|---|---|
| FINAL on A (chosen on this) | 1264 | 57.6 | 0.189 | 0.952 | 1.52 |
| FINAL on B (confirmation) | 607 | 51.7 | 0.151 | 0.466 | 1.39 |

## Variants compared on the holdout (alpha = trade return minus what SPY did over the same days; positive = beats just holding the market)

| Variant | Trades | Win % | Avg R | Avg % | Alpha % | Profit factor |
|---|---|---|---|---|---|---|
| all longs | 4735 | 47.3 | -0.01 | 0.045 | -0.166 | 0.98 |
| all shorts | 6401 | 42.1 | -0.108 | -0.587 | -0.257 | 0.81 |
| longs, market not bearish | 4499 | 46.5 | -0.025 | -0.04 | -0.148 | 0.95 |
| longs, market bullish only | 3050 | 47.0 | -0.022 | 0.003 | -0.191 | 0.96 |
| longs minus blacklisted patterns | 4384 | 47.8 | -0.007 | 0.051 | -0.158 | 0.98 |
| longs minus blacklist, market not bearish | 4161 | 47.0 | -0.024 | -0.038 | -0.14 | 0.95 |
| longs, high-volume only (rvol>=1.26) | 1846 | 49.3 | 0.029 | 0.346 | 0.003 | 1.07 |
| whitelist (validated patterns) longs | 496 | 46.0 | 0.027 | 0.225 | 0.059 | 1.06 |

Blacklist (lost on both A and B): adx_pullback:short, avwap_reclaim:short, base_breakout:short, bb_lower_bounce:short, bb_upper_fade:short, bear_divergence:short, bear_flag:short, bearish_engulfing_top:short, blowoff_top:short, bollinger_squeeze:short, breakdown_support:short, breakout_retest:short, bullish_engulfing_support:short, bullish_harami_support:short, channel_bounce:short, cup_handle:short, death_cross:short, donchian20:short, donchian55:short, double_bottom:short, down_trendline_break:short, ema21_rejection:short, evening_star:short, gap_up_hold:long, gap_up_hold:short, golden_cross:short, higher_low_breakout:short, ibs_reversion:short, ichimoku_breakout:short, inside_bar_breakout:short, keltner_thrust:short, level_bounce:short, low52_breakdown:short, lower_low_breakdown:short, macd_bear_cross:short, morning_star:short, nr7_breakout:short, outside_day_reversal:short, oversold_atr_stretch:short, piercing_line:short, pullback_reversal_day:short, range_breakdown:short, rising_wedge:short, rsi2_overbought:short, rsi2_reversion:short, rsi_divergence:short, rsi_oversold_uptrend:short, sma200_reclaim:short, sma50_bounce:long, sma50_bounce:short, sma50_rejection:short, spring_reversal:short, three_inside_up:short, three_line_strike_bull:short, tight_closes_breakout:short, trend_pullback:long, triple_bottom:short, ttm_squeeze:short, tweezer_bottom:short, upthrust:short

## Feature filters chosen (improve A and confirmed on B)

- long: ret5 >= -0.148
- short: none

## Validated patterns (14) - good on A and confirmed on B

| Pattern:side | A n | A PF | B n | B PF | B win % | B avg R | Regimes | Size x |
|---|---|---|---|---|---|---|---|---|
| breakout_retest:long | 95 | 1.63 | 40 | 2.24 | 67.5 | 0.427 | bull,bear | 1.25 |
| runaway_gap:long | 60 | 1.18 | 33 | 1.58 | 33.3 | 0.376 | bull,neutral | 1.25 |
| keltner_thrust:long | 65 | 1.35 | 22 | 2.08 | 59.1 | 0.303 | bull,neutral | 1.25 |
| golden_cross:long | 34 | 2.0 | 22 | 2.24 | 63.6 | 0.258 | bull,neutral | 1.25 |
| pullback_reversal_day:long | 62 | 1.73 | 26 | 1.72 | 61.5 | 0.258 | bull,bear,neutral | 1.25 |
| down_trendline_break:long | 60 | 2.06 | 22 | 1.53 | 54.5 | 0.218 | bull,bear,neutral | 1.25 |
| channel_bounce:long | 78 | 1.33 | 36 | 1.42 | 50.0 | 0.196 | bull,neutral | 1.0 |
| level_bounce:long | 73 | 1.59 | 38 | 1.38 | 55.3 | 0.178 | bull,bear,neutral | 1.0 |
| tight_closes_breakout:long | 196 | 1.3 | 98 | 1.28 | 49.0 | 0.114 | bull | 1.0 |
| fib_pullback:long | 46 | 1.89 | 34 | 1.23 | 55.9 | 0.095 | bull,bear,neutral | 1.0 |
| avwap_reclaim:long | 52 | 1.63 | 19 | 1.16 | 42.1 | 0.081 | bull,bear | 0.75 |
| pocket_pivot:short | 193 | 1.2 | 73 | 1.13 | 42.5 | 0.069 | bear,neutral | 0.75 |
| base_breakout:long | 205 | 1.49 | 105 | 1.12 | 53.3 | 0.041 | bull,bear,neutral | 0.75 |
| donchian55:long | 213 | 1.79 | 118 | 1.11 | 50.8 | 0.034 | bull,neutral | 0.75 |

## Exit tuning

Best on A: stop=atr3.0, target=none, hold=20d, scale=off
- avg % per trade: A 1.907 | B 0.947 vs default 0.466 | holdout C 0.8 vs default 0.116
- adopted by the bot: yes