# Champion vs challengers (data through 2026-12-18)

Backtests only. The live bot is **not** changed by this file. A challenger marked PROMOTE-CANDIDATE beat the champion on profit factor, total return, the last 12 months and all but at most one of the non-2022 years; it still needs review before it goes live.

Champion baseline reset 2026-11-30: it now includes the regression-z filter and the size tilt (both live) and drops the pre-filter cooldown live does not have; earlier PROMOTE-CANDIDATE flags were against an older setup and do not count toward the 3 consecutive weekly runs. Rows other than the first two are built with that cooldown. The live market gate and news veto are not modelled; PF with a size tilt is size-weighted.

| Variant | Trades | Win % | PF | Return % | Max DD % | Sharpe | Last 12m n | Last 12m win % | Last 12m PF | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| CHAMPION (live): A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, zreg20<-1.5, size tilt, hold 7, stop 4 ATR, 10% x 12, no pre-filter cooldown | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 2.39 | 67 | 74.6 | 4.1 | champion |
| live setup without the size tilt | 253 | 76.3 | 3.51 | 58.5 | 2.5 | 2.48 | 67 | 74.6 | 3.67 | better in 0/5 years |
| previous champion: A+E+F, SPY>200d, breadth, peer rank, vol60>=1.75% (no zreg, no tilt) | 313 | 74.1 | 2.79 | 60.4 | 4.3 | 2.24 | 84 | 75.0 | 3.45 | better in 1/5 years |
| previous champion: live setup without the volatility filter | 609 | 68.8 | 1.85 | 58.6 | 5.9 | 1.79 | 115 | 73.0 | 2.48 | better in 0/5 years |
| previous champion: A+E+F, SPY>200d, no breadth filter, no sector rank | 754 | 65.9 | 1.36 | 34.2 | 6.2 | 0.94 | 149 | 67.1 | 1.31 | better in 0/5 years |
| gate: strict bull regime | 561 | 67.0 | 1.45 | 30.3 | 5.2 | 1.07 | 86 | 69.8 | 1.54 | better in 0/5 years |
| gate: none (always on) | 880 | 65.5 | 1.28 | 31.4 | 8.5 | 0.79 | 177 | 65.5 | 1.25 | better in 0/5 years |
| hold 5 days | 773 | 63.6 | 1.29 | 28.1 | 8.0 | 0.73 | 151 | 61.6 | 1.16 | better in 0/5 years |
| hold 10 days | 745 | 67.2 | 1.39 | 36.4 | 7.4 | 0.93 | 148 | 68.2 | 1.41 | better in 0/5 years |
| stop 3 ATR | 763 | 65.9 | 1.35 | 34.7 | 6.5 | 0.92 | 152 | 67.8 | 1.33 | better in 0/5 years |
| stop 6 ATR | 752 | 66.0 | 1.41 | 37.8 | 6.0 | 1.06 | 149 | 67.1 | 1.38 | better in 0/5 years |
| exit: close > MA5 instead of prior high | 749 | 63.7 | 1.27 | 26.3 | 8.2 | 0.71 | 149 | 63.1 | 1.22 | better in 0/5 years |
| trend filter: only close > SMA200 | 1644 | 63.1 | 1.16 | 34.1 | 13.0 | 0.49 | 360 | 63.1 | 1.23 | better in 0/5 years |
| add rule G (3 down days) | 1568 | 63.9 | 1.15 | 29.0 | 9.7 | 0.57 | 323 | 65.0 | 1.17 | better in 0/5 years |
| A+E only | 585 | 64.8 | 1.38 | 25.9 | 4.9 | 1.0 | 111 | 67.6 | 1.42 | better in 0/5 years |
| hold 8 days | 748 | 66.8 | 1.38 | 35.4 | 7.3 | 0.95 | 148 | 68.2 | 1.36 | better in 0/5 years |
| hold 12 days | 743 | 67.4 | 1.38 | 36.0 | 7.5 | 0.91 | 148 | 68.2 | 1.38 | better in 0/5 years |
| hold 15 days | 742 | 67.5 | 1.39 | 36.3 | 7.5 | 0.92 | 148 | 68.2 | 1.37 | better in 0/5 years |
| hold 10 + strict bull gate | 557 | 68.0 | 1.44 | 29.5 | 7.1 | 0.96 | 85 | 70.6 | 1.61 | better in 0/5 years |
| hold 10 + stop 6 ATR | 742 | 67.3 | 1.43 | 39.4 | 7.4 | 1.01 | 147 | 68.0 | 1.5 | better in 0/5 years |
| A only | 422 | 65.6 | 1.44 | 19.2 | 3.9 | 1.04 | 74 | 73.0 | 1.51 | better in 0/5 years |
| A+E+F, 15 positions, 5/day | 768 | 66.0 | 1.43 | 32.5 | 5.0 | 1.07 | 150 | 66.7 | 1.31 | better in 0/5 years |
| size 8% x 10, 3/day | 728 | 65.4 | 1.36 | 25.5 | 4.9 | 0.95 | 144 | 66.0 | 1.26 | better in 0/5 years |
| size 12% x 10, 4/day | 744 | 65.7 | 1.37 | 42.4 | 7.5 | 0.94 | 148 | 66.9 | 1.3 | better in 0/5 years |
| lab: only if sector peers 3d < 0% | 630 | 67.1 | 1.62 | 45.9 | 5.3 | 1.31 | 128 | 69.5 | 1.64 | better in 0/5 years |
| lab: rank by weakest sector peers first | 754 | 66.7 | 1.45 | 43.7 | 6.5 | 1.11 | 150 | 68.0 | 1.34 | better in 0/5 years |
| lab: sector peers 3d < 0% and peers 20d > 0% | 363 | 68.6 | 1.94 | 36.7 | 3.5 | 1.56 | 72 | 70.8 | 2.04 | better in 0/5 years |
| lab: champion + sector-ETF rotation sleeve (top3 12-1m, monthly) | 921 | 64.6 | 1.51 | 77.5 | 7.9 | 1.24 | 177 | 64.4 | 1.35 | better in 0/5 years |
| lab: champion + bear-regime long sleeve (SPY<200d, stock>200d, rsi2<5) | 1030 | 66.3 | 1.42 | 60.0 | 7.5 | 1.32 | 195 | 66.7 | 1.39 | better in 0/5 years |
| lab: only if >=10% of universe RSI2<10 (breadth washout) | 610 | 68.4 | 1.77 | 51.5 | 5.6 | 1.71 | 116 | 73.3 | 2.5 | better in 0/5 years |
| lab: live setup (breadth+rank) + bear-regime long sleeve (breadth>=10%) | 849 | 68.3 | 1.71 | 77.9 | 6.8 | 1.79 | 158 | 69.0 | 2.15 | better in 0/5 years |
| LAB run19: size 1.5x if SPY 3d<-1% else 0.5x (PF is size-weighted) | 754 | 65.9 | 1.67 | 48.1 | 7.3 | 1.31 | 149 | 67.1 | 1.8 | better in 0/5 years |
| LAB run19: size 1.25x if SPY 3d<-1% else 0.75x (PF is size-weighted) | 754 | 65.9 | 1.49 | 41.0 | 6.7 | 1.15 | 149 | 67.1 | 1.5 | better in 0/5 years |
| lab: live setup + vol60>=1.75%, size 15% x 8 | 313 | 74.1 | 2.79 | 102.6 | 6.4 | 2.24 | 84 | 75.0 | 3.45 | better in 1/5 years |
| lab run52: live vol60>=1.75% setup, size 1.25x if dispersion pct>=0.5 else 0.75x (PF size-weighted) | 313 | 74.1 | 3.09 | 69.9 | 3.9 | 2.28 | 84 | 75.0 | 3.67 | better in 1/5 years |
| lab run30: live vol60>=1.75% setup, size 1.25x if SPY day IBS<0.3 else 0.75x (PF size-weighted) | 313 | 74.1 | 3.21 | 67.3 | 3.3 | 2.31 | 84 | 75.0 | 3.65 | better in 1/5 years |
| lab run57: live vol60>=1.75% setup, size 1.25x if SPY day volume >=1.1x its 20d avg else 0.75x (PF size-weighted) | 313 | 74.1 | 3.1 | 65.9 | 3.6 | 2.35 | 84 | 75.0 | 3.62 | better in 1/5 years |
| lab run58: live vol60>=1.75% setup, STACKED 3 tilts (disp pct>=0.5, SPY IBS<0.3, SPY vol ratio>=1.1; each 1.25x/0.75x, multiplied; PF size-weighted) | 313 | 74.1 | 3.97 | 87.4 | 2.8 | 2.27 | 84 | 75.0 | 4.25 | better in 1/5 years |
| lab run59: live vol60>=1.75% setup, STACKED 3 tilts with multiplier CLIPPED to 0.5-1.5x (PF size-weighted) | 313 | 74.1 | 3.63 | 73.2 | 2.7 | 2.35 | 84 | 75.0 | 3.98 | better in 1/5 years |
| lab run31: live vol60>=1.75% setup, STACKED tilts (disp pct>=0.5 and SPY IBS<0.3, each 1.25x/0.75x, multiplied; PF size-weighted) | 313 | 74.1 | 3.58 | 78.9 | 3.0 | 2.3 | 84 | 75.0 | 3.97 | better in 1/5 years |
| lab run36: vol60>=1.75% setup, skip bottom-third 20d dollar volume | 258 | 76.0 | 3.26 | 57.8 | 3.4 | 2.35 | 65 | 76.9 | 5.18 | better in 2/5 years |
| lab run44: vol60>=1.75% setup, 20d regression-residual z < -1.5 | 243 | 78.2 | 4.29 | 63.3 | 2.5 | 2.64 | 64 | 76.6 | 4.44 | reference only (pre-filter cooldown that live lacks, run 97) |
| lab run52b: live vol60>=1.75% setup + contraction D20 breakout sleeve (r10<=0.8*r60, vol>1.5x, hold 10) | 434 | 68.9 | 2.3 | 92.7 | 4.4 | 2.18 | 108 | 68.5 | 2.35 | better in 1/5 years |
| lab run152: live setup, only fresh signals (no A/E/F trigger in prior 2 sessions) | 228 | 77.2 | 5.04 | 68.1 | 2.0 | 2.58 | 61 | 77.0 | 5.15 | better in 2/5 years |
| lab run152: live setup, size 1.25x if fresh signal else 0.75x, clipped with the live tilt (PF size-weighted) | 253 | 76.3 | 4.31 | 79.2 | 2.1 | 2.58 | 67 | 74.6 | 4.25 | better in 2/5 years |
| lab run177: live setup, skip signals when SPY Ultimate Oscillator > 55.956 | 191 | 78.5 | 5.47 | 69.1 | 2.5 | 2.69 | 45 | 77.8 | 4.96 | reference only (cut was set using the test years, see the walk-forward row) |
| lab run177 walk-forward: skip when SPY Ultimate Oscillator is in the top third of earlier signals | 200 | 77.5 | 5.16 | 67.1 | 2.5 | 2.58 | 45 | 77.8 | 4.96 | better in 4/5 years |
| lab run187: live setup, size 1.25x from the 2nd washout session else 0.75x, clipped with the live tilt (PF size-weighted) | 253 | 76.3 | 4.7 | 75.4 | 1.9 | 2.7 | 67 | 74.6 | 4.63 | PROMOTE-CANDIDATE |

