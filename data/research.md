# Research (walk-forward, 3 periods) - 6y daily, 40 symbols

Signals: 70676. **A** (before 2024-03-01) = choose, **B** (2024-03-01 to 2025-07-23) = confirm, **C** (after 2025-07-23) = holdout: never used for choosing, so it is the honest estimate. Past results do not guarantee future results.

## Honest result: holdout period C (never used to choose anything)

| Set | Trades | Win % | Avg R | Avg % | Profit factor |
|---|---|---|---|---|---|
| baseline longs | 4692 | 46.9 | -0.013 | 0.021 | 0.97 |
| baseline shorts | 6403 | 42.8 | -0.093 | -0.532 | 0.83 |
| + filters longs | 556 | 44.2 | 0.038 | -0.004 | 1.08 |
| + filters shorts | 6403 | 42.8 | -0.093 | -0.532 | 0.83 |
| **FINAL: filters + validated patterns** | 353 | 43.1 | 0.045 | -0.053 | 1.1 |
| FINAL longs | 309 | 44.0 | 0.067 | 0.081 | 1.15 |
| FINAL shorts | 44 | 36.4 | -0.107 | -0.999 | 0.84 |

## Same sets on earlier periods (selection bias makes A and B look better than reality)

| Set | Trades | Win % | Avg R | Avg % | Profit factor |
|---|---|---|---|---|---|
| FINAL on A (chosen on this) | 843 | 59.2 | 0.226 | 1.193 | 1.73 |
| FINAL on B (confirmation) | 387 | 52.5 | 0.274 | 1.164 | 1.88 |

## Variants compared on the holdout (alpha = trade return minus what SPY did over the same days; positive = beats just holding the market)

| Variant | Trades | Win % | Avg R | Avg % | Alpha % | Profit factor |
|---|---|---|---|---|---|---|
| all longs | 4692 | 46.9 | -0.013 | 0.021 | -0.138 | 0.97 |
| all shorts | 6403 | 42.8 | -0.093 | -0.532 | -0.261 | 0.83 |
| longs, market not bearish | 4426 | 46.6 | -0.023 | -0.028 | -0.114 | 0.95 |
| longs, market bullish only | 2972 | 47.3 | -0.016 | 0.029 | -0.148 | 0.97 |
| longs minus blacklisted patterns | 4274 | 47.7 | -0.005 | 0.046 | -0.117 | 0.99 |
| longs minus blacklist, market not bearish | 4026 | 47.3 | -0.016 | -0.01 | -0.094 | 0.97 |
| longs, high-volume only (rvol>=1.26) | 1836 | 49.2 | 0.03 | 0.345 | 0.033 | 1.07 |
| whitelist (validated patterns) longs | 309 | 44.0 | 0.067 | 0.081 | -0.254 | 1.15 |

Blacklist (lost on both A and B): adx_pullback:short, avwap_reclaim:short, base_breakout:short, bb_lower_bounce:short, bb_upper_fade:short, bear_divergence:short, bear_flag:short, bearish_engulfing_top:short, blowoff_top:short, bollinger_squeeze:short, breakdown_support:short, breakout_retest:short, bullish_engulfing_support:short, bullish_harami_support:short, channel_bounce:short, cup_handle:short, death_cross:short, donchian20:short, donchian55:short, double_bottom:short, down_trendline_break:short, ema21_bounce:short, ema21_rejection:short, evening_star:short, gap_up_hold:long, gap_up_hold:short, golden_cross:short, higher_low_breakout:short, ibs_reversion:short, ichimoku_breakout:short, inside_bar_breakout:short, keltner_thrust:short, level_bounce:short, low52_breakdown:short, lower_low_breakdown:short, macd_bear_cross:short, morning_star:short, nr7_breakout:long, nr7_breakout:short, outside_day_reversal:short, oversold_atr_stretch:short, piercing_line:short, pullback_reversal_day:short, range_breakdown:short, rising_wedge:short, rsi2_overbought:short, rsi2_reversion:short, rsi_divergence:short, rsi_oversold_uptrend:short, sma200_reclaim:short, sma50_bounce:long, sma50_bounce:short, sma50_rejection:short, spring_reversal:short, three_inside_up:short, three_line_strike_bull:short, tight_closes_breakout:short, trend_pullback:long, triple_bottom:short, ttm_squeeze:short, tweezer_bottom:short, upthrust:short

## Feature filters chosen (improve A and confirmed on B)

- long: ret5 >= -0.147, ibs <= 0.835, pos20 >= 0.868
- short: none

## Validated patterns (14) - good on A and confirmed on B

| Pattern:side | A n | A PF | B n | B PF | B win % | B avg R | Regimes | Size x |
|---|---|---|---|---|---|---|---|---|
| runaway_gap:long | 20 | 1.19 | 13 | 5.95 | 53.8 | 1.681 | bull | 1.25 |
| momentum_burst:long | 23 | 2.09 | 9 | 11.76 | 66.7 | 1.297 | bull | 1.25 |
| bollinger_squeeze:long | 28 | 3.59 | 9 | 19.08 | 66.7 | 0.818 | bull | 1.25 |
| tight_closes_breakout:long | 86 | 1.53 | 46 | 2.17 | 58.7 | 0.39 | bull,neutral | 1.25 |
| flag:long | 88 | 1.22 | 51 | 1.69 | 51.0 | 0.258 | bull,neutral | 1.25 |
| ichimoku_breakout:long | 49 | 1.26 | 22 | 1.7 | 54.5 | 0.234 | bull,bear | 1.25 |
| high52_breakout:long | 42 | 2.45 | 29 | 1.7 | 58.6 | 0.174 | bull,neutral | 1.25 |
| donchian55:long | 103 | 3.43 | 48 | 1.61 | 58.3 | 0.168 | bull,neutral | 1.25 |
| ttm_squeeze:long | 35 | 1.24 | 12 | 1.39 | 50.0 | 0.114 | neutral | 1.0 |
| base_breakout:long | 75 | 1.86 | 42 | 1.34 | 52.4 | 0.102 | bull,neutral | 1.0 |
| donchian20:long | 130 | 2.4 | 68 | 1.28 | 48.5 | 0.082 | bull,neutral | 1.0 |
| pocket_pivot:short | 192 | 1.22 | 75 | 1.09 | 41.3 | 0.049 | bear,neutral | 0.75 |
| double_bottom:long | 45 | 1.39 | 18 | 1.17 | 50.0 | 0.031 | bull | 0.75 |
| triple_bottom:long | 52 | 2.16 | 19 | 1.08 | 47.4 | 0.021 | bull,neutral | 0.75 |

## Exit tuning

Best on A: stop=atr3.0, target=none, hold=20d, scale=off
- avg % per trade: A 2.224 | B 1.464 vs default 1.164 | holdout C 0.686 vs default -0.053
- adopted by the bot: yes