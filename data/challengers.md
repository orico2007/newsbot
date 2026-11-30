# Champion vs challengers (data through 2026-11-27)

Backtests only. The live bot is **not** changed by this file. A challenger marked PROMOTE-CANDIDATE beat the champion on profit factor, total return, the last 12 months and all but at most one of the non-2022 years; it still needs review before it goes live.

Champion baseline reset 2026-11-30: it now includes the regression-z filter and the size tilt (both live) and drops the pre-filter cooldown live does not have; earlier PROMOTE-CANDIDATE flags were against an older setup and do not count toward the 3 consecutive weekly runs. Rows other than the first two are built with that cooldown. The live market gate and news veto are not modelled; PF with a size tilt is size-weighted.

| Variant | Trades | Win % | PF | Return % | Max DD % | Sharpe | Last 12m n | Last 12m win % | Last 12m PF | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| CHAMPION (live): A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, zreg20<-1.5, size tilt, hold 7, stop 4 ATR, 10% x 12, no pre-filter cooldown | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 2.39 | 76 | 75.0 | 4.52 | champion |
| live setup without the size tilt | 253 | 76.3 | 3.51 | 58.5 | 2.5 | 2.48 | 76 | 75.0 | 4.01 | better in 0/5 years |
| previous champion: A+E+F, SPY>200d, breadth, peer rank, vol60>=1.75% (no zreg, no tilt) | 313 | 74.1 | 2.79 | 60.4 | 4.3 | 2.24 | 93 | 76.3 | 3.79 | better in 1/5 years |
| previous champion: live setup without the volatility filter | 609 | 68.8 | 1.85 | 58.6 | 5.9 | 1.79 | 125 | 74.4 | 2.73 | better in 0/5 years |
| previous champion: A+E+F, SPY>200d, no breadth filter, no sector rank | 753 | 65.9 | 1.36 | 34.0 | 6.2 | 0.95 | 159 | 67.9 | 1.37 | better in 0/5 years |
| gate: strict bull regime | 561 | 67.0 | 1.45 | 30.3 | 5.2 | 1.07 | 87 | 70.1 | 1.54 | better in 0/5 years |
| gate: none (always on) | 866 | 65.7 | 1.29 | 32.6 | 8.7 | 0.82 | 173 | 68.2 | 1.4 | better in 0/5 years |
| hold 5 days | 772 | 63.6 | 1.29 | 27.8 | 8.0 | 0.73 | 161 | 62.7 | 1.22 | better in 0/5 years |
| hold 10 days | 744 | 67.2 | 1.39 | 36.2 | 7.4 | 0.93 | 158 | 69.0 | 1.47 | better in 0/5 years |
| stop 3 ATR | 762 | 65.9 | 1.35 | 34.4 | 6.5 | 0.92 | 162 | 68.5 | 1.39 | better in 0/5 years |
| stop 6 ATR | 751 | 65.9 | 1.4 | 37.5 | 6.0 | 1.06 | 159 | 67.9 | 1.44 | better in 0/5 years |
| exit: close > MA5 instead of prior high | 748 | 63.6 | 1.27 | 26.1 | 8.2 | 0.71 | 159 | 63.5 | 1.28 | better in 0/5 years |
| trend filter: only close > SMA200 | 1642 | 63.0 | 1.15 | 33.8 | 13.0 | 0.49 | 379 | 63.1 | 1.24 | better in 0/5 years |
| add rule G (3 down days) | 1562 | 63.8 | 1.14 | 28.2 | 9.7 | 0.56 | 336 | 64.6 | 1.17 | better in 0/5 years |
| A+E only | 584 | 64.7 | 1.38 | 25.7 | 4.9 | 1.0 | 120 | 69.2 | 1.55 | better in 0/5 years |
| hold 8 days | 747 | 66.8 | 1.38 | 35.2 | 7.3 | 0.95 | 158 | 69.0 | 1.42 | better in 0/5 years |
| hold 12 days | 742 | 67.4 | 1.38 | 35.8 | 7.5 | 0.91 | 158 | 69.0 | 1.44 | better in 0/5 years |
| hold 15 days | 741 | 67.5 | 1.39 | 36.1 | 7.5 | 0.92 | 158 | 69.0 | 1.43 | better in 0/5 years |
| hold 10 + strict bull gate | 557 | 68.0 | 1.44 | 29.5 | 7.1 | 0.96 | 86 | 70.9 | 1.62 | better in 0/5 years |
| hold 10 + stop 6 ATR | 741 | 67.2 | 1.43 | 39.1 | 7.4 | 1.02 | 157 | 68.8 | 1.56 | better in 0/5 years |
| A only | 421 | 65.6 | 1.44 | 19.0 | 3.9 | 1.03 | 82 | 75.6 | 1.72 | better in 0/5 years |
| A+E+F, 15 positions, 5/day | 767 | 66.0 | 1.43 | 32.3 | 5.0 | 1.08 | 161 | 67.7 | 1.42 | better in 0/5 years |
| size 8% x 10, 3/day | 727 | 65.3 | 1.36 | 25.3 | 4.9 | 0.96 | 153 | 66.7 | 1.31 | better in 0/5 years |
| size 12% x 10, 4/day | 743 | 65.7 | 1.37 | 42.2 | 7.5 | 0.95 | 158 | 67.7 | 1.36 | better in 0/5 years |
| lab: only if sector peers 3d < 0% | 629 | 67.1 | 1.62 | 45.7 | 5.3 | 1.32 | 135 | 71.1 | 1.76 | better in 0/5 years |
| lab: rank by weakest sector peers first | 753 | 66.7 | 1.45 | 43.5 | 6.5 | 1.12 | 160 | 69.4 | 1.43 | better in 0/5 years |
| lab: sector peers 3d < 0% and peers 20d > 0% | 363 | 68.6 | 1.94 | 36.7 | 3.5 | 1.56 | 79 | 73.4 | 2.28 | better in 0/5 years |
| lab: champion + sector-ETF rotation sleeve (top3 12-1m, monthly) | 917 | 64.7 | 1.53 | 78.7 | 7.9 | 1.27 | 186 | 66.1 | 1.47 | better in 0/5 years |
| lab: champion + bear-regime long sleeve (SPY<200d, stock>200d, rsi2<5) | 1011 | 66.9 | 1.46 | 63.4 | 7.5 | 1.43 | 188 | 70.2 | 1.61 | better in 0/5 years |
| lab: only if >=10% of universe RSI2<10 (breadth washout) | 610 | 68.4 | 1.77 | 51.5 | 5.6 | 1.71 | 126 | 74.6 | 2.67 | better in 0/5 years |
| lab: live setup (breadth+rank) + bear-regime long sleeve (breadth>=10%) | 830 | 68.9 | 1.78 | 81.6 | 6.8 | 1.92 | 151 | 74.2 | 3.0 | better in 0/5 years |
| LAB run19: size 1.5x if SPY 3d<-1% else 0.5x (PF is size-weighted) | 753 | 65.9 | 1.67 | 48.0 | 7.3 | 1.32 | 159 | 67.9 | 1.92 | better in 0/5 years |
| LAB run19: size 1.25x if SPY 3d<-1% else 0.75x (PF is size-weighted) | 753 | 65.9 | 1.49 | 40.8 | 6.7 | 1.16 | 159 | 67.9 | 1.58 | better in 0/5 years |
| lab: live setup + vol60>=1.75%, size 15% x 8 | 313 | 74.1 | 2.79 | 102.6 | 6.4 | 2.24 | 93 | 76.3 | 3.79 | better in 1/5 years |
| lab run52: live vol60>=1.75% setup, size 1.25x if dispersion pct>=0.5 else 0.75x (PF size-weighted) | 313 | 74.1 | 3.09 | 69.9 | 3.9 | 2.28 | 93 | 76.3 | 4.05 | better in 1/5 years |
| lab run30: live vol60>=1.75% setup, size 1.25x if SPY day IBS<0.3 else 0.75x (PF size-weighted) | 313 | 74.1 | 3.21 | 67.3 | 3.3 | 2.31 | 93 | 76.3 | 4.11 | better in 1/5 years |
| lab run57: live vol60>=1.75% setup, size 1.25x if SPY day volume >=1.1x its 20d avg else 0.75x (PF size-weighted) | 313 | 74.1 | 3.1 | 65.9 | 3.6 | 2.35 | 93 | 76.3 | 3.88 | better in 1/5 years |
| lab run58: live vol60>=1.75% setup, STACKED 3 tilts (disp pct>=0.5, SPY IBS<0.3, SPY vol ratio>=1.1; each 1.25x/0.75x, multiplied; PF size-weighted) | 313 | 74.1 | 3.97 | 87.4 | 2.8 | 2.27 | 93 | 76.3 | 4.66 | better in 1/5 years |
| lab run59: live vol60>=1.75% setup, STACKED 3 tilts with multiplier CLIPPED to 0.5-1.5x (PF size-weighted) | 313 | 74.1 | 3.63 | 73.2 | 2.7 | 2.35 | 93 | 76.3 | 4.4 | better in 1/5 years |
| lab run31: live vol60>=1.75% setup, STACKED tilts (disp pct>=0.5 and SPY IBS<0.3, each 1.25x/0.75x, multiplied; PF size-weighted) | 313 | 74.1 | 3.58 | 78.9 | 3.0 | 2.3 | 93 | 76.3 | 4.49 | better in 1/5 years |
| lab run36: vol60>=1.75% setup, skip bottom-third 20d dollar volume | 258 | 76.0 | 3.26 | 57.8 | 3.4 | 2.35 | 74 | 79.7 | 5.91 | better in 2/5 years |
| lab run44: vol60>=1.75% setup, 20d regression-residual z < -1.5 | 243 | 78.2 | 4.29 | 63.3 | 2.5 | 2.64 | 73 | 78.1 | 4.95 | reference only (pre-filter cooldown that live lacks, run 97) |
| lab run52b: live vol60>=1.75% setup + contraction D20 breakout sleeve (r10<=0.8*r60, vol>1.5x, hold 10) | 434 | 68.9 | 2.3 | 92.7 | 4.4 | 2.18 | 118 | 69.5 | 2.45 | better in 1/5 years |

