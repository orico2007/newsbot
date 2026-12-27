# Champion vs challengers (data through 2026-12-24)

Backtests only. The live bot is **not** changed by this file. A challenger marked PROMOTE-CANDIDATE beat the champion on profit factor, total return, the last 12 months and all but at most one of the non-2022 years; it still needs review before it goes live.

Champion baseline reset 2026-11-30: it now includes the regression-z filter and the size tilt (both live) and drops the pre-filter cooldown live does not have; earlier PROMOTE-CANDIDATE flags were against an older setup and do not count toward the 3 consecutive weekly runs. Rows other than the first two are built with that cooldown. The live market gate and news veto are not modelled; PF with a size tilt is size-weighted.

| Variant | Trades | Win % | PF | Return % | Max DD % | Sharpe | Last 12m n | Last 12m win % | Last 12m PF | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| CHAMPION (live): A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, zreg20<-1.5, size tilt, hold 7, stop 4 ATR, 10% x 12, no pre-filter cooldown | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 2.39 | 67 | 74.6 | 4.1 | champion |
| live setup without the size tilt | 253 | 76.3 | 3.51 | 58.5 | 2.5 | 2.48 | 67 | 74.6 | 3.67 | better in 0/5 years |
| previous champion: A+E+F, SPY>200d, breadth, peer rank, vol60>=1.75% (no zreg, no tilt) | 312 | 74.4 | 2.89 | 61.7 | 4.3 | 2.28 | 84 | 75.0 | 3.45 | better in 1/5 years |
| previous champion: live setup without the volatility filter | 610 | 68.9 | 1.86 | 58.9 | 5.9 | 1.79 | 115 | 73.0 | 2.48 | better in 0/5 years |
| previous champion: A+E+F, SPY>200d, no breadth filter, no sector rank | 755 | 65.8 | 1.36 | 33.9 | 6.2 | 0.94 | 148 | 67.6 | 1.31 | better in 0/5 years |
| gate: strict bull regime | 562 | 66.9 | 1.45 | 30.0 | 5.2 | 1.06 | 84 | 70.2 | 1.53 | better in 0/5 years |
| gate: none (always on) | 881 | 65.4 | 1.27 | 31.0 | 8.5 | 0.78 | 176 | 65.9 | 1.25 | better in 0/5 years |
| hold 5 days | 774 | 63.6 | 1.29 | 27.8 | 8.0 | 0.72 | 150 | 62.0 | 1.17 | better in 0/5 years |
| hold 10 days | 746 | 67.3 | 1.39 | 36.6 | 7.4 | 0.93 | 147 | 68.7 | 1.41 | better in 0/5 years |
| stop 3 ATR | 764 | 65.8 | 1.35 | 34.4 | 6.5 | 0.91 | 151 | 68.2 | 1.34 | better in 0/5 years |
| stop 6 ATR | 753 | 65.9 | 1.4 | 37.5 | 6.0 | 1.05 | 148 | 67.6 | 1.38 | better in 0/5 years |
| exit: close > MA5 instead of prior high | 750 | 63.7 | 1.27 | 26.4 | 8.2 | 0.71 | 148 | 63.5 | 1.22 | better in 0/5 years |
| trend filter: only close > SMA200 | 1647 | 63.0 | 1.15 | 33.9 | 13.0 | 0.49 | 357 | 63.3 | 1.24 | better in 0/5 years |
| add rule G (3 down days) | 1571 | 63.8 | 1.14 | 28.8 | 9.7 | 0.56 | 320 | 65.3 | 1.18 | better in 0/5 years |
| A+E only | 587 | 64.9 | 1.39 | 26.4 | 4.9 | 1.02 | 110 | 68.2 | 1.43 | better in 0/5 years |
| hold 8 days | 749 | 66.9 | 1.38 | 35.6 | 7.3 | 0.95 | 147 | 68.7 | 1.37 | better in 0/5 years |
| hold 12 days | 744 | 67.5 | 1.39 | 36.2 | 7.5 | 0.91 | 147 | 68.7 | 1.38 | better in 0/5 years |
| hold 15 days | 743 | 67.6 | 1.39 | 36.5 | 7.5 | 0.92 | 147 | 68.7 | 1.38 | better in 0/5 years |
| hold 10 + strict bull gate | 558 | 68.1 | 1.44 | 29.7 | 7.1 | 0.96 | 83 | 71.1 | 1.61 | better in 0/5 years |
| hold 10 + stop 6 ATR | 743 | 67.3 | 1.43 | 39.6 | 7.4 | 1.02 | 146 | 68.5 | 1.5 | better in 0/5 years |
| A only | 424 | 65.8 | 1.46 | 19.7 | 3.9 | 1.06 | 73 | 74.0 | 1.52 | better in 0/5 years |
| A+E+F, 15 positions, 5/day | 769 | 65.9 | 1.43 | 32.3 | 5.0 | 1.07 | 149 | 67.1 | 1.32 | better in 0/5 years |
| size 8% x 10, 3/day | 729 | 65.3 | 1.36 | 25.3 | 4.9 | 0.95 | 143 | 66.4 | 1.26 | better in 0/5 years |
| size 12% x 10, 4/day | 745 | 65.6 | 1.36 | 42.1 | 7.5 | 0.94 | 147 | 67.3 | 1.31 | better in 0/5 years |
| lab: only if sector peers 3d < 0% | 631 | 67.2 | 1.62 | 46.3 | 5.3 | 1.32 | 127 | 70.1 | 1.64 | better in 0/5 years |
| lab: rank by weakest sector peers first | 755 | 66.6 | 1.45 | 43.4 | 6.5 | 1.11 | 149 | 68.5 | 1.34 | better in 0/5 years |
| lab: sector peers 3d < 0% and peers 20d > 0% | 364 | 68.7 | 1.94 | 37.0 | 3.5 | 1.57 | 72 | 70.8 | 2.04 | better in 0/5 years |
| lab: champion + sector-ETF rotation sleeve (top3 12-1m, monthly) | 922 | 64.5 | 1.51 | 77.2 | 7.9 | 1.24 | 176 | 64.8 | 1.35 | better in 0/5 years |
| lab: champion + bear-regime long sleeve (SPY<200d, stock>200d, rsi2<5) | 1033 | 66.3 | 1.42 | 59.9 | 7.5 | 1.32 | 196 | 67.3 | 1.4 | better in 0/5 years |
| lab: only if >=10% of universe RSI2<10 (breadth washout) | 611 | 68.4 | 1.77 | 51.9 | 5.6 | 1.71 | 116 | 73.3 | 2.5 | better in 0/5 years |
| lab: live setup (breadth+rank) + bear-regime long sleeve (breadth>=10%) | 850 | 68.4 | 1.72 | 78.6 | 6.8 | 1.8 | 158 | 69.0 | 2.17 | better in 0/5 years |
| LAB run19: size 1.5x if SPY 3d<-1% else 0.5x (PF is size-weighted) | 755 | 65.8 | 1.66 | 47.9 | 7.3 | 1.3 | 148 | 67.6 | 1.8 | better in 0/5 years |
| LAB run19: size 1.25x if SPY 3d<-1% else 0.75x (PF is size-weighted) | 755 | 65.8 | 1.49 | 40.8 | 6.7 | 1.15 | 148 | 67.6 | 1.5 | better in 0/5 years |
| lab: live setup + vol60>=1.75%, size 15% x 8 | 312 | 74.4 | 2.89 | 105.3 | 6.4 | 2.28 | 84 | 75.0 | 3.45 | better in 1/5 years |
| lab run52: live vol60>=1.75% setup, size 1.25x if dispersion pct>=0.5 else 0.75x (PF size-weighted) | 312 | 74.4 | 3.23 | 71.7 | 3.9 | 2.33 | 84 | 75.0 | 3.67 | better in 1/5 years |
| lab run30: live vol60>=1.75% setup, size 1.25x if SPY day IBS<0.3 else 0.75x (PF size-weighted) | 312 | 74.4 | 3.3 | 68.4 | 3.3 | 2.34 | 84 | 75.0 | 3.65 | better in 1/5 years |
| lab run57: live vol60>=1.75% setup, size 1.25x if SPY day volume >=1.1x its 20d avg else 0.75x (PF size-weighted) | 312 | 74.4 | 3.25 | 67.7 | 3.6 | 2.4 | 84 | 75.0 | 3.62 | better in 1/5 years |
| lab run58: live vol60>=1.75% setup, STACKED 3 tilts (disp pct>=0.5, SPY IBS<0.3, SPY vol ratio>=1.1; each 1.25x/0.75x, multiplied; PF size-weighted) | 312 | 74.4 | 4.16 | 89.3 | 2.8 | 2.3 | 84 | 75.0 | 4.25 | better in 1/5 years |
| lab run59: live vol60>=1.75% setup, STACKED 3 tilts with multiplier CLIPPED to 0.5-1.5x (PF size-weighted) | 312 | 74.4 | 3.81 | 74.9 | 2.7 | 2.4 | 84 | 75.0 | 3.98 | better in 1/5 years |
| lab run31: live vol60>=1.75% setup, STACKED tilts (disp pct>=0.5 and SPY IBS<0.3, each 1.25x/0.75x, multiplied; PF size-weighted) | 312 | 74.4 | 3.71 | 80.3 | 3.0 | 2.33 | 84 | 75.0 | 3.97 | better in 1/5 years |
| lab run36: vol60>=1.75% setup, skip bottom-third 20d dollar volume | 257 | 76.3 | 3.4 | 59.2 | 3.4 | 2.4 | 65 | 76.9 | 5.18 | better in 2/5 years |
| lab run44: vol60>=1.75% setup, 20d regression-residual z < -1.5 | 243 | 78.2 | 4.29 | 63.3 | 2.5 | 2.64 | 64 | 76.6 | 4.44 | reference only (pre-filter cooldown that live lacks, run 97) |
| lab run52b: live vol60>=1.75% setup + contraction D20 breakout sleeve (r10<=0.8*r60, vol>1.5x, hold 10) | 433 | 69.1 | 2.34 | 94.3 | 4.4 | 2.2 | 108 | 68.5 | 2.35 | better in 1/5 years |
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
| previous champion: A+E+F, SPY>200d, breadth, peer rank, vol60>=1.75% (no zreg, no tilt) | 3.07 | 0.87 | 1.62 | 4.74 | 2.51 | 3.2 |
| previous champion: live setup without the volatility filter | 1.9 | 0.13 | 1.42 | 2.19 | 1.92 | 2.51 |
| previous champion: A+E+F, SPY>200d, no breadth filter, no sector rank | 1.75 | 0.15 | 1.39 | 1.57 | 1.24 | 1.33 |
| gate: strict bull regime | 1.74 | 0.08 | 1.86 | 1.41 | 1.27 | 1.58 |
| gate: none (always on) | 1.75 | 0.55 | 1.54 | 1.57 | 1.19 | 1.26 |
| hold 5 days | 1.62 | 0.14 | 1.11 | 1.71 | 1.21 | 1.18 |
| hold 10 days | 1.9 | 0.15 | 1.27 | 1.63 | 1.27 | 1.41 |
| stop 3 ATR | 1.69 | 0.15 | 1.34 | 1.58 | 1.2 | 1.36 |
| stop 6 ATR | 1.85 | 0.15 | 1.41 | 1.58 | 1.25 | 1.4 |
| exit: close > MA5 instead of prior high | 1.93 | 0.12 | 1.0 | 1.55 | 1.29 | 1.21 |
| trend filter: only close > SMA200 | 1.32 | 0.14 | 1.22 | 1.37 | 1.03 | 1.23 |
| add rule G (3 down days) | 1.42 | 0.33 | 1.01 | 1.19 | 1.3 | 1.16 |
| A+E only | 1.58 | 0.07 | 1.57 | 1.38 | 1.61 | 1.47 |
| hold 8 days | 1.79 | 0.15 | 1.33 | 1.55 | 1.34 | 1.36 |
| hold 12 days | 1.82 | 0.15 | 1.34 | 1.62 | 1.26 | 1.37 |
| hold 15 days | 1.82 | 0.15 | 1.34 | 1.62 | 1.29 | 1.37 |
| hold 10 + strict bull gate | 1.83 | 0.07 | 1.63 | 1.39 | 1.34 | 1.6 |
| hold 10 + stop 6 ATR | 2.03 | 0.16 | 1.33 | 1.61 | 1.23 | 1.5 |
| A only | 1.77 | 0.12 | 1.58 | 1.43 | 1.52 | 1.6 |
| A+E+F, 15 positions, 5/day | 1.78 | 0.15 | 1.34 | 1.75 | 1.41 | 1.31 |
| size 8% x 10, 3/day | 1.79 | 0.18 | 1.47 | 1.5 | 1.24 | 1.29 |
| size 12% x 10, 4/day | 1.77 | 0.15 | 1.38 | 1.59 | 1.24 | 1.32 |
| lab: only if sector peers 3d < 0% | 2.04 | 0.19 | 1.32 | 2.02 | 1.64 | 1.63 |
| lab: rank by weakest sector peers first | 1.79 | 0.15 | 1.42 | 1.76 | 1.39 | 1.36 |
| lab: sector peers 3d < 0% and peers 20d > 0% | 2.32 | 0.16 | 1.84 | 2.27 | 1.87 | 1.88 |
| lab: champion + sector-ETF rotation sleeve (top3 12-1m, monthly) | 1.9 | 0.71 | 1.4 | 2.02 | 1.64 | 1.33 |
| lab: champion + bear-regime long sleeve (SPY<200d, stock>200d, rsi2<5) | 1.75 | 1.21 | 1.6 | 1.57 | 1.21 | 1.42 |
| lab: only if >=10% of universe RSI2<10 (breadth washout) | 2.05 | 0.13 | 1.35 | 1.93 | 1.71 | 2.51 |
| lab: live setup (breadth+rank) + bear-regime long sleeve (breadth>=10%) | 1.9 | 1.09 | 1.5 | 2.19 | 1.92 | 2.17 |
| LAB run19: size 1.5x if SPY 3d<-1% else 0.5x (PF is size-weighted) | 2.74 | 0.1 | 1.14 | 2.24 | 1.53 | 1.82 |
| LAB run19: size 1.25x if SPY 3d<-1% else 0.75x (PF is size-weighted) | 2.1 | 0.12 | 1.27 | 1.82 | 1.37 | 1.52 |
| lab: live setup + vol60>=1.75%, size 15% x 8 | 3.07 | 0.87 | 1.62 | 4.74 | 2.51 | 3.2 |
| lab run52: live vol60>=1.75% setup, size 1.25x if dispersion pct>=0.5 else 0.75x (PF size-weighted) | 4.26 | 0.87 | 1.78 | 5.3 | 2.58 | 3.49 |
| lab run30: live vol60>=1.75% setup, size 1.25x if SPY day IBS<0.3 else 0.75x (PF size-weighted) | 3.64 | 0.95 | 2.18 | 5.2 | 2.87 | 3.32 |
| lab run57: live vol60>=1.75% setup, size 1.25x if SPY day volume >=1.1x its 20d avg else 0.75x (PF size-weighted) | 4.29 | 1.37 | 1.98 | 5.03 | 2.74 | 3.3 |
| lab run58: live vol60>=1.75% setup, STACKED 3 tilts (disp pct>=0.5, SPY IBS<0.3, SPY vol ratio>=1.1; each 1.25x/0.75x, multiplied; PF size-weighted) | 7.07 | 1.45 | 3.08 | 6.24 | 3.05 | 3.93 |
| lab run59: live vol60>=1.75% setup, STACKED 3 tilts with multiplier CLIPPED to 0.5-1.5x (PF size-weighted) | 5.93 | 1.45 | 2.53 | 5.69 | 3.05 | 3.66 |
| lab run31: live vol60>=1.75% setup, STACKED tilts (disp pct>=0.5 and SPY IBS<0.3, each 1.25x/0.75x, multiplied; PF size-weighted) | 5.15 | 0.95 | 2.44 | 5.85 | 2.9 | 3.73 |
| lab run36: vol60>=1.75% setup, skip bottom-third 20d dollar volume | 3.85 | 0.87 | 2.04 | 5.41 | 2.4 | 4.77 |
| lab run44: vol60>=1.75% setup, 20d regression-residual z < -1.5 | 4.11 | 0.12 | 2.7 | 11.74 | 3.1 | 4.27 |
| lab run52b: live vol60>=1.75% setup + contraction D20 breakout sleeve (r10<=0.8*r60, vol>1.5x, hold 10) | 2.84 | 1.27 | 2.08 | 2.8 | 2.31 | 2.24 |
| lab run152: live setup, only fresh signals (no A/E/F trigger in prior 2 sessions) | 7.63 | 0.2 | 2.99 | 11.73 | 3.3 | 4.94 |
| lab run152: live setup, size 1.25x if fresh signal else 0.75x, clipped with the live tilt (PF size-weighted) | 7.09 | 0.2 | 3.5 | 11.94 | 2.33 | 4.15 |
| lab run177: live setup, skip signals when SPY Ultimate Oscillator > 55.956 | 12.97 | None | 4.32 | 15.4 | 2.81 | 4.92 |
| lab run177 walk-forward: skip when SPY Ultimate Oscillator is in the top third of earlier signals | 7.63 | 0.2 | 4.23 | 15.31 | 2.9 | 4.92 |
| lab run187: live setup, size 1.25x from the 2nd washout session else 0.75x, clipped with the live tilt (PF size-weighted) | 8.88 | 0.25 | 3.36 | 12.29 | 2.62 | 4.6 |