## Profit factor by year

| Variant | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| CHAMPION (live): A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, zreg20<-1.5, size tilt, hold 7, stop 4 ATR, 10% x 12, no pre-filter cooldown | 7.63 | 0.2 | 3.95 | 12.19 | 2.02 | 4.05 |
| live setup without the size tilt | 4.11 | 0.12 | 2.27 | 12.06 | 1.97 | 3.62 |
| previous champion: A+E+F, SPY>200d, breadth, peer rank, vol60>=1.75% (no zreg, no tilt) | 2.41 | 0.87 | 1.62 | 4.74 | 2.51 | 3.2 |
| previous champion: live setup without the volatility filter | 1.87 | 0.13 | 1.42 | 2.19 | 1.92 | 2.51 |
| previous champion: A+E+F, SPY>200d, no breadth filter, no sector rank | 1.78 | 0.15 | 1.39 | 1.57 | 1.24 | 1.33 |
| gate: strict bull regime | 1.78 | 0.08 | 1.86 | 1.41 | 1.27 | 1.58 |
| gate: none (always on) | 1.78 | 0.55 | 1.54 | 1.57 | 1.19 | 1.26 |
| hold 5 days | 1.65 | 0.14 | 1.11 | 1.71 | 1.21 | 1.18 |
| hold 10 days | 1.89 | 0.15 | 1.27 | 1.63 | 1.27 | 1.41 |
| stop 3 ATR | 1.72 | 0.15 | 1.34 | 1.58 | 1.2 | 1.36 |
| stop 6 ATR | 1.89 | 0.15 | 1.41 | 1.58 | 1.25 | 1.4 |
| exit: close > MA5 instead of prior high | 1.92 | 0.12 | 1.0 | 1.55 | 1.29 | 1.21 |
| trend filter: only close > SMA200 | 1.33 | 0.14 | 1.22 | 1.37 | 1.03 | 1.23 |
| add rule G (3 down days) | 1.43 | 0.33 | 1.01 | 1.19 | 1.3 | 1.16 |
| A+E only | 1.53 | 0.07 | 1.57 | 1.38 | 1.61 | 1.47 |
| hold 8 days | 1.78 | 0.15 | 1.33 | 1.55 | 1.34 | 1.36 |
| hold 12 days | 1.81 | 0.15 | 1.34 | 1.62 | 1.26 | 1.37 |
| hold 15 days | 1.8 | 0.15 | 1.34 | 1.62 | 1.29 | 1.37 |
| hold 10 + strict bull gate | 1.82 | 0.07 | 1.63 | 1.39 | 1.34 | 1.6 |
| hold 10 + stop 6 ATR | 2.01 | 0.16 | 1.33 | 1.61 | 1.23 | 1.5 |
| A only | 1.7 | 0.12 | 1.58 | 1.43 | 1.52 | 1.6 |
| A+E+F, 15 positions, 5/day | 1.81 | 0.15 | 1.34 | 1.75 | 1.41 | 1.31 |
| size 8% x 10, 3/day | 1.82 | 0.18 | 1.47 | 1.5 | 1.24 | 1.29 |
| size 12% x 10, 4/day | 1.8 | 0.15 | 1.38 | 1.59 | 1.24 | 1.32 |
| lab: only if sector peers 3d < 0% | 2.0 | 0.19 | 1.32 | 2.02 | 1.64 | 1.63 |
| lab: rank by weakest sector peers first | 1.82 | 0.15 | 1.42 | 1.76 | 1.39 | 1.36 |
| lab: sector peers 3d < 0% and peers 20d > 0% | 2.27 | 0.16 | 1.84 | 2.27 | 1.87 | 1.88 |
| lab: champion + sector-ETF rotation sleeve (top3 12-1m, monthly) | 1.93 | 0.71 | 1.4 | 2.02 | 1.64 | 1.33 |
| lab: champion + bear-regime long sleeve (SPY<200d, stock>200d, rsi2<5) | 1.78 | 1.21 | 1.6 | 1.57 | 1.21 | 1.41 |
| lab: only if >=10% of universe RSI2<10 (breadth washout) | 2.03 | 0.13 | 1.35 | 1.93 | 1.71 | 2.51 |
| lab: live setup (breadth+rank) + bear-regime long sleeve (breadth>=10%) | 1.87 | 1.09 | 1.5 | 2.19 | 1.92 | 2.16 |
| LAB run19: size 1.5x if SPY 3d<-1% else 0.5x (PF is size-weighted) | 2.78 | 0.1 | 1.14 | 2.24 | 1.53 | 1.82 |
| LAB run19: size 1.25x if SPY 3d<-1% else 0.75x (PF is size-weighted) | 2.14 | 0.12 | 1.27 | 1.82 | 1.37 | 1.52 |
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
| lab run152: live setup, only fresh signals (no A/E/F trigger in prior 2 sessions) | 7.63 | 0.2 | 2.99 | 11.73 | 3.3 | 4.94 |
| lab run152: live setup, size 1.25x if fresh signal else 0.75x, clipped with the live tilt (PF size-weighted) | 7.09 | 0.2 | 3.5 | 11.94 | 2.33 | 4.15 |
| lab run177: live setup, skip signals when SPY Ultimate Oscillator > 55.956 | 12.97 | None | 4.32 | 15.4 | 2.81 | 4.92 |
| lab run177 walk-forward: skip when SPY Ultimate Oscillator is in the top third of earlier signals | 7.63 | 0.2 | 4.23 | 15.31 | 2.9 | 4.92 |
| lab run187: live setup, size 1.25x from the 2nd washout session else 0.75x, clipped with the live tilt (PF size-weighted) | 8.88 | 0.25 | 3.36 | 12.29 | 2.62 | 4.6 |