## Profit factor by year

| Variant | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| CHAMPION (live): A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, zreg20<-1.5, size tilt, hold 7, stop 4 ATR, 10% x 12, no pre-filter cooldown | 7.63 | 0.2 | 3.95 | 12.19 | 2.02 | 4.05 |
| live setup without the size tilt | 4.11 | 0.12 | 2.27 | 12.06 | 1.97 | 3.62 |
| previous champion: A+E+F, SPY>200d, breadth, peer rank, vol60>=1.75% (no zreg, no tilt) | 2.41 | 0.87 | 1.62 | 4.74 | 2.51 | 3.2 |
| previous champion: live setup without the volatility filter | 1.87 | 0.13 | 1.42 | 2.19 | 1.92 | 2.51 |
| previous champion: A+E+F, SPY>200d, no breadth filter, no sector rank | 1.78 | 0.15 | 1.39 | 1.57 | 1.24 | 1.32 |
| gate: strict bull regime | 1.78 | 0.08 | 1.86 | 1.41 | 1.27 | 1.58 |
| gate: none (always on) | 1.78 | 0.55 | 1.54 | 1.57 | 1.19 | 1.35 |
| hold 5 days | 1.65 | 0.14 | 1.11 | 1.71 | 1.21 | 1.17 |
| hold 10 days | 1.89 | 0.15 | 1.27 | 1.63 | 1.27 | 1.4 |
| stop 3 ATR | 1.72 | 0.15 | 1.34 | 1.58 | 1.2 | 1.36 |
| stop 6 ATR | 1.89 | 0.15 | 1.41 | 1.58 | 1.25 | 1.39 |
| exit: close > MA5 instead of prior high | 1.92 | 0.12 | 1.0 | 1.55 | 1.29 | 1.2 |
| trend filter: only close > SMA200 | 1.33 | 0.14 | 1.22 | 1.37 | 1.03 | 1.23 |
| add rule G (3 down days) | 1.43 | 0.33 | 1.01 | 1.19 | 1.3 | 1.14 |
| A+E only | 1.53 | 0.07 | 1.57 | 1.38 | 1.61 | 1.45 |
| hold 8 days | 1.78 | 0.15 | 1.33 | 1.55 | 1.34 | 1.35 |
| hold 12 days | 1.81 | 0.15 | 1.34 | 1.62 | 1.26 | 1.37 |
| hold 15 days | 1.8 | 0.15 | 1.34 | 1.62 | 1.29 | 1.36 |
| hold 10 + strict bull gate | 1.82 | 0.07 | 1.63 | 1.39 | 1.34 | 1.6 |
| hold 10 + stop 6 ATR | 2.01 | 0.16 | 1.33 | 1.61 | 1.23 | 1.49 |
| A only | 1.7 | 0.12 | 1.58 | 1.43 | 1.52 | 1.57 |
| A+E+F, 15 positions, 5/day | 1.81 | 0.15 | 1.34 | 1.75 | 1.41 | 1.31 |
| size 8% x 10, 3/day | 1.82 | 0.18 | 1.47 | 1.5 | 1.24 | 1.28 |
| size 12% x 10, 4/day | 1.8 | 0.15 | 1.38 | 1.59 | 1.24 | 1.31 |
| lab: only if sector peers 3d < 0% | 2.0 | 0.19 | 1.32 | 2.02 | 1.64 | 1.62 |
| lab: rank by weakest sector peers first | 1.82 | 0.15 | 1.42 | 1.76 | 1.39 | 1.35 |
| lab: sector peers 3d < 0% and peers 20d > 0% | 2.27 | 0.16 | 1.84 | 2.27 | 1.87 | 1.88 |
| lab: champion + sector-ETF rotation sleeve (top3 12-1m, monthly) | 1.93 | 0.71 | 1.4 | 2.02 | 1.64 | 1.37 |
| lab: champion + bear-regime long sleeve (SPY<200d, stock>200d, rsi2<5) | 1.78 | 1.2 | 1.6 | 1.57 | 1.21 | 1.58 |
| lab: only if >=10% of universe RSI2<10 (breadth washout) | 2.03 | 0.13 | 1.35 | 1.93 | 1.71 | 2.51 |
| lab: live setup (breadth+rank) + bear-regime long sleeve (breadth>=10%) | 1.87 | 1.07 | 1.5 | 2.19 | 1.92 | 2.81 |
| LAB run19: size 1.5x if SPY 3d<-1% else 0.5x (PF is size-weighted) | 2.78 | 0.1 | 1.14 | 2.24 | 1.53 | 1.81 |
| LAB run19: size 1.25x if SPY 3d<-1% else 0.75x (PF is size-weighted) | 2.14 | 0.12 | 1.27 | 1.82 | 1.37 | 1.51 |
| lab: live setup + vol60>=1.75%, size 15% x 8 | 2.41 | 0.87 | 1.62 | 4.74 | 2.51 | 3.2 |
| lab run52: live vol60>=1.75% setup, size 1.25x if dispersion pct>=0.5 else 0.75x (PF size-weighted) | 2.93 | 0.87 | 1.78 | 5.3 | 2.58 | 3.49 |
| lab run30: live vol60>=1.75% setup, size 1.25x if SPY day IBS<0.3 else 0.75x (PF size-weighted) | 2.96 | 0.95 | 2.18 | 5.2 | 2.87 | 3.32 |
| lab run57: live vol60>=1.75% setup, size 1.25x if SPY day volume >=1.1x its 20d avg else 0.75x (PF size-weighted) | 2.95 | 1.37 | 1.98 | 5.03 | 2.74 | 3.3 |
| lab run58: live vol60>=1.75% setup, STACKED 3 tilts (disp pct>=0.5, SPY IBS<0.3, SPY vol ratio>=1.1; each 1.25x/0.75x, multiplied; PF size-weighted) | 4.37 | 1.45 | 3.08 | 6.24 | 3.05 | 3.93 |
| lab run59: live vol60>=1.75% setup, STACKED 3 tilts with multiplier CLIPPED to 0.5-1.5x (PF size-weighted) | 3.79 | 1.45 | 2.53 | 5.69 | 3.05 | 3.66 |
| lab run31: live vol60>=1.75% setup, STACKED tilts (disp pct>=0.5 and SPY IBS<0.3, each 1.25x/0.75x, multiplied; PF size-weighted) | 3.74 | 0.95 | 2.44 | 5.85 | 2.9 | 3.73 |
| lab run36: vol60>=1.75% setup, skip bottom-third 20d dollar volume | 2.71 | 0.87 | 2.04 | 5.41 | 2.4 | 4.77 |
| lab run44: vol60>=1.75% setup, 20d regression-residual z < -1.5 | 4.11 | 0.12 | 2.7 | 11.74 | 3.1 | 4.27 |
| lab run52b: live vol60>=1.75% setup + contraction D20 breakout sleeve (r10<=0.8*r60, vol>1.5x, hold 10) | 2.33 | 1.27 | 2.08 | 2.8 | 2.31 | 2.24 |
