# Lab log (research lab; never changes live rules)

## 2026-11-05 - 52-week-high momentum continuation (web idea)
Source: https://quantpedia.com/strategies/52-weeks-high-effect-in-stocks , https://www.r-bloggers.com/2017/05/trading-strategy-52-weeks-high-effect-in-stocks/ (George & Hwang 52-week-high effect; published as monthly cross-sectional, so this is an unverified daily-bar translation).
Rules: long when close > highest close of prior 252 days (variant: within 2%), close > SMA50 > SMA200, SPY > 200d, ATR/price < 6%, 10-day cooldown per symbol, enter at close (+0.05% slip), fixed hold N days, stop k ATR, no other exit. Rank by 63-day return. Same portfolio simulator as the champion (10% x 12 pos, 4/day). Script: lab_52wh.py. 7 variants tried (multiple-comparison discount applies; no year selection was needed since nothing passed).

| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| CHAMPION | 749 | 66.0 | 1.40 | 36.8 | 6.2 | 171 / 1.50 | 1.82/0.14/1.39/1.57/1.24/1.45 |
| new high, hold 10, stop 4 | 1042 | 51.2 | 1.14 | 33.3 | 19.8 | 247 / 1.19 | 1.11/0.49/1.12/1.32/1.42/1.03 |
| new high, hold 20 | 623 | 48.6 | 1.18 | 35.8 | 16.6 | 141 / 1.48 | 0.89/0.65/1.25/1.38/1.07/1.43 |
| new high, hold 5 | 1485 | 50.0 | 0.99 | -3.8 | 20.1 | 351 / 0.83 | - |
| new high + vol>1.5x avg, hold 10 | 628 | 54.1 | 1.31 | 53.1 | 14.9 | 148 / 1.08 | 1.83/0.57/1.04/1.77/1.55/1.03 |
| within 2% of high, hold 10 | 1202 | 51.8 | 1.16 | 47.7 | 15.2 | 270 / 1.14 | 1.35/0.87/0.85/1.30/1.42/1.09 |
| new high, hold 10, stop 6 | 1026 | 50.8 | 1.14 | 32.5 | 21.8 | 243 / 1.25 | - |
| new high, exit close<MA10 (hold 20) | 1889 | 49.4 | 0.93 | -9.7 | 12.2 | 428 / 0.89 | - |
| Champion + (vol>1.5x, hold 10) combined | 1175 | 59.6 | 1.34 | 87.5 | 14.0 | 273 / 1.26 | 1.72/0.37/1.26/1.59/1.58/1.16 |

Verdict: NOT a promotion candidate. Breakout continuation is far weaker than mean reversion on win rate (50-54% vs 66%), drawdown 15-20% vs 6%, and fails 2022 and the last 12 months. The volume-confirmed version (PF 1.31) is the only one of interest; it fades in 2023, 2026 and L12 (PF 1.03-1.08), and the combined portfolio's higher return comes with 2x the drawdown (the combined sim shares the same 12 slots, so it is not a clean diversification test). Not added to challenger.py. Possible follow-up: test volume-confirmed breakout only as a separate sleeve with its own slots, and correlation of monthly returns with the champion.

## 2026-11-05 (run 2) - turn-of-month calendar filter on champion entries (web idea)
Source: https://quantpedia.com/strategies/turn-of-the-month-in-equity-indexes , https://quantpedia.com/an-examination-of-the-turn-of-the-month-effect/ (published on index returns, not on mean-reversion entries; unverified translation).
Rules: take the champion's own trade list (A+E+F, SPY>200d, hold 7, stop 4 ATR) and keep only entries by calendar position (trading-day index from month start / to month end), then re-run the same portfolio simulator (10% x 12, 4/day). Script: lab_tom.py. 5 variants (multiple-comparison discount applies; no year selection needed since nothing passed).

| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| CHAMPION | 749 | 66.0 | 1.40 | 36.8 | 6.2 | 171 / 1.50 | 1.82/.14/1.39/1.57/1.24/1.45 |
| TOM window (last 2 + first 3 days) | 193 | 62.2 | 1.60 | 13.6 | 4.8 | 49 / 1.45 | 2.75/.06/.85/3.32/1.82/1.38 |
| NOT TOM window | 600 | 67.2 | 1.39 | 27.4 | 7.7 | 129 / 1.63 | 1.77/.24/1.54/1.30/1.15/1.59 |
| first half of month | 374 | 65.0 | 1.42 | 18.6 | 4.0 | 86 / 1.49 | 2.46/.15/1.28/1.22/2.28/1.42 |
| second half of month | 408 | 67.4 | 1.41 | 18.3 | 4.6 | 93 / 1.58 | 1.52/.13/1.29/1.99/1.05/1.54 |
| last 5 + first 5 days | 373 | 64.6 | 1.31 | 14.8 | 8.1 | 93 / 1.25 | 2.42/.09/1.88/1.59/.86/1.18 |

Verdict: NOT a promotion candidate. TOM entries show a higher PF (1.60) but on only 193 trades, lower win rate, 2023 PF 0.85, and L12 PF below the champion; the year pattern is erratic (2.75 / 3.32 vs 0.85), i.e. noise. Non-TOM entries are as good as the champion, so no calendar filter helps; it only removes trades and return. Not added to challenger.py. Possible follow-up: SPY-dip (3d < -1%) as a priority ranking rather than a hard filter; NR7/inside-day sleeve with its own slots.

## 2026-11-05 (run 3) - stock-selection ranking of same-day champion signals (own idea)
Source: none (own idea; follow-up from the fear-filter round). Rules: take the champion's trade list (A+E+F, SPY>200d, hold 7, stop 4 ATR) and change only WHICH signals fill the 4 daily slots by re-ranking on one feature (63d return minus SPY, ATR%, 20d dollar volume, RSI2, IBS, 3d return), either replacing the rule score or only breaking ties inside a rule tier. Same simulator (10% x 12, 4/day). Script: lab_rank.py. 8 features x 2 modes = 16 variants (heavy multiple-comparison discount).

| Variant (pure rank) | Trades | Win % | PF | Ret % | Max DD % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| CHAMPION | 749 | 66.0 | 1.40 | 36.8 | 6.2 | 1.50 | 1.82/.14/1.39/1.57/1.24/1.45 |
| high RS63 vs SPY first | 747 | 66.3 | 1.46 | 43.1 | 6.5 | 1.60 | 1.99/.15/1.22/1.74/1.37/1.47 |
| LOW RS63 first (opposite) | 753 | 66.9 | 1.44 | 42.6 | 6.5 | 1.43 | 1.59/.16/1.39/1.90/1.31/1.37 |
| low ATR% first | 751 | 66.6 | 1.42 | 38.7 | 6.5 | 1.51 | 1.68/.14/1.38/1.70/1.27/1.46 |
| high ATR% first (opposite) | 749 | 65.8 | 1.42 | 40.9 | 6.5 | 1.51 | 1.81/.17/1.20/1.75/1.37/1.37 |
| high dollar volume | 749 | 66.0 | 1.43 | 40.8 | 6.8 | 1.57 | 1.82/.15/1.27/1.79/1.22/1.47 |
| lowest RSI2 | 746 | 66.6 | 1.41 | 38.8 | 6.5 | 1.49 | 1.64/.17/1.31/1.73/1.35/1.37 |
| lowest IBS | 747 | 66.4 | 1.44 | 42.0 | 6.5 | 1.54 | 1.84/.15/1.26/1.79/1.33/1.43 |
| worst 3d return | 744 | 65.7 | 1.44 | 41.7 | 6.5 | 1.58 | 2.00/.17/1.20/1.73/1.32/1.44 |
Tie-break-within-rule-tier versions: PF 1.40-1.42, return 37-39%, i.e. identical to champion.

Verdict: NOT a promotion candidate; selection ranking is not a source of edge. Opposite rankings (high RS vs low RS, high vs low ATR%) both give PF ~1.42-1.46 vs 1.40, so the small gains are reshuffling noise, not signal. Best-looking (high RS) has lower 2023 PF (1.22) and a higher drawdown than champion. The edge sits in the entry rules and regime gate, not in which of the same-day candidates gets chosen. Not added to challenger.py. Possible follow-up (web run next): NR7/inside-day contraction sleeve with its own slots; multi-day-low (N-day low) reversion variants; pairs/relative value.

## 2026-11-05 (run 4) - Connors cumulative RSI(2), N-day-low and NR7 reversion sleeves (web idea)
Source: https://www.prorealcode.com/prorealtime-trading-strategies/rsi-2-strategy-larry-connors/ , https://www.mql5.com/en/articles/17636 (Connors RSI(2)/cumulative RSI; marketed backtests, unverified; daily-bar translation on the cached universe).
Rules: long, close > SMA200, SPY>200d gate, ATR/price < 6%, 3-day cooldown, enter at close, stop 4 ATR, hold 7. Triggers: crsi35 = RSI2(t)+RSI2(t-1) < 35; crsi10 = sum < 10; low10 = 10-day closing low and close 3% below MA5; low5down = 3 down closes + 6-day low + RSI2<20; NR7 = narrowest range of 7 days, close down, IBS<0.3. Same simulator (10% x 12, 4/day), standalone sleeve and combined with champion (shared slots). Script: lab_crsi.py. 6 variants (multiple-comparison discount; nothing passed so no year selection).

| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| CHAMPION | 749 | 66.0 | 1.40 | 36.8 | 6.2 | 171 / 1.50 | 1.82/.14/1.39/1.57/1.24/1.45 |
| crsi<35, ma5 exit | 2166 | 64.5 | 1.16 | 42.9 | 14.5 | 510 / 1.02 | 1.27/.25/1.23/1.53/1.21/.99 |
| crsi<10, ma5 exit | 883 | 64.4 | 1.23 | 25.4 | 6.8 | 220 / 1.54 | 1.49/.28/1.12/1.40/1.05/1.52 |
| crsi<10, prev-high exit | 897 | 66.2 | 1.35 | 38.6 | 6.0 | 222 / 1.62 | 1.45/.29/1.31/1.32/1.49/1.65 |
|   + champion combined | 1138 | 65.6 | 1.32 | 47.6 | 8.6 | 279 / 1.54 | 1.51/.14/1.23/1.47/1.22/1.59 |
| 10d low & 3% under MA5 | 1025 | 63.1 | 1.26 | 45.0 | 12.9 | 288 / 1.49 | 1.55/.14/1.15/1.43/1.20/1.53 |
| 3 down days + 6d low + RSI2<20 | 1919 | 64.8 | 1.21 | 52.5 | 13.4 | 447 / 1.01 | 1.48/.22/1.25/1.29/1.66/1.03 |
| NR7 + weak close | 1600 | 63.6 | 0.98 | -4.3 | 13.8 | 376 / 0.92 | 1.24/.42/.93/1.05/.98/.92 |

Verdict: NOT a promotion candidate. Best variant (crsi<10 with prior-high exit) is essentially a re-skin of the champion's RSI2 rules: PF 1.35 vs 1.40, lower on 4 of 5 non-2022 years vs champion, and the combined portfolio has higher return (47.6%) but lower PF (1.32) and 8.6% drawdown, i.e. same signals, no real diversification (2022 still fails ~0.14-0.29). Looser triggers (crsi<35, 3-down-days) add trades and drawdown 13-14% with L12 PF ~1.0. NR7 contraction has no edge on the long side (PF 0.98). Conclusion: the short-term reversion edge is already captured by A+E+F; more oversold-variant triggers only add correlated trades. Not added to challenger.py. Follow-ups: sector-relative reversion (buy the weakest stock within a strong sector), overnight-vs-intraday split, gap-fade sleeve.

## 2026-11-05 (run 5) - gap-down fade ("gap down then recover") and overnight-hold sleeves (own idea, gap-fade/overnight topics from the seed list)
Source: none (own idea; follow-up listed in runs 3-4). Rules: long, close > SMA200, SPY>200d gate, ATR/price < 6%, 3-day cooldown, enter at close (+0.05% slip), stop 4 ATR, exit on close > prior high, max hold 7. Trigger "gap-recover": open < prior close by X% and close > open. Overnight variants: buy close, sell next open. Same simulator (10% x 12, 4/day), standalone and combined with champion (shared slots). Script: lab_gap.py. 9 variants tried (multiple-comparison discount; no year selection, all thresholds reported).

| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| CHAMPION | 749 | 66.0 | 1.40 | 36.8 | 6.2 | 171 / 1.50 | 1.82/.14/1.39/1.57/1.24/1.45 |
| gap<-1% & close>open | 1904 | 68.4 | 1.30 | 89.0 | 12.3 | 497 / 1.38 | 1.28/.58/1.11/1.62/1.28/1.43 |
| gap<-2% & close>open | 790 | 69.0 | 1.41 | 52.7 | 11.5 | 213 / 1.67 | 2.60/.31/.89/1.74/1.48/1.64 |
|   + champion combined | 1317 | 66.7 | 1.40 | 85.7 | 9.7 | 324 / 1.53 | 2.14/.29/1.08/1.64/1.36/1.51 |
| gap<-3% & close>open | 379 | 71.8 | 1.40 | 21.7 | 4.2 | 116 / 1.23 | 1.79/.26/.94/2.01/1.85/1.20 |
|   + champion combined | 1012 | 67.5 | 1.37 | 52.4 | 6.6 | 247 / 1.25 | 1.81/.18/1.20/1.86/1.27/1.27 |
| gap<-2%, recover, IBS>.6 | 670 | 70.0 | 1.18 | 17.4 | 9.4 | 186 / 1.08 | 2.37/.39/.90/1.49/1.42/1.07 |
| gap<-3% & IBS<.3 (no recovery) | 196 | 57.7 | 1.10 | 3.2 | 5.1 | 61 / 1.06 | - |
| gap<-2% & RSI2<15 | 640 | 65.0 | 1.31 | 29.8 | 7.3 | 152 / 1.02 | 2.47/.28/1.41/1.23/1.46/1.08 |
| RSI2<5, prev-high exit (reference) | 1315 | 65.6 | 1.28 | 49.7 | 9.8 | 324 / 1.39 | 1.21/.25/1.21/1.69/1.22/1.39 |
| RSI2<5 overnight only | 1665 | 49.5 | 1.05 | 3.1 | 6.4 | 417 / 0.96 | - |
| RSI2<10 & IBS<.15 overnight only | 1566 | 51.4 | 1.03 | 1.5 | 6.7 | 387 / 1.16 | - |

Verdict: NOT a promotion candidate, but the most interesting complement so far. A stock that gaps down 2%+ and then closes above its open (intraday buyers absorbed the gap) is a different entry condition from RSI2/IBS "close near the low": win rate 69-72%, PF 1.3-1.4 across thresholds -1/-2/-3% (neighbours agree, so not a single lucky threshold), L12 PF 1.23-1.67, and 2022 PF 0.58 at the -1% threshold (better than the champion's 0.14). The combined portfolio (champion + gap<-2%) keeps PF 1.40, raises return 36.8 -> 85.7% and L12 PF 1.50 -> 1.53, but max drawdown rises 6.2 -> 9.7%, Sharpe is flat (1.02 vs 1.05) and 2023 PF falls to 1.08 (sleeve alone 0.89-0.94 in 2023 at every threshold). It does not beat the champion on PF or on all-but-one year, and the extra return is mostly more capital deployed in shared slots. Overnight-only holds have no edge (PF 1.03-1.05): the reversion profit accrues over the multi-day hold, not the first night. Not added to challenger.py. Follow-ups: gap-recover with 2023-style regime check (why does it fail 2023?), a gap sleeve with its own non-shared slots/position sizing, and sector-relative reversion.

## 2026-11-09 (run 6) - stochastic pullback sleeve (web idea)
Source: https://quantifiedstrategies.substack.com/p/a-simple-stochastic-pullback-strategy (claims SPY: 195 trades, 74% win, PF 2.3; exact rules are paywalled/in an image, so parameters below are my own guesses; claimed numbers unverified, single index, cost-free). Rules: long when fast Stochastic %K (lookback N) < K, close > SMA200, SPY>200d gate, ATR/price < 6%, 3-day cooldown, enter at close (+0.05% slip), stop 4 ATR, exit close > prior high, max hold 7. Same simulator (10% x 12, 4/day), standalone and combined with champion (shared slots). Script: lab_stoch.py. 5 variants tried (multiple-comparison discount; no year selection, all reported).

| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| CHAMPION | 749 | 66.0 | 1.40 | 36.8 | 6.2 | 171 / 1.50 | 1.82/.14/1.39/1.57/1.24/1.45 |
| %K(5)<10 | 2113 | 61.9 | 1.10 | 28.9 | 15.0 | 519 / 1.2 | 1.29/.30/1.02/1.17/1.06/1.29 |
| %K(5)<5 | 1583 | 64.8 | 1.25 | 56.5 | 12.8 | 404 / 1.47 | 1.57/.35/1.13/1.27/1.14/1.48 |
|   + champion combined | 1784 | 64.2 | 1.22 | 57.8 | 13.3 | 445 / 1.33 | 1.46/.21/1.18/1.45/1.06/1.36 |
| %K(5)<20 | 2654 | 62.6 | 1.06 | 18.2 | 16.8 | 633 / 1.14 | - |
| %K(14)<10 | 1593 | 62.3 | 1.18 | 37.9 | 13.4 | 390 / 1.27 | 1.38/.17/1.37/1.17/1.03/1.34 |
| %K(5, 3-smoothed)<15 | 1549 | 64.9 | 1.19 | 36.4 | 9.5 | 399 / 1.17 | 1.38/.31/1.12/1.28/1.31/1.16 |

Verdict: NOT a promotion candidate. Stochastic oversold is a looser, noisier version of the RSI2/IBS signal: more trades, PF 1.06-1.25 (monotonic: the tighter the threshold, the better, converging toward the champion's RSI2<5), drawdown 9-17% vs 6%, and every combined portfolio is worse than the champion on PF and Sharpe. Adds no independent edge; marketed PF 2.3 did not replicate on single stocks. Not added to challenger.py. Next run should be an own idea (B): e.g. a sleeve with its own non-shared slots for the gap-recover signal, or why gap-recover fails 2023.

## 2026-11-09 (run 7) - gap-recover sleeve re-tested on top of the NEW live setup (own idea, follow-up of run 5)
Source: none (own idea). Runs 3-6 used the old baseline (PF 1.40); this re-tests the best complement (gap-down then close>open) against the current live champion (breadth>=10% gate + weakest-peer rank, PF 1.88). Rules: gap-recover long, close > SMA200, SPY>200d gate, ATR/price<6%, 3-day cooldown, stop 4 ATR, exit close > prior high, hold 7; sleeve signals also pass the breadth>=10% gate and are ranked by weakest sector peers (same as live); shared slots (10% x 12, 4/day). Script: lab_gap2.py. 6 variants (3 gap thresholds x 2 priority orders; priority order made no difference to the sleeve alone). Multiple-comparison discount applies; no year selection.

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE champion | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| gap<-1% alone | 927 | 66.6 | 1.21 | 25.9 | 9.4 | 0.74 | 295 / 1.34 | 1.07/.40/.95/1.30/1.84/1.35 |
|   + live | 1190 | 67.0 | 1.40 | 67.0 | 12.1 | 1.20 | 343 / 1.60 | 1.28/.35/1.07/1.61/1.84/1.64 |
| gap<-2% alone | 418 | 69.1 | 1.14 | 9.2 | 11.0 | 0.34 | 124 / 1.11 | 4.12/.18/.74/1.17/2.13/1.08 |
|   + live | 864 | 68.4 | 1.48 | 58.7 | 11.4 | 1.24 | 220 / 1.62 | 2.28/.14/.96/1.78/2.33/1.52 |
| gap<-3% alone | 194 | 73.2 | 1.39 | 10.9 | 3.8 | 0.65 | 69 / 0.95 | 4.90/.69/.96/1.51/2.21/.94 |
|   + live | 716 | 69.7 | 1.76 | 69.1 | 4.9 | 1.92 | 178 / 1.69 | 2.20/.20/1.43/2.32/1.92/1.65 |

Verdict: NOT a promotion candidate. Once the live breadth gate and peer ranking are applied, the gap-recover sleeve loses most of its earlier appeal: alone PF 1.14-1.39, L12 PF 0.95-1.34 (the -3% sleeve is flat/losing in the last 12 months and 2026), and 2023 is below 1 at every threshold. Combined with live, PF falls (1.40-1.76 vs 1.88) and last-12-month PF falls (1.60-1.69 vs 2.65); only gap<-3% raises return (69.1 vs 59.6%) and Sharpe (1.92 vs 1.85), with lower drawdown than other sleeves (4.9 vs 5.9 live), but it fails on PF, L12 and 2026. The earlier "good complement" read was an artifact of the weaker old baseline; the live filters already capture the same washout days. Gap-recover is closed as an idea. Not added to challenger.py. Next run should be web research (A): e.g. sector-relative reversion is already covered by the peer rank, so try post-earnings drift if earnings dates are available (earnings.py), or a documented market-breadth thrust/short-term reversal-after-selloff rule from Quantpedia.

## 2026-11-09 (run 8) - realized-volatility / beta / price conditioning of the LIVE setup (web idea)
Source: https://alphaarchitect.com/how-volatility-and-turnover-affect-return-reversals/ (claim: higher volatility -> faster, initially stronger reversals; unverified, other construction/market). Rules: take the live setup's trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, hold 7, stop 4 ATR, 10% x 12, 4/day) and keep only signals by 60-day stdev of daily returns (vol60, %), SPY beta (60d), or price. Terciles computed on the whole sample (mild look-ahead); absolute thresholds reported too. Scripts: lab_beta.py, lab_beta2.py. 17 variants tried (multiple-comparison discount applies; no year selection, all reported).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE champion | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| vol60 low tercile (<1.42) | 240 | 67.1 | 1.24 | 4.8 | 3.7 | 0.65 | 21 / 2.0 | 1.11/.12/.92/1.46/2.69/1.06 |
| vol60 mid tercile | 211 | 66.4 | 1.18 | 4.0 | 4.5 | 0.41 | 48 / 1.69 | .60/.02/1.77/1.64/1.46/1.42 |
| vol60 high tercile (>=1.95) | 244 | 75.8 | 3.38 | 58.0 | 4.7 | 2.46 | 79 / 4.03 | 8.05/1.38/1.46/4.63/2.55/4.61 |
| beta high tercile (>=1.27) | 218 | 72.0 | 2.85 | 42.0 | 4.9 | 2.29 | 50 / 3.86 | 2.54/-/1.47/5.02/2.36/3.85 |
| beta low / mid tercile | 236 / 228 | 67 | 1.37 / 1.34 | 7.1 / 8.4 | 4.4 / 3.4 | .72 / .71 | 65 / 2.44, 31 / 1.86 | weak, 2024 PF 1.0 for low |
| price < $50 / >= $50 | 80 / 559 | 67.5 / 68.5 | 1.86 / 1.77 | 7.0 / 47.7 | 2.7 / 5.3 | 0.9 / 1.77 | 6 / 2.43, 131 / 2.69 | no signal |
| vol60 >= 1.5 | 382 | 71.7 | 2.33 | 59.8 | 4.9 | 2.05 | 117 / 3.44 | 1.74/.19/1.66/3.15/2.10/3.52 |
| vol60 >= 1.75 | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| vol60 >= 2.0 | 235 | 75.7 | 3.39 | 56.8 | 4.5 | 2.45 | 76 / 4.13 | 7.68/1.38/1.42/4.62/2.60/4.80 |
| vol60 >= 2.5 | 139 | 74.8 | 3.30 | 35.8 | 2.5 | 2.07 | 43 / 4.08 | 3.99/-/1.91/4.37/2.02/5.42 |
| vol60 >= 3.0 | 86 | 77.9 | 3.22 | 24.0 | 2.4 | 2.09 | 34 / 3.83 | 2.16/-/2.33/4.31/1.81/5.24 |
| rank by vol60 (no filter) | 605 | 68.1 | 1.82 | 57.6 | 6.6 | 1.64 | 137 / 2.81 | no gain |
| vol>=2.0 first, others as filler | 607 | 69.0 | 1.92 | 62.4 | 5.9 | 1.82 | 138 / 2.84 | 2.02/.13/1.25/2.27/2.13/2.70 |

Verdict: PROMOTION CANDIDATE (filter, not rank): restrict live entries to stocks with 60d daily-return stdev >= ~1.75%. Dose-response is monotonic across thresholds 1.5 -> 3.0 (PF 2.33, 2.83, 3.39, 3.30, 3.22; win 72-78%), not a single lucky cutoff; the low/mid-vol terciles are poor (PF 1.2) so nearly all of the champion's edge sits in volatile stocks. At >=1.75: PF 2.83 vs 1.88, return 60.6 vs 59.6%, Sharpe 2.28 vs 1.85, drawdown 4.3 vs 5.9%, L12 PF 3.37 vs 2.65, and PF higher in 2021, 2023, 2024, 2025 and 2026 (2022 0.87 vs 0.13; every non-2022 year better). Caveats: (1) return is flat, not higher, because ~half the signals are dropped and the cash sits idle - the gain is risk-adjusted; pairing with more slots/larger size for the high-vol bucket is the obvious next test; (2) the cached universe is a fixed list and may favour survivors, so high-vol names that did well are overrepresented; (3) terciles used full-sample cutoffs, but fixed absolute thresholds agree; (4) 17 variants tried, but the effect is large and consistent across 6 years. Rank-only use (vol as priority) adds nothing, because the live rank already picks few signals per day. Added to challenger.py as "live_vol175" so the weekly job tracks it. The daily improvement task decides on any live change. Follow-ups: size-up (e.g. 15% per position or 8 slots at 15%) for vol60>=1.75 only; ATR% vs stdev as the volatility measure; check that vol filter is not just proxying high beta (beta-high tercile PF 2.85 overlaps).

## 2026-11-09 (run 9) - sizing up the vol60>=1.75% live setup, vol-vs-beta disentangling, early/late split (own idea, follow-up of run 8)
Source: none (own idea). Rules: LIVE setup (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, hold 7, stop 4 ATR) filtered to 60d daily-return stdev >= 1.75%; vary only portfolio size/slots; split by SPY beta(60d); choose threshold on 2021-23, check on 2024-26. Script: lab_volsize.py. 12 portfolio/split variants plus 8 early/late rows (multiple-comparison discount; all reported, nothing dropped).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE 10x12 | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| vol>=1.75, 10x12 | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| vol>=1.75, 12x10 | 308 | 74.4 | 2.83 | 76.5 | 5.2 | 2.28 | 100 / 3.37 | same |
| vol>=1.75, 15x8 (4/day) | 308 | 74.4 | 2.83 | 103.2 | 6.4 | 2.28 | 100 / 3.37 | same |
| vol>=1.75, 20x6 (3/day) | 295 | 73.9 | 2.73 | 137.7 | 8.5 | 2.29 | 96 / 3.10 | 2.29/.87/1.48/4.90/2.35/3.19 |
| vol>=1.75 & beta<1.0 | 83 | 71.1 | 2.12 | 7.9 | 1.6 | 1.37 | 44 / 2.66 | 1.36/0/3.38/5.34/1.54/2.22 |
| vol<1.75 & beta>=1.0 | 99 | 71.7 | 2.06 | 7.7 | 1.8 | 1.69 | 6 / - | 3.74/-/1.23/2.26/1.21/- |
| vol>=1.75 & beta<1.27 | 126 | 73.0 | 2.21 | 13.2 | 1.3 | 1.56 | 54 / 2.80 | 1.69/0/3.36/2.56/1.31/3.16 |
| vol<1.75 & beta>=1.27 | 40 | 65.0 | 1.41 | 1.3 | 1.0 | 0.66 | 1 / - | weak |
| EARLY 2021-23: vol>=0 / 1.5 / 1.75 / 2.0 | 221/125/99/72 | 64.7/65.6/70.7/73.6 | 1.38/1.51/1.89/2.49 | - | - | - | - | monotonic in threshold |
| LATE 2024-26: vol>=0 / 1.5 / 1.75 / 2.0 | 383/257/209/163 | 71.5/74.7/76.1/76.7 | 2.25/2.92/3.48/3.93 | - | - | - | L12 2.65/3.44/3.37/4.13 | monotonic in threshold |

Findings: (1) Sizing does not change PF/trade set at 10-15% (the 12-slot cap rarely binds for the filtered list); it only scales return and drawdown roughly linearly: 15x8 gives +103% / DD 6.4% vs live +60% / DD 5.9%, i.e. about 1.7x the return for ~0.5pt more drawdown. 20x6 reaches 138% but DD 8.5% and lower PF (fewer slots, signals dropped). (2) The vol effect is not just beta: vol>=1.75 with beta<1.0 still has PF 2.12, while high-beta but low-vol is weaker only when beta>=1.27 (PF 1.41); vol and beta both carry signal and overlap, samples in the cross cells are small (40-126 trades), treat as indicative only. (3) Out-of-sample style check: the dose-response (PF rising with the vol threshold) shows up in the early years alone (1.38 -> 1.89 -> 2.49) and again in the late years alone (2.25 -> 3.48 -> 3.93), and the 1.75 cutoff was fixed in run 8 on the full sample, so this is a consistency check rather than a sealed test. 2026 has not been held out here (it is inside the cached sample and is included in L12).
Verdict: PROMOTION CANDIDATE reaffirmed (vol60>=1.75% filter). Optional sizing: 15% x 8 positions, 4/day gives the best return/DD tradeoff of those tried; added to challenger.py as "lab: live setup + vol60>=1.75%, size 15% x 8" so the weekly job tracks it. Caveat unchanged: fixed universe may favour survivors; fewer trades (308 vs 604 over ~5.8y) means higher variance per trade, and larger sizes concentrate risk on volatile names (max loss per position bigger in dollars). Daily improvement task decides. Follow-ups: realistic gap/stop slippage stress for high-vol names (stop 4 ATR may fill worse), and test vol filter on the sector-ETF/bear sleeves.

## 2026-11-09 (run 10) - MAX / lottery effect as a conditioner of the LIVE setup, controlling for vol60 (web idea)
Source: https://nber.org/papers/w14804 (Bali/Cakici/Whitelaw "Maxing Out": stocks with extreme max daily return in the past month; claim is mostly about the cross-section of monthly returns, other construction; unverified here). Search results otherwise only returned TradingView scripts (no usable evidence). Rules: live setup (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, hold 7, stop 4 ATR, 10% x 12, 4/day); keep signals by MAX = max daily return over the prior 21 sessions (%), alone and inside the vol60 buckets from run 8. Terciles full-sample (mild look-ahead; terciles 2.46 / 4.13). Script: lab_max.py. 17 variants (multiple-comparison discount applies; all reported).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE champion | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| MAX low tercile | 234 | 67.5 | 1.12 | 2.6 | 2.9 | 0.28 | 26 / 1.09 | 1.29/.08/.97/1.41/1.39/.82 |
| MAX mid tercile | 222 | 65.8 | 1.26 | 5.9 | 4.6 | 0.46 | 48 / 2.59 | .88/0/.91/1.82/1.41/1.88 |
| MAX high tercile (>=4.13) | 246 | 74.0 | 2.93 | 51.2 | 4.1 | 2.18 | 74 / 3.97 | 2.69/.40/1.22/4.27/2.90/4.65 |
| MAX>=3% | 356 | 70.5 | 2.33 | 53.9 | 5.9 | 1.93 | 103 / 3.52 | 1.98/.20/1.03/3.60/2.45/3.64 |
| MAX>=5% | 188 | 76.1 | 3.14 | 40.8 | 2.4 | 2.30 | 58 / 4.65 | 4.52/.06/2.10/2.89/2.34/6.33 |
| MAX>=6% / >=8% | 145 / 81 | 73.8 / 67.9 | 2.75 / 2.00 | 26.2 / 9.5 | 1.9 / 1.7 | 1.94 / 1.09 | 46 / 3.74, 29 / 2.62 | non-monotonic above 5% |
| vol>=1.75 (run 8 candidate) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| vol>=1.75 & MAX>=4% | 210 | 74.8 | 2.98 | 47.0 | 3.9 | 2.19 | 70 / 3.80 | 2.75/.87/1.17/4.85/2.71/4.43 |
| vol>=1.75 & MAX<4% | 116 | 73.3 | 2.02 | 9.5 | 2.8 | 1.09 | 32 / 2.35 | 1.94/-/1.20/5.47/2.06/1.76 |
| vol>=1.75 & MAX>=6% / <6% | 134 / 193 | 74.6 / 73.6 | 2.87 / 2.76 | 26.0 / 29.9 | 2.1 / 3.3 | 1.99 / 2.07 | 44 / 3.65, 60 / 3.10 | no difference |
| vol<1.75 & MAX<4% | 323 | 64.4 | 1.03 | 0.8 | 5.6 | 0.06 | 41 / 1.59 | 1.03/.05/1.14/1.04/1.44/1.27 |
| vol<1.75 & MAX>=4% | 52 | 71.2 | 2.08 | 3.5 | 1.3 | 1.28 | 5 / - | tiny sample |

Verdict: NOT a promotion candidate; MAX is largely a proxy for the vol60 effect already found in run 8. Alone it looks as good (MAX>=4%: PF 2.81, win 73%, L12 3.98) but 2023 is weak (1.03-1.22) and it is no better than vol60>=1.75 on return, drawdown or Sharpe. Controlling for vol, MAX adds little: inside vol>=1.75, MAX>=4% vs <4% is PF 2.98 vs 2.02 (return mostly from more trades), and MAX>=6% vs <6% is 2.87 vs 2.76 (no difference). The informative finding is the negative one: signals with vol60<1.75 AND MAX<4% (323 trades, over half of the low-vol bucket) have PF 1.03 and 0.8% return in 5.8 years, i.e. no edge at all, which reinforces the run 8 vol filter. Not added to challenger.py. Next: run 11 should be own idea (B): the slippage/gap stress on the vol60>=1.75 candidate (stop fills worse for volatile names) since the daily task may adopt it; or ATR% as the volatility measure.

## 2026-11-09 (run 11) - execution-cost and stop-gap slippage stress: LIVE vs vol60>=1.75% candidate (own idea, follow-up of runs 8-9)
Source: none (own idea). Rules: same trade sets as run 9 (LIVE setup, breadth>=10%, weakest-peer rank, hold 7, stop 4 ATR, 10% x 12, 4/day), baseline sim cost 0.05% per side. Subtract an extra round-trip cost (0.1 / 0.2 / 0.4%) from every trade and/or an extra 1-2% fill penalty on stop-outs (R <= -0.99), then rerun the portfolio simulator. Script: lab_slip.py. 17 variants (stress grid, all reported; nothing selected, so no winner bias).
Stop frequency: only 33 of 1437 raw LIVE trades (2 in the vol>=1.75 raw set of 638) hit the 4-ATR stop, and gaps beyond the stop are about 2, so stop slippage is nearly irrelevant; round-trip cost is what matters.

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE base | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| vol>=1.75 base | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| LIVE +0.1% rt | 604 | 69.0 | 1.74 | 50.2 | 6.3 | 1.61 | 2.49 | 1.74/.12/1.31/2.01/1.78/2.52 |
| vol>=1.75 +0.1% rt | 308 | 74.4 | 2.66 | 55.8 | 4.5 | 2.15 | 3.17 | 2.26/.78/1.52/4.44/2.36/3.21 |
| LIVE +0.2% rt | 604 | 69.0 | 1.61 | 41.4 | 6.6 | 1.37 | 2.33 | 1.61/.11/1.21/1.85/1.64/2.36 |
| vol>=1.75 +0.2% rt | 308 | 74.4 | 2.50 | 51.1 | 4.6 | 2.02 | 2.99 | 2.13/.70/1.43/4.14/2.21/3.03 |
| LIVE +0.4% rt | 604 | 69.0 | 1.37 | 25.4 | 7.3 | 0.89 | 2.04 | 1.36/.08/1.02/1.55/1.40/2.07 |
| vol>=1.75 +0.4% rt | 308 | 74.4 | 2.20 | 42.0 | 4.9 | 1.75 | 2.65 | 1.88/.55/1.26/3.59/1.94/2.68 |
| LIVE +0.4% rt, +2% on stops | 604 | 69.0 | 1.31 | 21.9 | 7.3 | 0.76 | 2.01 | 2023 PF 0.97 |
| vol>=1.75 +0.4% rt, +2% on stops | 308 | 74.4 | 2.19 | 41.8 | 4.9 | 1.74 | 2.65 | 1.80/.55/1.26/3.59/1.94/2.68 |
| vol>=1.75 same stress, 15% x 8 | 308 | 74.4 | 2.19 | 68.4 | 7.3 | 1.74 | 2.65 | same |
| stop penalty only (+1% / +2%) | LIVE PF 1.83 / 1.78; vol>=1.75 PF 2.82 / 2.81 | | | | | | | negligible |

Findings: (1) The unfiltered LIVE setup is fragile to execution cost: each extra 0.1% round trip costs about 0.13 PF and ~9 points of return; at +0.4% (total ~0.5% round trip, plausible for closing-auction market orders in smaller names) PF falls to 1.37, return 25%, Sharpe 0.89 and 2023 is at breakeven. (2) The vol60>=1.75% subset degrades much more gracefully (PF 2.83 -> 2.20, return 60.6 -> 42.0%, Sharpe 1.75, every non-2022 year still PF > 1.25) because its average trade is larger in % terms, so a fixed cost eats less. At every cost level it beats LIVE on PF, return, drawdown and Sharpe. (3) Stop gaps are a non-issue (stops rarely trigger). (4) With 15% x 8 under heavy stress the candidate still returns 68% at 7.3% drawdown, above LIVE base risk-adjusted. Caveat: costs are applied uniformly; real slippage is likely lower for liquid names but higher on the volatile ones the filter selects, which is why the 0.2-0.4% rows matter. Paper-trading fills can measure the true cost: compare the bot's logged fill prices against the signal-day close.
Verdict: strengthens the run 8/9 PROMOTION CANDIDATE (vol60>=1.75%); no new variant (already in challenger.py). Next: web-research run (post-earnings/sector-rotation or NR7-type ideas not yet tested), and an ATR% volatility measure.

## 2026-11-09 (run 12) - ATR% (ATR14/close) as the volatility measure on the LIVE setup, vs vol60 stdev (own idea, follow-up of runs 8-11)
Source: none (own idea). Rules: live setup (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, hold 7, stop 4 ATR, 10% x 12, 4/day); keep signals by ATR% on the signal day, alone and crossed with vol60>=1.75. Terciles full-sample (1.83 / 2.44, mild look-ahead); early (2021-23) / late (2024-26) split. Script: lab_atr.py. 21 variants (multiple-comparison discount; all reported).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE champion | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| ATR% low tercile (<1.83) | 232 | 65.1 | 0.99 | -0.3 | 5.8 | -0.03 | 17 / 2.36 | .79/.05/.77/1.13/1.80/1.75 |
| ATR% mid | 221 | 67.0 | 1.39 | 8.6 | 4.0 | 0.75 | 43 / 1.75 | .67/.05/2.14/2.15/1.70/1.47 |
| ATR% high (>=2.44) | 250 | 74.0 | 2.92 | 50.8 | 4.3 | 2.22 | 87 / 3.49 | 5.31/.57/1.38/4.94/2.11/3.70 |
| ATR%>=2.5 | 237 | 75.1 | 2.99 | 48.8 | 4.3 | 2.13 | 83 / 3.69 | 4.96/1.89/1.02/4.87/2.35/4.03 |
| ATR%>=3 | 153 | 73.9 | 3.40 | 40.7 | 2.4 | 2.27 | 56 / 4.19 | 6.17/1.38/1.63/4.30/2.13/5.07 |
| ATR%>=3.5 | 102 | 74.5 | 3.14 | 27.2 | 3.1 | 1.80 | 40 / 4.38 | 4.28/-/1.12/4.17/1.34/6.45 |
| ATR%>=4 | 71 | 74.6 | 2.72 | 18.9 | 2.4 | 1.61 | 33 / 4.42 | 2.71/-/1.71/3.31/.96/6.99 |
| vol60>=1.75 (run 8 candidate) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| vol>=1.75 & ATR%<3 | 173 | 74.0 | 2.14 | 16.2 | 2.7 | 1.45 | 44 / 2.19 | 1.10/.26/1.81/4.45/2.72/1.68 |
| (ATR%>=3 is entirely inside vol>=1.75: vol<1.75 & ATR%>=3 has 0 signals) | | | | | | | | |
| EARLY ATR%>=0 / 3 / 4 | 221 / 48 / 17 | 64.7 / 75 / 76.5 | 1.38 / 2.74 / 2.13 | | | | | monotonic then small n |
| LATE ATR%>=0 / 3 / 4 | 383 / 105 / 54 | 71.5 / 73.3 / 74.1 | 2.25 / 3.74 / 2.92 | | | | | peak at 3 |

Findings: ATR% reproduces the vol60 result (low tercile has no edge, PF 0.99; high tercile PF 2.92) so the volatility effect is robust to the measure used, which lowers the chance it is an artifact of stdev. But ATR% is not better than vol60 as a filter: ATR%>=3 has a higher PF (3.40) and L12 PF (4.19) yet only 153 trades, return 40.7% vs 60.6% for vol60>=1.75, and it is a strict subset of it. Beyond ATR% 3 the PF falls (3.5: 3.14, 4: 2.72), with 2025 at 0.96-1.34, so there is no further dose-response gain. Inside vol>=1.75, the ATR%<3 half still has PF 2.14 but return of only 16%. Early-years-only check: threshold 3 gives PF 2.74 on 48 trades (vs 1.38 unfiltered), late 3.74, so the direction holds out of sample but the early sample is tiny.
Verdict: NOT a new promotion candidate; confirms the run 8 candidate (vol60>=1.75%) with an independent volatility measure. Prefer vol60>=1.75 over ATR% thresholds because it keeps twice the trades and the full return; ATR%>=3 would only make sense as a high-conviction tier (e.g. larger size) and is thin. Not added to challenger.py. Next: web-research run (post-earnings drift or pairs/relative-value idea not yet tested), or a two-tier sizing test (15% for ATR%>=3, 10% for the rest of vol>=1.75).

## 2026-11-10 (run 13) - volume-conditioned reversal (Campbell-Grossman-Wang) on the LIVE setup (web idea)
Source: https://dash.harvard.edu/bitstream/1/3128710/2/campbell_trading.pdf (claim: price declines on LOW volume reverse, declines on HIGH volume continue; other era/construction, unverified). Rules: live setup trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, hold 7, stop 4 ATR, 10% x 12, 4/day); keep signals by signal-day volume / 20d-avg volume (r1) or 3-day average of it (v3); terciles full-sample (mild look-ahead) plus absolute cutoffs. Script: lab_volrev.py. ~22 variants (multiple-comparison discount; all reported).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE champion | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| r1 low tercile (<0.87) | 246 | 67.5 | 1.43 | 10.9 | 3.9 | 0.83 | 59 / 2.43 | 1.48/0/.88/1.38/1.19/2.74 |
| r1 mid | 265 | 69.8 | 1.78 | 19.7 | 2.9 | 1.64 | 56 / 2.11 | 1.03/.18/1.69/4.34/1.72/1.98 |
| r1 high (>=1.28) | 253 | 68.4 | 1.85 | 23.3 | 4.1 | 1.47 | 45 / 3.53 | 2.08/.10/1.08/2.53/1.80/3.01 |
| v3 low (<0.85) | 235 | 65.1 | 1.32 | 8.2 | 3.1 | 0.62 | 57 / 1.62 | .84/0/1.29/2.04/1.07/1.65 |
| v3 mid | 260 | 67.3 | 1.61 | 17.1 | 4.3 | 1.03 | 54 / 2.31 | 1.35/.04/.92/3.19/1.87/2.11 |
| v3 high (>=1.10) | 249 | 71.9 | 2.15 | 26.8 | 4.9 | 1.89 | 46 / 5.03 | 2.00/.33/1.58/2.35/1.75/4.70 |
| r1 >=1.0 / <1.0 | 392 / 312 | 67.1 / 67.9 | 1.81 / 1.51 | 35.1 / 16.2 | 4.8 / 4.1 | 1.57 / 1.03 | 74 / 2.93, 80 / 2.39 | |
| r1 >=1.5 / >=2.0 | 154 / 47 | 66.2 / 66.0 | 1.60 / 2.28 | 10.7 / 7.1 | | | 29 / 3.88, 4 | thin |

Verdict: NOT a promotion candidate; the paper's prediction (high-volume declines should NOT revert) is not supported: high-volume signals revert as well or slightly better (v3 high tercile PF 2.15, L12 5.03), and very-low-volume signals are the weakest (v3 low PF 1.32, r1 low 1.43). No bucket beats the champion on return (each tercile is a third of the trades, ~8-27% return) and 2023 is weak in several buckets. The gradient is monotonic but mild versus the volatility effect (PF 1.2 -> 3.4 across vol60 terciles, run 8), and volume likely correlates with it. At most a weak hint that skipping very-low-volume signals (v3<0.85) removes ~235 poor trades; untested in combination with the vol60>=1.75 candidate. Not added to challenger.py. Next: test v3 < 0.85 exclusion on top of vol60>=1.75, or a web idea on sector rotation/pairs not yet logged.

## 2026-11-10 (run 14) - idiosyncratic vs market-wide oversold reversion (web-inspired: short-term/residual reversal literature)
Source: https://www.quantconnect.com/research/15311/short-term-reversal-strategy-in-stocks/ , https://www.cxoadvisory.com/technical-trading/reviving-short-term-reversal/ (residual / market-adjusted short-term reversal, published on monthly cross-sections; search snippets only, unverified daily-bar translation).
Rules: long, RSI2<10, close > SMA200, SPY>200d gate, ATR/price<6%, 3-day cooldown, enter at close (+0.05% slip), stop 4 ATR, exit on close > prior high, max hold 7. Split by cause of the drop: rel = stock 3d return minus SPY 3d return; idio-N = rel < -N% AND SPY 3d > -1%; sys = SPY 3d < -2%. Same simulator (10% x 12, 4/day), standalone and combined with champion (shared slots). Script: lab_resid.py. 6 variants tried (multiple-comparison discount; data through 2026-10-29, 2026 not used to select anything).

| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| CHAMPION | 749 | 66.0 | 1.40 | 36.8 | 6.2 | 171 / 1.50 | 1.82/.14/1.39/1.57/1.24/1.45 |
| rsi2<10 (base) | 2083 | 63.9 | 1.20 | 60.5 | 14.6 | 490 / 1.15 | 1.19/.21/1.26/1.31/1.46/1.15 |
| idio-3 | 1296 | 61.1 | 1.03 | 4.4 | 12.1 | 329 / 0.96 | 1.11/.07/1.30/1.12/1.08/1.00 |
| idio-5 | 671 | 61.3 | 1.15 | 14.3 | 7.9 | 212 / 0.95 | 1.18/.08/1.97/1.34/1.19/.96 |
|   + champion combined | 1159 | 63.7 | 1.30 | 47.7 | 9.3 | 299 / 1.22 | 1.26/.08/1.72/1.53/1.40/1.18 |
| idio-8 | 197 | 62.9 | 1.45 | 12.8 | 2.6 | 59 / 1.45 | 1.38/0/3.99/1.12/1.45/1.55 |
| sys (SPY 3d < -2%) | 177 | 66.7 | 1.49 | 12.4 | 5.4 | 18 / 0.87 | 3.74/.24/1.15/2.57/1.61/.81 |
| not idio-5 | 1894 | 63.8 | 1.17 | 42.3 | 17.3 | 443 / 1.35 | 1.12/.20/1.01/1.37/1.40/1.32 |

Verdict: NOT a promotion candidate. Stock-specific drops (the residual-reversal prediction) do NOT revert better than market-wide ones on this universe: idio-3/5 are worse than the base trigger (PF 1.03-1.15, L12 PF below 1). Only the extreme idio-8 (197 trades) and sys (177 trades, L12 only 18 trades) reach PF ~1.45-1.5, both too few trades, erratic by year (2023 PF 3.99, 2022 PF 0) and consistent with chance after 6 variants. Combining with the champion lowers PF (1.30 vs 1.40) and doubles drawdown. Not added to challenger.py. Follow-ups: sector-ETF-relative (not SPY-relative) drop, which needs a stock-to-sector map; gap sleeve with its own non-shared slots; pairs/relative value.

## 2026-11-10 (run 15) - down-close streak length and SMA50 context inside the LIVE setup (lab_streak.py)
Live: n=604 PF 1.88 ret 59.6% Sharpe 1.85. Streak>=2: PF 1.79 / ret 51.7. Streak>=3: n=487 win 71.0 PF 2.03 ret 50.6 Sharpe 2.0 (2021 1.98, 23 1.50, 24 2.79, 25 1.98, 26 2.73). Streak<=2: n=204 PF 1.27 ret 6.3 (weak). close>SMA50 is already implied by the rules (identical to live). Result: longer streaks are better quality but the filter cuts total return (50.6 < 59.6), so it fails the return bar; 4 variants tried, selection discount applies. Not promoted, not added to challenger.py.


## 2026-11-10 (run 16) - stock-quality filters (126d momentum, 60d vol, SMA200 slope, 252d range position) on the LIVE setup (web-inspired: RSI2 + momentum/low-vol filter write-ups)
Source: web search only returned generic RSI(2) pages (https://www.mql5.com/en/articles/17636, https://dev.to/fmzquant/mean-reversion-rsi2-momentum-breakout-trading-strategy-with-moving-average-trend-filter-2iac); no testable specific claim, so this is an own-idea translation. Rules: live setup trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, hold 7, stop 4 ATR, 10% x 12, 4/day); keep signals by feature on signal day; median splits full-sample (mild look-ahead). Script: lab_qual.py. 8 split variants + 6 fixed vol thresholds + 3 vol bands (multiple-comparison discount; all reported). NOTE: the vol60 result re-derives run 8 independently; the lab_log.md at HEAD had lost runs 8-13 in a concurrent overwrite, which this commit restores (the runs 6-7 written on 11-10 are renumbered 14-15).

| Variant | n | Win % | PF | Ret % | MaxDD | L12 PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| mom126 > median | 340 | 69.4 | 1.94 | 39.3 | 4.3 | 3.88 | 1.56/.19/1.22/2.2/1.96/3.97 |
| mom126 < median | 330 | 67.3 | 1.62 | 17.1 | 3.2 | 1.93 | 1.63/.07/1.73/1.81/1.67/1.92 |
| mom126 > 0 | 571 | 69.0 | 1.91 | 57.8 | 5.4 | 2.88 | 1.72/.16/1.48/2.19/1.82/2.99 |
| rvol60 < median | 336 | 64.3 | 1.07 | 2.1 | 5.9 | 1.56 | 1.06/.05/1.06/1.15/1.95/1.22 |
| rvol60 > median (1.64%) | 333 | 73.6 | 2.61 | 60.2 | 4.9 | 3.36 | 2.09/.87/1.52/4.19/2.18/3.43 |
| rvol60 > 1.4 / 1.6 / 1.8 / 2.0% | 418/350/286/229 | 70.6-75.5 | 2.14/2.59/2.86/3.42 | 55.9/62.2/55.8/55.5 | 4.9/4.9/4.3/4.5 | 2.83/3.45/3.32/4.08 | monotone in threshold |
| rvol60 bands <1.35 / 1.35-1.85 / >=1.85 | 217/213/273 | 67.3/66.2/74.7 | 1.16/1.20/3.07 | 3.0/4.4/58.0 | | 1.64/1.80/3.76 | only top band has edge |
| SMA200 rising | 566 | 68.2 | 1.86 | 53.9 | 5.9 | 2.57 | no gain |
| 252d range pos > median | 316 | 69.0 | 2.12 | 30.6 | 2.5 | 4.68 | 1.18/.19/1.85/2.45/3.25/4.04 |
| 252d range pos < median | 333 | 69.4 | 1.80 | 28.7 | 4.3 | 2.44 | 3.04/.08/1.05/2.29/1.64/2.52 |
| rank by HIGH rvol first (no filter) | 605 | 68.1 | 1.82 | 57.6 | 6.6 | 2.81 | no gain |
| early (2021-23) LIVE vs rvol>med | 221 vs 105 | 64.7 vs 69.5 | 1.38 vs 1.74 | 9.0 vs 8.9 | 5.9 vs 4.9 | | late: 2.25 vs 3.19 |

Verdict: no new candidate. Momentum, MA-slope and range-position filters only halve the trade count and the return (no PF/return improvement worth promoting). The volatility effect is the only real dose-response: PF rises monotonically with realized vol, the lowest two vol bands are worth ~3-4% return each (PF ~1.2) while the top band carries essentially all the profit; holds in both early and late years and with a second measure (ATR%, run 12). This independently re-confirms the run 8 PROMOTION CANDIDATE (vol60>=1.75%, already in challenger.py); nothing further to add. Caveat unchanged: highest-vol stocks cost more to trade (run 11). Next: sector-ETF-relative drop (needs sector map), pairs/relative value, true PEAD with earnings dates.

## 2026-11-10 (run 17) - pre-holiday effect and volume exclusion on the vol60>=1.75% candidate (web idea)
Source: https://quantpedia.com/strategies/pre-holiday-effect (search only returned the page list plus a commodities variant, https://quantpedia.com/pre-holiday-effect-in-commodities/?a=6080; claim of abnormal returns on the day before market holidays is index/other-era, unverified for single stocks). Rules: (a) tag LIVE-setup trades by whether the signal day is the last (k=1) or one of the last two (k=2) trading days before a market closure (gap of >=1 weekday in SPY dates; 61 / 121 such days); (b) standalone sleeve: buy close the last trading day before a closure, sell next close; close>SMA200 and SMA50>SMA200 trend, SPY>200d, ATR/price<6%, stop 4 ATR, ranked by weakest 3d return; (c) vol60>=1.75% candidate with signal-day 3-day relative volume v3>=0.85 / >=1.0 (follow-up suggested by run 13), and with pre-holiday signals excluded. Same simulator (10% x 12, 4/day). Script: lab_holiday.py. ~12 variants (multiple-comparison discount; all reported).

| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| LIVE signal on pre-holiday k=1 | 23 | 56.5 | 0.75 | -0.8 | 2.2 | 7 / 2.77 | -/-/.20/.27/1.36/- |
| LIVE excluding pre-holiday k=1 | 589 | 69.4 | 1.93 | 60.4 | 5.9 | 130 / 2.63 | 1.89/.13/1.48/2.43/1.91/2.62 |
| LIVE signal on pre-holiday k=2 | 43 | 62.8 | 1.15 | 0.6 | 2.7 | 9 / 3.69 | thin |
| standalone 1-day pre-holiday sleeve | 168 | 48.2 | 0.65 | -5.2 | 6.1 | 36 / 0.68 | 1.30/0/.32/.77/1.56/.44 |
|   + champion (shared slots) | 896 | 62.5 | 1.29 | 30.1 | 6.7 | 198 / 1.40 | 1.7/.11/1.18/1.47/1.24/1.34 |
| vol60>=1.75% candidate | 300 | 74.7 | 2.99 | 61.8 | 4.3 | 100 / 3.37 | 3.47/.87/1.54/5.22/2.45/3.41 |
|   + v3>=0.85 | 200 | 74.5 | 3.53 | 44.1 | 4.3 | 64 / 4.98 | 7.13/-/1.09/7.7/2.29/5.37 |
|   + v3>=1.0 | 130 | 73.8 | 3.05 | 25.6 | 3.4 | 42 / 6.33 | 4.83/-/1.05/5.38/1.83/6.05 |
|   excluding pre-holiday k=1 | 289 | 75.4 | 3.09 | 60.9 | 4.3 | 94 / 3.14 | 3.47/.87/1.79/5.73/2.22/3.37 |

Verdict: NOT a promotion candidate. The pre-holiday long effect does not exist in this stock universe on daily bars: the standalone sleeve loses money (PF 0.65, L12 0.68) and dilutes the champion (PF 1.88 -> 1.29 combined). Live-setup signals on the last pre-holiday day are weak (n=23, PF 0.75) but too few to act on; excluding them adds only ~1 return point (n=15 trades, noise-level). The v3 volume floor on top of vol60>=1.75% raises PF (2.99 -> 3.53) but cuts return from 61.8% to 44.1% and 2023 drops to PF ~1.1, so it fails the return bar and is a sample-shrinking filter, not a clear gain. The vol60>=1.75% candidate (already in challenger.py) stands unchanged. Not added to challenger.py. Next: sector-ETF-relative drop (needs sector map), pairs/relative value, true PEAD with earnings dates.

## 2026-11-10 (run 18) - option-expiration-week (monthly opex) calendar effect on the LIVE setup (web idea)
Source: Quantpedia "Option Expiration Week Effect" (https://quantpedia.com/strategies/option-expiration-week-effect/, search-level knowledge only, not fetched) and the Stoll-Whaley expiry-week literature; unverified, indices-era claims. Rules: LIVE setup trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day) tagged by trading-day offset from the third Friday (opex day). Script: lab_opex.py. 6 groupings tried (multiple-comparison discount); data through 2026-10-29, 2026 not used to select.

| Group | Trades | Win % | PF | Ret % | MaxDD | L12 n / PF | PF by year (21/22/23/24/25/26) |
|---|---|---|---|---|---|---|---|
| LIVE + vol60>=1.75 (ref) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| opex week (-4..0) | 96 | 68.8 | 1.99 | 10.9 | 3.4 | 33 / 2.63 | 5.7/-/.03/4.83/1.67/2.61 |
| week after opex (+1..+5) | 66 | 80.3 | 3.47 | 11.5 | 1.4 | 12 / 2.23 | 44/-/5.3/3.2/1.37/2.23 |
| not opex week | 222 | 75.2 | 2.90 | 41.7 | 3.6 | 68 / 4.08 | 1.47/.87/2.24/4.1/2.91/3.85 |
| entry -6..-1 (hold spans opex) | 109 | 67.0 | 1.53 | 8.0 | 3.7 | 38 / 2.47 | 1.27/-/.33/2.07/1.77/2.75 |

Verdict: NOT a promotion candidate. Opex-week and hold-spans-opex entries are somewhat weaker (PF 1.5-2.0 vs 2.9 elsewhere), but the gap is driven by 2023 (PF 0.03-0.33) on ~100 trades, the per-offset average returns are noisy with no monotonic pattern, and excluding them would just remove trades and return (41.7% vs 60.6%). Consistent with chance after 6 comparisons. No change to challenger.py. Next ideas: true PEAD/earnings-gap with earnings dates, relative-value pairs within sector, SPY-gap-day conditioning.

## 2026-11-10 (run 19, filed as "run 6" by a stale-clone session) - SPY-dip position sizing / priority on champion entries (own idea; follow-up of the 2026-11-05 fear-filter result in improvement_log.md and web hint that reversal strength rises after market declines: https://quantpedia.com/short-term-return-reversals-and-intraday-transactions/ , unverified)
Rules: champion entries and exits unchanged (A+E+F, SPY>200d, hold 7, stop 4 ATR, 10% x 12, 4/day). Only the size of each trade changes with SPY's 3-day change on the entry day: multiplier hi if < -1%, else lo (emulated by scaling the trade's pnl; PF below is therefore size-weighted). Script: lab_dipsize.py. 6 variants tried (multiple-comparison discount; the -1% threshold was inherited from the earlier fear-filter run, so it is NOT fully out-of-sample; only 4 sizing combos explored).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| CHAMPION | 749 | 66.0 | 1.40 | 36.8 | 6.2 | 1.05 | 1.50 | 1.82/.14/1.39/1.57/1.24/1.45 |
| 1.5x if dip, else 1x | 749 | 66.0 | 1.50 | 54.6 | 8.2 | 1.21 | 1.64 | 2.10/.13/1.29/1.76/1.34/1.60 |
| 1.5x if dip, else 0.5x | 749 | 66.0 | 1.70 | 49.6 | 7.3 | 1.39 | 1.93 | 2.85/.10/1.14/2.24/1.53/1.97 |
| 1.25x if dip, else 0.75x | 749 | 66.0 | 1.52 | 43.1 | 6.7 | 1.24 | 1.68 | 2.19/.12/1.27/1.82/1.37/1.65 |
| 2x if SPY 3d < -2% | 749 | 66.0 | 1.45 | 46.7 | 6.6 | 1.13 | 1.59 | 2.00/.13/1.39/1.63/1.30/1.58 |
| priority: deepest SPY dip first | 749 | 66.0 | 1.40 | 36.8 | 6.2 | 1.05 | 1.50 | identical to champion (slots rarely bind) |
| control: lowest stock score first | 746 | 66.1 | 1.40 | 37.3 | 6.5 | 1.00 | 1.42 | worse |

Verdict: PROMOTION CANDIDATE (conditional) - dip-scaled sizing "1.5x if SPY 3d<-1% else 0.5x" (and the milder 1.25x/0.75x) beats the champion on PF, return, Sharpe, last 12 months and 4 of 5 non-2022 years (2023 is worse: 1.14 vs 1.39); max DD rises 6.2 -> 7.3%. Ranking by dip depth does nothing because slots almost never bind. Caveats before anyone promotes it: (1) PF is size-weighted so it is flattered versus a fixed-size PF; the fair read is return/Sharpe/DD. (2) The dip threshold was chosen after seeing the fear-filter result, so there is selection bias; the mild 1.25x/0.75x version is the safer test. (3) With 1.5x on up to 12 positions gross exposure can reach 180% of equity on deep-dip days (paper account margin 2x, but it is real leverage); a cap on total exposure is needed. (4) 2022 is still a loss. Added both multipliers to challenger.py as variants (callable post-processor) so the weekly job tracks them. NOTE: this run was made from a stale clone that overwrote runs 7-18; they were restored from 549127a. No live files touched.

## 2026-11-10 (run 20) - SPY-dip sizing re-tested on the NEW live setup (vol60>=1.75%, breadth>=10%, peer rank) (own idea, follow-up of run 19)
Source: none. Rules: live trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day); only trade size scales with SPY 3-day change on entry day (PF size-weighted). Script: lab_dip_live.py. 4 variants (multiple-comparison discount; dip threshold -1% inherited from run 19, not out-of-sample).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE (vol175) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| 1.5x if dip else 1x | 308 | 74.4 | 3.01 | 86.2 | 5.4 | 2.25 | 3.49 | 2.83/.93/1.57/5.17/2.62/3.64 |
| 1.5x if dip else 0.5x | 308 | 74.4 | 3.29 | 70.6 | 4.4 | 2.12 | 3.68 | 4.08/1.10/1.50/5.91/2.78/4.05 |
| 1.25x if dip else 0.75x | 308 | 74.4 | 3.05 | 65.6 | 4.4 | 2.23 | 3.52 | 2.97/.95/1.56/5.28/2.65/3.70 |
| control: 0.5x if SPY 3d>0 else 1x | 308 | 74.4 | 3.28 | 62.3 | 4.2 | 2.39 | 3.66 | 3.55/1.74/1.56/6.31/2.76/3.84 |

Verdict: NOT a promotion candidate. On the vol-filtered live set the dip-sizing edge mostly disappears: Sharpe is flat or lower (2.12-2.25 vs 2.28), the return gain comes only from added exposure (and drawdown 4.3 -> 5.4% for the 1.5x/1x version), and 2023 is slightly worse in every variant. The vol filter already concentrates trades in high-volatility, often post-dip conditions, so run 19's sizing signal is largely the same information. The calm-day shrink control scores similarly, confirming it is a generic exposure effect. Also a reminder that the run-19 variants in challenger.py are on the OLD champion list; they are tracking only. Not added as a live-setup variant.

Repo hygiene note: the original run-6 commit (7c81e67) was made from a stale clone and overwrote lab_log.md runs 7-18 and the live variants in challenger.py; this session restored them from 549127a and re-added the dip-sizing material as run 19. Future lab sessions must `git pull --rebase` BEFORE editing and never `git checkout <old commit> -- data/lab_log.md`.

## 2026-11-14 (run 21) - equity-curve throttling: skip entries after the strategy's own recent losers (web-seeded)
Source: https://www.luxalgo.com/library/concept/equity-curve-based-throttling/ (concept page only; no testable numbers, treated as unverified hypothesis). Script: lab_eqcurve.py.
Rules: LIVE setup unchanged (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day). Shadow curve = the unfiltered live portfolio's closed trades; an entry is skipped if, among the last N trades that exited BEFORE the entry date, mean pnl < 0 (or win% below a threshold). CONTRA rows do the opposite (skip after winners) as a direction control. 8 variants tried (multiple-comparison discount; N=10/20/30 grid, no tuning beyond that).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE (vol175) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| skip if last10 mean pnl<0 | 274 | 74.8 | 3.06 | 57.8 | 2.4 | 2.61 | 3.34 | 1.93/.87/2.30/4.74/2.88/3.38 |
| skip if last20 mean pnl<0 | 275 | 73.5 | 2.83 | 56.1 | 4.9 | 2.32 | 3.37 | 2.41/.87/1.43/4.67/2.72/3.41 |
| skip if last30 mean pnl<0 | 276 | 73.2 | 2.71 | 51.7 | 4.3 | 2.10 | 3.37 | 2.41/.87/1.57/5.47/2.02/3.41 |
| skip if last10 win%<50 | 291 | 75.3 | 3.13 | 62.5 | 2.4 | 2.65 | 3.37 | 2.41/.87/2.30/4.74/2.75/3.41 |
| skip if last20 win%<60 | 277 | 73.3 | 2.81 | 56.0 | 5.0 | 2.29 | 3.37 | 2.41/.87/1.41/4.67/2.72/3.41 |
| CONTRA skip after winners (N=10/20/30) | 49-65 | 69-79 | 1.2-2.8 | 1-9 | 2.4 | 0.3-2.1 | - | tiny samples |

Verdict: NOT a promotion candidate. Only the N=10 versions help (max DD 4.3 -> 2.4, Sharpe 2.28 -> 2.65, PF 3.13), and they do so by dropping just 17-34 trades; the N=20/30 windows give no gain and lower return, so the effect is not stable across the window grid. Last-12-month PF is unchanged (3.37, the filter never fires in that period), and the "better" years are only 2023 and 2025 with the rest equal. A win%<50 on 10 trades is a very small-sample signal, the shadow curve depends on the same trades being evaluated, and the contra rows show winners-only periods are simply the low-trade-count periods (not informative). Possible use as a drawdown guard only; needs live data (the live bot has too few closed stock trades) before it is worth tracking. Not added to challenger.py.

## 2026-11-15 (run 22) - market-conditioned exits (SPY state decides when to leave) on the LIVE setup (own idea)
Source: none (the web-seeded exit variants were already covered by runs 25/28/42; this ties the exit to the market, not the stock). Script: lab_mktexit.py.
Rules: LIVE setup entries (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day). Only the exit changes: the live exit is "close > prior high". 6 variants tried (multiple-comparison discount; SPY RSI2 thresholds 10/20/70/80 are not tuned, one-shot).

| Variant | Trades | Win % | PF | Ret % | MaxDD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| ignore prior-high exit while SPY RSI2<10 | 306 | 74.2 | 2.80 | 62.2 | 4.3 | 2.31 | 100 / 3.53 | 2.06/.65/1.68/4.85/2.45/3.64 |
| ignore prior-high exit while SPY RSI2<20 | 304 | 74.0 | 2.88 | 65.3 | 4.2 | 2.30 | 100 / 3.82 | 1.96/.65/1.75/4.89/2.45/4.04 |
| also exit if SPY RSI2>70 | 326 | 70.9 | 2.81 | 52.4 | 3.6 | 2.38 | 106 / 2.72 | 8.39/.87/1.53/4.33/2.12/2.77 |
| also exit if SPY RSI2>80 | 320 | 73.1 | 3.03 | 60.5 | 3.5 | 2.49 | 104 / 2.87 | 6.77/.87/1.73/5.08/2.23/2.87 |
| prior-high exit only if SPY closed up | 302 | 72.5 | 2.76 | 64.7 | 4.4 | 2.38 | 99 / 3.36 | 1.99/.65/1.74/4.68/2.49/3.40 |
| control: prior-high exit only if SPY closed down/flat | 298 | 60.1 | 1.71 | 41.4 | 4.7 | 1.22 | 94 / 2.09 | 1.09/0/1.63/2.39/2.14/1.57 |

Verdict: NOT a promotion candidate. No variant moves PF/return meaningfully beyond noise: holding through market washouts (RSI2<20) gives PF 2.88 / return 65.3 / L12 3.82, but 2021 and 2022 get worse, only ~4 trades change, and it is one of 6 comparisons. The SPY-RSI2>80 exit lifts Sharpe slightly (2.49) and cuts drawdown (3.5) but L12 PF falls 3.37 -> 2.87 and 2021's PF is inflated by a tiny sample. The control (exit only on SPY-down days) is clearly worse (PF 1.71), which only confirms that the live exit already works best with market strength helping. The stock-level exit is not improved by market state. Not added to challenger.py. Next: true PEAD with earnings dates; relative-value pairs inside sector; cross-sectional stock 12-1m momentum sleeve with the vol60 filter.

## 2026-11-15 (run 23) - prior 21d/10d/5d return and distance-from-20d-high conditioning of the vol60>=1.75% LIVE setup (own idea; web search for a new Quantpedia short-term-reversal angle returned only index pages, https://quantpedia.com/strategies/short-term-reversal-in-stocks, no testable new rule). Script: lab_ret21.py.
Rules: LIVE setup (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day). Signals split at the full-sample median of the feature (mild look-ahead); each half re-run through the portfolio simulator. 8 variants (multiple-comparison discount).

| Variant | Trades | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE vol175 | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| ret21 > median (+1.4%) | 171 | 77.2 | 3.57 | 37.3 | 2.5 | 58 / 5.72 | 5.8/.12/1.48/4.35/2.81/8.09 |
| ret21 <= median | 163 | 71.2 | 2.08 | 19.1 | 3.4 | 48 / 2.23 | 1.73/-/1.04/4.59/2.37/1.9 |
| ret10 > / <= median (-4.2%) | 181 / 156 | 75.1 / 71.8 | 2.98 / 2.43 | 32.9 / 23.4 | 3.5 / 2.1 | 53 / 7.8 ; 54 / 2.03 | direction unstable |
| ret5 > / <= median (-5.3%) | 180 / 168 | 71.1 / 78.0 | 2.14 / 3.75 | 19.9 / 38.8 | 3.1 / 2.2 | 44 / 1.94 ; 69 / 4.54 | opposite sign of ret10 |
| dist from 20d high deeper / shallower | 167 / 169 | 74.3 / 75.1 | 2.81 / 2.98 | 34.3 / 23.9 | 2.9 / 2.1 | 67 / 3.57 ; 42 / 2.61 | no effect |

Verdict: NOT a promotion candidate. Each filter roughly halves the trade count and the return (37% or less vs 60.6%). The best, ret21 above median (PF 3.57, L12 5.72, 2026 PF 8.1), fails the return bar and collapses in 2022 (0.12); the ret10 and ret5 splits point in opposite directions, so the effect is not monotone and fits chance after 8 comparisons. Distance from the 20d high does nothing. Weak hint only: pullbacks inside a positive 1-month trend revert a bit better, consistent with the existing SMA50>SMA200 trend rule. Not added to challenger.py. Next: true PEAD with earnings dates, pairs inside sector, a non-overlapping sleeve (e.g. long-only gap-up continuation) to combine with the champion.

## 2026-11-15 (run 24) - SPY short-term trend (close vs SMA20) and 5d realized-vol state as conditioner of the LIVE setup (own idea). Script: lab_spysma.py.
4 variants (median split of SPY 5d realized vol, mild look-ahead). LIVE vol175: n=308, PF 2.83, ret 60.6, DD 4.3.
| Variant | n | Win % | PF | Ret % | DD | L12 PF |
|---|---|---|---|---|---|---|
| SPY > SMA20 | 162 | 74.1 | 2.49 | 20.8 | 2.4 | 2.92 |
| SPY <= SMA20 | 161 | 74.5 | 3.14 | 36.2 | 3.2 | 3.62 |
| SPY 5d rv > median | 170 | 73.5 | 3.11 | 36.2 | 3.8 | 2.75 |
| SPY 5d rv <= median | 156 | 73.7 | 2.28 | 18.8 | 2.4 | 4.38 |
Verdict: null. Win rate is identical across halves; PF differences come from a few years with tiny loss counts and the split halves return, failing the return bar. Mild hint (consistent with earlier fear-filter runs): signals during SPY weakness/higher vol are slightly better, already captured by the breadth filter. Not added to challenger.py.

## 2026-11-15 (run 25) - cross-sectional stock 12-1m momentum monthly sleeve, +/- vol60 tilt, combined with champion (web-seeded)
Source: https://quantpedia.com/strategies/momentum-factor-effect-in-stocks and https://quantpedia.com/optimization-of-equity-momentum/ (search results only; claims unverified, not relied on). Script: lab_xsmom.py (reuses lab_rotation.rotation on the stock universe).
Rules: first trading day of each month, rank universe stocks by 12-1m (or 6-1m) return, buy top N, hold 21 days, 0.05% slippage per side, optional SPY>200d gate, optional vol60>=1.75% filter on picks. Portfolio simulator 10% x 12, 4/day. 6 variants tried (multiple-comparison discount; no tuning beyond N=5/10/20 and lookback 6 vs 12).

| Variant | Trades | Win % | PF | Ret % | MaxDD % | Sharpe | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE vol175 champion | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| mom 12-1 top5 gate | 136 | 54.4 | 1.72 | 59.6 | 20.4 | 0.90 | 20 / 2.13 | 1.01/.10/1.08/4.72/1.42/2.68 |
| mom 12-1 top10 gate | 182 | 49.5 | 1.64 | 69.9 | 21.0 | 0.86 | 33 / 2.72 | 1.01/.10/1.03/3.02/1.19/3.18 |
| mom 12-1 top10 no gate | 232 | 53.9 | 1.84 | 121.8 | 17.2 | 1.05 | 37 / 3.09 | 1.01/.65/1.44/3.02/1.64/3.62 |
| mom 12-1 top10 gate + vol60>=1.75 | 160 | 51.2 | 1.82 | 84.3 | 20.2 | 0.98 | 30 / 2.97 | 1.01/.10/1.16/3.69/1.35/3.61 |
| mom 6-1 top10 gate | 192 | 49.5 | 1.49 | 48.3 | 20.8 | 0.79 | 36 / 1.83 | 1.42/.01/1.43/2.43/1.46/2.28 |
| mom 12-1 top20 gate (control) | 192 | 50.0 | 1.74 | 85.5 | 21.0 | 1.02 | 40 / 2.93 | 1.01/.10/1.03/3.18/1.18/3.43 |
| COMBINED champion + top10 no-gate | 483 | 64.0 | 1.91 | 195.0 | 15.9 | 1.14 | 116 / 3.18 | 1.31/.65/1.48/2.98/1.70/3.45 |
| COMBINED champion + top10 gate+vol | 406 | 64.5 | 1.92 | 143.8 | 17.3 | 1.04 | 109 / 3.10 | 1.31/.10/1.24/3.45/1.58/3.42 |

Verdict: NOT a promotion candidate. Standalone momentum earns real return (PF 1.6-1.8, 50-54% win) but with 17-21% max drawdown (champion 4.3%) and PF around 1.0 in 2021 and 2023; 2022 collapses when gated (0.10). Adding it raises combined return (up to 195%) but drops Sharpe 2.28 -> ~1.0-1.1 and PF 2.83 -> ~1.9, driven by a high-beta, highly correlated-to-market book that loses in selloffs, i.e. the opposite of an uncorrelated complement. Return gain is mostly leverage on market beta in a bull sample (2023-2026); vol60 tilt helps a little but is one of 6 comparisons. Not added to challenger.py. Next: pairs inside sector (relative value), true PEAD with earnings dates, momentum sleeve with market-neutral hedge (short SPY) to test whether the alpha survives beta removal.

## 2026-11-15 (run 26) - gap-up continuation sleeve (web-seeded: earnings/runaway-gap drift proxy)
Sources (search results only, titles; claims unverified, not relied on): https://quantifiedstrategies.substack.com/p/gap-trading-strategies-with-backtest , https://www.quantifiedstrategies.com/runaway-gaps/ , https://financialnoob.substack.com/p/buy-on-gap-strategy-and-its-performance . Script: lab_gapup.py.
Rules: open > prior close by >= g%, close > open, IBS >= 0.6, volume >= k x 20d avg, close > SMA50 > SMA200, SPY>200d, ATR% <= 8; buy at close, stop 4 ATR, hold 10 or 20 days (no early exit), 10-day cooldown per stock. Same simulator (10% x 12, 4/day). 6 variants tried (multiple-comparison discount). Combined = LIVE vol60>=1.75% setup + sleeve.

| Variant | Trades | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE vol175 | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| gap>=3% vol>=2x h10 | 157 | 54.8 | 1.07 | 2.4 | 8.6 | 33 / 0.71 | 1.41/.14/1.46/1.61/.67/.93 |
| gap>=3% vol>=2x h20 | 148 | 52.0 | 1.06 | 2.5 | 9.9 | 30 / 0.56 | 1.32/0/1.31/1.93/.72/.66 |
| gap>=5% vol>=2x h10 | 88 | 50.0 | 1.01 | -0.1 | 9.7 | 19 / 0.43 | |
| gap>=2% vol>=1.5x h10 | 287 | 51.2 | 1.10 | 8.1 | 11.0 | 72 / 0.90 | |
| gap>=3% vol>=2x h10 + vol60 | 121 | 55.4 | 1.07 | 2.4 | 11.3 | 29 / 0.70 | |
| gap>=5% vol>=2x h20 | 86 | 52.3 | 1.34 | 11.9 | 7.2 | 18 / 0.60 | |
| COMBINED LIVE + best (gap5 h20) | 368 | 68.8 | 1.92 | 69.3 | 8.9 | 109 / 1.50 | 2.0/.2/1.78/3.08/1.54/1.51 |
| COMBINED LIVE + gap3 h10 | 449 | 67.0 | 1.65 | 54.4 | 7.3 | 128 / 1.45 | |

Verdict: NOT a promotion candidate. Gap-up continuation has no edge on daily bars of this universe: PF ~1.0-1.3, ~50-55% win, last-12-month PF below 1 in every variant (0.43-0.90), 2025/2026 negative. Every combination lowers the champion's PF (2.83 -> 1.4-1.9), Sharpe and doubles drawdown; the sleeve is not a useful complement. Consistent with the earlier finding that this universe pays for short-term reversion, not continuation (also 52wh run 1, xsmom run 25). Not added to challenger.py. Next: pairs/relative value inside sector; true PEAD with earnings dates (earnings.py exists); market-neutral hedge of the momentum sleeve.

## 2026-11-15 (run 27) - relative-value pairs reversion (stock vs its most-correlated peer), own idea (also a Quantpedia/QuantConnect pairs/residual-reversal theme; no new sources fetched). Script: lab_pairs.py (first logged run).
Rules: each stock's partner = highest-correlation stock over the 252 days BEFORE each calendar year (corr > 0.5, 505 stock-years). Signal: z of the 60d log spread (stock/partner) <= threshold, close > SMA200, SPY>200d gate, ATR% <= 9; buy at close, exit on prior-high or 7 days, stop 4 ATR, 5-day cooldown. Same simulator (10% x 12, 4/day). 5 variants tried (multiple-comparison discount). Reference is the live setup before the vol60 filter (breadth>=10% + peer rank, PF 1.88), so compare within this table only.

| Variant | Trades | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref (breadth+rank) | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 136 / 2.65 | .13/1.42/2.19/1.92/2.68 |
| z<-2 h7 | 1022 | 65.4 | 1.21 | 25.8 | 6.3 | 283 / 1.33 | .43/1.02/1.37/1.36/1.31 |
| z<-2.5 h7 | 512 | 64.5 | 1.26 | 14.9 | 4.7 | 147 / 1.22 | .45/.99/1.77/1.27/1.22 |
| z<-2 & rsi2<10 | 320 | 66.9 | 1.47 | 17.3 | 3.6 | 98 / 1.48 | .09/1.97/2.03/.77/1.64 |
| z<-2 h5 | 1098 | 64.1 | 1.18 | 23.9 | 9.0 | 304 / 1.31 | .33/.97/1.46/1.28/1.31 |
| z<-1.5 & rsi2<10 | 528 | 63.1 | 1.35 | 23.0 | 5.7 | 152 / 1.54 | .16/1.61/1.60/1.08/1.57 |
| z<-2 breadth>=10% alone | 481 | 65.7 | 1.41 | 22.5 | 3.9 | 157 / 1.26 | .44/1.38/1.75/1.39/1.31 |
| COMBINED LIVE + z<-2 & rsi2<10 | 838 | 68.4 | 1.69 | 73.1 | 6.7 | 209 / 1.90 | .11/1.61/2.13/1.61/1.92 |
| COMBINED LIVE + z<-1.5 & rsi2<10 | 979 | 66.5 | 1.58 | 73.1 | 7.7 | 248 / 1.65 | .14/1.43/1.84/1.43/1.66 |

Verdict: NOT a promotion candidate. Pair-spread reversion has a mild positive edge standalone (PF 1.2-1.5, win 63-67%) but is weaker than the champion in every year, and the strongest variant (z<-2 & rsi2<10) is mostly the RSI2 rule already in the champion, with 2022 collapsing (0.09) and 2025 below 1. Combining adds return (60 -> 73%) but lowers PF (1.88 -> 1.58-1.69) and Sharpe and raises drawdown, so it is not a clean complement; the signals are largely the same oversold stocks the champion already trades (correlated, not diversifying). Long-only pairs here is not true market-neutral relative value. Not added to challenger.py. Next: true PEAD with earnings dates; momentum sleeve with a SPY hedge; sector-ETF-relative drop (needs sector map).

## 2026-11-15 (run 28) - capitulation-bar reversion sleeve: big ATR-sized down day + volume spike (web-seeded)
Sources (search results only, titles; claims unverified, not relied on): https://www.tradingview.com/script/WWuTjyDx-Capitulation-Stretch-Reversion-Jayadev-Rana/ , https://quantifiedstrategies.substack.com/p/turnaround-tuesday-strategy-backtest . Script: lab_climax.py. (Turnaround Tuesday itself is already covered by the weekday split in lab_dow.py.)
Rules: one-day drop (prior close - close)/ATR14 >= k, optional volume >= m x 20d avg and IBS cap, close > SMA50 > SMA200, SPY>200d, ATR% <= 9; buy at close, exit on prior high, hold 7, stop 4 ATR, 5-day cooldown. Same simulator (10% x 12, 4/day). 6 variants tried (multiple-comparison discount).

| Variant | Trades | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE vol175 | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| drop>=2ATR vol>=2x | 70 | 55.7 | 1.08 | 0.8 | 3.7 | 9 / 2.9 | -/0/1.25/.53/1.52/2.9 |
| drop>=3ATR vol>=2x | 13 | 69.2 | 0.72 | -0.6 | 1.3 | 1 | too few |
| drop>=2ATR vol>=2x IBS<=.2 | 46 | 58.7 | 1.50 | 2.8 | 2.8 | 8 / 8.6 | -/-/1.41/.52/8.9/8.6 |
| drop>=2ATR no vol filter | 134 | 57.5 | 1.11 | 1.9 | 7.0 | 18 / 3.2 | 1.41/0/1.8/.6/1.09/3.7 |
| drop>=3ATR vol>=2x + vol60 | 3 | 66.7 | 0.33 | -0.8 | 1.1 | 1 | too few |
| drop>=2ATR vol>=3x | 19 | 57.9 | 0.86 | -0.4 | 1.8 | 1 | too few |
| COMBINED LIVE + drop2 vol2 | 365 | 71.0 | 2.20 | 51.2 | 4.7 | 106 / 3.01 | 2.5/.82/1.35/2.22/2.37/2.94 |
| COMBINED LIVE + drop2 vol2 IBS<=.2 | 347 | 72.3 | 2.57 | 61.2 | 4.7 | 107 / 3.48 | 2.5/.87/1.39/2.99/2.59/3.57 |

Verdict: NOT a promotion candidate. Capitulation bars inside an uptrend with SPY>200d are rare (13-134 trades in 5+ years) and have no edge as a standalone sleeve (PF 0.7-1.5, 56-59% win, ~0-3% return). The only variant that looks good (IBS<=.2) has 46 trades and its PF is carried by 2025-26 (8.9/8.6 on 8 recent trades) while 2024 is 0.52 - small-sample luck among 6 comparisons. Combining dilutes the champion's PF (2.83 -> 2.2-2.6) with no return gain. Panic-day size is not a better selector than the champion's RSI2/breadth/vol60 logic. Not added to challenger.py. Next: true PEAD using earnings.py dates; momentum sleeve with SPY hedge; sector-ETF-relative drop.

## 2026-11-15 (run 29) - short-term volatility expansion (sd5/sd60, sd20/sd60, signal-day TR/ATR14) as conditioner of the vol60>=1.75% LIVE setup (own idea; follow-up of runs 12 and 28). Script: lab_volratio.py.
Rules: LIVE vol175 trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day) split at the median of each feature. 6 variants tried (multiple-comparison discount); 2026 not used to choose.

| Variant | Trades | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE vol175 | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| sd5/sd60 > med | 160 | 70.6 | 3.15 | 33.4 | 2.9 | 57 / 3.61 | 5.25/-/1.23/6.76/1.65/3.44 |
| sd5/sd60 <= med | 177 | 74.6 | 2.26 | 21.9 | 3.6 | 51 / 3.06 | 1.27/.75/1.70/3.38/2.23/3.73 |
| sd20/sd60 > med | 160 | 72.5 | 2.60 | 28.6 | 3.1 | 61 / 4.18 | 3.22/.12/1.23/2.44/2.21/4.78 |
| sd20/sd60 <= med | 170 | 76.5 | 3.30 | 29.9 | 2.2 | 46 / 2.77 | 1.88/-/2.03/9.67/3.48/2.36 |
| TR/ATR14 > med | 170 | 73.5 | 3.09 | 35.0 | 2.3 | 53 / 4.08 | 1.77/1.89/2.14/8.12/2.16/3.77 |
| TR/ATR14 <= med | 180 | 75.0 | 2.48 | 24.9 | 2.9 | 59 / 2.63 | 6.25/0/1.34/3.30/1.66/3.10 |

Verdict: NOT a promotion candidate. The two vol-ratio splits point in opposite directions (sd5 high better, sd20 high worse) and flip sign year to year, i.e. noise. Only TR/ATR14 > median looks good (PF 3.09, 2022 even 1.89) but it beats live in only 3/5 non-2022 years (2021 and 2025 lower), halves the trade count and return, and is 1 of 6 comparisons; consistent with run 28 that bigger signal-day bars are not a reliable selector. Not added to challenger.py. Next: true PEAD with earnings.py dates; momentum sleeve with SPY hedge; sector-ETF-relative drop.

## 2026-11-15 (run 30) - SPY signal-day close location (IBS) and overnight-gap vs intraday split as conditioner / size tilt of the vol60>=1.75% LIVE setup (own idea; web search for market-wide selloff reversion returned only substack/blog index pages, e.g. https://backtest.substack.com/p/buying-weakness-on-the-nasdaq-100, nothing testable and not relied on). Script: lab_spyibs.py.
Rules: LIVE vol175 trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day) split by SPY's own signal-day IBS = (close-low)/(high-low), SPY open-to-close return and SPY overnight gap (all known at the close). Size tilts emulated by scaling pnl (PF size-weighted). 11 comparisons tried (multiple-comparison discount). Earlier SPY 1d return skips were already tested (improvement_log); IBS/intraday/gap were not.

| Variant | Trades | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE vol175 | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| SPY IBS<0.3 only | 153 | 77.8 | 3.62 | 34.6 | 2.3 | 45 / 4.45 | 8.0/-/2.93/4.33/2.88/3.19 |
| SPY IBS>=0.3 only | 187 | 69.5 | 1.85 | 18.1 | 4.3 | 65 / 2.51 | 1.12/.75/.64/3.39/1.5/3.33 |
| SPY intraday<0 | 218 | 76.1 | 3.36 | 50.9 | 3.3 | 75 / 3.41 | 9.67/.26/2.11/3.96/2.79/3.27 |
| SPY intraday>=0 | 118 | 66.1 | 1.57 | 7.3 | 3.4 | 30 / 2.38 | .6/1.38/.81/5.03/.73/2.9 |
| SPY gap<-0.3% | 131 | 76.3 | 3.05 | 23.4 | 3.3 | 46 / 2.98 | -/-/1.3/7.07/1.29/4.43 |
| tilt 1.25x if SPY IBS<0.3 else 0.75x | 308 | 74.4 | 3.25 | 67.5 | 3.3 | 100 / 3.70 | 2.96/.95/2.18/5.20/2.87/3.49 |
| tilt 1.5x / 0.5x | 308 | 74.4 | 3.78 | 74.6 | 2.5 | 100 / 4.10 | 3.72/1.10/3.04/5.80/3.30/3.58 |
| tilt IBS<0.5 1.25x / 0.75x | 308 | 74.4 | 3.12 | 72.6 | 3.9 | 100 / 3.37 | 2.81/.72/1.94/5.52/2.68/3.45 |

Early/late check (threshold 0.3 was the first one tried, not tuned): IBS<0.3 vs live in 2021-23 PF 4.29 vs 1.89; in 2024-26 PF 3.31 vs 3.48 (equal-ish), so the effect is concentrated in the early years, and the late years are neutral rather than contradicting.
Verdict: PROMOTION CANDIDATE (as a size tilt, NOT as a filter). Days where SPY closes near its daily low (a market sell-off into the close) have much better reversion follow-through (PF 3.6 vs 1.9 elsewhere); intraday<0 shows the same thing. As a filter it halves return so it fails the return bar, but as a mild 1.25x/0.75x size tilt it beats live in every year including 2022 (0.87 -> 0.95), return 60.6 -> 67.5, max DD 4.3 -> 3.3, L12 PF 3.37 -> 3.70. Caveats: 11 comparisons, the three SPY features are strongly overlapping (one idea, not three), 2024-26 alone is only neutral, and it is the same economic story as the SPY-3d dip tilt (run 19/20, which did not hold on the new setup) and the dispersion tilt (run 52), so tilts may be partly redundant with each other; test stacking before any promotion. Added to challenger.py as "lab run30" variant for weekly tracking. Live rules NOT changed (the daily improvement task decides). Next: stack run30 + run52 tilts; true PEAD with earnings dates; sector-ETF-relative drop.

## 2026-11-16 (run 31) - stacking the run30 (SPY IBS) and run52 (dispersion) size tilts on the vol60>=1.75% LIVE setup (own idea; the follow-up named in run 30). Script: lab_stack.py. No web source this run (run 30 and 29 were own ideas; next run should be web).
Rules: LIVE vol175 trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day). Tilt D = 1.25x if cross-sectional dispersion trailing-250d percentile >= 0.5 else 0.75x; tilt I = 1.25x if SPY day IBS < 0.3 else 0.75x. Stack = product (or additive). PF is size-weighted. Data through 2026-10-29 (bars cache). 5 variants + 4 unscaled 2x2 cells (multiple-comparison discount; thresholds were fixed by runs 30/52, nothing re-tuned).

| Variant | Trades | Win % | PF | Ret % | MaxDD | Sharpe | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE vol175 | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| D tilt only | 308 | 74.4 | 3.14 | 70.3 | 3.9 | 2.33 | 100 / 3.76 | 2.93/.87/1.78/5.30/2.58/3.73 |
| I tilt only | 308 | 74.4 | 3.25 | 67.5 | 3.3 | 2.35 | 100 / 3.70 | 2.96/.95/2.18/5.20/2.87/3.49 |
| STACK multiplicative | 308 | 74.4 | 3.63 | 79.2 | 3.0 | 2.34 | 100 / 4.17 | 3.74/.95/2.44/5.85/2.90/3.94 |
| STACK additive | 308 | 74.4 | 3.62 | 77.5 | 2.9 | 2.36 | 100 / 4.13 | 3.69/.93/2.46/5.88/2.94/3.83 |
| STACK 1.15/.85 each | 308 | 74.4 | 3.28 | 71.2 | 3.5 | 2.36 | 100 / 3.82 | 3.10/.91/2.05/5.37/2.75/3.70 |

2x2 cells (unscaled, n / PF): D&I 91 / 4.63; D only 87 / 2.13; I only 70 / 3.12; neither 111 / 1.62. Each condition is true on roughly 40-55% of signals; both-true 91 of 308 trades, so the two are partly independent, ordering is monotone (neither < one < both).
Verdict: the tilts stack in the expected direction: better than either alone and better than live in every year (2022 0.87 -> 0.95, 2023 1.62 -> 2.44), return 60.6 -> 79.2, DD 4.3 -> 3.0, L12 PF 3.37 -> 4.17. Caveats: Sharpe does not improve (2.28 -> 2.34), so much of the gain is a leverage-like effect of sizing up on days that are already the best; PF is size-weighted, so part of the PF gain is mechanical; the 'neither' cell is still PF 1.62, i.e. fine but worse; the 'D only/I only' cells in some years have a handful of trades. Both tilts come from one family (market-wide stress days), so this is one idea, not two. PROMOTION CANDIDATE only as a mild size rule (1.15x-1.25x / 0.75x-0.85x); not as a filter. Added to challenger.py as "lab run31" for weekly tracking. Live rules NOT changed. Next: web-seeded idea (true PEAD with earnings dates if earnings.py has history; residual-momentum), and check tilt implementability in bot sizing (needs live dispersion percentile + SPY IBS at the close).

## 2026-11-16 (run 32) - profit-lock exits (breakeven stop / ATR trailing stop once in profit) on the vol60>=1.75% LIVE setup (own idea; no earlier run tested trailing/breakeven stops; PEAD still untestable because the repo has no historical earnings dates, only a forward-looking Nasdaq calendar fetch; a web search for Quantpedia short-term-reversal pages returned only index pages: https://quantpedia.com/strategies/combining-fundamental-fscore-and-equity-short-term-reversals needs fundamentals, not testable on daily bars). Script: lab_trail.py.
Rules: LIVE vol175 trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, prior-high exit, 10% x 12, 4/day). Added: once a close >= entry + trigger x ATR the stop is raised to entry (BE) or to max(entry, highest close - trail x ATR). 5 variants tried (multiple-comparison discount).

| Variant | Trades | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE vol175 | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| BE after +0.5 ATR | 311 | 71.1 | 2.76 | 56.8 | 4.9 | 101 / 3.34 | 2.44/.87/1.42/4.84/2.49/3.38 |
| BE after +1 ATR | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | identical to live |
| BE after +1.5 ATR | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | identical to live |
| trail 1.5 ATR after +1 ATR | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | identical to live |
| trail 1 ATR after +0.5 ATR | 311 | 71.1 | 2.73 | 55.8 | 4.9 | 101 / 3.34 | 2.26/.87/1.42/4.84/2.49/3.38 |

Verdict: NOT a promotion candidate. Profit-lock stops are inert at +1 ATR and above because the live prior-high exit already sells on the first close above the previous day's high, so a trade almost never reaches +1 ATR without exiting; at +0.5 ATR they only convert some winners into scratches (return 60.6 -> 56-57, DD 4.3 -> 4.9, 2023 PF 1.62 -> 1.42). The existing exit already acts as the profit-taking rule. Not added to challenger.py. Next: sector-ETF-relative drop; residual momentum sleeve; a web search on market-wide capitulation / VIX-spike proxies.

## 2026-11-16 (run 21) - re-tuning hold / stop / exit / trigger breadth / vol threshold under the NEW live base (own idea; parameters were tuned before the vol filter existed)
Source: a web search for RSI2 exit/hold variants returned only generic pages (mql5 RSI2 article, Quantified Strategies RSI pullback posts); no testable specific claim. Rules: live base (breadth>=10%, weakest-peer rank, vol60>=1.75%, SPY>200d, 10% x 12, 4/day); one parameter changed at a time. Script: lab_retune.py. 12 variants tried (multiple-comparison discount; 2026 not used to select).

| Variant | Trades | Win % | PF | Ret % | MaxDD | Sharpe | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE (vol175) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| LIVE at 12% x 10 | 308 | 74.4 | 2.83 | 76.5 | 5.2 | 2.28 | 100 / 3.37 | same |
| hold 5 | 311 | 70.7 | 2.39 | 50.0 | 5.5 | 1.86 | 100 / 2.63 | 2.71/.87/1.35/4.39/1.93/2.48 |
| hold 10 | 306 | 75.8 | 2.91 | 62.0 | 5.0 | 2.27 | 100 / 3.86 | 2.75/.87/1.55/5.58/2.00/4.34 |
| hold 15 | 305 | 76.1 | 2.92 | 62.1 | 4.8 | 2.29 | 100 / 3.72 | 2.75/.87/1.59/5.38/2.05/4.17 |
| stop 3 ATR / 6 ATR | 308 | 74.4 | 2.66 / 2.79 | 57.9 / 60.0 | 4.3 | 2.17 / 2.25 | 100 / 3.16, 3.37 | worse or equal |
| exit close>MA5 | 304 | 71.7 | 2.33 | 51.2 | 5.0 | 1.88 | 99 / 2.63 | 3.14/.23/1.23/3.18/2.30/2.65 |
| + rule G (3 down days) | 560 | 70.0 | 1.70 | 55.5 | 9.9 | 1.57 | 170 / 2.03 | 1.74/.33/.80/3.16/1.90/2.16 |
| + rule H (RSI2<10, nocrash) | 512 | 68.9 | 1.89 | 62.7 | 8.8 | 1.69 | 153 / 2.25 | 1.65/.69/.91/3.37/2.25/2.47 |
| gate none | 365 | 72.6 | 2.35 | 59.9 | 5.0 | 1.85 | 102 / 3.25 | 2.41/.75/1.97/4.74/2.51/3.25 |
| vol>=1.5 + rule H | 647 | 67.7 | 1.63 | 56.4 | 10.1 | 1.42 | 188 / 2.16 | 1.33/.40/.90/2.62/1.95/2.33 |
| vol>=2.0 | 235 | 75.7 | 3.39 | 56.8 | 4.5 | 2.45 | 76 / 4.13 | 7.68/1.38/1.42/4.62/2.60/4.80 |

Verdict: NOT a promotion candidate; the live parameters (hold 7, stop 4 ATR, prior-high exit, A+E+F, SPY>200d gate) remain near a local optimum under the new base. Hold 10/15 gain only ~3% PF and ~1.5 return points with higher drawdown and worse 2023/2025 - within noise after 12 variants. Widening the trigger set (G, H, lower vol threshold) adds trades but cuts PF to 1.6-1.9 and doubles drawdown, i.e. the edge is concentrated in the strict triggers. vol>=2.0 has higher PF/Sharpe and fixes 2022 (1.38) but loses ~4 return points on fewer trades (235); it is just the continuation of the monotone vol gradient (runs 8, 16) with ever fewer trades, not an independent signal. Sizing 12% x 10 raises return 60.6 -> 76.5% for +0.9pt drawdown (already known from run 9). Not added to challenger.py. Next: sector-ETF-relative drop (needs sector map), pairs/relative value, true PEAD with earnings dates.

## 2026-11-16 (run 22) - industry-momentum conditioning of the LIVE setup (web idea: reversal works better in winning industries)
Sources: https://www.cxoadvisory.com/technical-trading/reviving-short-term-reversal/ , https://www.cxoadvisory.com/momentum-investing/short-term-reversal-by-industry , https://mysimon.rochester.edu/novy-marx/research/RRLP.pdf (search results only, pages not fetched; claims are for monthly reversals on all stocks, unverified for this 3-7 day daily setup). Rules: live setup trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day) kept only if the sector-peer mean (self excluded) 126d return, or 12-1 month return, at signal day passes a threshold. Same simulator. Script: lab_indmom.py. 10 variants tried (multiple-comparison discount; 2026 not used to select; data through 2026-10-29).

| Variant | Trades | Win % | PF | Ret % | MaxDD | Sharpe | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE (vol175) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| sector 126d > 0 | 242 | 74.4 | 3.20 | 52.7 | 3.6 | 2.45 | 75 / 3.72 | 3.59/.87/1.94/4.76/2.53/3.99 |
| sector 126d <= 0 | 53 | 75.5 | 2.10 | 4.9 | 1.0 | 1.85 | 25 / 2.37 | thin |
| sector 126d > 5% | 208 | 72.6 | 3.26 | 47.7 | 2.8 | 2.55 | 65 / 3.47 | 7.01/.87/2.33/4.39/2.18/3.77 |
| sector 12-1m > 0 | 256 | 73.4 | 2.97 | 50.5 | 3.7 | 2.47 | 90 / 3.04 | 3.69/.87/1.15/6.17/2.39/3.0 |
| sector 12-1m > 10% | 208 | 73.6 | 3.07 | 42.4 | 2.9 | 2.36 | 60 / 3.44 | 3.69/.87/1.13/5.95/1.92/3.91 |
| no-vol base (breadth+rank) | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| no-vol + sector 126d > 0 | 470 | 67.9 | 1.88 | 45.8 | 5.1 | 1.82 | 106 / 2.83 | no gain |

Verdict: NOT a promotion candidate. Winning-industry filters raise PF modestly (2.83 -> 3.2) and lower drawdown, but they remove 14-30% of trades and 8-18 return points, so they fail the return bar; weak-sector trades are still profitable (PF 2.1, 1.9 without the vol filter), so the literature effect does not turn into a loss to avoid here. Without the vol filter the filter does nothing for PF. Consistent with a small, noisy gain after 10 variants. Not added to challenger.py. Possible use only as a sizing tilt (not tested). Next: true PEAD with earnings dates, pairs/relative value, trend-following sleeve uncorrelated with champion.

## 2026-11-16 (run 21) - failed-breakdown / Turtle-Soup reversal sleeve on top of the LIVE setup (web idea)
Source: search hits only (Quantified Strategies new-low / reversal-day pages, https://quantifiedstrategies.substack.com/p/new-low-trading-strategy , https://www.pulse.bot/stock-trading/news/reversal-day-strategy-for-the-markets-1fbb2118-59a3-415b-8f16-28b75dbc8c47/); not fetched, claims unverified. Rules: long at close when today's low undercuts the prior N-day low (N=10 or 20) but the close is back above that prior low; optional IBS>=0.5; optional vol60>=1.75%; close>SMA200, SPY>200d, ATR/price<6%, breadth>=10%; exit prior-high/hold 7/stop 4 ATR; 10% x 12, 4/day; sleeve ranked AFTER live signals. Script: lab_fbd.py. 8 variants (multiple-comparison discount). Data through 2026-10-29, 2026 not used to select.

| Variant | Trades | Win % | PF | Ret % | MaxDD | L12 PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE (vol175) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| N=10 alone | 1174 | 63.9 | 1.03 | 2.9 | 18.4 | 1.39 | .91/.28/1.03/.94/1.0/1.46 |
| N=10 ibs>=.5 + vol175 alone | 501 | 69.3 | 1.24 | 15.7 | 7.9 | 1.63 | 3.31/.29/1.11/1.05/.90/1.99 |
| N=20 ibs>=.5 + vol175 alone | 299 | 71.2 | 1.31 | 11.3 | 6.1 | 1.72 | 5.32/.14/1.11/1.18/1.15/1.88 |
|   + live combined | 518 | 72.0 | 1.98 | 64.0 | 5.6 | 2.32 | 2.7/.14/1.62/2.75/1.7/2.36 |
| (other 5 variants: PF 0.97-1.16 alone, combined PF 1.21-1.68) | | | | | | | |

Verdict: NOT a promotion candidate. Standalone, the failed-breakdown signal has no real edge on daily bars (PF 0.97-1.31, best only after stacking vol and IBS filters, which is the same exposure the live setup already captures). Every combination dilutes the live setup (PF 2.83 -> <=1.98, Sharpe 2.28 -> <=1.72, worse in 2022-2025 each year). Not added to challenger.py. Next ideas: sector-relative pairs with live signals, multi-day (2-5 day) holding-period decay by vol tier, true PEAD with earnings dates.

## 2026-11-16 (run 23) - SPY-hedge overlay (market-neutralising each trade) on the LIVE setup (own idea, previously untested)
Source: none (web search for new daily-bar reversion ideas returned only gap / Turnaround Tuesday / IBS / 5-day-low pages that earlier runs already cover: https://algomatictrading.substack.com/p/strategy-9-the-5-day-mean-reversion , https://financialnoob.substack.com/p/buy-on-gap-strategy-and-its-performance , https://quantifiedstrategies.substack.com/p/turnaround-tuesday-strategy-backtest). Rules: live trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day); each trade's pnl_pct reduced by h x SPY return over the same entry-to-exit dates (a short-SPY hedge, zero hedge cost assumed, which flatters it). Script: lab_hedge.py. 7 variants (multiple-comparison discount; 2026 not used to select).

| Variant | Trades | Win % | PF | Ret % | MaxDD | Sharpe | L12 PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE unhedged | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| hedge 0.25 x SPY | 308 | 74.4 | 2.80 | 56.7 | 4.0 | 2.26 | 3.27 | 2.44/.99/1.64/4.47/2.34/3.46 |
| hedge 0.5 x SPY | 308 | 74.4 | 2.74 | 52.8 | 3.6 | 2.21 | 3.17 | 2.47/1.22/1.66/4.08/2.17/3.51 |
| hedge 1.0 x SPY | 308 | 74.4 | 2.54 | 45.3 | 3.3 | 2.06 | 2.95 | 2.45/3.32/1.63/3.21/1.83/3.59 |
| hedge 1.0 x beta60 x SPY | 308 | 74.4 | 2.03 | 32.7 | 3.2 | 1.61 | 2.49 | 1.95/1.20/1.57/2.11/1.43/3.13 |
| hedge 0.5 x beta60 x SPY | 308 | 74.4 | 2.53 | 46.0 | 3.3 | 2.05 | 2.96 | 2.29/.94/1.67/3.39/1.97/3.33 |
| hedge 1.0 only if SPY<SMA50 | 308 | 74.4 | 2.77 | 56.0 | 3.7 | 2.23 | 3.21 | 2.23/.48/1.91/3.99/2.24/3.66 |

Verdict: NOT a promotion candidate. The strategy's edge is not market beta: every hedge lowers PF, return, Sharpe and last-12-month PF while only trimming drawdown (4.3 -> 3.3% at best) and turning 2022 positive (full hedge 3.32, but at -15 return points and the 2024-25 PF dropping). Even with a free hedge Sharpe falls, so a costly real hedge would be worse. The 2022 benefit is the only argument, and the live SPY>200d gate plus breadth filter already handle most of it. Not added to challenger.py. Next: true PEAD with earnings dates (needs data), universe/survivorship cross-check, trend-following sleeve uncorrelated with champion.

## 2026-11-17 (run 24) - hold period per volatility tier on the LIVE setup (own idea; follow-up listed in run 21)
Source: web search for new daily-bar reversion ideas (consecutive-down-days, 5-day-low, rubber-band, residual reversal pages on pulse.bot, quantifiedstrategies, cxoadvisory, robeco) only returned topics already covered in runs 4, 14, 15 and 21, so this is an own-idea run. Rules: live trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, stop 4 ATR, exit prior high, 10% x 12, 4/day); each signal takes its max hold from its vol60 tier (cut 2.5%). Script: lab_holdtier.py. 9 variants (multiple-comparison discount; tier cut 2.5% chosen a priori, 2026 not used to select).

| Variant | Trades | Win % | PF | Ret % | MaxDD | Sharpe | L12 PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE hold 7 | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| hold 5 all | 311 | 70.7 | 2.39 | 50.0 | 5.5 | 1.86 | 2.63 | 2.71/.87/1.35/4.39/1.93/2.48 |
| hold 10 all | 306 | 75.8 | 2.91 | 62.0 | 5.0 | 2.27 | 3.86 | 2.75/.87/1.55/5.58/2.00/4.34 |
| vol<2.5: hold 10, else 7 | 307 | 75.6 | 3.05 | 63.9 | 4.4 | 2.41 | 3.59 | 2.75/.87/1.73/5.43/2.51/3.73 |
| vol<2.5: hold 15, else 7 | 307 | 75.6 | 3.03 | 63.6 | 4.4 | 2.40 | 3.51 | 2.75/.87/1.73/5.43/2.51/3.61 |
| vol<2.5: 7, else 5 | 310 | 72.6 | 2.41 | 51.2 | 5.3 | 1.91 | 2.63 | 2.32/.87/1.40/4.26/2.21/2.47 |
| vol<2.5: 10, else 5 | 309 | 73.8 | 2.59 | 54.6 | 5.2 | 2.09 | 2.77 | 2.63/.87/1.53/4.81/2.21/2.65 |
| vol<2.5: 5, else 10 | 309 | 72.5 | 2.63 | 56.5 | 5.7 | 1.99 | 3.63 | 2.83/.87/1.29/5.02/1.76/3.96 |
| vol<2.5: 7, else 10 | 308 | 74.4 | 2.68 | 58.2 | 5.3 | 2.12 | 3.60 | 2.41/.87/1.62/4.85/2.00/3.91 |

Verdict: marginal, WATCH only (weak PROMOTION CANDIDATE, not added to challenger.py because per-tier hold needs a new post-processor and the gain is small). "Low-vol tier (vol60 1.75-2.5%) holds 10 days, high-vol tier holds 7" is >= live in every year and on PF (3.05 vs 2.83), return, Sharpe and L12 (3.59 vs 3.37), with max DD flat (4.4 vs 4.3). But the gain is +0.2 PF on ~9 comparisons, tied to an exit-time parameter the live bot already tuned (run 21 found hold 10 slightly better too), and the same direction (longer hold helps low-vol stocks) shows in hold 10 all. Shorter holds hurt everywhere (hold 5 PF 2.39), so the signal is that live hold 7 is near-optimal and a longer hold for the calmer tier is a small, plausible refinement. Expected live benefit is within noise. Next: PEAD with earnings dates (needs data), trend-following sleeve uncorrelated with champion, survivorship cross-check.


## 2026-11-17 (run 33) - washout-cascade conditioners on the LIVE setup: consecutive lower lows, N-day closing low, signal-day IBS, 5d depth in ATR (web-seeded)
Source: https://algomatictrading.substack.com/p/strategy-9-the-5-day-mean-reversion (idea only: "5-day washout, a close after a cascade of lower lows"; rules are paywalled, no numbers trusted), https://algotr.substack.com/p/the-mean-reversion-portfolio-that (IBS/RSI2/%B combo, paywalled, no rules). Search surfaced no other testable rule. Script: lab_lowcascade.py. Base = live trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day). Each variant is a filter (or size tilt) on signal-day features. 13 variants tried (multiple-comparison discount; choose-early/confirm-late not needed because nothing passed).

| Variant | Trades | Win % | PF | Ret % | MaxDD | Sharpe | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE vol175 | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| lower-lows streak >=2 | 256 | 74.2 | 2.86 | 50.2 | 4.6 | 2.16 | 3.76 | 2.86/.87/1.28/4.66/2.48/4.09 |
| lower-lows streak >=3 | 194 | 74.2 | 3.02 | 38.0 | 3.0 | 2.36 | 3.52 | 3.62/1.89/1.14/6.38/2.85/3.40 |
| lower-lows streak <=1 | 78 | 71.8 | 1.86 | 7.0 | 2.4 | 1.16 | 2.31 | 1.34/-/1.18/3.33/2.48/1.58 |
| close = 10d closing low | 254 | 73.6 | 3.01 | 50.1 | 3.0 | 2.30 | 2.90 | 3.91/-/1.78/5.63/2.37/2.76 |
| close = 20d closing low | 97 | 69.1 | 2.07 | 11.4 | 1.9 | 1.30 | 2.21 | 2.4/-/1.24/3.69/1.4/2.18 |
| signal-day IBS <= 0.25 | 202 | 73.8 | 2.48 | 32.2 | 2.7 | 1.77 | 4.24 | 2.02/-/1.99/2.09/2.52/3.73 |
| signal-day IBS > 0.25 | 155 | 71.6 | 2.49 | 21.9 | 3.9 | 1.64 | 2.24 | 3.61/.75/.86/7.95/1.48/2.81 |
| 5d depth >= 3 ATR | 49 | 85.7 | 4.99 | 12.2 | 2.1 | 2.27 | 9.87 | thin (only 3 years have trades) |
| 5d depth < 3 ATR | 281 | 72.2 | 2.42 | 44.2 | 4.2 | 1.86 | 2.80 | 2.17/.75/1.63/4.28/1.63/2.85 |
| size LL>=3 x1.5 else x1 | 308 | 74.4 | 2.90 | 87.1 | 5.8 | 2.27 | 3.45 | 2.51/1.06/1.50/5.25/2.62/3.51 |
| size LL>=3 x1.25 else x0.75 | 308 | 74.4 | 2.91 | 66.4 | 4.7 | 2.26 | 3.47 | 2.53/1.11/1.48/5.40/2.65/3.54 |
| size LL>=3 x1.5 else x0.75 | 308 | 74.4 | 2.93 | 79.5 | 5.5 | 2.24 | 3.50 | 2.58/1.19/1.43/5.65/2.69/3.58 |

("close = 5d closing low" was identical to live: the live rules already force it.)
Verdict: NOT a candidate. Filtering by cascade depth raises PF a little (LL>=3 3.02, 10d low 3.01) but cuts total return by 17-37% because the trades removed were still profitable, and 2023 gets worse (1.14-1.28 vs 1.62). As a size tilt, Sharpe is flat or lower (2.24-2.27 vs 2.28): the extra return is just more exposure with higher drawdown. The "5d depth >= 3 ATR" bucket looks great (PF 5, L12 9.9) but has only 49 trades and 3 active years, so it is noise-sized. Lower-low streak is largely redundant with the already-tested down-close streak and the vol60 filter. Not added to challenger.py. Web claims (cascade washout edge) not confirmed on this universe.

Repo hygiene note: the lab_log.md on origin/main had lost runs 21-32 filed on a parallel branch (commit 59c69ed history); this run restored that full text and re-appended main's runs 21-24 sections. Run numbers 21-24 therefore appear twice with different topics.

## 2026-11-17 (run 34) - priority ranking of same-day signals by vol60 on the LIVE setup (own idea). Script: lab_volrank.py
Live (weakest-peer rank): n=308, PF 2.83, ret 60.6%, Sharpe 2.28. Rank vol60 high first: PF 2.74, ret 59.4%. Low first: PF 2.84, ret 60.5%. Per-day cap rarely binds on the filtered set, so ranking is irrelevant; no variant beats live on return. No edge, not added to challenger.py. (2 variants tried.)

## 2026-11-17 (run 35) - signal-weekday seasonality re-tested on the vol60>=1.75% LIVE setup (web-seeded: Turnaround Tuesday / day-of-week pages, https://quantifiedstrategies.substack.com/p/turnaround-tuesday-strategy-backtest , claims unverified). Script: lab_dow_live.py
Follow-up of run 18, which ran before the vol filter. Live setup (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day), trades filtered by signal weekday. 10 variants tried (multiple-comparison discount: with ~60-90 trades per day-slice, differences in PF are mostly noise).

| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| only Mon | 48 | 60.4 | 1.54 | 2.9 | 2.0 | 19 / 0.64 | -/1.38/1.74/1.15/1.14/0.50 |
| only Tue | 87 | 73.6 | 2.23 | 11.0 | 2.7 | 33 / 3.29 | 3.52/0/1.43/3.35/1.56/3.90 |
| only Wed | 93 | 78.5 | 4.40 | 19.3 | 0.9 | 28 / 3.32 | 2.03/-/31/18.8/4.18/2.46 |
| only Thu | 81 | 72.8 | 2.04 | 9.4 | 1.8 | 20 / 5.91 | 0.6/-/0.93/4.07/1.46/11.5 |
| only Fri | 73 | 76.7 | 3.52 | 14.8 | 1.8 | 22 / 24.1 | -/-/0.79/3.07/1.93/41 |
| skip Mon | 279 | 76.7 | 3.07 | 58.0 | 4.1 | 91 / 4.90 | 1.91/.26/1.40/4.93/2.88/5.21 |
| skip Tue | 259 | 75.3 | 3.02 | 50.9 | 2.8 | 79 / 3.43 | 2.45/1.89/1.81/5.46/2.54/3.20 |
| skip Wed | 242 | 71.9 | 2.42 | 37.7 | 4.1 | 79 / 3.15 | |
| skip Thu | 255 | 72.9 | 2.98 | 50.0 | 3.5 | 87 / 3.10 | |
| skip Fri | 256 | 73.4 | 2.50 | 42.1 | 4.1 | 83 / 2.69 | |

Verdict: NOT a promotion candidate. Monday-signal trades are the weakest slice (PF 1.54, 60% win, L12 PF 0.64, n=48), and skipping them lifts PF to 3.07 and L12 PF to 4.90, but total return falls (58.0 vs 60.6%), 2022 and 2023 get worse, and with 10 slices tried the Monday weakness is within what chance would produce. No "Turnaround Tuesday" edge on this setup (Tue PF 2.23 is below the average). Only watch item: Monday weakness persisting in 2026 live trades. Not added to challenger.py.

## 2026-11-17 (run 36) - walk-forward re-selection of the vol60 threshold (own idea: out-of-sample audit of the live vol60>=1.75% filter). Script: lab_wfvol.py
Source: none (own idea; no web run needed, runs 33 and 35 were web-seeded). Rules: base = live trade list without the vol filter (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, hold 7, stop 4 ATR, 10% x 12, 4/day). For each year Y from 2022, the vol60 threshold from {0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0} is chosen using ONLY trades before Y (objective PF, or return), then applied to year Y; the yearly slices are chained. Year 2021 unfiltered (no history). 7 fixed + 2 walk-forward variants (multiple-comparison discount).

| Variant | Trades | Win % | PF | Ret % | MaxDD | Sharpe | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| fixed thr 0 (no filter) | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| fixed 1.5 | 382 | 71.7 | 2.33 | 59.8 | 4.9 | 2.05 | 117 / 3.44 | 1.74/.19/1.66/3.15/2.10/3.52 |
| fixed 1.75 (LIVE) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| fixed 2.0 | 235 | 75.7 | 3.39 | 56.8 | 4.5 | 2.45 | 76 / 4.13 | 7.68/1.38/1.42/4.62/2.60/4.80 |
| fixed 2.5 | 139 | 74.8 | 3.30 | 35.8 | 2.5 | 2.07 | 43 / 4.08 | 3.99/-/1.91/4.37/2.02/5.42 |
| walk-forward, objective PF | 284 | 72.2 | 2.61 | 49.8 | 4.5 | 2.06 | 76 / 4.13 | 1.89/1.38/1.42/4.37/2.60/4.80 (chose 2.0,2.0,2.5,2.0,2.0) |
| walk-forward, objective return | 332 | 72.6 | 2.56 | 57.0 | 4.5 | 2.31 | 100 / 3.37 | 1.89/1.38/1.42/4.62/2.51/3.41 (chose 2.0,2.0,2.0,1.75,1.75) |

Verdict: the vol filter survives an honest out-of-sample selection. Choosing the threshold only from past data picks 1.75-2.5 in every year (never 0 or 1.25), and the chained out-of-sample result (PF 2.56-2.61, Sharpe 2.06-2.31, max DD 4.5%) is far above the unfiltered base (PF 1.88, DD 5.9%); the walk-forward by return reproduces live-like numbers (ret 57.0 vs 60.6%). Walk-forward never rescues 2023 (1.42) and 2022 only appears positive because the 2.0 threshold keeps few trades. The 2.0 threshold keeps winning PF and Sharpe each year but gives up return (56.8 vs 60.6%) from fewer trades, so no case to move off 1.75. No change; not added to challenger.py (not a new strategy). Confidence in the filter rises; it is not a lucky full-sample pick. Next: trend-following sleeve uncorrelated with champion, survivorship cross-check, true PEAD if earnings dates become available.

## 2026-11-17 (run 37) - risk-appetite leadership (IWM small-cap, QQQ growth vs SPY, 5d/20d) as conditioner of the LIVE setup (own idea; cross-asset filter from the seed list, follow-up of the XLP/XLU test). Script: lab_riskapp.py
Source: none (own idea). Live setup filtered by whether IWM or QQQ out/under-performed SPY over the last 5 or 20 days at signal time. 8 variants tried (multiple-comparison discount; slices are ~100-230 trades).

| Variant | Trades | Win % | PF | Ret % | MaxDD | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 2.32 | 100 / 3.39 | 2.41/.87/1.72/4.7/2.51/3.44 |
| IWM leads SPY 5d | 86 | 75.6 | 3.53 | 19.0 | 2.8 | 1.64 | 34 / 5.18 | .43/0/2.07/26/7.6/5.1 |
| IWM lags SPY 5d | 229 | 73.8 | 2.54 | 35.7 | 4.7 | 2.07 | 69 / 2.93 | 7.7/-/1.36/2.88/2.15/2.87 |
| IWM leads SPY 20d | 108 | 79.6 | 3.46 | 21.6 | 2.4 | 1.85 | 37 / 13.8 | .76/-/1.31/4.1/17/10.3 |
| IWM lags SPY 20d | 205 | 69.8 | 2.29 | 29.6 | 4.2 | 1.93 | 63 / 2.18 | 4.96/.87/1.43/3.6/1.26/2.5 |
| QQQ leads SPY 5d | 144 | 67.4 | 1.74 | 11.1 | 2.4 | 1.22 | 45 / 2.03 | 1.54/-/.97/2.15/2.04/1.88 |
| QQQ lags SPY 5d | 177 | 78.5 | 3.40 | 42.7 | 4.9 | 2.17 | 57 / 4.62 | 8.25/.87/1.53/12.2/1.89/5.9 |
| QQQ leads SPY 20d | 184 | 70.7 | 2.23 | 22.5 | 2.4 | 1.64 | 46 / 2.07 | 2.04/-/1.82/2.83/2.51/1.84 |
| QQQ lags SPY 20d | 136 | 80.9 | 4.47 | 37.3 | 2.3 | 2.62 | 58 / 4.89 | 4.7/.87/2.09/26.9/2.66/6.5 |

Verdict: NOT a candidate as a filter. "QQQ lags SPY" slices have much higher PF (3.4-4.5) and win rate (79-81%), but each drops 30-40% of total return since half the trades are removed, and 2022 is unchanged (.87). IWM slices are inconsistent (IWM leads: 2021 PF 0.43-0.76 then huge later, a regime artifact; IWM lags: PF 7.7 in 2021 then 1.3-2.9). Direction of effect differs between IWM and QQQ, a sign of noise. Only watch item: "QQQ lags SPY 20d" as a possible size tilt (up-size when growth lags) - worth one run if sizing tilts are revisited. Not added to challenger.py.

## 2026-11-17 (run 21) - FOMC-meeting cycle (pre-FOMC drift) on the live vol60>=1.75% setup (web idea)
Source: Lucca-Moench pre-FOMC announcement drift, https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr512.pdf ; Quantpedia https://quantpedia.com/strategies/federal-open-market-committee-meeting-effect-in-stocks (search-level only, not fetched; index-level, other era, unverified for single-stock reversion). FOMC decision dates typed from memory of the Fed calendar (not verified; a wrong date would only add noise). Rules: live setup (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day); tag signals by trading-day offset to the decision day. Script: lab_fomc.py. 7 groupings (multiple-comparison discount; data through 2026-10-29, 2026 not used to select).

| Group | Trades | Win % | PF | Ret % | MaxDD | L12 n / PF |
|---|---|---|---|---|---|---|
| LIVE vol60>=1.75 (ref) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 |
| entry day -1 / 0 / +1 | 10 / 9 / 12 | 60 / 67 / 67 | 1.17 / 2.74 / 1.11 | ~0-1 | | too few |
| window -2..+1 | 34 | 64.7 | 1.84 | 2.9 | 1.4 | 9 / 1.0 |
| hold spans FOMC (-6..-1) | 60 | 75.0 | 3.28 | 13.6 | 2.4 | 21 / 5.32 |
| excluding window -2..+1 | 280 | 75.4 | 3.05 | 58.7 | 3.3 | 92 / 3.78 |
| post-FOMC +1..+5 | 36 | 77.8 | 3.93 | 5.0 | 0.9 | 14 / 11.96 |

Verdict: NOT a promotion candidate. The only visible pattern (signals right around the announcement are weaker, PF 1.84 on 34 trades) is within chance after 7 comparisons; excluding them lifts PF 2.83 -> 3.05 but lowers return 60.6 -> 58.7%, failing the return bar. No bucket has enough trades per year to judge. Not added to challenger.py. Next: true PEAD with earnings dates (earnings.py), sector-ETF-relative drop, per-stock reversion-hit-rate memory re-test on the vol-filtered set.

Repo hygiene (2026-11-17): the 28 entries below ("runs 6-33" of the 11-05..11-09 lineage) had been clobbered out of this file by a concurrent run; restored verbatim from 4679e88. Their run numbers overlap the numbering above; use the dates. Always `git pull --rebase` BEFORE editing this file.

## RESTORED ENTRIES (from 4679e88)

## 2026-11-05 (run 6) - volume-conditioned short-term reversal filter on champion entries (web idea)
Source: https://ideas.repec.org/a/bla/jfinan/v61y2006i5p2365-2394.html (Avramov, Chordia, Goyal 2006, liquidity and autocorrelations), https://users.nber.org/~confer/2004/mmsu04/goyal.pdf (search hits only; I did not fetch the papers, so the exact claims are unverified). Literature hypothesis: low-volume declines reverse more than high-volume ones. Daily-bar translation on the cached universe.
Rules: take the champion's own trades (A+E+F, SPY>200d, hold 7, stop 4 ATR) and keep only those whose signal-day volume / 20d avg volume (or 3-day avg volume ratio) falls in a band; re-run the same simulator (10% x 12, 4/day). Script: lab_vol.py. 7 variants (multiple-comparison discount). Filtered lists are fewer trades, so total return falls mechanically.

| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| CHAMPION | 749 | 66.0 | 1.40 | 36.8 | 6.2 | 171 / 1.50 | 1.82/.14/1.39/1.57/1.24/1.45 |
| vol ratio < 0.8 | 250 | 65.6 | 1.20 | 5.7 | 3.9 | 59 / 1.51 | 1.43/1.00/.78/1.30/1.14/1.42 |
| vol ratio < 1.0 | 399 | 67.7 | 1.28 | 12.2 | 4.7 | 106 / 1.61 | 1.14/.16/1.13/1.54/.92/1.71 |
| vol ratio >= 1.0 | 477 | 64.4 | 1.50 | 29.2 | 4.8 | 95 / 1.70 | 1.73/.13/1.24/1.96/1.54/1.50 |
| vol ratio >= 1.5 | 201 | 63.2 | 1.30 | 7.8 | 3.5 | 38 / 2.12 | 1.69/.01/1.05/1.25/1.32/1.97 |
| vol ratio >= 2.0 | 62 | 61.3 | 1.51 | 4.8 | 2.0 | 5 / 3.82 | 0.60/0/1.53/1.59/2.97/2.77 |
| 3d avg vol < 1.0x | 449 | 64.6 | 1.26 | 14.0 | 5.7 | 113 / 1.28 | .88/.16/1.30/1.99/1.03/1.24 |
| 3d avg vol >= 1.3x | 151 | 67.5 | 1.78 | 11.6 | 2.1 | 21 / 3.27 | 3.16/.06/1.32/1.91/1.71/2.52 |

Verdict: NOT a promotion candidate; the published low-volume effect does NOT show up (low-volume entries PF 1.20-1.28, worse than champion). Heavier volume is mildly better (>=1.0x: PF 1.50, Sharpe 1.28, lower drawdown) but with 36% fewer trades, lower return (29.2 vs 36.8%), and 2023 PF 1.24 < champion 1.39, so it fails the beat-on-return and year tests. Notable: heavy-volume days (selling capitulation) pair with run 5's gap-recover finding; a volume-ranked tie-break was effectively covered in run 3 (dollar volume = noise). Not added to challenger.py. Follow-ups: sector-relative reversion, gap sleeve with own slots, pairs.

## 2026-11-05 (run 7) - sector-relative reversion: filter/rank champion entries by sector-peer weakness (own idea)
Source: none (own idea; follow-up listed in runs 3-6; related to fear-filter finding that weakness is where the edge is richest). Rules: take the champion's trades (A+E+F, SPY>200d, hold 7, stop 4 ATR). For each signal compute the mean 3-day (and 20-day) return of the other cached stocks in the same sector (market.SECTOR_OF, self excluded, >=2 peers) and the share of peers above SMA50, then filter or re-rank. Same simulator (10% x 12, 4/day). Scripts: lab_sector.py, lab_sector2.py. 16 variants tried (8 + 8 threshold/rank neighbours; discount applies). Year choice: 2021-23 were the early years, 2024-26 confirmation; 2026 never used for picking thresholds (the 0% threshold is the least tuned of the gradient).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| CHAMPION | 749 | 66.0 | 1.40 | 36.8 | 6.2 | 1.05 | 171 / 1.50 | 1.82/.14/1.39/1.57/1.24/1.45 |
| stock-specific drop (3d idio < -3% vs peers) | 281 | 69.0 | 1.66 | 24.7 | 4.1 | 1.40 | 79 / 1.58 | 3.98/0/1.46/1.51/1.50/1.54 |
| sector-wide drop (idio >= -3%) | 557 | 65.4 | 1.34 | 19.8 | 5.8 | 0.86 | 114 / 1.63 | 1.31/.17/1.07/2.02/1.28/1.44 |
| peers 20d > 0 (strong sector) | 464 | 66.8 | 1.55 | 30.8 | 4.2 | 1.26 | 101 / 1.66 | 1.81/.08/1.93/1.65/1.32/1.55 |
| peers 20d <= 0 (weak sector) | 347 | 66.0 | 1.32 | 12.2 | 5.8 | 0.64 | 80 / 1.40 | 1.58/.20/.79/2.14/1.55/1.18 |
| weakest in strong sector (idio<-3 & m20>0) | 207 | 68.1 | 1.52 | 14.3 | 4.1 | 1.03 | 51 / 1.23 | 3.05/0/3.05/1.35/.99/1.37 |
| peers >=50% above SMA50 | 520 | 66.2 | 1.48 | 30.0 | 6.6 | 1.10 | 109 / 1.49 | 1.93/.17/1.58/1.74/1.34/1.35 |
| **peers 3d < 0%** | 623 | 67.1 | 1.63 | 46.4 | 5.3 | 1.37 | 144 / 1.76 | 2.05/.19/1.32/2.02/1.64/1.67 |
| peers 3d < -0.5% | 562 | 66.5 | 1.65 | 43.2 | 5.9 | 1.37 | 132 / 1.80 | 2.03/.17/1.16/2.29/1.65/1.70 |
| peers 3d < -1% | 489 | 67.3 | 1.80 | 44.5 | 5.9 | 1.56 | 123 / 1.90 | 2.71/.20/.92/2.82/1.75/1.74 |
| peers 3d < -1.5% | 405 | 67.4 | 1.77 | 37.3 | 5.8 | 1.40 | 104 / 1.78 | 2.15/.19/1.02/2.87/1.73/1.67 |
| peers 3d < -2% | 322 | 68.3 | 1.71 | 27.2 | 4.8 | 1.33 | 91 / 1.71 | 1.95/.09/1.19/2.67/2.18/1.52 |
| peers 3d < -3% | 192 | 74.0 | 2.59 | 29.3 | 2.6 | 1.87 | 49 / 2.86 | 10.2/.05/1.50/3.64/2.05/2.71 |
| **rank all signals by weakest peers first (no filter)** | 749 | 66.8 | 1.49 | 46.7 | 6.5 | 1.23 | 172 / 1.58 | 1.86/.14/1.42/1.76/1.39/1.49 |
| rank by weak peers within rule tier | 749 | 66.6 | 1.43 | 40.6 | 6.5 | 1.12 | 171 / 1.51 | 1.97/.14/1.43/1.53/1.35/1.46 |

Verdict: PROMOTION CANDIDATE (two forms, both added to challenger.py as "lab:" variants; weekly job now tracks them). The signal is "the stock's own sector fell over the last 3 days": PF rises monotonically with the threshold (1.63 at <0%, 1.65, 1.80, 1.77, 1.71, 2.59 at <-3%), a smooth gradient rather than one lucky cut, with L12 PF 1.71-2.86 and lower drawdown. Strict form "peers 3d < 0%": PF 1.63 vs 1.40, return 46.4% vs 36.8%, L12 PF 1.76 vs 1.50, Sharpe 1.37 vs 1.05, maxDD 5.3% vs 6.2%; beats the champion in 2021, 2024, 2025, 2026 and misses only 2023 (1.32 vs 1.39); 2022 stays bad (0.19), so the SPY>200d gate must stay. Tighter thresholds fail 2023 harder (0.92-1.19), so do not tighten. Soft form "rank by weakest peers first" keeps all trades and beats the champion in every year (PF 1.49, ret 46.7%, L12 1.58) with drawdown flat (6.5%), the safer change. Idiosyncratic vs sector-wide drop does not matter; what matters is that the sector is currently falling (this is the same effect as the SPY-3d-dip finding from the fear-filter round, localized to the sector, and it improved return, unlike the SPY version). Caveats: ~16 variants (but the gradient is monotone, which a pure data-mining artifact usually is not); the universe is today's ~126 survivors, with 4-17 stocks per sector so peer averages are noisy; costs are only 0.05% slippage; no independent out-of-sample beyond 2024-26. Suggested review step for the daily improvement task: consider the soft rank form first (a tie-break/priority change when more than 4 signals compete), then the strict <0% filter; the live bot needs a sector-peer 3d-return computation from its own bars. Live rules were NOT changed.
Follow-ups: apply the same peer-weakness feature to the gap-recover sleeve (run 5, which failed 2023); test the weak-sector effect using the sector ETFs (XL*) instead of peers to check it is not a universe artifact.

## 2026-11-06 (run 8) - sector dip inside a strong sector; sector filter on the gap-recover sleeve (follow-ups of runs 5 and 7; literature on industry-adjusted reversal searched only: https://www.cxoadvisory.com/momentum-investing/short-term-reversal-by-industry , not fetched, unverified)
Rules: champion trades (A+E+F, SPY>200d, hold 7, stop 4 ATR) filtered by sector-peer features from lab_sector.feats; gap sleeve = lab_gap "gap<-2% & close>open". Same simulator (10% x 12, 4/day). Script: lab_sector3.py. 7 variants here, ~23 sector-feature variants cumulative across runs 7-8 (multiple-comparison discount applies; 2026 not used to pick; the new filter is the intersection of two run-7 features that each already worked).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| CHAMPION | 749 | 66.0 | 1.40 | 36.8 | 6.2 | 1.05 | 171 / 1.50 | 1.82/.14/1.39/1.57/1.24/1.45 |
| peers 3d<0 (run 7 ref) | 623 | 67.1 | 1.63 | 46.4 | 5.3 | 1.37 | 144 / 1.76 | 2.05/.19/1.32/2.02/1.64/1.67 |
| **peers 3d<0 & peers 20d>0** | 359 | 68.5 | 1.94 | 36.7 | 3.5 | 1.58 | 81 / 2.18 | 2.23/.16/1.84/2.27/1.87/1.93 |
| peers 3d<0 & >=50% peers>SMA50 | 408 | 67.9 | 1.76 | 33.5 | 5.2 | 1.39 | 87 / 1.73 | 2.79/.24/1.48/2.07/1.85/1.52 |
| gap<-2% recover alone | 790 | 69.0 | 1.41 | 52.7 | 11.5 | 0.78 | 213 / 1.67 | 2.60/.31/.89/1.74/1.48/1.64 |
| gap<-2% recover & peers 3d<0 | 435 | 72.9 | 1.49 | 31.5 | 9.0 | 0.89 | 125 / 1.49 | 4.68/.23/.82/1.93/2.54/1.40 |
| champ strict + gap strict combined | 914 | 68.9 | 1.54 | 70.7 | 10.3 | 1.23 | 228 / 1.58 | 2.66/.17/.98/2.22/1.87/1.49 |
| champ + gap, rank weakest peers, no filter | 1324 | 66.4 | 1.41 | 91.0 | 10.1 | 1.08 | 324 / 1.59 | 2.21/.27/1.01/1.67/1.41/1.55 |

Verdict: "peers 3d<0 & peers 20d>0" (a short dip inside an intact sector uptrend) is the cleanest champion refinement so far: PF 1.94 vs 1.40, Sharpe 1.58, maxDD 3.5% vs 6.2%, L12 PF 2.18, and it beats the champion in every year including 2023 (1.84 vs 1.39); 2022 still fails (0.16), so the SPY>200d gate stays. Caveat: total return is flat (36.7% vs 36.8%) because only 359 trades fill the slots, so it is a quality-over-quantity filter (capital sits idle ~half the time), and it was found by intersecting features after seeing run 7. WATCH-LIST (not a full PROMOTION CANDIDATE since return does not beat the champion); added to challenger.py as a "lab:" variant so the weekly job tracks it. Idle capital could be used by a second sleeve, but the gap sleeve does not fill that role: the gap-recover sleeve fails 2023 (0.82-0.89) even with the peer filter, with drawdown 9-11%; the sector filter does not rescue it. Combined champion+gap runs return 70-91% but at ~10% drawdown and 2023 PF ~1.0, i.e. leverage-like, not an edge. Live rules NOT changed.
Follow-up: the sector-ETF cross-check (to rule out a today's-survivors universe artifact in peer averages); use the strict form as a sizing tier (larger positions when peers 3d<0 & 20d>0) rather than a filter, so idle capital is used.

## 2026-11-06 (run 9) - sector-ETF cross-check of the peer-weakness filter (own idea; follow-up of runs 7-8, rules out a survivor-universe artifact)
Source: none. Rules: champion trades (A+E+F, SPY>200d, hold 7, stop 4 ATR) filtered by the 3d / 20d return of the stock's sector ETF (market.SECTOR_OF; XLK/XLF/XLE/XLV/XLY/XLP/XLI/XLB/XLU/XLC/XLRE/SMH/XBI/ITA bars from the cache) instead of the average of cached peer stocks. Same simulator (10% x 12, 4/day). Script: lab_sector4.py. 7 variants (cumulative ~30 sector-feature variants across runs 7-9; discount applies; no thresholds tuned this run, the 0% cuts are the ones from runs 7-8).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| CHAMPION | 749 | 66.0 | 1.40 | 36.8 | 6.2 | 1.05 | 171 / 1.50 | 1.82/.14/1.39/1.57/1.24/1.45 |
| ETF 3d<0 | 634 | 66.6 | 1.46 | 36.2 | 6.1 | 1.11 | 150 / 1.55 | 1.63/.16/1.43/1.90/1.24/1.50 |
| ETF 3d<0 & ETF 20d>0 | 382 | 69.4 | 1.64 | 27.0 | 3.4 | 1.18 | 83 / 1.72 | 1.61/.08/2.08/2.00/1.44/1.60 |
| peers 3d<0 & 20d>0 (run 8 ref) | 359 | 68.5 | 1.94 | 36.7 | 3.5 | 1.58 | 81 / 2.18 | 2.23/.16/1.84/2.27/1.87/1.93 |
| ETF AND peers (both) | 286 | 69.2 | 1.82 | 24.5 | 3.3 | 1.32 | 70 / 1.94 | 1.41/.16/2.56/1.74/3.14/1.62 |
| ETF 3d<0 but peers 3d>=0 (disagree) | 70 | 65.7 | 0.87 | -1.3 | 3.5 | -0.24 | 19 / 1.11 | thin |
| ETF 3d>=0 (sector up) | 153 | 62.7 | 1.17 | 2.9 | 2.7 | 0.33 | 28 / 1.17 | 2.16/0/.98/1.08/1.31/1.07 |
| ETF 3d>=0 & 20d>0 (control) | 120 | 63.3 | 1.21 | 3.0 | 2.3 | 0.41 | 22 / 1.15 | thin |

Verdict: the sector-dip effect is REAL, not a peer-average artifact: with independent ETF data, entries when the sector is down 3d inside a 20d uptrend have PF 1.64 vs 1.40 (every year but 2021/2022 better than champion, 2023 2.08, L12 1.72, maxDD 3.4%), and the control (sector flat/up) is clearly worse (PF 1.17-1.21, near-zero return). It is weaker than the peer version (PF 1.94) and, like it, return does not beat the champion (27% vs 36.8%, fewer trades), so the ETF form is NOT added to challenger.py; the run-8 watch-list variant stays as is. Entries where the stock's sector is rising are the weak ones: the edge is concentrated in sector pullbacks. Useful for the daily-improvement task: if the sector rule is ever adopted, the live bot can use the sector ETF 3d return (cheaper than peer averages) as a fallback, but the peer form tested better. Live rules NOT changed.
Follow-up: a sector-pullback rank or size tier (priority for sector-dip signals rather than a hard filter) is already covered by run 7's rank form; remaining untested seed ideas: sector momentum rotation (long top ETFs), pairs/relative value, post-earnings drift (needs earnings dates).

## 2026-11-06 (run 10) - monthly sector-momentum rotation sleeve (web idea: Faber 'relative strength' sector rotation)
Source: https://quantpedia.com/strategies/sector-momentum-rotational-system (fetched; claims 13.9% a year, Sharpe 0.54, 1928-2009, costs excluded; treated as an unverified hypothesis). Rules (daily bars, scripts lab_rotation.py, lab_rotation2.py): on the first trading day of each month rank the 14 cached sector ETFs by 12-month return skipping the last month (12-1), buy the top 3 at that close, exit the close 21 trading days later (no stop), 0.05% slippage per side, 10% per position. Sleeve is simulated alone (max 12 pos) and combined with the champion trades (18 slots, 6 new/day, 10% each). 12 variants tried in total (6 + 6 robustness; discount applies; the base 12-1m top-3 rule is the published one and was not tuned).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| CHAMPION | 749 | 66.0 | 1.40 | 36.8 | 6.2 | 1.05 | 171 / 1.50 | 1.82/.14/1.39/1.57/1.24/1.45 |
| **ETF top3 12-1m, no gate (sleeve alone)** | 140 | 57.1 | 1.87 | 26.2 | 4.8 | 1.23 | 25 / 1.73 | 2.62/1.01/1.49/4.20/2.54/1.91 |
| **champion + that sleeve (18 slots)** | 910 | 64.7 | 1.57 | 83.1 | 7.9 | 1.35 | 198 / 1.58 | 1.97/.71/1.40/2.02/1.64/1.51 |
| ETF top3 12-1m, SPY>200d | 106 | 56.6 | 1.68 | 15.4 | 5.9 | 1.09 | 22 / 1.31 | 2.62/.47/.92/4.20/2.29/1.44 |
| ETF top3 6m, SPY>200d | 124 | 54.0 | 1.58 | 14.7 | 5.1 | 0.80 | 24 / 1.53 | 1.16/.19/.82/2.89/3.83/1.86 |
| ETF top3 3m, SPY>200d | 124 | 51.6 | 1.54 | 14.9 | 8.0 | 0.74 | 23 / 1.80 | .98/.18/.49/2.52/6.47/1.77 |
| stocks top10 12-1m, SPY>200d | 351 | 52.1 | 1.61 | 144.7 | 32.6 | 0.89 | 76 / 1.80 | 1.57/.17/1.09/3.77/1.45/2.08 |
| stocks top10 6m, SPY>200d | 385 | 52.5 | 1.51 | 114.2 | 23.6 | 0.80 | 74 / 1.95 | 1.32/.13/.91/2.34/1.79/2.24 |
| robustness: ex SMH | 138 | 52.9 | 1.36 | 10.5 | 5.3 | 0.62 | 25 / 0.82 | 1.49/1.21/1.03/2.06/2.17/.94 |
| robustness: 11 broad SPDR only | 139 | 59.0 | 1.96 | 25.6 | 4.8 | 1.31 | 25 / 2.68 | 1.49/1.17/1.62/3.09/2.51/3.53 |
| robustness: top5 | 235 | 59.1 | 1.99 | 50.5 | 6.4 | 1.33 | 41 / 1.71 | 1.81/1.13/1.73/3.44/3.90/1.91 |
| robustness: top3 hold 10d | 186 | 55.4 | 1.58 | 17.2 | 6.9 | 0.81 | 36 / 1.46 | 14.0/.56/1.59/3.60/1.38/1.78 |
| base split 2021-23 | 66 | 50.0 | 1.35 | 5.6 | 4.8 | 0.65 | - | 2.62/1.01/1.49 |
| base split 2024-26 | 77 | 64.9 | 2.80 | 22.3 | 2.8 | 1.89 | 25 / 1.73 | 5.14/2.54/1.91 |

Monthly-return correlation with the champion: 0.27 (base), 0.13-0.28 for the other ETF forms, 0.14-0.17 for stocks. Stock-level top-10 momentum is not comparable: it is ~100% invested, 24-33% drawdown, 2023 PF about 1.0, so it is leverage, not edge; rejected.
Verdict: usefully COMPLEMENTS the champion, but with caveats, so treat as WATCH-LIST / PROMOTION CANDIDATE for the combined portfolio only (challenger.py flags it by its automatic rule). Pros: low correlation, positive in every year including 2022 (PF 1.01 alone; combined 2022 PF 0.71 vs 0.14 for the champion alone), combined return 83% vs 37%, Sharpe 1.35 vs 1.05, L12 PF 1.58 vs 1.50, combined beats the champion in every non-2022 year; the 12-1m rule works without a gate (the SPY>200d gate hurt: PF 1.68, return 15%). Cons: (1) the edge is mostly 2024-26 (PF 2.80) versus a weak 2021-23 (PF 1.35, return 5.6%), so it fails the early-years-then-confirm pattern in strength even though it was positive early; (2) it leans on SMH (39 of 140 trades) and is fragile to the ETF list: dropping SMH only gives PF 1.36 and L12 0.82, while dropping SMH, XBI and ITA gives PF 1.96, i.e. the sample is noisy (about 47 monthly rebalances, 14 ETFs); (3) combined drawdown rises 6.2 to 7.9% because the combined portfolio uses 18 slots (more capital deployed), so part of the extra return is exposure; (4) 2026 never used for choices. Not for live yet: needs a live-path decision on monthly rebalance orders and ETFs in the universe, which belongs to the daily improvement task. Live rules NOT changed. Added challenger.py variant "lab: champion + sector-ETF rotation sleeve" and tests/test_lab_rotation.py.
Follow-ups: sleeve sizing at fixed 5% per ETF to compare risk-matched; longer ETF history if the bars cache is extended (only 2021+ trades since 12-month lookback); pairs/relative value and post-earnings drift remain untested.

## 2026-11-06 (run 11) - bear-regime sleeves: short-the-rip and strict long reversion when SPY < 200d (own idea; shorts were on the "be skeptical" list)
Source: none. Script lab_bear.py. Idea: the champion is switched off when SPY < 200d, so test what can fill those days. Rules: same entry triggers as sweep.py (rsi2 / ibs), 3-day cooldown, ATR/price < 6%, enter at close (+0.05% slip), exit when close > prior high (or MA5), hold 5-10, stop 3-6 ATR; only on days SPY < 200d. Same portfolio simulator (10% x 12, 4/day). Round 1: 6 variants (4 short, 2 long); round 2: 8 neighbour/robustness variants of the winner. 14 variants in total (discount applies).

| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF per year |
|---|---|---|---|---|---|---|---|
| CHAMPION | 749 | 66.0 | 1.40 | 36.8 | 6.2 | 171 / 1.50 | 1.82/.14/1.39/1.57/1.24/1.45 (2021-26) |
| short rsi2>95, s50<s200, SPY<200d | 152 | 55.9 | 0.86 | -3.5 | 8.3 | 4 / 0.13 | 2022 1.33, 2023 .22, 2025 .49, 2026 .13 |
| short rsi2>90, below 200d, SPY<200d | 431 | 57.3 | 0.74 | -20.6 | 31.2 | 17 / 0.46 | .96/.22/.64/.46 |
| short ibs>.9, below 200d | 538 | 50.7 | 0.73 | -25.4 | 30.2 | 28 / 0.24 | .84/.15/1.15/.24 |
| short rsi2>95 in bear regime, no trend | 310 | 50.0 | 0.71 | -15.7 | 22.3 | 32 / 0.45 | .85/.27/1.01/.45 |
| long rsi2<5, stock>200d, SPY<200d (BASE) | 250 | 68.8 | 1.67 | 19.3 | 6.8 | 19 / 4.96 | 2022 1.46, 2023 2.18, 2025 1.12, 2026 4.96 |
| **BASE + champion combined (same 12 slots)** | 994 | 66.7 | 1.47 | 63.3 | 7.5 | 188 / 1.63 | 1.82/1.21/1.60/1.57/1.21/1.61 |
| long rsi2<5, stock>50>200, SPY<200d | 98 | 63.3 | 0.92 | -1.2 | 6.9 | 5 / 0.56 | 2022 .73, 2023 4.39 |
| robustness: rsi2<10 | 393 | 69.0 | 1.51 | 23.6 | 7.5 | 30 / 3.85 | 1.43/1.65/1.14/3.85 |
| robustness: hold 5 / hold 10 | 257 / 247 | 66.9 / 69.2 | 1.66 / 1.78 | 19.4 / 21.1 | 5.4 / 5.7 | 19 / 4.8-5.0 | all years > 1.1 except 2025 1.10-1.12 |
| robustness: stop 3 / stop 6 | 255 / 249 | 68.6 / 69.1 | 1.61 / 1.60 | 18.5 / 18.0 | 6.4 / 7.2 | 19 / 6.1, 4.8 | 2025 0.96 / 0.90 |
| robustness: exit MA5 | 244 | 68.9 | 1.54 | 15.7 | 4.5 | 20 / 3.86 | 1.33/2.14/1.15/3.86 |
| robustness: ibs<.1 | 463 | 67.6 | 1.41 | 24.5 | 11.6 | 26 / 3.71 | 1.50/1.81/.73/3.71 |
| split <=2023 / >=2024 | 207 / 43 | 68.6 / 69.8 | 1.60 / 1.94 | 14.0 / 4.7 | 6.8 / 2.8 | - | confirms in later years (thin n=43) |

Verdict:
1) SHORTS REJECTED again: every short form has PF 0.71-0.86 and the larger ones draw down 22-31%. Rips in this universe keep going; the only year above 1 is 2022. Shorts stay unproven.
2) Long reversion in the bear regime, but ONLY in stocks that are still above their own 200d, is a PROMOTION CANDIDATE (as a complement). It fills the champion's idle days: sleeve alone PF 1.67, win 69%, maxDD 6.8%; combined PF 1.47, return 63% vs 37%, Sharpe 1.46 vs 1.05, L12 PF 1.63 vs 1.50, and the champion's worst year 2022 goes from PF 0.14 to 1.21 (the sleeve is positive in 2022, 2023 and 2026, 1.12 in 2025). It holds for all 8 neighbour variants (PF 1.41-1.78), so it is not a single lucky parameter. The challenger.py automatic rule shows "better in 2/5 years" only because the sleeve is idle (tie) in 2021 and 2024, when SPY never fell below its 200d; it never loses a year except 2025 (1.21 vs 1.24). Requiring stock > s50 > s200 kills the effect (PF 0.92), so "above 200d only" is the active ingredient, not a stricter trend.
Caveats (important): (a) only about 5 bear-regime episodes (2022 dominates: 207 of 250 trades in 2022-23), so n is large but independent episodes are few; (b) the 126-stock universe is today's survivors, which flatters "still above its 200d during a bear market" (2022 winners such as LLY, AMGN, COP, CVX, GILD are the top symbols); (c) 2026 (PF 4.96, n=19) was NOT used for selection but looks too good to extrapolate; (d) capital is only deployed in bear regimes, so return comes with the same 12-slot cap, no extra exposure. Live rules NOT changed. Added challenger.py variant "lab: champion + bear-regime long sleeve" and tests/test_lab_bear.py. For the daily-improvement task: the cheapest live change would be to allow the existing rules A/E/F when SPY < 200d only for stocks above their 200d (check also with a delisted-stock universe if one ever exists).
Follow-ups: test the sleeve with a size cap (5% per position in bear regime); a pairs/relative-value study and post-earnings drift remain untested.

## 2026-11-06 (run 12) - market-breadth washout filter on champion entries (web-seeded: breadth-capitulation literature, e.g. https://sentimentrader.com/blog/do-new-lows-suggest-capitulation ; search snippets only, not fetched, unverified)
Script lab_breadth.py. Rule: on the signal day (known at the close, where the bot enters), breadth = share of the 126-stock universe with RSI2 < 10 (or closing at a 5-day low). Keep a champion trade only if breadth is above a threshold. Same simulator (10% x 12, 4/day). 8 variants tried (thresholds 10/20/30% RSI2, 25/40/60% 5d-low, plus the complementary low-breadth sets); discount applies, but every threshold points the same way (monotonic), and the early/late split was done for the headline rule.

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| CHAMPION | 749 | 66.0 | 1.40 | 36.8 | 6.2 | 1.05 | 171 / 1.50 | 1.82/.14/1.39/1.57/1.24/1.45 |
| **RSI2<10 breadth >= 10%** | 605 | 68.6 | 1.79 | 52.3 | 5.6 | 1.75 | 137 / 2.59 | 2.04/.13/1.35/1.93/1.71/2.66 |
| RSI2<10 breadth < 10% (complement) | 195 | 59.0 | 0.76 | -7.1 | 8.8 | -0.62 | 51 / 0.60 | 1.25/.25/1.18/.77/.71/.60 |
| RSI2<10 breadth >= 20% | 348 | 66.1 | 1.75 | 26.0 | 4.5 | 1.41 | 65 / 2.99 | 2.54/.03/1.52/1.73/1.81/3.46 |
| RSI2<10 breadth >= 30% | 176 | 69.3 | 2.22 | 17.1 | 2.3 | 1.75 | 28 / 2.10 | 24.2/.03/2.72/2.21/1.45/2.21 |
| 5d-low breadth >= 25% | 556 | 66.5 | 1.68 | 43.5 | 5.9 | 1.50 | 124 / 2.29 | 2.25/.18/1.41/1.89/1.33/2.25 |
| 5d-low breadth >= 40% | 344 | 67.7 | 1.85 | 27.5 | 4.0 | 1.57 | 70 / 2.31 | 3.75/.13/1.31/2.09/1.64/2.10 |
| 5d-low breadth >= 60% | 103 | 70.9 | 3.46 | 14.4 | 1.6 | 2.16 | 8 / 2.29 | thin |
| 5d-low breadth < 25% (complement) | 255 | 65.1 | 0.98 | -0.9 | 6.4 | -0.05 | 64 / 1.01 | .80/.08/.81/1.17/1.23/1.02 |
| split of RSI2 breadth >=10%: <=2023 / >=2024 | 220 / 385 | 64.1 / 71.2 | 1.37 / 2.07 | 8.3 / 40.7 | 5.6 / 5.5 | - | 137 / 2.59 | confirms in later years |

Verdict: PROMOTION CANDIDATE (filter). Single-stock oversold signals when the rest of the market is NOT oversold (idiosyncratic dips, breadth < 10%) are net losers (PF 0.76, 0.98 by the other measure); all of the champion's edge comes from market-wide washouts. Dropping them lifts PF 1.40 to 1.79, return 36.8 to 52.3%, Sharpe 1.05 to 1.75, L12 PF 1.50 to 2.59, drawdown 6.2 to 5.6%, with 19% fewer trades. Better than the champion in 2021, 2024, 2025, 2026, about equal in 2023 (1.35 vs 1.39) and 2022 (both ~0.13); the effect is monotonic across thresholds and across two breadth measures, and the low-breadth complement loses in 5 of 6 years. Caveats: early-years edge is modest (PF 1.37 in 2021-23 vs 2.07 in 2024-26, so most of the gain is in later years); the survivor-biased universe makes breadth a slightly rosier measure; 2022 still fails (the filter does nothing there, the SPY gate/bear sleeve are the other levers); related to run 6/7 findings (washouts and sector-wide dips beat idiosyncratic dips), so it is partly the same effect, not independent evidence. Live rules NOT changed; added challenger.py variant "lab: only if >=10% of universe RSI2<10" and tests/test_lab_breadth.py. For the daily-improvement task: needs a universe-wide RSI2 count at signal time (the bot already computes RSI2 for the whole universe when scanning). Suggest testing it as a rank/size tier combined with the sector-peer rank.
Follow-ups: breadth vs bear-sleeve combination; sizing tiers (e.g. 12% when breadth >= 20%); pairs/relative value and post-earnings drift still untested.

## 2026-11-06 (run 13) - bear-regime long sleeve on top of the NEW live setup (own idea; follow-up of runs 11-12)
Source: none. Script lab_bear2.py. Rules: live setup = champion A+E+F (SPY>200d, hold 7, stop 4 ATR) + breadth>=10% filter + weakest-sector-peer rank. Sleeve (from run 11): SPY<200d, stock>own 200d, RSI2<5, exit close>prev high, hold 7, stop 4 ATR; tested with and without the breadth filter on the sleeve. Same simulator (10% x 12, 4/day). 6 combined variants (multiple-comparison discount; thresholds 10%/20% were reused from run 12, not tuned here). Data through 2026-10-29.

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| OLD champion | 749 | 66.0 | 1.40 | 36.8 | 6.2 | 1.05 | 171 / 1.50 | 1.82/.14/1.39/1.57/1.24/1.45 |
| NEW LIVE (breadth+rank) | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| bear sleeve alone | 251 | 68.5 | 1.52 | 16.0 | 7.2 | 1.28 | 21 / 4.07 | -/1.38/1.71/-/1.12/4.07 |
| sleeve alone, breadth>=10% | 212 | 69.3 | 1.62 | 14.6 | 6.8 | 1.25 | 18 / 8.61 | -/1.33/1.79/-/1.87/8.61 |
| LIVE + sleeve (no breadth on sleeve) | 851 | 68.9 | 1.75 | 84.5 | 7.2 | 1.96 | 155 / 2.78 | 1.89/1.17/1.51/2.19/1.67/2.84 |
| **LIVE + sleeve, breadth>=10%** | 813 | 69.1 | 1.80 | 82.5 | 6.8 | 1.96 | 152 / 2.91 | 1.89/1.11/1.50/2.19/1.92/3.01 |
| LIVE + sleeve, breadth>=20% | 783 | 69.9 | 1.90 | 87.2 | 5.9 | 2.07 | 150 / 2.88 | 1.89/1.43/1.39/2.19/1.96/2.96 |
| split 2021-23: LIVE -> LIVE+sleeve10 | 221 -> 399 | 64.7 -> 66.7 | 1.38 -> 1.39 | 9.0 -> 17.7 | 5.9 -> 6.8 | 0.80 -> 1.02 | - | 2022 .13 -> 1.11 |
| split 2024-26: LIVE -> LIVE+sleeve10 | 383 -> 414 | 71.5 | 2.25 -> 2.33 | 46.5 -> 55.0 | 5.2 -> 5.6 | 2.78 -> 3.27 | 152 / 2.91 | same |

Verdict: usefully COMPLEMENTS the new live setup (WATCH-LIST / PROMOTION CANDIDATE for combined portfolio; added to challenger.py as "lab: live setup (breadth+rank) + bear-regime long sleeve (breadth>=10%)"). The sleeve fills days when the SPY>200d gate is off: return 59.6% -> 82.5%, Sharpe 1.85 -> 1.96, L12 PF 2.65 -> 2.91, 2022 PF 0.13 -> 1.11, and the benefit shows in the early selection period too (2021-23 return 9.0% -> 17.7%, Sharpe 0.80 -> 1.02) as well as the later one, so it passes the walk-forward check. Cost: combined PF 1.88 -> 1.80 (it does not beat live on PF), maxDD 5.9 -> 6.8. Breadth>=20% on the sleeve looks better still (PF 1.90, 2022 1.43) but is the more tuned choice, treat as one-sided evidence. Caveats carry over from run 11: survivor universe flatters "stock still above its 200d in a bear market", only ~2 bear episodes in the data (2022, early 2025), sleeve n in the last 12 months is just 18-21. Note: bear_long raw signal count is 421, 251 survive the portfolio caps. Needs more bear-regime data before live; SPY>200d gate for the main strategy stays.
Follow-ups: risk-matched sleeve size (5%); pairs/relative value and post-earnings drift remain untested.

## 2026-11-06 (run 14) - short max-hold and volatility-targeted sizing on the NEW live setup (web idea)
Source: https://quantpedia.com/testing-an-ai-assisted-research-workflow-for-multi-asset-pullback-strategy-discovery/ (fetched; ETF pullback study 2006-2025 recommending 1-day holds and 10%/21d-vol sizing; its own caveats: parameters chosen in-sample, no costs, inconsistent sweep count; treated as an unverified hypothesis on ETFs, not single stocks). Script lab_hold.py. Rules: live setup (A+E+F, SPY>200d, stop 4 ATR, breadth>=10%, weakest-peer rank), vary max hold 1/2/3/5/10 days (prev-high exit unchanged); sizing post-hoc scaled by 2.5/ATR% (caps 1.5x, 1.0x). Same simulator (10% x 12, 4/day). 7 variants. Data through 2026-10-29.

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE hold 7 (ref) | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| hold 1 | 743 | 50.7 | 1.26 | 13.1 | 3.9 | 0.84 | 1.35 | 1.12/.19/1.04/1.63/1.49/1.25 |
| hold 2 | 666 | 56.8 | 1.37 | 23.0 | 4.9 | 0.98 | 1.62 | 1.54/.13/1.20/1.69/1.21/1.59 |
| hold 3 | 646 | 63.6 | 1.71 | 47.2 | 5.8 | 1.57 | 1.88 | 1.66/.12/1.27/2.49/1.66/1.94 |
| hold 5 | 614 | 66.8 | 1.70 | 49.2 | 7.4 | 1.45 | 2.14 | 1.88/.14/1.23/2.15/1.71/2.10 |
| hold 10 | 598 | 70.1 | 1.91 | 60.9 | 6.8 | 1.77 | 2.77 | 2.06/.14/1.46/2.32/1.69/2.84 |
| size 2.5/ATR% cap 1.5x | - | - | - | 40.3 | 6.5 | 1.40 | - | 1.53/.10/1.34/1.72/1.84/2.13 |
| size 2.5/ATR% cap 1.0x | - | - | - | 39.4 | 5.2 | 1.61 | - | 1.66/.12/1.40/1.96/1.85/2.24 |

Verdict: NOT a promotion candidate. The published 1-day hold does not transfer to single stocks here: PF falls monotonically as the hold shortens (hold 1: PF 1.26, win 51%, return 13%). Hold 10 is a tie with hold 7 (PF 1.91 vs 1.88, return 60.9 vs 59.6, higher drawdown 6.8 vs 5.9, worse 2025), consistent with the earlier hold sweep. Vol-targeted sizing lowers return (39-40% vs 59.6%) and Sharpe in both the early and late periods (2021-23 Sharpe 0.80 -> 0.47; 2024-26 2.78 -> 2.29): this mean-reversion edge is richer in higher-volatility names, so scaling them down hurts. The current exit (hold 7, prior-high exit) stays.
Follow-ups: pairs/relative value and post-earnings drift remain untested; sleeve sizing at 5%.

## 2026-11-06 (run 15) - post-earnings-drift PROXY (gap + volume spike) as a sleeve (web idea: PEAD)
Source: https://pl.tradingview.com/scripts/pead , https://doc.stocksharp.com/pt/api-examples/1161_PEAD (open PEAD strategy scripts found by search; snippets only, not fetched, unverified; academic PEAD is on earnings surprise, which we cannot test: no earnings dates offline). Script lab_pead.py.
Rules: "earnings-like day" = open gap vs prior close >= X% AND volume >= 3x 20d avg AND close > open (continuation long), ATR/price < 9%, SPY>200d gate (one variant without), 10-day cooldown, enter at close (+slip), stop 4 ATR, fixed hold N, no other exit. Reversal variant: gap <= -5%, vol >= 3x, close > open, prev-high exit, hold 7. Same simulator (10% x 12, 4/day), standalone and combined with the NEW live setup (breadth>=10% + weakest-peer rank). 6 variants (multiple-comparison discount; nothing passed so no year selection).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE (breadth+rank) | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| gap-up>=5%, h10 | 101 | 58.4 | 1.34 | 8.6 | 8.0 | 0.52 | 24 / 1.03 | 10.5/0/1.39/2.19/.28/1.56 |
| gap-up>=5%, h20 | 97 | 56.7 | 1.74 | 26.9 | 7.8 | 1.01 | 24 / 1.84 | 8.7/0/1.09/5.09/.30/2.63 |
|   + live combined | 656 | 66.8 | 1.79 | 88.6 | 9.8 | 1.65 | 151 / 2.26 | 2.77/.08/1.26/2.69/1.15/2.43 |
| gap-up>=8%, h20 | 59 | 54.2 | 1.81 | 19.6 | 9.5 | 0.96 | 15 / 1.89 | -/0/2.63/7.28/.10/2.48 |
|   + live combined | 633 | 66.8 | 1.76 | 74.4 | 8.5 | 1.55 | 144 / 2.24 | 2.39/.08/1.65/2.57/1.06/2.33 |
| gap-up>=5%, IBS>.7, h10 | 67 | 67.2 | 1.47 | 9.2 | 7.7 | 0.65 | 17 / 0.61 | -/0/2.39/3.31/.21/.97 |
| gap-up>=5%, h10, no SPY gate | 115 | 56.5 | 1.19 | 5.9 | 8.8 | 0.30 | 24 / 1.03 | 10.5/.48/1.57/2.19/.28/1.56 |
| gap-down<=-5% recover, h7 | 70 | 61.4 | 0.92 | -1.1 | 4.9 | -0.16 | 8 / 2.68 | 1.31/.98/1.70/.59/1.12/1.15 |

Verdict: NOT a promotion candidate. Only ~60-115 signals in 5.8 years (this universe has few big earnings gaps that pass the filters), so every row is a tiny sample (2021 PF 8-10 comes from a handful of trades). Continuation after a volume-confirmed gap-up has a lower win rate (54-58%) than the live reversion (69%), 2025 PF is 0.1-0.3 in every gap-up variant, and combining with live lowers PF (1.88 -> 1.76-1.79) and Sharpe (1.85 -> 1.55-1.65) while raising drawdown (5.9 -> 8.5-9.8%); the higher combined return is again just more capital deployed. The gap-down reversal is flat (PF 0.92). A true PEAD test needs earnings dates and surprise data, which the sandbox cannot fetch. Not added to challenger.py. Follow-ups: pairs/relative value (long-only spread z-score vs most-correlated peer); sleeve sizing at 5%; extend the universe if the bars cache grows.

## 2026-11-07 (run 16) - SPY-gate alternatives now that the breadth filter is live (own idea)
Source: none (own idea; follow-up of runs 12-13, asks whether breadth>=10% makes the SPY>200d gate redundant or replaceable). Script lab_gate.py. Rules: NEW live setup (A+E+F, hold 7, stop 4 ATR, breadth>=10%, weakest-peer rank), only the market gate changed. Same simulator (10% x 12, 4/day). Data through 2026-10-29. 8 variants incl. reference (multiple-comparison discount; nothing passed).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE SPY>200d (ref) | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| no SPY gate | 697 | 68.3 | 1.73 | 61.2 | 6.4 | 1.64 | 2.65 | 1.89/.68/1.59/2.19/1.86/2.68 |
| not-bear regime | 639 | 67.8 | 1.76 | 56.1 | 5.9 | 1.58 | 2.65 | 1.89/.35/1.44/2.19/1.86/2.68 |
| SPY>50d | 487 | 69.6 | 2.00 | 49.4 | 4.8 | 1.68 | 3.14 | 1.73/.49/1.73/2.10/2.22/3.19 |
| SPY drawdown from 252d high > -10% | 620 | 68.1 | 1.76 | 55.8 | 5.9 | 1.77 | 2.65 | 1.89/.51/1.23/2.19/1.86/2.68 |
| SPY drawdown > -15% | 652 | 68.1 | 1.78 | 60.1 | 5.9 | 1.79 | 2.65 | 1.89/.67/1.39/2.19/1.86/2.68 |
| SPY>200d OR breadth>=25% | 676 | 68.8 | 1.80 | 64.4 | 5.9 | 1.75 | 2.63 | 1.89/.84/1.51/2.19/1.92/2.64 |
| SPY>200d AND 200d slope up | 581 | 68.5 | 1.82 | 54.4 | 5.9 | 1.82 | 2.65 | 1.84/.13/1.18/2.19/1.90/2.68 |

Verdict: NOT a promotion candidate; the SPY>200d gate stays. Every looser gate improves 2022 (PF 0.13 -> 0.35-0.84, still below 1) but lowers overall PF and Sharpe versus the live setup, and 2021-2026 other years are unchanged by construction. The best (OR breadth>=25%) adds +4.8 pts of return for -0.08 PF and -0.10 Sharpe and still loses money in 2022, so it is a trade-off, not an improvement. SPY>50d has the highest PF (2.00) and L12 PF (3.14) but fewer trades, lower return (49.4%) and 2021 worse, so it fails the "beats on return" test. The 2022 bear year is not rescued by any gate here; insurance is not free. Not added to challenger.py.
Follow-ups still untested: pairs/relative value (long-only spread z-score vs most-correlated peer); sleeve sizing at 5%; true PEAD needs earnings data.

## 2026-11-07 (run 17) - long-only pairs / relative-value reversion vs most-correlated peer (own idea; pairs was the open follow-up from runs 13-16)
Source: none fetched (classic Gatev/Goetzmann/Rouwenhorst distance-pairs idea, adapted; treated as an unverified hypothesis). Script lab_pairs.py. Rules: each stock gets one partner per calendar year = the universe stock with the highest daily-return correlation over the 252 sessions BEFORE that year (corr > 0.5, no lookahead). Spread = log(price / partner price); z = (today - mean) / sd over the prior 60 days. Long the laggard when z <= threshold, stock > own 200d, ATR/price < 9%, SPY>200d gate, 5-day cooldown, exit close > prior high, hold 7, stop 4 ATR; rank by -z. Same simulator (10% x 12, 4/day). Data through 2026-10-29. 5 variants x (standalone, +live, breadth>=10% standalone) (multiple-comparison discount; nothing passed so no year selection). The sleeve has no 2021 trades because partners need a full prior year.

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE (breadth+rank) ref | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| z<-2, h7 | 1022 | 65.4 | 1.21 | 25.8 | 6.3 | 0.92 | 283 / 1.33 | -/.43/1.02/1.37/1.36/1.31 |
|   + LIVE | 1486 | 66.6 | 1.38 | 78.4 | 8.1 | 1.44 | 379 / 1.57 | 1.89/.32/1.13/1.48/1.63/1.54 |
| z<-2.5, h7 | 512 | 64.5 | 1.26 | 14.9 | 4.7 | 0.78 | 147 / 1.22 | -/.45/.99/1.77/1.27/1.22 |
| z<-2 & RSI2<10, h7 | 320 | 66.9 | 1.47 | 17.3 | 3.6 | 1.17 | 98 / 1.48 | -/.09/1.97/2.03/.77/1.64 |
|   + LIVE | 838 | 68.4 | 1.69 | 73.1 | 6.7 | 1.74 | 209 / 1.90 | 1.89/.11/1.61/2.13/1.61/1.92 |
| z<-2 & RSI2<10, breadth>=10% alone | 215 | 66.5 | 1.78 | 16.5 | 2.0 | 1.49 | 67 / 1.38 | -/.22/2.67/2.66/1.17/1.39 |
| z<-1.5 & RSI2<10, h7 | 528 | 63.1 | 1.35 | 23.0 | 5.7 | 0.98 | 152 / 1.54 | -/.16/1.61/1.60/1.08/1.57 |
|   + LIVE | 979 | 66.5 | 1.58 | 73.1 | 7.7 | 1.59 | 248 / 1.65 | 1.89/.14/1.82/1.84/1.43/1.66 |
| z<-2, h5 | 1098 | 64.1 | 1.18 | 23.9 | 9.0 | 0.88 | 304 / 1.31 | -/.33/.97/1.46/1.28/1.31 |

Verdict: NOT a promotion candidate. Peer-relative weakness alone is a weak edge (PF 1.18-1.35, 2023 about 1.0) well below the live setup (PF 1.88). Every combination lowers PF (1.88 -> 1.38-1.69), Sharpe (1.85 -> 1.44-1.74) and raises drawdown (5.9 -> 6.7-10.6); the extra return is only more capital deployed. The best idea, z<-2 with RSI2<10 and breadth>=10%, is a nice small sleeve on its own (PF 1.78, maxDD 2.0) but it is mostly the same oversold stocks the live rules already catch, 2025 PF is 0.77-1.17, and 2022 is a loss. It adds nothing the sector-peer ranking in the live bot does not already capture. Not added to challenger.py.
Follow-ups still untested: sleeve sizing at 5%; true PEAD needs earnings data; seasonality by month/weekday within the live setup; ETF cross-asset filters (bonds/VIX proxies) for the gate.

## 2026-11-07 (run 18) - intraday vs overnight decomposition of the recent decline, on the NEW live setup (web idea: Quantpedia)
Source: https://quantpedia.com/short-term-return-reversals-and-intraday-transactions/ (fetched; abstract-level only: intraday returns reverse the following week, overnight returns do not; no explicit trading rule, costs or performance given, so the rules below are my translation; unverified). Script lab_intraday.py.
Rules: on the live setup's trades (A+E+F, SPY>200d, hold 7, stop 4 ATR, breadth>=10%, weakest-peer rank), compute over the 3 (or 5) sessions ending on the signal day: intraday = sum of ln(close/open), overnight = sum of ln(open/prior close). Use as a filter or as the ranking key. Same simulator (10% x 12, 4/day). Data through 2026-10-29. 8 variants incl. reference (multiple-comparison discount; no year selection since nothing passed).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE ref | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| intraday3 < overnight3 | 453 | 68.4 | 1.75 | 38.0 | 4.7 | 1.36 | 3.23 | 1.29/.16/1.20/2.36/1.64/3.31 |
| intraday3 < -2% | 401 | 68.8 | 2.16 | 51.2 | 4.4 | 1.76 | 4.15 | 1.63/.06/1.26/3.17/1.91/4.15 |
| overnight3 > -1% | 349 | 68.8 | 1.50 | 17.5 | 4.3 | 0.97 | 4.64 | 1.16/.06/1.63/1.54/1.71/4.00 |
| intraday5 < 0 and ovn5 > intraday5 | 443 | 68.4 | 1.73 | 35.9 | 4.5 | 1.43 | 2.92 | 1.46/.16/1.07/2.52/1.71/2.66 |
| rank by most-negative intraday3 | 604 | 67.5 | 1.73 | 49.9 | 6.4 | 1.48 | 2.55 | 1.78/.13/1.11/2.37/1.55/2.40 |
| rank by intraday3 - overnight3 | 603 | 67.0 | 1.71 | 49.0 | 6.8 | 1.45 | 2.58 | 1.78/.13/1.17/2.14/1.63/2.40 |
| EXCLUDE intraday3 < overnight3 (opposite) | 217 | 72.4 | 1.90 | 17.6 | 4.1 | 1.39 | 1.40 | 5.31/0/1.38/2.57/1.66/1.52 |

Verdict: NOT a promotion candidate. The paper's direction is only weakly supported: the best filter (intraday 3-day return < -2%) lifts PF 1.88 -> 2.16 and last-12-month PF 2.65 -> 4.15, but cuts trades by a third and return 59.6% -> 51.2%, and loses to live in 2021 and 2023 (1.63 vs 1.89, 1.26 vs 1.42). Pure decomposition rules (intraday < overnight) reduce PF, return and Sharpe, and the opposite subset has PF 1.90 too, so the intraday/overnight split is not a clean separator here; the gain from "intraday < -2%" is mostly just a deeper-drop filter (it is correlated with the existing RSI2/3-day-drop rules). Ranking by intraday weakness is worse than the peer-weakness rank already live (PF 1.71-1.73 vs 1.88). Not added to challenger.py.
Follow-ups still untested: sleeve sizing at 5%; month/weekday seasonality within the live setup; ETF cross-asset (bond/VIX proxy) filters; true PEAD needs earnings data.

## 2026-11-07 (run 19) - VIXY volatility-regime and IWM/SPY risk-appetite filters on the LIVE setup (own idea; cross-asset follow-up of runs 16-18)
Source: none (own idea; TLT/HYG are not in the bars cache, so the cross-asset proxies are VIXY and IWM vs SPY). Script lab_vixy.py. Rules: LIVE setup (A+E+F, SPY>200d, hold 7, stop 4 ATR, breadth>=10%, weakest-peer rank) filtered by signal-day state: VIXY close vs its 20d SMA (VIXY decays from futures roll, so only relative measures are used), VIXY 5d change, IWM/SPY 20d relative return. Same simulator (10% x 12, 4/day). Data through 2026-10-29. 8 rows incl. reference (multiple-comparison discount; nothing passed so no year selection). Subset rows drop signals on days lacking VIXY history.

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE ref | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| VIXY > 20d SMA +10% (fear spike) | 76 | 77.6 | 3.90 | 12.6 | 1.1 | 3.46 | 20 / 1.86 | 23.8/-/9.5/4.2/2.9/1.4 |
| skip VIXY > SMA +25% (panic) | 591 | 68.5 | 1.82 | 54.4 | 5.9 | 1.75 | 136 / 2.65 | 1.57/.13/1.42/2.16/1.92/2.68 |
| VIXY 5d change < +15% | 571 | 68.0 | 1.77 | 49.2 | 6.3 | 1.59 | 132 / 2.65 | 1.45/.13/1.42/2.06/2.07/2.55 |
| VIXY above 20d SMA | 268 | 66.4 | 2.06 | 29.0 | 3.8 | 1.72 | 52 / 1.99 | 3.15/0/1.00/3.65/1.47/2.29 |
| VIXY below 20d SMA | 363 | 69.7 | 1.55 | 20.3 | 5.4 | 0.99 | 88 / 3.19 | 1.20/.21/1.67/1.03/1.91/2.89 |
| IWM 20d RS vs SPY > 0 | 217 | 74.2 | 2.57 | 27.6 | 3.0 | 1.86 | 48 / 5.18 | 0.80/-/1.31/8.53/3.96/4.77 |
| IWM 20d RS vs SPY < 0 | 407 | 65.4 | 1.47 | 21.4 | 7.5 | 1.03 | 89 / 1.97 | 3.13/.13/1.30/1.29/1.19/2.10 |

Verdict: NOT a promotion candidate. Skipping panic (VIXY spikes) only lowers PF and return, so the live bot should keep buying fear. Splitting by VIXY state is unstable: "VIXY above SMA" has PF 2.06 but halves return and 2023 is 1.00; "below SMA" has the best L12 (3.19) but 2024 PF 1.03. IWM>SPY risk-on looks attractive (PF 2.57, L12 5.18) but it cuts trades to 217 and return by 54%, and its edge flips sign by year (2021 PF 0.80 vs 3.13 for the opposite half; 2024-26 the reverse), a regime drift not a stable filter, and the fear-spike subset is tiny (n=76, 2021 PF 23.8 from a handful of trades). None beats live on return, and both subsets together re-add up to the live book, so they only say where the live edge was earned in each era. Not added to challenger.py.
Follow-ups still untested: sleeve sizing at 5%; month-of-year seasonality within the live setup; true PEAD needs earnings data; bond ETFs (TLT/HYG) would need adding to the bars cache.

## 2026-11-07 (run 20) - Connors "Double 7" (7-day closing low, exit at 7-day closing high) as a stock sleeve (web idea)
Source: https://strategyquant.com/blog/larry-connors-double-7-strategy-tested-on-spy-and-8-other-markets/ , https://quantifiedstrategies.substack.com/p/larry-connors-double-seven-trading-bad , https://therighttrader.com/learn/trading-strategies/double-sevens-strategy (search results only, not fetched; marketed/index-level backtests, treated as unverified). Script lab_double7.py.
Rules: long when close is the lowest close of the last n days (n=7 main; 5 and 10 as robustness), close > SMA200 (variant: SMA50>SMA200 too), SPY>200d gate, ATR/price < 6%, 3-day cooldown, enter at close (+0.05% slip), stop 4 ATR, exit when close >= 7-day closing high (max hold 15) or prior-high exit with hold 7. Same simulator (10% x 12, 4/day), 8 variants counted (5 base + 3 breadth/combination rows).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE (breadth+rank) ref | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| D7 n7 >SMA200, exit 7d high, hold 15 | 1678 | 66.2 | 1.14 | 44.2 | 22.3 | 0.52 | 371 / 1.29 | 1.07/.29/1.36/1.13/1.20/1.31 |
| D7 n7 >SMA200, prev-high exit, hold 7 | 2719 | 64.6 | 1.07 | 21.5 | 20.6 | 0.32 | 638 / 1.16 | 1.02/.35/1.01/1.18/1.11/1.26 |
| D7 n7, SMA50>200, exit 7d high | 1659 | 67.0 | 1.15 | 47.6 | 21.6 | 0.56 | 366 / 1.36 | 1.08/.26/1.25/1.21/1.19/1.39 |
| D7 n5, SMA50>200, prev-high exit | 2882 | 63.8 | 1.10 | 37.2 | 24.6 | 0.43 | 675 / 1.42 | 1.03/.41/.98/1.10/1.12/1.50 |
| D7 n10, SMA50>200, prev-high exit | 2287 | 62.6 | 1.08 | 21.8 | 19.8 | 0.35 | 553 / 1.26 | 1.00/.24/1.24/1.13/1.12/1.25 |
| D7 n7 + breadth>=10% | 1123 | 64.8 | 1.10 | 21.3 | 19.1 | 0.32 | 295 / 1.61 | 1.06/.21/1.03/1.27/.95/1.74 |
| LIVE + D7 n7 (breadth), 12 slots | 1131 | 64.9 | 1.12 | 24.9 | 19.1 | 0.36 | 297 / 1.62 | 1.07/.21/1.03/1.31/.96/1.75 |

Verdict: NOT a promotion candidate. A plain n-day closing low is a much weaker trigger than RSI2/IBS: PF 1.07-1.15 on 1,600-2,900 trades, drawdown 20-25% (3-4x live), 2022 0.2-0.4, and several non-2022 years at 1.0. Adding the breadth filter does not rescue it (PF 1.10). The "combined" rows are dominated by Double-7 signals crowding out the live trades from the same 12 slots (equal-score sleeve, no priority for live), so they show a worse-than-live result; a priority-aware combination was not worth running since the sleeve alone is this weak and the live setup stays unchanged. Consistent with run 4 (10-day-low variants PF 1.26 and below). Not added to challenger.py.
Follow-ups still untested: month-of-year seasonality inside the live setup; sleeve sizing at 5%; bond ETFs (TLT/HYG) need adding to the bars cache; true PEAD needs earnings data.

## 2026-11-07 (run 21) - month-of-year seasonality inside the LIVE setup (own idea; open follow-up from runs 18-20)
Source: none (own idea). Script lab_moy.py. Rules: LIVE setup (A+E+F, SPY>200d, hold 7, stop 4 ATR, breadth>=10%, weakest-peer rank), trades bucketed by signal month; then skip-month variants incl. a walk-forward pick (3 worst months chosen on 2021-23 only, judged on 2024-26). Same simulator (10% x 12, 4/day), data through 2026-10-29. About 16 comparisons (12 month buckets + 4 skip rows): heavy multiple-comparison discount.

Per-month PF (n / all / 2021-23 / 2024-26): Jan 200/1.76/0.07/3.65, Feb 87/1.08/2.25/0.73, Mar 61/1.16/-/1.10, Apr 93/3.74/5.09/2.78, May 68/1.50/0.57/5.00, Jun 152/2.20/1.30/4.78, Jul 88/7.55/(few losses)/4.80, Aug 121/1.13/0.60/3.80, Sep 183/0.74/0.33/1.71, Oct 131/3.23/-/2.91, Nov 100/2.78/2.32/3.49, Dec 153/2.43/-/1.48.

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE ref | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| skip Sep | 527 | 71.2 | 2.08 | 61.0 | 5.2 | 2.02 | 117 / 2.68 | 2.72/.13/1.89/2.15/2.14/2.72 |
| skip Sep+Oct | 470 | 72.3 | 2.03 | 50.3 | 5.2 | 1.89 | 107 / 2.69 | 2.62/.13/1.79/2.36/1.85/2.74 |
| skip Jan+Feb | 515 | 69.1 | 1.97 | 53.9 | 5.9 | 2.07 | 122 / 2.61 | no 2022 trades; 1.89/-/1.29/1.88/2.56/2.63 |
| skip worst3 on 2021-23 (Jan, Sep, May) | 438 | 71.9 | 2.31 | 59.3 | 5.5 | 2.27 | 103 / 2.72 | 2.68/-/2.19/2.11/2.06/2.79 |

Verdict: NOT a promotion candidate. Month buckets are 60-200 trades each and flip sign between eras: Jan is 0.07 in 2021-23 but 3.65 in 2024-26, Aug 0.60 then 3.80, May 0.57 then 5.00, Feb 2.25 then 0.73. The walk-forward pick (Jan, Sep, May) therefore fails out of sample for two of its three months (Jan and May are strongly positive in 2024-26); its PF 2.31 is mostly the removal of the 2022 bear trades (Jan/Sep/May 2022 happened to hold all of them) and total return does not rise (59.3 vs 59.6). "Skip Sep" is the only one with a persistent hint (PF 0.74 overall, 2024-26 PF 1.71, still the weakest month), improves PF 1.88 to 2.08 and return 61.0 vs 59.6, but return gain is within noise, 2024 is slightly lower (2.15 vs 2.19), and it is one post-hoc cut out of 12 months, so it fails the discipline. No stable calendar effect inside the live setup, consistent with run 18 (weekdays). Not added to challenger.py.
Follow-ups still untested: sleeve sizing at 5%; TLT/HYG need adding to the bars cache; true PEAD needs earnings data; re-check Sep in 2027 as out-of-sample evidence accrues.

## 2026-11-07 (run 22) - limit-order pullback entry and next-open entry on the LIVE setup (web idea: Connors-style "buy on limit below the close")
Source: https://strategyquant.com/blog/larry-connors-double-7-strategy-tested-on-spy-and-8-other-markets/ and general Connors/Quantified Strategies write-ups on limit entries (search results from run 20, not fetched; marketed backtests, unverified). Script lab_limit.py.
Rules: LIVE signals (A+E+F, SPY>200d, hold 7, stop 4 ATR, breadth>=10%, weakest-peer rank). Instead of filling at the signal close, (a) buy at the NEXT open, or (b) place a buy limit at signal close - k*ATR for the next session only (fills at min(open, limit) if the low reaches it, else no trade), k = 0.25/0.5/1.0/1.5. Stop 4 ATR below the fill, exit when close > prior high, max hold counted from the signal day. Same simulator (10% x 12, 4/day), 0.05% slippage, data through 2026-10-29. 5 variants counted.

| Variant | Fill rate | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE ref (signal close) | - | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| next-open entry | 100% | 635 | 67.7 | 1.55 | 44.2 | 7.0 | 141 / 1.89 | 1.92/.19/1.12/1.91/1.28/1.93 |
| limit close-0.25 ATR | 54% | 374 | 66.6 | 1.89 | 34.5 | 5.5 | 88 / 3.61 | 2.42/.29/.90/2.30/1.68/3.37 |
| limit close-0.5 ATR | 38% | 271 | 67.2 | 2.08 | 28.7 | 3.3 | 62 / 3.61 | 2.52/.22/1.29/2.82/1.88/2.93 |
| limit close-1.0 ATR | 14% | 117 | 67.5 | 2.32 | 13.4 | 2.0 | 28 / 2.72 | 1.32/.21/1.25/22.8/3.65/2.60 |
| limit close-1.5 ATR | 6% | 51 | 74.5 | 2.83 | 6.9 | 0.7 | 7 / 1.54 | 1.36/.71/4.46/48.8/18.1/1.39 |

(Raw fills of the 1437 pre-slot signals: next-open 1437, 0.25 ATR 781 (54%), 0.5 ATR 542 (38%), 1.0 ATR 208 (14%), 1.5 ATR 86 (6%).)

Verdict: NOT a promotion candidate. Limit entries raise per-trade quality a little (PF 1.89-2.32) because a fill requires a further drop, i.e. they are just a deeper-dip filter, but they miss most signals so return collapses (59.6% -> 34.5% at 0.25 ATR, 13% at 1.0 ATR) and 2023 gets worse (0.90-1.29 vs 1.42). Deep-limit rows rest on tiny samples (2024 PF 22-49 from a handful of trades). The more useful finding is the opposite direction: entering at the NEXT OPEN instead of the signal close costs about 0.33 PF and 15 points of return (1.88 -> 1.55, 59.6% -> 44.2%, 2025 1.92 -> 1.28), so the live edge depends on getting filled near the signal-day close; execution at the open the next day (or a late-day order before the close) is not equivalent. Whoever runs live should keep entries as close to the signal-day closing price as possible. Not added to challenger.py.
Follow-ups still untested: sleeve sizing at 5%; TLT/HYG need adding to the bars cache; true PEAD needs earnings data; check how the live bot's real fills compare with signal-day closes (slippage audit) once enough paper fills exist.

## 2026-11-07 (run 23) - same-symbol re-entry memory on the LIVE setup (own idea: skip/favour a signal if the stock's previous signal-trade lost recently)
Source: none (own idea). Script lab_reentry.py. Rules: LIVE setup (A+E+F, SPY>200d, hold 7, stop 4 ATR, breadth>=10%, weakest-peer rank); history = the unfiltered live signal-trade list; a signal is skipped/kept depending on the same stock's previous trade that exited within N days. Same simulator (10% x 12, 4/day), data through 2026-10-29. 5 variants counted.

| Variant | Signals kept | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE ref | 1437 | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| skip if prev trade lost <=20d | 1425 | 599 | 69.1 | 1.90 | 60.3 | 5.9 | 136 / 2.64 | 1.87/.16/1.42/2.21/1.92/2.67 |
| skip if prev trade lost <=60d | 1395 | 593 | 69.0 | 1.87 | 57.9 | 5.7 | 135 / 2.61 | 1.77/.16/1.41/2.21/1.89/2.63 |
| skip any re-entry <=20d | 1326 | 561 | 69.7 | 1.87 | 54.1 | 5.6 | 125 / 2.52 | 1.83/.19/1.48/2.19/1.99/2.38 |
| only re-entry after loss <=20d | 12 | 6 | - | - | 0.1 | - | too few | - |
| only re-entry after win <=20d | 99 | 56 | 57.1 | 1.47 | 2.8 | 2.5 | 13 / 5.48 | tiny samples |

Verdict: NOT a promotion candidate. Re-entries within 20 days are rare (about 1% of signals after a loss, 8% after any trade), so the filter changes almost nothing (PF 1.87-1.90, return within +-1 point, which is noise). The signal generator's own cooldown already limits repeat entries. Re-entries after a win are weaker (PF 1.47 on 56 trades, small sample), so no hint that a stock "in play" is better or worse. Stock-level path dependence is not an edge here. Not added to challenger.py.
Follow-ups still untested: sleeve sizing at 5%; TLT/HYG need adding to the bars cache; true PEAD needs earnings data; next run should be a WEB-sourced idea (e.g. an out-of-sample re-check of Sep weakness, or Quantpedia ideas not yet covered such as short-term reversal with an overnight-gap component).

## 2026-11-08 (run 24) - 52-week-high proximity conditioning of the LIVE setup (web idea: George-Hwang anchoring / short-term reversal by distance from 52w high)
Source: https://www.cxoadvisory.com/technical-trading/proximity-to-52-week-high-and-short-term-momentum-reversal/ (search result only, not fetched; academic claim treated as unverified hypothesis). Script lab_prox.py. Rules: LIVE signals (A+E+F, SPY>200d, hold 7, stop 4 ATR, breadth>=10%, weakest-peer rank); filter or rank by close / max(close, prior 252d). Same simulator (10% x 12, 4/day), data through 2026-10-29. 9 variants counted (heavy multiple-comparison discount). Signals lacking 252d history dropped for non-ref rows (1348 of 1437 kept).

| Variant | n | Win % | PF | Ret % | MaxDD | L12 PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| within 10% of high | 462 | 67.3 | 1.53 | 23.6 | 3.9 | 2.54 | 1.19/.13/1.33/1.87/1.74/2.23 |
| within 20% of high | 550 | 68.5 | 1.80 | 47.4 | 6.2 | 2.44 | 1.95/.13/1.36/2.24/1.69/2.54 |
| >10% below high | 155 | 74.8 | 2.92 | 29.9 | 3.0 | 3.55 | 2023 1.25 / 2024 2.85 / 2025 2.5 / 2026 4.33 |
| >20% below high | 32 | 71.9 | 2.59 | 6.0 | 2.1 | tiny | tiny samples |
| rank nearest-high (tiebreak / replace) | 569 / 567 | 68.9 / 68.3 | 1.89 / 1.89 | 56.3 / 57.1 | 5.9 / 6.3 | 2.65 / 2.74 | replace: 2023 1.17 |
| rank farthest (tiebreak / replace) | 569 / 575 | 68.9 / 68.5 | 1.89 / 1.77 | 56.3 / 47.6 | 5.9 | 2.65 / 2.71 | replace worse |

Verdict: NOT a promotion candidate. The published idea (reversal strongest near the 52w high) is not supported: near-high entries are WEAKER (PF 1.53 within 10%), and the better side is the opposite, entries more than 10% below the high (PF 2.92, win 75%), but that is 155 trades, return 29.9% vs 59.6% (capital idle), 2021 is a few-trade outlier, and it is the reverse of the source's claim, i.e. found post hoc. Ranking by proximity is reshuffling noise (PF 1.77-1.89). Not added to challenger.py.
Follow-ups still untested: sleeve sizing at 5%; TLT/HYG in bars cache; true PEAD needs earnings data; a size-up tier (not filter) for entries >10% below high.

## 2026-11-08 (run 25) - exit-rule variants on the LIVE setup (web idea: Connors RSI(2) literature exits)
Sources (search results only, not fetched, unverified): https://tradingmarkets.com/?p=1581420 , https://therighttrader.com/learn/trading-strategies/rsi-2-strategy , https://backtrex.com/en/backtests/connors-rsi-2-nasdaq-100 . Script lab_exit.py. Rules: LIVE entries (A+E+F, SPY>200d, stop 4 ATR, breadth>=10%, weakest-peer rank), only the exit changed. Same simulator (10% x 12, 4/day), data through 2026-10-29. 6 rows counted (5 alternatives).

| Variant | n | Win % | PF | Ret % | MaxDD | L12 PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref (close > prior high, hold 7) | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| exit RSI2>70, hold 7 | 584 | 65.2 | 1.52 | 44.0 | 8.1 | 1.61 | 1.60/.11/1.01/2.36/1.66/1.61 |
| exit RSI2>70, hold 10 | 573 | 68.1 | 1.57 | 47.4 | 8.0 | 1.64 | 1.83/.10/1.16/2.52/1.34/1.70 |
| exit close > MA10, hold 12 | 545 | 65.5 | 1.38 | 36.6 | 13.2 | 1.65 | 1.54/.10/1.21/1.93/1.22/1.49 |
| exit close > MA5, hold 7 | 597 | 67.5 | 1.71 | 50.8 | 7.6 | 2.08 | 2.00/.10/1.06/2.30/2.02/2.10 |
| no signal exit, time stop 7 | 561 | 52.2 | 1.30 | 32.7 | 15.3 | 1.41 | 1.25/.03/.84/1.97/1.66/1.30 |

Verdict: NOT a promotion candidate. Every alternative is worse than the live "close above prior day's high" exit on PF, return, drawdown and last 12 months. The prior-high exit takes profit quickly at the first bounce; waiting for RSI2>70 or MA crossings gives back gains (win % and drawdown worsen). Pure time stop is clearly worst (PF 1.30, DD 15%), so the signal exit carries real value. Live exit stays. Only 2024 is better under RSI2 exits, a single year. Not added to challenger.py.
Follow-ups still untested: sleeve sizing at 5%; TLT/HYG in bars cache; true PEAD needs earnings data; size-up tier for entries >10% below 252d high; profit-target / trailing-stop exits.

## 2026-11-08 (run 26) - size-up tier for LIVE entries >10% below their 252d high (follow-up of run 24)
Script lab_proxsize.py. Post-hoc scaling of the 604 taken live-setup trades (breadth>=10%, weakest-peer rank, SPY>200d); 569 have 252d history, 126 are >10% below high. Data through 2026-10-29. 3 sizing variants counted, but the 10% threshold came from run 24 on the same sample (post hoc).

| Variant | Ret % | MaxDD | Sharpe | PF 21/22/23/24/25/26 |
|---|---|---|---|---|
| flat 10% (live) | 59.6 | 5.9 | 1.85 | 1.89/.13/1.42/2.19/1.92/2.68 |
| 1.5x if far | 78.6 | 7.0 | 1.92 | 2.13/.13/1.44/2.29/1.99/2.81 |
| 1.5x far, 0.75x else | 68.3 | 6.1 | 1.92 | 2.37/.13/1.45/2.37/2.05/2.90 |
| 1.3x far | 70.8 | 6.6 | 1.90 | 2.03/.13/1.43/2.25/1.97/2.76 |

Split: 2021-23 return 9.0 -> 12.2 (1.5x), Sharpe 0.80 -> 0.91; 2024-26 46.5 -> 59.2, Sharpe flat 2.78. Unlike the SPY-dip size tier (run 10), the gain shows in the early period and in every year, but it is modest in Sharpe, costs ~1pt drawdown, the threshold is post hoc, and untested for capital limits (far entries cluster in washouts). Not promoted: needs per-trade sizing in the live bot and the 3-consecutive-weekly-run rule is not met (not tracked in challenger.py).
Follow-up: if it persists, add per-trade size multiplier support to the portfolio simulator and challenger.py, and test with real capital limits.

## 2026-11-08 (run 27) - Bollinger %B and 5-day-drop-size conditioning of the LIVE setup (web idea: Connors %B strategy)
Sources (search results only, not fetched, unverified): https://www.pulse.bot/stock-trading/news/larry-connors-b-strategy-a-simple-mean-reversion-edge-explained-643c3403-0b1c-4b94-a5e5-f387424c1505/ , https://www.pulse.bot/stock-trading/news/backtested-bollinger-bands-trading-strategy-dc419590-b797-4f6c-b961-21c073e81ab4/ . Script lab_pctb.py. Rules: LIVE signals (A+E+F, SPY>200d, hold 7, stop 4 ATR, breadth>=10%, weakest-peer rank); filter or rank by %B(20,2) on the signal close, or by the 5-day close decline measured in units of the 14d mean absolute daily close change. Same simulator (10% x 12, 4/day), data through 2026-10-29. 8 variants counted (discount winners).

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| %B<0 | 145 | 60.7 | 1.51 | 8.3 | 2.5 | 32 / 1.50 | 2.11/0/.75/2.82/1.47/1.37 |
| %B<0.1 | 252 | 66.7 | 1.68 | 17.3 | 3.2 | 51 / 1.81 | 1.85/0/1.11/2.15/2.95/1.44 |
| %B>=0.1 | 438 | 69.9 | 1.79 | 37.2 | 5.2 | 97 / 3.60 | 1.13/.19/1.26/2.26/1.66/4.17 |
| 5d drop >=4 | 307 | 73.3 | 2.16 | 31.8 | 4.6 | 61 / 5.37 | 2.13/.30/1.15/2.65/2.03/5.12 |
| 5d drop >=6 | 53 | 73.6 | 2.29 | 4.8 | 0.8 | 7 / 2.32 | tiny samples |
| 5d drop <6 | 588 | 69.0 | 1.89 | 58.7 | 6.1 | 135 / 2.63 | same as ref |
| rank biggest 5d drop first | 607 | 68.9 | 1.83 | 56.3 | 5.9 | 138 / 2.73 | 1.64/.13/1.41/2.31/1.81/2.62 |
| rank lowest %B first | 603 | 68.2 | 1.79 | 53.2 | 6.9 | 136 / 2.56 | 1.94/.13/1.21/2.20/1.77/2.49 |

Verdict: NOT a promotion candidate. The Connors claim (deeper below the lower band is better) fails: %B<0 entries are clearly worse (PF 1.51, win 61%, 2023 PF 0.75); the more extreme the oversold reading, the weaker, consistent with run 24 where far-from-high looked better only in count-limited slices. Requiring a large 5-day drop (>=4 average moves) lifts PF to 2.16 and last-12m to 5.4 but cuts return from 59.6% to 31.8% by idling capital, 2023 falls to 1.15, and the threshold was picked after seeing the quantiles; as a ranking it does nothing (PF 1.83). Same lesson as runs 24/26: quality-filtering the signals trades return for PF, no free gain. Not added to challenger.py.
Follow-ups still untested: sleeve sizing at 5%; TLT/HYG in bars cache; true PEAD needs earnings data; profit-target / trailing-stop exits.

## 2026-11-08 (run 28) - profit-target, breakeven and trailing-stop exits on the LIVE setup (own idea; open follow-up from run 25)
Script lab_target.py. LIVE signals (A+E+F, SPY>200d, hold 7, stop 4 ATR, breadth>=10%, weakest-peer rank), exit "close > prior high" kept; added: profit target at entry+k*ATR (intraday high fills at target, gap-up at open), stop to breakeven after a close >= entry+1 ATR, trailing stop from highest close. Same simulator (10% x 12, 4/day), data through 2026-10-29. 6 variants counted (discount winners).

| Variant | n | Win % | PF | Ret % | MaxDD | Sharpe | L12 PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE ref | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| target 1.0 ATR | 609 | 70.9 | 1.78 | 49.0 | 5.9 | 1.84 | 2.37 | 1.74/.26/1.25/2.41/1.68/2.39 |
| target 1.5 ATR | 606 | 70.0 | 1.93 | 61.9 | 5.9 | 2.07 | 2.65 | 1.88/.26/1.47/2.48/1.80/2.66 |
| target 2.5 ATR | 604 | 69.0 | 1.89 | 61.2 | 5.9 | 1.91 | 2.75 | 1.88/.13/1.47/2.17/1.95/2.75 |
| breakeven after +1 ATR close | 604 | 68.5 | 1.88 | 59.0 | 5.9 | 1.86 | 2.65 | 1.84/.13/1.42/2.25/1.92/2.68 |
| trail 2 ATR | 619 | 67.7 | 1.62 | 46.7 | 6.4 | 1.41 | 1.78 | 1.88/.14/1.27/2.23/1.35/1.88 |
| trail 3 ATR | 607 | 68.9 | 1.79 | 55.8 | 5.9 | 1.65 | 2.51 | 1.92/.12/1.38/1.97/1.84/2.63 |

Verdict: NOT a promotion candidate. Breakeven stops change nothing; trailing stops and a tight 1 ATR target cut winners and are worse. Target 1.5 ATR is +0.05 PF / +2 pts return and better than live in only 3 of 5 non-2022 years (2025 worse, 2021/2026 flat): within noise of 6 comparisons, not worth live complexity. The prior-high exit already captures the bounce. Not added to challenger.py.
Follow-ups still untested: sleeve sizing at 5%; TLT/HYG cross-asset filter (not in bars cache?); true PEAD needs earnings data.

## 2026-11-08 (run 29) - breadth-washout SIZE tier on the LIVE setup (own idea; follow-up listed in runs 13/26)
Source: none (own idea; web run 28-style searches already covered breadth). Script lab_breadthsize.py. Post-hoc scaling of the 604 taken LIVE trades (A+E+F, SPY>200d, hold 7, stop 4 ATR, breadth>=10%, weakest-peer rank); the position weight is 10% x multiplier by the share of the universe with RSI2<10 on the signal day (quartiles of taken trades: 14% / 21% / 30%). Data through 2026-10-29. 5 variants counted (discount winners; scaling is not re-run through the slot simulator, so exposure caps are ignored).

| Variant | Ret % | MaxDD | Sharpe | PF 21/22/23/24/25/26 |
|---|---|---|---|---|
| flat (LIVE ref) | 59.6 | 5.9 | 1.85 | 1.89/.13/1.42/2.19/1.92/2.68 |
| 1.5x if breadth>=20% | 80.5 | 7.7 | 1.87 | 2.24/.10/1.43/2.03/2.06/2.71 |
| 1.5x if breadth>=30% | 73.5 | 6.5 | 1.95 | 2.26/.10/1.55/2.23/1.93/2.65 |
| 1.5x >=20%, 0.75x <15% | 75.2 | 7.2 | 1.87 | 2.35/.09/1.47/1.97/2.11/2.66 |
| 0.5x if breadth 10-15% | 50.3 | 5.1 | 1.88 | 2.06/.12/1.52/2.03/2.05/2.55 |
Split: 2021-23 Sharpe 0.80 -> 0.85-0.99, 2024-26 2.78 -> 2.90-2.96; 2022 gets worse (-3.3% -> -5.0%, 11 of its 14 trades are high-breadth).

Verdict: NOT a promotion candidate. The return gain (+14 to +21 pts) comes with a proportional rise in drawdown (5.9 -> 6.5-7.7); Sharpe is flat (1.85 -> 1.87-1.95), i.e. this is leverage, not edge. High-breadth trades are only slightly better than low-breadth ones (PF per year mixed: 2024 worse, 2022 worse). Same lesson as runs 10 and 26: sizing tiers on signal quality do not add risk-adjusted value. Not added to challenger.py. If Ori simply wants more return, raising base size is the equivalent lever.
Follow-ups still untested: sleeve sizing at 5%; TLT/HYG (not in bars cache); true PEAD needs earnings data.

## 2026-11-08 (run 30) - residual (SPY-beta-adjusted) 5-day reversal conditioning of the LIVE setup (web idea: Blitz/Huij/Lansdorp/Verbeek "short-term residual reversal")
Sources (search results only, not fetched, unverified): https://www.robeco.com/en-za/insights/2011/11/short-term-residual-reversal , https://econpapers.repec.org/RePEc:eee:finmar:v:16:y:2013:i:3:p:477-504 . Script lab_resid.py. Rules: LIVE signals (A+E+F, SPY>200d, hold 7, stop 4 ATR, breadth>=10%, weakest-peer rank); residual = 5d stock return minus beta*5d SPY return, beta from 60d daily returns; filter by quartile/median of the residual (quantiles from all 1437 pre-slot signals) or re-rank by it. Same simulator (10% x 12, 4/day), data through 2026-10-29. 6 variants counted (discount winners).

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| resid below median | 350 | 70.3 | 1.92 | 35.6 | 5.7 | 97 / 2.64 | 1.69/.13/1.53/2.38/1.50/2.67 |
| resid above median | 343 | 66.5 | 1.51 | 17.1 | 5.3 | 51 / 2.77 | .85/.11/1.01/2.69/2.85/2.35 |
| bottom quartile | 192 | 75.0 | 2.60 | 30.0 | 2.2 | 67 / 2.82 | 5.18/.25/1.85/2.54/2.08/2.93 |
| top quartile | 181 | 66.3 | 2.17 | 16.8 | 2.1 | 25 / 3.40 | 1.96/.25/1.59/2.97/2.87/2.48 |
| rank most-negative resid first | 604 | 68.4 | 1.80 | 54.2 | 5.9 | 137 / 2.72 | 1.73/.15/1.27/2.00/1.98/2.59 |
| rank least-negative resid first | 607 | 67.9 | 1.79 | 53.9 | 6.5 | 136 / 2.61 | 1.77/.13/1.24/2.50/1.45/2.73 |

Verdict: NOT a promotion candidate. The residual-reversal claim is not confirmed as an add-on: both extreme quartiles beat the middle (non-monotonic, i.e. noise), the bottom quartile's PF 2.6 is driven by 2021 (5.18) and halves return (30% vs 59.6%) by idling capital, and ranking by residual in either direction is worse than the live weakest-peer ranking (PF 1.80 / 1.79 vs 1.88). Same lesson as runs 24/26/27: quality-filtering trades return for PF; the live ranking already captures the relative-weakness effect. Not added to challenger.py.
Follow-ups still untested: sleeve sizing at 5%; TLT/HYG (not in bars cache); true PEAD needs earnings data.

## 2026-11-08 (run 31) - risk-matched SIZE of the bear-regime sleeve on the LIVE setup (own idea; follow-up listed in runs 13/25-30)
Source: none. Script lab_sleeve5.py. LIVE setup (A+E+F, SPY>200d, hold 7, stop 4 ATR, breadth>=10%, weakest-peer rank) plus the run-11/13 bear sleeve (SPY<200d, stock>own 200d, RSI2<5, breadth>=10%, prior-high exit), sleeve pnl scaled by weight w post-hoc (slots still one per trade; PF is computed on the scaled pnl so it is approximate). Same simulator (10% x 12, 4/day), data through 2026-10-29. 3 weights tried (sleeve rules and breadth threshold reused from run 13, nothing new tuned).

| Variant | n | Win % | PF | Ret % | MaxDD | Sharpe | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| + sleeve w=1.0 (10%) | 813 | 69.1 | 1.80 | 82.5 | 6.8 | 1.96 | 152 / 2.91 | 1.89/1.11/1.50/2.19/1.92/3.01 |
| + sleeve w=0.75 | 813 | 69.1 | 1.81 | 76.5 | 5.9 | 1.97 | 152 / 2.85 | 1.89/1.05/1.48/2.19/1.92/2.93 |
| + sleeve w=0.5 (5%) | 813 | 69.1 | 1.83 | 70.7 | 5.9 | 1.91 | 152 / 2.79 | 1.89/.96/1.46/2.19/1.92/2.85 |
| split 2021-23: LIVE -> +sleeve .5 | 221 -> 399 | 64.7 -> 66.7 | 1.38 -> 1.38 | 9.0 -> 13.3 | 5.9 -> 5.9 | 0.80 -> 0.93 | - | 2022 .13 -> .96 |
| split 2024-26: LIVE -> +sleeve .5 | 383 -> 414 | 71.5 | 2.25 -> 2.29 | 46.5 -> 50.7 | 5.2 -> 5.2 | 2.78 -> 3.06 | 152 / 2.79 | same |

Verdict: WATCH-LIST, supports run 13's PROMOTION CANDIDATE with a risk-matched size. At w=0.5-0.75 the sleeve adds +11 to +17 pts return and Sharpe 1.85 -> 1.91-1.97 with max drawdown unchanged at 5.9 (w=1.0 raises it to 6.8), lifts L12 PF 2.65 -> 2.79-2.85, never hurts 2021/2024/2025, and the gain shows in both the early selection period and the confirmation period. It does not beat live on PF (1.81-1.83 vs 1.88) and the 2022 rescue shrinks as w falls (PF 1.11 -> .96), so it is a diversifier, not an edge upgrade. Caveats unchanged from run 11/13: survivor universe flatters "above 200d in a bear market", only ~2 bear episodes, sleeve n small in the last year (21 trades). A live implementation would need the SPY<200d branch in mr.py (not done here; belongs to the daily improvement round). Not added as a new challenger row (run-13 row already tracks it).
Follow-ups still untested: TLT/HYG (not in bars cache); true PEAD needs earnings data; scale-in second tranche.

## 2026-11-08 (run 32) - market-state timing of the LIVE setup: SPY direction on the signal day and breadth deepening vs easing (own idea; search-only web seed: Connors/Quantified Strategies pullback pages, snippets not fetched, unverified: https://quantifiedstrategies.substack.com/p/rsi-pullback-strategy)
Script lab_turn.py. LIVE signals (A+E+F, SPY>200d, hold 7, stop 4 ATR, breadth>=10%, weakest-peer rank), filtered by SPY 1-day / 3-day return on the signal day or by the day-over-day change in the RSI2<10 breadth share. Same simulator (10% x 12, 4/day), data through 2026-10-29. 6 variants counted (discount winners).

| Variant | n | Win % | PF | Ret % | MaxDD | Sharpe | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE ref | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| SPY up on signal day | 200 | 69.5 | 1.74 | 13.1 | 3.0 | 1.07 | 45 / 3.97 | 1.34/.0/.98/1.71/1.23/4.52 |
| SPY down on signal day | 460 | 67.8 | 1.78 | 40.6 | 5.3 | 1.46 | 99 / 2.27 | 1.95/.14/1.51/2.2/1.87/2.11 |
| breadth easing (today<yesterday) | 165 | 68.5 | 1.44 | 7.9 | 3.4 | 0.72 | 41 / 2.56 | .72/1.47/1.2/1.25/1.63/3.41 |
| breadth deepening (today>=yesterday) | 503 | 69.0 | 1.96 | 51.5 | 4.6 | 1.72 | 107 / 2.56 | 1.99/.04/1.36/3.07/2.03/2.37 |
| SPY 3d return < -2% | 97 | 71.1 | 2.37 | 11.6 | 2.8 | 1.36 | 8 / 8.53 | 16.0/.06/.63/3.85/1.67/- |
| SPY 3d return >= -2% | 531 | 68.2 | 1.73 | 42.1 | 5.5 | 1.54 | 128 / 2.49 | 1.59/.16/1.4/1.98/1.68/2.4 |

Verdict: NOT a promotion candidate. Every filter lowers return and Sharpe versus live because it just idles capital (the live setup is already the best-selected subset). Breadth deepening has PF 1.96 vs 1.88 but 51.5% return vs 59.6% and is worse in 2023/2026; its complement (easing) is weak (PF 1.44), but this is consistent with simply "more washout = better" already captured by the breadth>=10% filter (run 12). SPY 3d < -2% looks great (PF 2.37) but is 97 trades with 2021 PF 16 and 2023 PF 0.63, i.e. a hand-full of episodes. SPY direction on the signal day carries no usable signal. Not added to challenger.py.
Follow-ups still untested: TLT/HYG (not in bars cache); true PEAD needs earnings data; scale-in second tranche.

## 2026-11-09 (run 33) - volatility-expansion conditioning of the LIVE setup: 5d/50d range ratio and signal-day range vs ATR (own idea; one web search for "ATR ratio filter on RSI2 mean reversion" returned only TradingView script pages, nothing fetched or usable)
Script lab_volx.py. LIVE signals (A+E+F, SPY>200d, hold 7, stop 4 ATR, breadth>=10%, weakest-peer rank) filtered by (a) mean high-low range of the last 5 days divided by the 50-day mean range, (b) signal-day range in ATRs. Same simulator (10% x 12, 4/day), data through 2026-10-29. 8 rows counted (discount winners).

| Variant | n | Win % | PF | Ret % | MaxDD | Sharpe | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE ref | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 1.85 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| 5d/50d range >= 1.2 | 154 | 68.2 | 2.24 | 18.6 | 4.3 | 1.64 | 42 / 3.23 | 7.32/.99/1.19/2.31/1.21/4.27 |
| 5d/50d range < 1.2 | 503 | 69.2 | 1.79 | 40.6 | 4.6 | 1.71 | 104 / 2.68 | 1.46/.05/1.47/2.05/2.60/2.47 |
| 5d/50d range >= 1.0 | 341 | 69.8 | 2.17 | 41.0 | 4.8 | 1.82 | 77 / 3.63 | 4.21/.22/.95/2.49/1.80/4.03 |
| 5d/50d range < 1.0 (contraction) | 346 | 67.3 | 1.45 | 15.7 | 5.2 | 0.91 | 72 / 2.18 | .73/.06/1.61/2.00/2.15/2.03 |
| signal-day range >= 1.5 ATR | 128 | 64.1 | 1.96 | 13.4 | 2.2 | 1.21 | 21 / 5.77 | 1.42/0/2.93/2.69/1.55/6.04 |
| signal-day range < 1.5 ATR | 538 | 69.7 | 1.76 | 43.8 | 6.0 | 1.58 | 125 / 2.49 | 1.67/.21/1.43/1.92/1.71/2.56 |
| signal-day range < 1.0 ATR | 344 | 70.3 | 1.84 | 25.7 | 2.9 | 1.79 | 82 / 2.72 | 1.86/.05/1.66/1.71/1.54/3.27 |

Verdict: NOT a promotion candidate. Entries after volatility expansion (5d range >= 1.0x the 50d range) have a higher PF (2.17 vs 1.88) and contraction entries are clearly worse (PF 1.45, 2021 0.73), which fits the capitulation story seen in runs 5/6/12. But the filter cuts return 59.6 -> 41.0%, Sharpe is flat (1.82 vs 1.85), and 2023 PF falls to 0.95, so it fails the beat-on-return and year tests; the stricter >=1.2 cut has a 2021 PF of 7.3 on a handful of trades. Signal-day range gives nothing usable. Like runs 29-32, it idles capital without adding edge. Not added to challenger.py.
Follow-ups still untested: TLT/HYG filters (not in bars cache); true PEAD needs earnings data; scale-in second tranche.

## 2026-11-17 (run 38) - own-history oversold percentile (QPI-like) and SPY realized-vol regime as conditioners / size tilt of the vol60>=1.75% LIVE setup (web-seeded). Script: lab_qpi.py
Source: https://hn.jakechampion.name/reader/https://www.quantitativo.com/p/long-and-short-mean-reversion-machine (mirror of Quantitativo "Long & Short Mean Reversion"; fetched; trigger = 3-day QPI < 15, 20 slots, -5% stop, 6-bar exit, long sized down when VIX > 1.15 x its SMA15; the model-probability part is not reproducible and its claims are unverified). Translation: (a) percentile of the stock's own k-day return (k=3,5) within its prior 252 days, keep <= 5/10/15th pct; (b) VIX proxy = SPY 10d realized vol > 1.15 x its 15d SMA (keep calm days, or keep only stressed days). Applied to LIVE trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day). 8 filter variants + 2 size tilts = 10 tried (discount lucky winners).

| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| own 3d pct <= 10 | 172 | 74.4 | 3.52 | 40.5 | 2.0 | 66 / 4.12 | 4.9/.12/1.07/7.42/1.95/4.64 |
| own 5d pct <= 10 | 162 | 79.6 | 4.14 | 40.3 | 2.2 | 74 / 4.38 | 45/none/1.29/13.1/2.14/5.47 |
| own 5d pct <= 5 | 87 | 81.6 | 4.18 | 22.8 | 3.3 | 42 / 6.90 | 38/none/1.48/none/1.70/6.98 |
| own 5d pct <= 15 | 209 | 76.1 | 3.49 | 45.0 | 2.2 | 83 / 4.07 | 4.55/.12/1.34/7.24/2.17/4.84 |
| SPY rvol calm (not > 1.15x SMA15) | 231 | 73.6 | 2.29 | 29.9 | 3.3 | 78 / 3.22 | 1.14/.87/1.55/3.93/2.15/3.02 |
| SPY rvol stressed only | 91 | 73.6 | 3.94 | 25.0 | 2.7 | 26 / 3.64 | 127/none/1.66/7.12/1.86/4.86 |
| TILT 1.25x/0.75x if own 5d pct <= 10 | 308 | 74.4 | 3.22 | 68.5 | 3.9 | 100 / 3.78 | 2.99/.95/1.67/5.68/2.38/4.17 |
| TILT 1.25x/0.75x if own 3d pct <= 10 | 308 | 74.4 | 3.07 | 68.9 | 4.0 | 100 / 3.59 | 2.74/.57/1.60/5.35/2.35/3.76 |

Findings: a deeper-than-usual drop relative to the stock's OWN 5-day history raises PF (4.1 vs 2.9, win 80%) and L12 PF, but as a hard filter it halves the trade count and return (40% vs 62%) and 2023 is worse (1.29 vs 1.72), so it is not a replacement. As a size tilt it lifts PF to 3.22, return to 68.5, drawdown 3.9, but is below LIVE in 2023 and 2025 (1.67 vs 1.72, 2.38 vs 2.51) and is not better than the already-logged tilts (run52 PF 3.14, run30 3.25, run31 stacked 3.63). It is likely another proxy for dip depth, which the dispersion/SPY-dip tilts already capture. Stressed-SPY-vol days have PF 3.94 vs 2.29 on calm days (same direction as run 24/19 SPY-dip findings: trade more after market stress; the source's "size down in stress" is NOT supported here, the opposite holds on this setup). 2021 values of 38-127 come from 1-3 losers only and are noise.
Verdict: NOT a promotion candidate (no new variant added to challenger.py). Possible later check: include the own-history 5d percentile in the stacked tilt only if a future run shows it adds beyond run31 (untested; would be a 3rd tilt on ~300 trades, high overfit risk).

## 2026-11-17 (run 39) - PLACEBO / null-model audit of the LIVE setup (own idea; no web source). Script: lab_placebo.py
Question: does the RSI(2) pullback trigger add anything beyond "buy any uptrend stock (close>SMA50>SMA200) with vol60>=1.75% on a breadth>=10% day with SPY>200d", using the same exit (prior-high, hold 7, stop 4 ATR), same simulator (10% x 12, 4/day), data through 2026-10-29? Placebo candidates replace the RSI2 triggers (and skip the A/E/F extras atrpct4/price15/nocrash); random score (3 seeds) or peer-rank. 5 placebo conditions x 4 orderings = 20 rows counted.

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE (signals, peer rank) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| any uptrend stock, random (3 seeds) | ~1165 | ~66 | 1.09-1.17 | 15-30 | 11-16 | 357-362 / 1.04-1.39 | mixed, 2022 .48-.85 |
| any uptrend stock, peer-rank | 1168 | 63.5 | 0.96 | -7.6 | 20.6 | 362 / 0.98 | 2022 .35 |
| down close today, random (3 seeds) | ~1250 | ~63 | 1.05-1.24 | 8-51 | 13-20 | ~390 / 1.0-1.22 | 2022 ~.45 |
| 5d return < 0, random (3 seeds) | ~1130 | ~65 | 1.21-1.27 | 37-50 | 17-18 | ~350 / 1.45-1.64 | 2022 ~.34 |
| 5d return < -3%, random (3 seeds) | ~705 | ~66 | 1.17-1.22 | 20-27 | 17-19 | ~232 / 1.37-1.49 | 2022 ~.14 |
| IBS<0.25 only (no RSI2), random (3 seeds) | ~1065 | ~64 | 1.25-1.37 | 45-67 | 11-12 | ~349 / 1.40-1.69 | 2022 ~.59 |

Verdict: NOT a new challenger; a CONFIRMATION of the live edge. Regime + volatility + washout filters alone give PF 1.0-1.4 with 11-20% drawdowns, versus PF 2.83 and 4.3% drawdown for the live signals. So the live result is not just "high-vol stocks bounce when the market washes out": the multi-condition RSI2 pullback selection (RSI2<5/10, IBS, extension, extras) carries most of the edge. Even IBS<0.25 alone, the closest placebo, reaches only PF 1.25-1.37. Caveats: placebo skips the A/E/F extras, and its higher trade count is fully drawn from the same slot budget; RSI2 is correlated with "5d return < 0" so this is not a pure independence test. Peer-rank beats random ordering only for the signal set (peer-rank on placebos is not better), which fits earlier runs where it helped modestly. No code change to challenger.py.
Follow-ups still untested: TLT/HYG (not in bars cache); true PEAD needs earnings data; scale-in second tranche.

## 2026-11-18 (run 40) - cross-asset "correlated stress" conditioners of the vol60>=1.75% LIVE setup (web-seeded). Script: lab_stress.py
Source: https://quantpedia.com/short-term-correlated-stress-reversal-trading/ (fetched; rule = same-day simultaneous decline in two risk-on assets, or risk-asset down + safe-haven up, enter at close, hold 1 day; results are images so no numbers read; threshold choice and in/out-of-sample status unstated; GLD/IEF/USO are NOT in the bars cache). Translation: use cached SPY/QQQ/IWM/XLU/XLP/VIXY same-day returns at the signal close as a filter on LIVE trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day; data through 2026-10-29). 8 variants tried (discount winners).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 2.32 | 100 / 3.39 | 2.41/.87/1.72/4.7/2.51/3.44 |
| SPY dn & XLU up | 102 | 77.5 | 4.04 | 23.8 | 2.4 | 1.80 | 29 / 14.1 | 5.19/-/1.23/8.51/2.35/30.9 |
| SPY dn & XLP up | 107 | 77.6 | 3.98 | 26.5 | 1.9 | 2.18 | 49 / 5.16 | 19.8/.26/1.40/8.52/2.66/6.02 |
| SPY dn & VIXY up | 207 | 78.3 | 4.12 | 53.4 | 2.3 | 2.82 | 72 / 4.11 | 10.6/-/2.66/5.5/2.86/4.28 |
| SPY, QQQ, IWM all dn | 196 | 76.0 | 3.53 | 42.8 | 4.2 | 2.34 | 59 / 4.34 | 7.84/.26/1.64/5.92/3.17/3.95 |
| NOT (SPY dn & XLU up) | 235 | 72.8 | 2.32 | 34.3 | 3.7 | 1.95 | 80 / 2.47 | 1.79/.75/1.87/4.37/1.96/2.11 |
| SPY dn & XLU dn | 160 | 74.4 | 2.60 | 25.5 | 2.4 | 1.83 | 53 / 1.94 | 125/1.63/2.63/3.65/2.46/1.16 |
| SPY dn & XLU, XLP dn | 118 | 75.4 | 2.73 | 16.6 | 2.4 | 1.62 | 28 / 1.72 | 127/-/2.46/2.48/5.40/1.06 |
| SPY up (control) | 92 | 67.4 | 1.69 | 7.6 | 3.0 | 0.84 | 31 / 4.04 | .55/0/.58/3.61/.57/4.83 |

Findings: the useful split is simply SPY down vs up on the signal day (SPY-up signals PF 1.69, SPY-down PF ~3.6+); "VIXY up" is nearly the same set as SPY down (207 of ~216 trades). Defensive-rotation variants (XLU/XLP up) have higher PF but 2022 is 0.26 or empty and 2023 1.2-1.4, with L12 PF 14 coming from 29 trades; they idle capital (return 24-27% vs 62%). "SPY dn & VIXY up" is the only one with higher PF (4.12), Sharpe (2.82), L12 PF (4.11) and lower drawdown (2.3), but return falls 61.7 -> 53.4 and 2022 has no trades, so it fails the beat-on-return test; it is essentially the SPY-down/IBS tilts of runs 19/20/30 (run30 tilt: PF 3.25, ret 67.5, keeps all trades), i.e. no new information. Cross-asset concordance adds nothing beyond SPY's own sign.
Verdict: NOT a promotion candidate; not added to challenger.py. Confirms run30 direction (market-down signal days are the better ones under the vol filter; a size tilt beats a hard filter). Follow-ups still untested: TLT/IEF/GLD/HYG (not in bars cache), true PEAD (no earnings data), scale-in second tranche, ticker-subset jackknife of the universe (next own-idea run).

## 2026-11-19 (run 41) - ticker / sector JACKKNIFE of the vol60>=1.75% LIVE setup (own idea; no web source this run, run 40 was web). Script: lab_jackknife.py
Question: is the live edge spread across the universe or carried by a few symbols / one sector? Trades = LIVE (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day; data through 2026-10-29), re-run through the same portfolio simulator after removing symbols. Diagnostic only: 13 sector drops + 3 top-k drops + 30 random draws (distribution, not a search for a winner).

| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| drop SMH (semis, 166 trades) | 233 | 71.7 | 2.16 | 29.4 | 3.1 | 79 / 2.55 | 1.56/0/1.42/3.52/1.68/2.64 |
| drop XLK (132 trades) | 246 | 73.6 | 2.59 | 38.9 | 3.6 | 84 / 3.14 | 1.85/1.89/1.47/3.66/4.58/2.54 |
| drop XLF | 280 | 75.7 | 3.15 | 59.3 | 3.6 | 98 / 3.31 | 3.66/.87/1.72/6.8/2.54/3.33 |
| drop XLY | 273 | 74.4 | 3.02 | 57.4 | 3.1 | 88 / 3.68 | 2.13/.87/1.89/5.0/2.73/3.7 |
| drop XLC | 288 | 74.3 | 2.77 | 55.3 | 4.3 | 94 / 3.32 | 2.37/.87/1.39/4.66/2.4/3.47 |
| other 8 sector drops (ITA, XBI, XLB, XLE, XLI, XLP, XLRE, XLV) | 294-306 | 73.9-75.0 | 2.78-3.03 | 57.2-61.3 | 3.9-4.6 | 90-100 / 3.08-4.17 | all years within ~0.3 of ref except 2022 (XLV drop: 1.60) |
| drop top-3 P&L symbols (NVDA, CRWD, KLAC; post-hoc, biased) | 286 | 72.0 | 2.23 | 39.2 | 4.7 | 96 / 2.96 | 1.8/.87/1.36/3.61/1.84/2.94 |
| drop top-5 | 275 | 70.9 | 2.04 | 31.4 | 3.9 | 93 / 2.60 | 1.8/.87/1.48/2.89/1.45/2.8 |
| drop top-10 | 249 | 69.9 | 1.72 | 19.9 | 3.9 | 88 / 2.40 | 1.3/.12/.95/2.84/1.34/2.37 |
| random 20% of symbols dropped, 30 draws | - | - | PF min 2.25 / p10 2.47 / median 2.81 / p90 3.08 | ret min 35 / median 49 / max 60 | 2.4-4.8 | - | - |

Findings: (1) The edge is real across the board but CONCENTRATED. 91 of 126 symbols traded; the semis/tech block (SMH 166 + XLK 132 sector labels, overlapping coverage of the high-vol60 names) supplies ~half of the trades and ~half of the return: without SMH return halves (60.6 -> 29.4%) and PF falls to 2.16, still >2 and positive in 5 of 6 years (2022 has no SMH trades). NVDA alone is 12% of P&L, top-10 symbols ~60%. (2) Dropping any other single sector leaves PF 2.8-3.15; financials/consumer-discretionary drops even raise PF. (3) Random 20% symbol removal keeps PF 2.25-3.33 (median 2.81 = ref) and return 35-60% (median 49%), so no single lucky ticker explains the result, but the live return figure is at the optimistic end of its jackknife distribution (ref 60.6 vs median 49), a useful haircut for expectations. (4) Dropping the 10 best symbols post-hoc (a deliberately harsh, biased test) still gives PF 1.72, above every non-vol60 variant in challengers.md.
Implication for the live bot: the vol60>=1.75% filter effectively means "trade high-beta semis/tech/growth"; correlated-sector exposure (run 8/10 sector caps were tested earlier, see lab_seccap) is the main risk, not the signal itself. Realistic expectation: PF ~2.2-2.8, return ~35-50% per backtest span, not 60%.
Verdict: robustness CONFIRMATION, not a promotion candidate; nothing added to challenger.py. Follow-ups still untested: TLT/HYG filters (not in bars cache), true PEAD (no earnings history), a semis-exposure cap (max N concurrent SMH names) re-tested under the vol60 base if lab_seccap predates it.

## 2026-11-19 (run 42) - open-position correlation (diversification) filter on the vol60>=1.75% LIVE setup (own idea, web-seeded by search hits only: https://quantpedia.com/testing-an-ai-assisted-research-workflow-for-multi-asset-pullback-strategy-discovery/ , not fetched, unverified). Script: lab_opencorr.py
Question: run 41 showed the edge is concentrated in correlated high-beta semis/tech. Does skipping a same-day signal that is highly correlated (60d daily-return corr) with the currently open positions improve risk-adjusted results? (Sector cap 2 was already tested in run 23.) Rules: LIVE trades, same 10% x 12, 4/day, sector cap 2, weakest-peer rank; a candidate is skipped if mean (or max) 60d correlation with open positions exceeds a threshold. The no-filter reference reproduces the live numbers exactly. 4 variants tried (no selection; all reported).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| skip if mean corr > 0.6 | 294 | 73.8 | 2.72 | 54.4 | 4.3 | 2.17 | 99 / 3.35 | 2.16/.87/1.41/4.86/2.36/3.39 |
| skip if mean corr > 0.5 | 277 | 72.6 | 2.47 | 45.6 | 3.7 | 1.94 | 97 / 3.24 | 1.83/.87/1.43/4.29/1.9/3.31 |
| skip if max corr > 0.8 | 297 | 74.1 | 2.76 | 56.6 | 4.3 | 2.22 | 96 / 3.16 | 2.41/.87/1.62/4.93/2.34/3.19 |
| skip if max corr > 0.7 | 286 | 73.1 | 2.62 | 50.3 | 4.3 | 2.13 | 94 / 3.13 | 2.15/.87/1.34/4.82/2.29/3.15 |

Findings: every threshold lowers PF, return, Sharpe and last-12m PF; max drawdown does not improve except at the harshest mean-corr cut (4.3 -> 3.7%, bought with -15 points of return). Trades skipped for being correlated were as good as the ones kept: the clustered high-beta signals are where the edge is, and diversification-by-correlation just removes edge. Consistent with run 23 (sector caps) and run 23-hedge (market-neutralising lowers PF).
Verdict: NOT a promotion candidate; nothing added to challenger.py. Closes the "concentration risk" thread (sector cap, SPY hedge, correlation filter all fail). Remaining untested: TLT/HYG filters (not in cache), true PEAD (no earnings history).

## 2026-11-20 (run 43) - 3-bar linear-regression-slope "hook" reversal sleeve (web idea). Script: lab_linreg.py
Source: https://algomatictrading.substack.com/p/strategy-4-a-mean-reversion-strategy (fetched; index futures, 2000-2025, claims ~69% win rate, no profit factor; exit variants shown only as images). Also read the intro of https://delphicalpha.substack.com/p/us-equity-cross-sectional-mean-reversion (cross-sectional N-bar loser/winner long-short; results paywalled, unusable). Scale-in second tranche was already tested earlier (lab_scalein.py), so removed from the follow-up list.
Rules (daily stock bars, cached universe): slope = (typical price[i] - typical price[i-2])/2 with typical = (H+L+C)/3; signal when slope[i] > slope[i-1] and slope[i-1] < slope[i-2], red candle (close<open), close > SMA200, SPY>200d gate, ATR/close <= 6%, 3-day cooldown. Entry at close, stop 4 ATR, hold 7, exit close>SMA5 or close>prior high. Same portfolio simulator (10% x 12, 4/day; data through 2026-10-29). 5 variants (+4 combo rows) tried.

| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| hook, SMA5 exit | 2811 | 64.0 | 1.02 | 4.6 | 17.7 | 627 / 1.07 | .89/.37/1.27/1.11/.98/1.10 |
| hook, prior-high exit | 2634 | 64.5 | 1.08 | 24.6 | 18.2 | 587 / 1.18 | 1.01/.38/1.20/1.13/1.09/1.19 |
| hook + vol60>=1.75, SMA5 exit | 1665 | 65.5 | 1.20 | 42.5 | 12.2 | 464 / 1.13 | 1.57/.41/1.34/1.43/1.02/1.19 |
| hook + vol60>=1.75, prior-high exit | 1589 | 67.0 | 1.24 | 65.3 | 13.6 | 446 / 1.20 | 1.41/.44/1.26/1.52/1.16/1.24 |
| hook, no trend, vol60>=1.75, prior-high | 2086 | 65.2 | 1.16 | 55.1 | 14.7 | 569 / 1.04 | 1.27/.44/1.43/1.14/1.26/1.07 |
| LIVE + hook vol60 prior-high | 1662 | 67.5 | 1.29 | 87.6 | 13.4 | 464 / 1.29 | 1.56/.45/1.24/1.56/1.14/1.34 |
| LIVE + hook vol60 prior-high, breadth>=10% | 959 | 70.3 | 1.61 | 95.1 | 8.0 | 301 / 1.42 | 3.56/.55/1.41/2.15/1.37/1.42 |

Findings: the slope hook is essentially a "second day of a bounce" tick with no oversold requirement; on stocks it gives PF 1.02-1.24 with 12-18% drawdowns, near the placebo level of run 39. The 69% win rate in the source does not survive on stocks (64-67%, PF barely >1), consistent with the expectation that web backtests are optimistic. Combined with LIVE it adds return only by filling slots with lower-quality trades, which cuts PF to 1.3-1.6 and drawdown to 8-13% versus 4.3%; the sleeve crowds out live signals. 2022 is below 1 everywhere. Nothing in the hook beats the live RSI2/IBS pullback selection.
Verdict: NOT a promotion candidate; nothing added to challenger.py. Open follow-ups: TLT/HYG filters (not in cache), true PEAD (no earnings history), semis-exposure cap under vol60 base.

## 2026-11-20 (run 44) - nominal share-price level and distance above the 252d low as conditioners of the vol60>=1.75% LIVE setup (own idea; no web source this run, run 43 was web). Script: lab_price.py
Rules: LIVE trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day; data through 2026-10-29), keep a signal only if the signal-day close satisfies the filter. Price quartiles of live trades: 72 / 135 / 250 USD. 8 variants tried (all reported; multiple-comparison discount applies).

| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| price >= 20 | 302 | 74.2 | 2.85 | 59.2 | 3.6 | 98 / 3.31 | 2.2/.87/1.78/4.74/2.51/3.34 |
| price >= 50 | 276 | 75.4 | 3.04 | 55.6 | 3.1 | 96 / 3.46 | 3.14/.87/1.74/4.62/2.64/3.39 |
| price >= 100 | 212 | 72.6 | 2.69 | 35.3 | 3.0 | 85 / 3.63 | 1.96/1.63/2.22/3.01/2.21/3.67 |
| price < 150 | 173 | 72.3 | 2.19 | 23.6 | 4.1 | 32 / 3.28 | 2.3/.22/1.11/4.15/1.53/2.86 |
| price < 300 | 263 | 74.1 | 2.71 | 49.7 | 4.1 | 73 / 2.85 | 2.29/.87/1.58/5.53/2.13/2.94 |
| 52w-low dist >= 50% | 206 | 74.3 | 3.22 | 46.8 | 4.0 | 65 / 4.73 | 2.95/0/1.46/5.8/2.42/5.66 |
| 52w-low dist >= 100% | 92 | 73.9 | 2.91 | 23.7 | 2.4 | 36 / 4.31 | 2.96/-/1.4/6.79/1.66/5.09 |
| 52w-low dist < 100% | 217 | 73.3 | 2.59 | 28.0 | 3.1 | 69 / 2.83 | 4.67/.87/1.4/3.71/2.32/2.86 |

Findings: no price tier lifts return; every filter shrinks the trade count and return (60.6 -> 55.6 best case) for at most a modest PF gain. Price >= 50 (PF 3.04, DD 3.1) mostly removes cheap-stock noise but its gain is a 2021 artifact (3.14 vs 2.41) and 2024 is slightly worse. "Far above the 52w low >= 50%" lifts PF (3.22) and L12 PF (4.73) but 2022 has zero PF (all trades lost) and return falls to 46.8; the >=100% bucket is the same effect with 92 trades. Stocks that have run far from their lows pull back better recently, but this is the same high-beta/semis concentration shown in run 41, not new information. Nothing passes the beat-on-return, last-12m and all-but-one-non-2022-year test.
Verdict: NOT a promotion candidate; nothing added to challenger.py. Remaining untested: TLT/HYG filters (not in cache), true PEAD (no earnings history), semis-exposure cap under vol60 base.

## 2026-11-20 (run 45) - depth of the regression-residual z inside the live zreg20<-1.5 setup, and a size tilt on it (own idea). Script: lab_zdepth.py
Rules: LIVE trades incl. zreg20<-1.5 (238 trades, data through 2026-10-29); bucket by z depth and test size x1.25/x1.5 when z<-2 (optionally x0.75 otherwise). 6 variants tried (multiple-comparison discount).
| Variant | Trades | Win % | PF | Ret % | Max DD % |
|---|---|---|---|---|---|
| LIVE | 238 | 78.6 | 4.41 | 63.6 | 2.5 |
| z in [-2.0,-1.5) | 125 | 79.2 | 3.97 | 26.3 | 2.0 |
| z in [-2.5,-2.0) | 95 | 74.7 | 3.33 | 18.6 | 1.7 |
| z < -2.5 | 56 | 75.0 | 3.24 | 10.4 | 2.5 |
| x1.25 if z<-2 | 238 | 78.6 | 4.38 | 74.5 | 2.8 |
| x1.5 if z<-2 | 238 | 78.6 | 4.36 | 86.1 | 3.2 |
| x1.25 if z<-2 else x0.75 | 238 | 78.6 | 4.35 | 64.7 | 2.6 |
Findings: deeper z is NOT better; PF and win rate fall with depth (3.97 -> 3.33 -> 3.24), so the filter is a threshold effect, not a dose-response. Tilting toward deeper z leaves PF flat/slightly lower; extra return is just extra exposure. Early (2021-23) and late (2024-26) halves agree (z<-2 PF 2.74 / 4.05 vs ref 2.99 / 5.25).
Verdict: NOT a promotion candidate; nothing added to challenger.py.

## 2026-11-20 (run 46) - CCI(14), Williams %R(14) and Keltner-depth conditioners of the vol60>=1.75% LIVE setup (web-seeded; sources https://www.quantifiedstrategies.com/williams-r-trading-strategy/ , https://quantifiedstrategies.substack.com/p/we-tested-williams-r-on-all-nasdaq - search snippets only, claims unverified). Script: lab_cci.py
Rules: LIVE trades (data through 2026-10-29); keep a signal only if the signal-day indicator passes. 9 variants tried (multiple-comparison discount applies). Quartiles: CCI -174/-132/-77, WR -96/-90/-74, Keltner depth (SMA20-close)/ATR20 0.54/1.28/1.79.
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| CCI14 < -100 | 209 | 75.1 | 3.39 | 41.4 | 2.5 | 63 / 2.67 | 12.1/-/2.32/5.4/3.22/2.1 |
| CCI14 < -150 | 138 | 76.1 | 3.83 | 28.4 | 1.3 | 39 / 2.79 | 9.13/-/3.2/8.19/3.45/2.22 |
| CCI14 >= -100 | 129 | 71.3 | 2.14 | 16.9 | 3.1 | 43 / 6.2 | .95/0/.99/2.82/1.32/15.35 |
| WR14 < -90 | 151 | 75.5 | 3.15 | 31.0 | 2.1 | 51 / 3.39 | 4.36/-/3.14/2.9/3.12/2.83 |
| WR14 < -97 | 71 | 76.1 | 2.28 | 11.3 | 1.6 | 24 / 2.83 | 2.02/-/2.17/1.25/-/1.46 |
| WR14 >= -90 | 200 | 74.5 | 2.63 | 29.3 | 3.6 | 61 / 3.58 | 1.89/.75/.92/7.1/1.57/4.52 |
| Keltner depth >= 1.5 ATR | 127 | 71.7 | 2.55 | 20.2 | 1.8 | 40 / 2.09 | 11.93/-/1.46/2.33/2.71/1.9 |
| Keltner depth >= 2.5 ATR | 15 | 53.3 | 0.77 | -0.6 | 1.3 | 7 / 0.55 | too few |
Findings: deeper oscillator readings raise PF slightly (CCI<-100 3.39) but cut return by a third (60.6 -> 41.4) and the last-12-month PF falls (3.37 -> 2.67), so it fails the beat-on-return and last-12m tests; the PF gain is mostly a 2021 artifact (12.1). Williams %R adds nothing beyond the live IBS/RSI2 selection. Extreme Keltner depth (>=2.5 ATR) is a falling knife (PF 0.77, n=15), consistent with the run 45 finding that deeper is not better. The web claim of high win rates for Williams %R is not reproduced as an edge over the live setup.
Verdict: NOT a promotion candidate; nothing added to challenger.py.

## 2026-11-20 (run 47) - 1-day idiosyncratic drop (stock return minus 60d-beta x SPY return on the signal day) and stock-vs-market divergence as conditioners of the vol60>=1.75% LIVE setup (own idea; run 30 tested only the 5d residual, run 32 only SPY direction; no web source this run, run 46 was web). Script: lab_idio1.py
Rules: LIVE trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day; data through 2026-10-29); keep a signal only if the signal-day feature passes. idio1 quartiles of live trades -2.59 / -1.51 / -0.55 %. 8 variants tried (multiple-comparison discount applies).

| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| idio1 < -2% | 128 | 67.2 | 2.19 | 19.0 | 3.0 | 50 / 4.5 | 1.62/.22/.77/4.4/.82/5.15 |
| idio1 < -4% | 36 | 72.2 | 3.69 | 9.4 | 0.9 | 15 / 4.59 | too few |
| idio1 >= -2% (market-driven) | 211 | 76.3 | 3.05 | 36.8 | 3.7 | 57 / 2.64 | 6.25/1.63/1.69/4.76/3.42/2.19 |
| idio1 >= -1% | 123 | 79.7 | 4.24 | 22.9 | 1.9 | 24 / 5.3 | 8.16/-/2.16/5.42/8.36/2.76 |
| stock<0 & SPY>0 (divergence) | 91 | 67.0 | 1.67 | 7.3 | 3.0 | 31 / 4.04 | .55/0/.58/3.47/.57/4.83 |
| SPY 1d < -0.5% (market-led) | 160 | 79.4 | 4.40 | 41.5 | 2.3 | 54 / 4.04 | 229.7/-/3.12/5.77/2.51/4.31 |
| stock 1d < -3% | 114 | 76.3 | 4.11 | 32.3 | 2.5 | 44 / 5.24 | 25.8/-/1.02/9.24/1.62/5.48 |
| stock 1d >= -1% | 75 | 74.7 | 2.23 | 6.6 | 1.6 | 20 / 3.59 | 1.37/-/.68/3.43/4.26/3.31 |

Findings: the weak side is clear: stock-specific (idiosyncratic) and divergence drops (stock down while SPY up) are the worst trades (PF 1.67-2.19, 2022/2023/2025 at or below 1) - consistent with news-driven drops continuing while market-wide washouts revert. The strong side (SPY down >0.5% on the signal day, PF 4.40, win 79.4%, DD 2.3) is the same information as run 30's SPY-day-IBS size tilt and the market-state timing of run 32, so it is not independent evidence. Every PF-raising filter cuts return by 30-60% (60.6 -> 41.5 best) and the 2021 PF values are artifacts of tiny samples; none passes beat-on-return. The only usable form would be a size tilt (up on SPY-down days, down on divergence days), which overlaps the existing run 30 PROMOTION CANDIDATE.
Verdict: NOT a promotion candidate; nothing added to challenger.py. Possible follow-up: check whether the divergence-day size-down adds anything on top of run 30's tilt.

## 2026-11-20 (run 48) - bullish outside / key reversal-day sleeve (web idea). Script: lab_revday.py
Source: https://www.pulse.bot/stock-trading/news/reversal-day-strategy-for-the-markets-1fbb2118-59a3-415b-8f16-28b75dbc8c47/ (search snippet only, not fetched; marketed backtest, unverified).
Rules: long at close when low < prior low AND close > prior high (outside reversal) [or key reversal: low<prior low, close>prior close and >open]; close>SMA200, SPY>200d, ATR%<6%, 3-day cooldown; exit close>SMA5 (or >prior high), hold 7, stop 4 ATR; simulator 10% x 12, 4/day. 6 variants tried (discount applies). Data through 2026-10-29.
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| outside rev, s200 | 1637 | 54.3 | 0.99 | -1.8 | 9.1 | 345 / 0.96 | 1.38/.62/.95/1.06/.87/.99 |
| + prior 3 down closes | 467 | 57.4 | 0.99 | -0.7 | 5.9 | 103 / 1.07 | 1.51/.51/.96/.96/.85/.99 |
| + vol60>=1.75 | 767 | 53.7 | 1.01 | 0.4 | 7.8 | 217 / 0.86 | 1.35/.72/1.61/.63/.95/.94 |
| + vol60>=1.75, exit prev high | 751 | 68.6 | 1.21 | 19.1 | 7.3 | 211 / 1.15 | 1.37/.77/1.68/.79/1.3/1.24 |
| + down3 + vol60>=1.75 | 194 | 59.3 | 1.39 | 6.1 | 3.1 | 55 / 0.91 | 1.51/.71/3.02/1.23/1.18/.94 |
| key reversal, vol60>=1.75 | 1989 | 61.4 | 1.12 | 25.3 | 12.6 | 549 / 1.29 | .91/.59/1.26/1.06/1.25/1.22 |
Combined with LIVE: every combination lowers PF (best: LIVE + down3 sleeve PF 2.26 vs 2.83, return 66.1 vs 60.6, L12 PF 2.26 vs 3.37) - the extra return is just extra exposure at lower quality.
Findings: the reversal-bar pattern carries no edge by itself (PF ~1.0 standalone); the live setup's edge comes from multi-day washout + vol + breadth, not a single reversal candle.
Verdict: NOT a promotion candidate; nothing added to challenger.py.

## 2026-11-20 (run 49) - structural stops (signal-day low / 5d low) and weekend-avoidance (Friday) exits on the vol60>=1.75% LIVE setup (own idea; no earlier run tested a price-structure stop or a weekend exit; no web source this run, run 48 was web). Script: lab_stop.py
Rules: LIVE = A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, exit close>prior high, hold 7, 10% x 12, 4/day, data through 2026-10-29. Variants replace the 4 ATR stop with max(entry-4ATR, low[signal day or 5d]-k ATR), or add a Friday-close exit (any Friday, or only if in profit). 6 variants tried (discount winners).
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| stop = signal-day low - 0 ATR | 377 | 34.2 | 1.68 | 22.5 | 3.1 | 122 / 1.47 | 1.04/.69/1.53/2.68/2.17/1.18 |
| stop = signal-day low - 0.5 ATR | 345 | 55.9 | 1.68 | 30.8 | 4.3 | 113 / 1.86 | 1.2/.36/1.41/2.43/1.64/1.67 |
| stop = signal-day low - 1 ATR | 324 | 67.3 | 1.86 | 38.7 | 5.7 | 105 / 1.74 | 2.3/.43/1.26/2.93/1.61/1.71 |
| stop = 5d low - 0.5 ATR | 345 | 55.9 | 1.66 | 29.9 | 4.3 | 113 / 1.85 | 1.16/.36/1.41/2.35/1.62/1.65 |
| exit any Friday close | 333 | 61.3 | 1.83 | 30.9 | 5.3 | 105 / 1.78 | 3.14/.69/1.25/2.11/1.58/1.95 |
| exit Friday close only if in profit | 312 | 76.9 | 2.93 | 54.5 | 4.5 | 101 / 3.17 | 4.13/.87/1.58/4.73/2.46/3.32 |
Findings: tight structural stops destroy the edge (the reversion needs room to retrace below the signal-day low before it bounces; win rate 34-56% vs 74%). Forced weekend flattening also hurts (PF 1.83). Friday-exit-if-profitable is the only near-neutral variant: PF 2.93 vs 2.83 (2021 4.13 vs 2.41) but return 54.5 vs 60.6, L12 PF 3.17 vs 3.37, 2023 and 2025 lower; it fails the return and last-12-months tests and the PF gain is within noise. The existing 4 ATR stop and prior-high exit look well placed.
Verdict: NOT a promotion candidate; nothing added to challenger.py.
Follow-ups still untested: TLT/IEF/GLD/HYG (not in bars cache), true PEAD (no earnings data), mean-reversion half-life per stock as selector, next run should be web.

## 2026-11-20 (run 50) - prior-trend quality (60d log-price R^2 / slope, measured on the 60 days ending 5 days before the signal) and MACD(12,26,9) histogram depth as conditioners of the vol60>=1.75% LIVE setup (web-seeded by search only: https://medium.com/@constandinou.antonio/quant-post-3-1-a-guided-path-into-mean-reversion-8b33b3c279e4 , snippet only, unverified; the OU half-life idea itself was already covered by autocorr/stockmem/ER runs). Script: lab_trendq.py
Rules: LIVE = A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, exit close>prior high, hold 7, stop 4 ATR, 10% x 12, 4/day, data through 2026-10-29. Each variant is a pure filter on live signals. 9 variants tried (discount winners).
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| prior60 R2 >= 0.5 | 230 | 73.0 | 2.90 | 46.7 | 3.5 | 79 / 4.00 | 3.16/1.60/1.36/4.93/2.01/4.25 |
| prior60 R2 < 0.5 | 94 | 75.5 | 1.99 | 8.7 | 2.2 | 24 / 1.91 | 1.45/0/1.42/4.95/1.80/1.95 |
| prior60 slope > 0.10 | 261 | 74.7 | 2.94 | 53.7 | 3.3 | 84 / 3.33 | 3.39/.87/1.82/4.38/2.58/3.17 |
| MACD hist/price < -0.5% | 231 | 77.5 | 3.40 | 50.4 | 2.1 | 73 / 3.04 | 4.99/-/2.40/4.54/3.78/2.51 |
| MACD hist/price < -1% | 134 | 74.6 | 2.93 | 27.7 | 2.1 | 54 / 3.38 | 4.93/-/2.00/2.74/2.83/3.03 |
| MACD hist/price >= -0.5% | 99 | 67.7 | 1.87 | 9.3 | 3.1 | 31 / 4.23 | 1.07/0/.56/6.43/.57/10.2 |
Findings: smooth prior uptrends (R2>=0.5) lift PF slightly (2.90 vs 2.83) and L12 PF (4.00) and turn 2022 positive, but return falls 60.6 -> 46.7 because capacity goes unused; 2023 and 2025 get worse, so it fails the return and all-but-one-year tests. MACD depth < -0.5% has the best PF (3.40) but return 50.4 vs 60.6, L12 PF 3.04 < 3.37, and its 2022 has no trades. Slope>0 alone is a no-op (only 13 trades removed). Trade-quality filters here trade return for PF; with 9 variants tried, a PF gain of this size is inside multiple-comparison noise.
Verdict: NOT a promotion candidate; nothing added to challenger.py.
Follow-ups still untested: TLT/IEF/GLD/HYG (not in bars cache), true PEAD (no earnings data). Next run should be own idea.

## 2026-11-20 (run 51) - information discreteness ("frog in the pan") of the pre-signal decline as conditioner of the vol60>=1.75% LIVE setup (web-seeded by search hit only: https://www3.nd.edu/~zda/Frog.pdf , Da/Gurun/Warachka; not fetched, unverified). Script: lab_infodisc.py
Rules: LIVE = A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, exit close>prior high, hold 7, stop 4 ATR, 10% x 12, 4/day, data through 2026-10-29. For a dip, ID_n = %up days - %down days over n=10/20 days (high = few big drops, "discrete"); mx_n = largest single down day / sum of all down days. Median splits, pure filters. 8 variants tried (discount winners); ties at the median make split counts overlap slightly.
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| id10 continuous half | 111 | 73.0 | 2.65 | 17.4 | 2.6 | 32 / 6.59 | 1.98/0/.70/6.78/.94/37.5 |
| id10 discrete half | 224 | 74.6 | 2.91 | 39.8 | 1.9 | 74 / 2.73 | 3.17/-/2.50/3.97/3.14/2.28 |
| id20 continuous half | 162 | 75.3 | 2.95 | 29.0 | 2.7 | 53 / 4.54 | 4.57/0/1.74/6.34/1.79/5.18 |
| id20 discrete half | 188 | 73.4 | 2.54 | 28.7 | 2.7 | 57 / 2.88 | 1.95/-/1.47/3.86/1.77/2.95 |
| mx10 one day dominates | 169 | 74.0 | 3.47 | 35.6 | 2.6 | 55 / 8.68 | 1.69/.87/1.69/7.17/2.6/7.6 |
| mx10 spread over days | 173 | 71.7 | 2.18 | 21.9 | 2.7 | 52 / 1.87 | 3.62/-/1.44/3.39/1.4/2.2 |
| mx20 one day dominates | 165 | 73.9 | 2.91 | 30.3 | 3.0 | 55 / 5.97 | 1.92/.87/.95/4.25/2.51/5.64 |
| mx20 spread over days | 175 | 73.1 | 2.50 | 26.1 | 2.9 | 56 / 2.20 | 3.08/-/1.67/6.3/1.82/2.43 |
Findings: the paper's prediction (discrete-information drops revert more) is not supported by the ID measure: id10 and id20 point in opposite directions, so it is noise. The only consistent pattern is mx10: when one big down day dominates the 10-day drop, PF 3.47 vs 2.18 (spread-out slides), L12 8.7 vs 1.9 - plausibly the same "capitulation/shock day" information as the earlier ATR-drop/gap runs. But it halves return (35.6 vs 60.6), 2021 and 2023 are no better than live, and it is one of 8 variants tried.
Verdict: NOT a promotion candidate; nothing added to challenger.py. Possible low-priority follow-up: mx10 as a size tilt (up when one day dominates), overlapping run 28/33 shock-day findings.

## 2026-11-21 (run 52) - per-stock mean-reversion half-life and variance ratio as selectors of the vol60>=1.75% LIVE setup (web-seeded by search hits only, not fetched, unverified: https://medium.com/@constandinou.antonio/quant-post-3-1-a-guided-path-into-mean-reversion-8b33b3c279e4 , https://arxiv.org/html/2412.12458v1). Script: lab_halflife.py
Rules: LIVE = A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, exit close>prior high, hold 7, stop 4 ATR, 10% x 12, 4/day, data through 2026-10-29. Half-life = AR(1) on log-price deviation from 20d SMA over the 252 days before the signal; variance ratio VR(q) = Var(q-day returns)/(q*Var(1-day)) over 252 days (VR<1 = stock historically mean-reverting). Pure filters on live signals. First pass 6 tertile variants; robustness pass 10 more (16 total, discount winners).
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| half-life low third | 112 | 75.9 | 3.67 | 23.0 | 2.3 | 45 / 4.1 | 2.03/-/1.17/23.2/2.78/4.2 |
| half-life mid third | 103 | 69.9 | 1.73 | 8.4 | 3.9 | 35 / 1.97 | 52.6/0/.71/5.16/1.75/1.37 |
| half-life high third | 103 | 71.8 | 2.90 | 18.9 | 1.9 | 27 / 4.9 | -/1.63/2.01/2.36/1.58/6.45 |
| VR(5) low third | 103 | 81.6 | 5.14 | 22.2 | 1.0 | 41 / 6.56 | 2.45/-/2.75/43.9/3.74/6.56 |
| VR(5) < 1.0 | 185 | 75.7 | 3.48 | 39.7 | 2.9 | 73 / 3.38 | 2.84/-/2.51/16.7/1.87/3.82 |
| VR(5) >= 1.0 | 124 | 71.0 | 2.03 | 13.9 | 3.3 | 30 / 3.59 | -/0/.85/2.54/2.38/3.07 |
| VR(3) < 1.0 | 154 | 74.7 | 2.92 | 23.2 | 2.6 | 56 / 4.5 | 2.46/1.89/1.53/6.21/1.71/4.31 |
| VR(10) < 1.0 | 200 | 73.5 | 2.56 | 31.9 | 4.5 | 75 / 2.89 | 2.78/-/1.25/6.93/1.89/2.94 |
| VR(5, 120d) < 1.0 | 200 | 75.5 | 2.86 | 35.5 | 2.2 | 65 / 2.88 | 1.73/-/2.41/10.61/1.82/3.44 |
Findings: half-life is non-monotonic (low 3.67 / mid 1.73 / high 2.90), i.e. noise. VR(5) low third (PF 5.14) looks striking but does not replicate across windows/horizons (VR(3)<0.95 PF 2.8, VR(10)<0.95 PF 2.64, 120d window PF 2.8); every filtered subset is dominated by 2024 (PF 7-44, tiny n), 2022 has no trades, and in every case total return falls (22-40% vs 60.6%) because capacity goes unused. VR>=1 is weaker (PF 2.03), so a mild direction exists (historically mean-reverting stocks revert a bit better) but it never beats the champion on return, and 1 winner of 16 variants is what chance alone produces.
Verdict: NOT a promotion candidate; nothing added to challenger.py.
Follow-ups still untested: TLT/IEF/GLD/HYG (not in bars cache), true PEAD (no earnings data), mx10 one-day-dominates as size tilt (run 51). Next run should be own idea.

## 2026-11-21 (run 53) - size tilt on mx10 (share of the 10-day drop caused by the single largest down day), follow-up of run 51 (own idea, no web source). Script: lab_mxtilt.py
Rules: LIVE = A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, exit close>prior high, hold 7, stop 4 ATR, 10% x 12, 4/day, data through 2026-10-29. Size multiplier hi if mx10 >= threshold else lo (PF is size-weighted, same method as runs 30/31). Median mx10 = 0.36, p75 = 0.44. 4 variants tried (discount winners).
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| 1.25x if mx>=med else 0.75x | 308 | 74.4 | 3.00 | 64.7 | 4.2 | 100 / 4.12 | 2.2/.87/1.7/5.03/2.65/4.01 |
| 1.5x if mx>=med else 0.5x | 308 | 74.4 | 3.19 | 68.7 | 4.0 | 100 / 5.2 | 2.01/.87/1.8/5.33/2.79/4.8 |
| 1.5x if mx>=p75 else 1.0x | 308 | 74.4 | 2.86 | 71.1 | 5.1 | 100 / 3.77 | 2.22/.98/1.51/5.0/2.45/3.86 |
| 1.0x if mx>=med else 0.5x | 308 | 74.4 | 3.06 | 46.4 | 3.1 | 100 / 4.44 | 2.13/.87/1.73/5.13/2.7/4.24 |
Split check (1.5/0.5 tilt): <=2023 PF 1.84 vs live 1.89 (return 8.9 vs 9.8): no help early. >=2024 PF 4.19 vs 3.48 (return 55.0 vs 46.4).
Findings: the tilt lifts PF, return and L12 on the full sample, but the whole gain sits in 2024-2026; in the early years (2021-2023) it is neutral to slightly negative and 2021 gets worse. That fails the choose-early/confirm-late discipline, the mx10 signal was selected from a run-51 median split on the same data, and it is a scaled-pnl approximation that ignores position-size caps. Same shock-day information as runs 28/33.
Verdict: NOT a promotion candidate; nothing added to challenger.py.
Follow-ups still untested: TLT/IEF/GLD/HYG (not in bars cache), true PEAD (no earnings data). Next run should be web (actually fetched pages, not search snippets).

## 2026-11-21 (run 54) - "signal-day close is the lowest close of N days" filter on the vol60>=1.75% live setup (lab_lown.py). Own idea.
Results (n / PF / return): close=10d low 254 / 3.01 / 50.1%; not 10d low 72 / 1.59 / 5.2%; close=20d low 97 / 2.07 / 11.4%; not 20d low 234 / 3.23 / 46.9%. The 40d/60d sets were too small and crashed the row printer (empty set, no 'alpha' key; not fixed, lab-only). Result: extra-deep new lows are not better (20d low is worse); 10d low is mostly the existing set. Return falls in every subset. Verdict: NOT a candidate; nothing added to challenger.py.

## 2026-11-21 (run 55) - 12-1 month momentum (close[i-21]/close[i-252]-1) as conditioner of the vol60>=1.75% live setup (web-seeded by search hits only, not fetched, unverified: https://mysimon.rochester.edu/novy-marx/research/RRLP.pdf , https://www.quantconnect.com/research/15367/short-term-reversal/). Script: lab_mom121.py
Rules: live setup without the zreg step (ref PF 2.96, 289 trades), split on 12-1 momentum at the median (0.379) and at 0. 4 variants tried.
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| ref | 289 | 74.4 | 2.96 | 58.6 | 4.3 | 100 / 3.37 | 3.69/.87/1.62/4.74/2.51/3.41 |
| mom >= median | 156 | 76.3 | 3.89 | 37.6 | 1.9 | 56 / 4.18 | 2.84/0/1.61/7.62/4.52/3.64 |
| mom < median | 151 | 72.2 | 2.14 | 17.2 | 3.3 | 48 / 2.79 | 44.9/-/1.55/2.11/1.53/3.44 |
| mom > 0 | 249 | 73.1 | 2.83 | 48.1 | 4.5 | 91 / 3.63 | 3.26/.87/1.22/4.64/2.36/3.64 |
| mom <= 0 | 46 | 80.4 | 3.97 | 7.4 | 0.8 | 11 / 2.02 | -/-/4.22/4.27/5.68/2.11 |
Findings: mild direction (winners-of-last-year dips revert better, PF 3.89 vs 2.14) but the filter halves trades and return (37.6 vs 58.6), 2021 and 2023 do not improve, 2022 has no trades; same pattern as runs 16/52. Not a candidate; nothing added to challenger.py.
Follow-ups untested: TLT/IEF/GLD/HYG (not in bars cache), true PEAD (no earnings data). Next run should be own idea.

## 2026-11-21 (run 56) - web fetch: "5-day mean reversion" (washout after a cascade of lower lows). Source (fetched): https://algomatictrading.substack.com/p/strategy-9-the-5-day-mean-reversion ; other search hits not fetched: https://quantifiedstrategies.substack.com/p/new-low-trading-strategy , https://strategyquant.com/blog/tuesday-reversal-strategy-tested-on-nasdaq-100-and-sp-500-stocks/
Result: page is paywalled after the overview, so no exact rules. Entry is "a close after a quick cascade of lower lows", exit is "signs of recovery" plus a hard time stop, with no thresholds given. Claimed (unverified) on Nasdaq-100 futures 2000-2025: 436 trades, win 67%, PF 1.58, max DD -10.7%, CAGR 4.95%.
Verdict: untestable as published. The cascade and new-low parts were already tested in run 33 (consecutive lower lows, N-day closing low) and run 54 (N-day low filter); the live setup has PF 2.83 against the claimed 1.58. No new backtest this run, nothing added to challenger.py.
Housekeeping: lab_lown.py crashes on the 40d/60d rows (empty subsets), lab-only and not fixed.
Next run: own idea, or a web page that is not paywalled (Quantpedia free pages, arXiv).

## 2026-11-21 (run 57) - SPY signal-day volume ratio (SPY vol / prior-20d avg) as filter and size tilt of the vol60>=1.75% live setup (own idea; no market-volume conditioner in runs 1-56, run 56 was web). Script: lab_spyvol.py
Rules: live setup (before zreg step), data through 2026-10-29. Median ratio on signal days 1.08. 8 variants tried (4 filters + 4 tilts; all correlated, same direction, so discount modestly). Tilt = PF-size-weighted like runs 30/31/53.
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| filter ratio>=1.08 | 163 | 76.1 | 3.27 | 32.3 | 2.4 | 53 / 3.27 | 6.75/-/2.36/4.09/2.21/3.65 |
| filter ratio<1.08 | 170 | 68.8 | 1.94 | 18.7 | 4.1 | 54 / 3.01 | 1.22/.12/.86/4.03/1.68/2.81 |
| filter ratio>=1.2 | 123 | 77.2 | 3.95 | 29.1 | 2.2 | 32 / 3.15 | 91/-/4.34/4.64/1.8/3.95 |
| tilt 1.25x if >=1.08 else 0.75x | 308 | 74.4 | 3.16 | 66.7 | 3.6 | 100 / 3.45 | 2.97/1.37/1.98/4.99/2.68/3.63 |
| tilt 1.5x/0.5x | 308 | 74.4 | 3.56 | 73.0 | 2.9 | 100 / 3.53 | 3.75/2.37/2.51/5.28/2.84/3.88 |
| tilt 1.5x if >=1.2 else 1.0x | 308 | 74.4 | 3.12 | 84.3 | 4.4 | 100 / 3.40 | 3.13/1.24/1.9/4.96/2.54/3.60 |
| tilt 1.0x/0.5x | 308 | 74.4 | 2.83->3.28 | 48.2 | 2.5 | 100 / 3.48 | 3.2/1.62/2.14/5.08/2.73/3.71 |
Split (1.5/0.5 tilt, threshold fixed from full-sample median): <=2023 PF 3.00 vs live 1.89 (ret 15.6 vs 9.8); >=2024 PF 3.84 vs 3.48 (ret 49.6 vs 46.4). Unlike run 53, the gain is present in the early years too, and every single year improves (2022 included).
Findings: dips taken on heavier-than-normal market volume (capitulation days) revert better. Dropping the low-volume signals cuts return, so use it as a size tilt, not a filter. Challenger (1.25x/0.75x, fixed threshold 1.1): PF 3.17, ret 66.2%, DD 3.6%, L12 PF 3.48, beats champion in 6/6 years (2.95/1.37/1.98/5.03/2.74/3.59). Caveats: scaled-pnl approximation ignoring position caps; 2026 not sealed in this framework; threshold near the in-sample median; overlaps in spirit with the SPY-IBS and dispersion tilts (market-stress proxies), so stacking probably adds little: not tested.
Verdict: PROMOTION CANDIDATE (as a size rule, same class as runs 30/52). Added to challenger.py as "lab run57". Live files untouched.
Follow-ups: correlation with run30/52 tilts and stack of all three; true PEAD / TLT/HYG still impossible (no data). Next run should be web (fetch a non-paywalled page).

## 2026-11-21 (run 58) - stack / vote of the three market-state size tilts (dispersion pct>=0.5, SPY IBS<0.3, SPY volume ratio>=1.1) on the vol60>=1.75% live setup. Web seed: search hit only, not fetched, unverified: https://alphaarchitect.com/how-volatility-and-turnover-affect-return-reversals/ . Script: lab_tiltstack.py
Rules: live setup before the zreg step (308 trades); each trade gets a 1.25x/0.75x multiplier per flag; flags count per trade: 0 flags 124, 1 flag 210, 2 flags 196, 3 flags 108. 8 variants tried (each also shown normalised to mean multiplier 1 so extra leverage is not mistaken for edge). Tilts are PF-size-weighted approximations ignoring position caps.
| Variant | Mean mult | Win % | PF | Ret % | Max DD % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 1.00 | 74.4 | 2.83 | 60.6 | 4.3 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| disp only (run52) | 1.00 | 74.4 | 3.14 | 70.3 | 3.9 | 3.76 | 2.93/.87/1.78/5.30/2.58/3.73 |
| SPY IBS only (run30) | 1.00 | 74.4 | 3.25 | 67.5 | 3.3 | 3.70 | 2.96/.95/2.18/5.20/2.87/3.49 |
| SPY vol only (run57) | 0.97 | 74.4 | 3.17 | 66.2 | 3.6 | 3.48 | 2.95/1.37/1.98/5.03/2.74/3.59 |
| stack disp x ibs (run31) | 1.01 | 74.4 | 3.63 | 79.2 | 3.0 | 4.17 | 3.74/.95/2.44/5.85/2.90/3.94 |
| stack all three (multiplied) | 1.00 | 74.4 | 4.05 | 87.8 | 2.8 | 4.33 | 4.37/1.45/3.08/6.24/3.05/4.23 |
| vote 0.5+0.25k | 0.86 | 74.4 | 3.48 | 62.0 (74.8 normalised) | 2.7 | 3.86 | 3.45/1.16/2.31/5.55/2.89/3.76 |
| vote 0.75+0.25k | 1.11 | 74.4 | 3.32 | 82.2 (71.5 norm.) | 3.8 | 3.74 | 3.17/1.08/2.12/5.35/2.80/3.68 |
| 1.5x if >=2 flags else 0.75x | 1.11 | 74.4 | 3.49 | 85.3 (74.6 norm.) | 3.4 | 4.05 | 3.42/1.74/2.15/5.18/3.15/3.85 |
Split, stack all three normalised to mean 1: <=2023 PF 3.52 vs live 1.89 (ret 18.7 vs 9.8); >=2024 PF 4.29 vs 3.48 (ret 57.7 vs 46.4). Every year improves and the stack is monotonic in the number of flags, with normalisation changing almost nothing (so it is not just leverage).
Findings: the three flags are different views of the same thing (a washed-out, high-volume, wide-dispersion market day) but they are not redundant: stacking beats every single tilt in every year, including 2022 (PF 1.45, the first time that year clears 1). Caveats: all three thresholds were picked in-sample on this same trade set (runs 30, 52, 57), so the stack carries three rounds of selection; flags correlate; the scaled-PnL approximation ignores caps and a 1.25^3 = 1.95x top size is above what 10% x 12 sizing could hold (3 flags = 108 trades get 1.95x, 0 flags = 124 get 0.42x); 2026 is not sealed. Treat as direction (more market stress -> bigger size), not as a precise PF of 4.
Verdict: PROMOTION CANDIDATE (size rule, strongest of the tilt family; the vote version 0.5+0.25k is the more conservative form, PF 3.48 / DD 2.7%). Added to challenger.py as "lab run58" (multiplied stack). Live files untouched. The daily improvement task should prefer a capped version (e.g. 0.5x to 1.5x) if it ever promotes this.
Follow-ups: a capped stack (clip multiplier 0.5-1.5) through the real portfolio simulator with position caps; true PEAD / TLT/HYG still impossible (no data). Next run should be own idea.

## 2026-11-21 (run 59) - CAPPED version of the run-58 three-tilt stack (multiplier clipped), follow-up to run 58. Own idea (no web this run; runs 56-58 were web-seeded). Script: lab_tiltcap.py
Rules: live vol60>=1.75% setup before zreg (308 trades). Multiplier = product of three 1.25x/0.75x flags (disp pct>=0.5, SPY IBS<0.3, SPY vol ratio>=1.1), clipped. PF-size-weighted approximation (not the real simulator with position caps). 4 variants tried; thresholds were chosen in-sample in runs 30/52/57, so selection bias remains.
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| uncapped stack (run 58) | 308 | 74.4 | 4.05 | 87.8 | 2.8 | 4.33 | 4.37/1.45/3.08/6.24/3.05/4.23 |
| clip 0.5-1.5 | 308 | 74.4 | 3.70 | 73.5 | 2.7 | 4.10 | 3.79/1.45/2.53/5.69/3.05/3.94 |
| clip 0.6-1.6 | 308 | 74.4 | 3.65 | 77.1 | 2.9 | 4.10 | 3.63/1.45/2.45/5.62/2.99/4.01 |
| clip 0.75-1.25 | 308 | 74.4 | 3.29 | 67.7 | 3.4 | 3.84 | 3.08/1.36/1.99/5.09/2.91/3.74 |
| 3-level 0.75/1.0/1.5 by flag count | 308 | 74.4 | 3.26 | 74.7 | 3.7 | 3.65 | 3.02/.87/2.13/5.46/2.62/3.69 |
Split (clip 0.5-1.5, normalised to mean 1): <=2023 PF 2.98 vs live 1.89 (ret 16.1 vs 9.8); >=2024 PF 4.08 vs 3.48 (ret 54.4 vs 46.4).
Placebo (2000 shuffles of the multipliers across trades, same normalisation): median PF 2.86, p95 3.09, p99 3.18, real 3.31 (live 2.86), so the ordering of the multipliers beats random assignment at >99%, though this does not remove the in-sample threshold selection.
Findings: capping keeps most of the gain (PF 3.70 vs 4.05, return 73.5 vs 87.8, DD 2.7) and still beats the live setup in all six years, including 2022 (1.45). Max size 1.5x of a 10% slot is 15%, within a plausible cap. Same caveats as run 58: in-sample thresholds, scaled-PnL approximation, 2026 not sealed.
Verdict: PROMOTION CANDIDATE (the more deployable form of the run-58 stack; prefer this over the uncapped one). Added to challenger.py as "lab run59" (verified through challenger.py: PF 3.7 / ret 73.5). Live files untouched. Real position-cap simulation remains untested.
Next run: web (fetch a non-paywalled page, e.g. Quantpedia free page or arXiv).

## 2026-11-21 (run 60) - web check (no testable rules) + run-59 capped size stack through an exposure-cap simulator. Script: lab_capsim.py
Web: fetched https://alphaarchitect.com/what-drives-momentum-and-reversal/ (Barardehi/Bogousslavsky/Muravyev, day vs night signals). Summary page only: no lookbacks, breakpoints or returns given, and it contradicts itself on overnight reversal. Intraday reversal / overnight-no-reversal was already tested in runs 18 and 30 (lab_ovnintra.py). Nothing new to backtest; unverified.
Own test (follow-up named in runs 58/59): take the 308 live vol60>=1.75% trades actually selected by the portfolio simulator (10% x 12, 4/day), size each by base 10% x multiplier, compounding at exit, with a total-exposure cap (entries scaled down to the remaining room, skipped if <2%). 15 variants (5 sizings x 3 caps), all on the same trades.
| Sizing | Cap | Ret % | Max DD % | PF | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|
| flat 10% (live) | any | 60.6 | 4.3 | 2.83 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| clip 0.5-1.5 | none/120/100 | 73.5 | 2.7 | 3.70 | 4.10 | 3.79/1.45/2.53/5.69/3.05/3.94 |
| clip 0.5-1.5 normalised to mean 1 | none/120/100 | 81.3 | 2.9 | 3.70 | 4.10 | same |
| clip 0.75-1.25 | any | 67.7 | 3.4 | 3.29 | 3.84 | 3.08/1.36/1.99/5.09/2.91/3.74 |
| uncapped stack | 120 / 100 | 87.8 / 86.1 | 2.8 | 4.05 / 4.00 | 4.33 / 4.21 | 4.37/1.45/3.08/6.24/3.05/4.23 |
Peak concurrent exposure: flat 80% of equity; clip 0.5-1.5 90.5%. Extra caps at 80% (ret 71.7, PF 3.65) and 60% (ret 69.0, PF 3.57, 4 trades skipped) cost little.
Findings: position/exposure caps do not bind (a 120% or 100% cap changes nothing for the clipped stack), so the run-59 approximation holds in a cap-aware simulator: clip 0.5-1.5 gives PF 3.70, return 73.5 vs 60.6, DD 2.7 vs 4.3, better in all six years incl. 2022. Remaining caveats unchanged: the three thresholds were chosen in-sample on these trades (runs 30/52/57), 2026 not sealed, and the sizer ignores real cash/margin and fill effects.
Verdict: confirms the run-59 PROMOTION CANDIDATE (clip 0.5-1.5); already in challenger.py as "lab run59", no change. Live files untouched.
Next run: own idea (this one was web + validation), or a non-paywalled web page with explicit rules.

## 2026-11-22 (run 61) - WALK-FORWARD audit of the run-58/59 three-tilt size stack (own idea; web was run 60). Script: lab_wftilt.py
Rules: live vol60>=1.75% setup before zreg (638 trades in the raw generator list incl. pre-simulator overlap, 261 in 2023-26). Each test year 2023..2026, the three flag thresholds (dispersion pct {.3-.7}, SPY IBS {.2-.5}, SPY vol ratio {.9-1.3}) are re-fitted on ONLY earlier years (objective: single-tilt PF, 1.25x/0.75x), then applied as the clip 0.5-1.5 stack to that year. Chained out-of-sample path. Trials: 14 grid cells x 4 folds, one reported path. PF/return from the scaled-PnL approximation (caps shown not to bind in run 60).
| Variant (2023-26 only) | Trades | Win % | PF | Ret % | Max DD % | L12 PF | PF 2023/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE flat | 261 | 74.7 | 3.00 | 53.0 | 4.3 | 3.39 | 1.72/4.70/2.51/3.44 |
| walk-forward clip 0.5-1.5 | 261 | 74.7 | 3.67 | 60.0 | 2.9 | 3.65 | 2.93/5.91/2.61/3.95 |
| walk-forward, normalised to mean multiplier 1 | 261 | 74.7 | 3.67 | 62.9 | 3.0 | 3.65 | same |
| fixed in-sample thresholds (.5/.3/1.1) clip 0.5-1.5 | 261 | 74.7 | 3.83 | 61.6 | 2.7 | 4.13 | 2.86/5.63/3.05/3.98 |
Chosen thresholds (disp, ibs, vol) per test year: 2023 (.3,.4,1.2); 2024 (.3,.2,1.2); 2025 (.3,.4,1.2); 2026 (.6,.2,1.2). Mean multiplier 0.96.
Findings: with thresholds chosen only from the past, the stack still beats flat sizing in every test year (PF 3.67 vs 3.00, DD 2.9 vs 4.3, last-12m PF 3.65 vs 3.39), and gives up only a little to the in-sample thresholds (3.83). The fitted thresholds are stable in direction (dispersion low-to-mid, IBS low, volume ratio 1.2 every year), so the effect is not a product of the exact in-sample cut-offs. Weaknesses: the 2023 fit window holds only ~89 trades (2022 has 7), so 2023's gain (1.72 -> 2.93) comes from a weakly fitted model; return gain is modest (60.0 vs 53.0) because the clip limits upside; 2022 (the weak year) cannot be audited this way; 2026 is not sealed. The three market-state flags remain correlated, so treat the size rule as direction, not a precise PF of ~3.7.
Verdict: supports the existing run-59 PROMOTION CANDIDATE (clip 0.5-1.5 stack); nothing new added to challenger.py (already tracked as "lab run59"). Live files untouched.
Follow-ups: true PEAD / TLT / HYG still impossible (no data). Next run should be web (fetch a non-paywalled page with explicit rules).

## 2026-11-22 (run 62) - SPY drawdown from its N-day closing high as filter / size tilt of the vol60>=1.75% live setup (own idea; web search this run returned only Quantified Strategies SPY-index pages with no stock-level rules: https://quantifiedstrategies.substack.com/p/the-classical-mean-reversion-strategy, unfetched, unverified). Script: lab_spydd.py
Rules: live vol60>=1.75% setup before zreg (308 trades); signal-day SPY close / max(SPY close, last N days) - 1 for N = 20, 60, 120; filter at -2/-4/-6% and 1.25x/0.75x size tilt. 19 variants tried (discount lucky ones).
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| only SPY dd20 <= -2% | 127 | 74.8 | 3.56 | 29.8 | 3.0 | 4.46 | n/a(few)/-/1.47/6.12/1.90/7.53 |
| only SPY dd20 <= -4% | 36 | 77.8 | 4.16 | 6.6 | 0.6 | 4.34 (n=7) | 36.5/-/4.56/5.45/1.73/3.92 |
| only SPY dd120 <= -4% | 41 | 80.5 | 4.70 | 7.7 | 0.6 | 4.34 (n=7) | 36.5/-/5.16/7.09/2.23/3.92 |
| complement dd20 > -2% | 194 | 73.2 | 2.28 | 25.2 | 3.5 | 2.74 | 1.59/0/1.56/4.15/2.53/2.32 |
| size tilt dd20<=-2% 1.25/.75 | 308 | 74.4 | 3.11 | 63.3 | 3.7 | 3.63 | 2.94/1.45/1.78/4.90/2.51/4.00 |
| size tilt dd60<=-4% 1.25/.75 | 308 | 74.4 | 2.95 | 48.1 | 3.2 | 3.49 | 2.69/.87/1.80/4.79/2.46/3.47 |
Findings: signals taken when SPY is already down >=2% from its 20d high have higher PF (3.56 vs 2.28) in every year with enough trades, but filtering halves the return (29.8 vs 61.7), and the deep-drawdown buckets are tiny (36-41 trades, 7 in the last 12 months). As a size tilt it (PF 3.11) is no better than the existing single tilts (disp 3.14, SPY IBS 3.25, vol ratio 3.17) and well below the run-59 stack, and 2022 is only fixed by dd20 (1.45), likely because it overlaps the same washed-out-market information as those flags (not tested for overlap this run). Treat as a fourth view of the same market-stress effect, not a new edge.
Verdict: no promotion, not added to challenger.py (redundant with run 58/59 flags; only direction confirmed: more market stress -> better reversion). Live files untouched.
Next run: web (fetch a page with explicit stock-level rules); optionally test whether dd20 adds anything on top of the run-59 stack.

## 2026-11-22 (run 63) - SPY 20d drawdown (<=-2%) as a 4th flag on the run-59 clipped 3-tilt stack (own idea; follow-up to run 62). Script: lab_ddstack.py
Rules: live vol60>=1.75% setup before zreg (308 trades); multiplier = product of 1.25/0.75 per flag, clipped 0.5-1.5. 2 variants (x2 normalisation).
| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 2.32 | 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| 3-tilt clip | 308 | 74.4 | 3.79 | 74.8 | 2.7 | 2.45 | 4.13 | 3.79/1.45/2.86/5.63/3.05/3.98 |
| 4-tilt (+dd20) clip | 308 | 74.4 | 3.95 | 73.1 | 2.4 | 2.41 | 4.33 | 3.99/2.41/2.98/5.49/3.19/4.35 |
Findings: the dd20 flag overlaps the other three (53-65% co-occurrence), PF +0.16 but return and Sharpe are slightly lower, 2022 gain (1.45 -> 2.41) rests on few trades; 2024 is worse. Not an independent improvement.
Verdict: no promotion, not added to challenger.py. Live files untouched.

## 2026-11-22 (run 64) - "falling knife" conditioners: stock's 20d return and age of the decline (days since 60d closing high) on the vol60>=1.75% live setup (own idea; web search for stock-level pullback rules returned only generic pages, e.g. https://www.pulse.bot/stock-trading/news/buy-weakness-win-big-the-5-day-low-trading-strategy-89cc6501-8f84-4450-99be-3ca7240658ad/ and https://quantpedia.com/testing-an-ai-assisted-research-workflow-for-multi-asset-pullback-strategy-discovery/, unfetched, no testable rules). Script: lab_age.py
Rules: live setup before zreg (308 trades). Filters on signal day: age = days since 60d closing high (<=5/10/20/30); 20d return (> -3/-5/-7.5/-10%); size tilts. 21 variants tried (discount lucky ones).
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| 20d ret > -5% | 275 | 75.6 | 3.35 | 57.8 | 3.6 | 4.56 | 2.81/.87/1.76/5.28/2.78/5.44 |
| 20d ret <= -5% (removed) | 49 | 61.2 | 1.33 | 2.6 | 2.2 | 1.36 | 1.53/-/.77/1.96/.56/1.36 |
| age <= 20 | 276 | 75.0 | 3.18 | 61.4 | 3.6 | 3.63 | 3.33/.87/1.85/5.51/2.39/3.79 |
| age > 20 (removed) | 37 | 67.6 | 0.85 | -0.8 | 2.5 | 0.98 | .42/-/.27/2.13/-/.96 |
| 20d > -5% & age <= 20 | 253 | 75.1 | 3.36 | 54.4 | 2.9 | 4.42 | 2.67/.87/1.92/5.45/2.66/5.22 |
| size 1.25x if 20d > -5% else 0.5x | 308 | 74.4 | 3.14 | 78.6 | 4.9 | 3.97 | 2.61/.87/1.81/4.92/2.66/4.34 |
| size 0.5x if 20d <= -5% else 1x | 308 | 74.4 | 3.09 | 59.6 | 4.0 | 3.85 | 2.57/.87/1.79/4.88/2.64/4.15 |
Split: <=2023 PF 2.06 vs 1.96 live; >=2024 PF 4.30 vs 3.48.
Findings: signals on stocks already down >5% over 20 days (49 trades) or whose high is >20 days old (37 trades) are the weak ones (PF 1.33 / 0.85): the reversion works on sharp dips inside an intact short-term trend, not on slow bleeds. The filter is better than live in every year with data (2022 unchanged), but as a filter total return falls slightly (57.8 vs 61.7), and the effect rests on ~50 trades chosen from 21 variants, so the exact -5% cut is probably lucky; 2026 not sealed. As a size tilt it (PF 3.14) is on par with the existing single tilts (3.14-3.25) and was not stacked with the run-59 stack.
Verdict: no promotion, not added to challenger.py. Direction (avoid slow-bleed names) is the only takeaway. Live files untouched.
Next run: optionally test whether the 20d-return flag adds to the run-59 clipped stack; otherwise web with a fetchable rule page (WebFetch not directly available this run, search only).

## 2026-11-22 (run 65) - EWMA (RiskMetrics) volatility forecast as replacement/addition for the vol60>=1.75% filter (web-seeded). Script: lab_ewma.py
Source (fetched): https://setup4alpha.substack.com/p/low-drawdown-nasdaq-mean-reversion - says only "EWMA-based volatility forecast" + close>SMA200 + a Connors/Alvarez condition + limit entries; no parameters, results only in images, paid rules; unverified. Other search hits not fetched (low-volume pullback pages, Quantified Strategies new-low/RSI-drop pages; volume and N-day-low ideas already tested in runs 6, 54).
Rules: live trade list WITHOUT the vol filter (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, hold 7, stop 4 ATR, 10% x 12, 4/day); filter by EWMA vol of daily returns (lambda .94 / .97, 250d seed) at the signal close. 13 variants tried (discount lucky ones).
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref vol60>=1.75 | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| EWMA.94 >=1.75 | 284 | 74.6 | 2.95 | 57.1 | 4.6 | 93 / 4.02 | 3.54/.57/1.69/3.82/2.17/4.52 |
| EWMA.94 >=2.0 | 218 | 74.8 | 3.23 | 51.2 | 4.2 | 72 / 4.13 | 6.89/.87/1.41/4.36/2.31/4.96 |
| EWMA.97 >=1.75 | 303 | 75.9 | 3.00 | 63.6 | 4.4 | 98 / 3.63 | 3.88/.87/1.60/4.83/2.21/3.78 |
| EWMA.97 >=2.0 | 226 | 74.8 | 3.18 | 51.7 | 4.7 | 71 / 3.95 | 3.63/.87/1.56/4.44/2.76/4.66 |
| EWMA.94 >=1.5 | 368 | 71.7 | 2.37 | 58.2 | 4.8 | 112 / 2.98 | 2.65/.31/1.67/2.90/1.98/2.92 |
| vol60>=1.75 & vol falling (EWMA94<vol60) | 218 | 74.8 | 2.75 | 36.0 | 3.4 | 64 / 2.91 | 1.23/-/1.63/6.62/4.89/2.30 |
| vol60>=1.75 & vol rising | 112 | 71.4 | 2.90 | 21.1 | 2.2 | 40 / 4.40 | 14.3/.12/1.17/2.62/1.52/7.14 |
(other rows: EWMA.94>=2.25 n155 PF3.35 ret39.7; EWMA.97>=2.25 n179 PF3.41 ret44.8; vol60&EWMA94>=1.5/2.0 n296/213 PF2.87/3.20.)
Findings: EWMA.97>=1.75 is essentially the same filter as vol60>=1.75 (303 vs 308 trades, PF 3.00 vs 2.88, return 63.6 vs 61.7) and is worse in 2023 and 2025, better in 2021 and 2026; a rewording, not a new edge. Higher thresholds raise PF only by cutting return (51 vs 62), the same trade-off as the vol60 threshold walk-forward (run 36). Rising vs falling vol split is erratic across years (2021 14.3 vs 1.2; 2024 2.6 vs 6.6). Nothing beats live on PF, return, L12 and all-but-one year together.
Verdict: no promotion, not added to challenger.py. Live files untouched. Next: web run should fetch a page with explicit rules (Algomatic/Quantified Strategies pages with numbered strategies), or test whether the run-64 20d-return flag adds to the run-59 clipped stack.

## 2026-11-22 (run 66) - run-64 "20d return > -5%" flag stacked on the run-59 clipped 3-tilt stack (own idea; no web this run, run 65 was web). Script: lab_ret20stack.py
Rules: live vol60>=1.75% setup before zreg (308 trades); multiplier = product of 1.25/0.75 per flag (disp rank>=.5, SPY IBS<.3, SPY vol ratio>=1.1, optional 4th: stock 20d ret > -5%), clipped 0.5-1.5. 3 variants (x2 normalisation). The -5% cut was itself picked among 21 variants in run 64, so every gain here is optimistic.
| Variant | Trades | PF | Ret % | Max DD % | Sharpe | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 2.88 | 61.7 | 4.3 | 2.32 | 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| 3-tilt clip | 308 | 3.79 | 74.8 | 2.7 | 2.45 | 4.13 | 3.79/1.45/2.86/5.63/3.05/3.98 |
| 4-tilt (+r20>-5%) | 308 | 3.82 | 85.6 | 3.1 | 2.54 | 4.44 | 3.53/1.45/2.68/5.84/3.14/4.31 |
| 3-tilt, zero size if r20<=-5% | ~259 effective | 4.40 | 66.0 | 2.3 | 2.69 | 5.25 | 3.96/1.45/3.07/6.25/3.70/5.63 |
Findings: r20 flag overlaps the others 43-51%. As a 4th tilt: PF flat (3.82 vs 3.79), return up (85.6 vs 74.8) mostly from larger average size (mean mult 1.06 vs 0.94; normalised return 78.8 vs 80.8 is no better), 2021/2023 slightly worse. As a hard filter on the stack: PF 4.40, Sharpe 2.69, L12 PF 5.25, better than the 3-tilt stack in every year, but un-normalised return falls (66.0 vs 74.8) because 49 trades are removed; the normalised figure (86.4) is just leverage. Gain rests on the in-sample -5% cut.
Verdict: no promotion, not added to challenger.py. Mildly supportive evidence that avoiding slow-bleed names is real, but wait for forward data (2026 not sealed). Live files untouched.
Next run: web (fetch a page with explicit stock-level rules).

## 2026-11-22 (run 67) - signal-day opening gap (vs prior close / prior low, scaled by vol60) and "open above SMA20" as conditioners of the vol60>=1.75% live setup (web-seeded). Script: lab_gapday.py
Source (fetched): https://www.quantrocket.com/blog/buy-or-sell-down-gaps/ (Sep 2020, 2014-2020 minute data, Zipline): buying gap-downs (open < prior low - 1 std, top-decile dollar volume, prior close > SMA20) loses intraday; small gaps with the open still above SMA20 recover, large gaps break the trend; claims are chart-only, no costs, unverified, different horizon (intraday). Also searched, paywalled/not testable: https://concretumgroup.substack.com/p/identifying-stocks-to-fade . Translation to daily bars: gap = open[i]/close[i-1]-1 on the SIGNAL day, z = gap/vol60.
Rules: live setup before zreg (308 trades, same simulator 10% x 12, 4/day). 17 variants tried (discount lucky ones).
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| gap z <= -1.0 | 44 | 77.3 | 4.65 | 9.9 | 0.8 | 16 / 10.27 | -/-/.43/10.6/1.19/13.8 |
| gap z <= -0.5 | 118 | 78.0 | 3.96 | 26.4 | 2.0 | 39 / 4.57 | -/0/1.33/7.63/2.00/4.67 |
| gap z > -0.5 | 222 | 70.7 | 2.14 | 28.9 | 3.7 | 67 / 2.61 | 1.65/1.89/1.59/3.51/1.82/2.44 |
| gap z > -1.0 (drop deepest gaps) | 281 | 73.3 | 2.56 | 48.0 | 4.9 | 89 / 2.93 | worse than live |
| open < prior low | 152 | 74.3 | 3.00 | 25.8 | 2.4 | 50 / 2.33 | 22.0/-/1.34/8.88/1.42/2.79 |
| open >= prior low | 189 | 73.0 | 2.45 | 30.5 | 3.7 | 55 / 5.20 | 1.65/.12/1.52/3.12/2.82/4.51 |
| open > SMA20 (trend intact) | 108 | 75.0 | 3.35 | 23.8 | 2.4 | 34 / 8.35 | 1.38/0/1.61/9.63/1.60/18.7 |
| open <= SMA20 | 228 | 73.7 | 2.48 | 33.8 | 3.2 | 69 / 2.36 | 4.50/-/1.42/3.31/2.71/2.05 |
| gap >= 0 | 106 | 71.7 | 2.09 | 13.3 | 2.3 | 34 / 15.15 | 1.03/.28/1.72/1.48/3.15/8.34 |
| intraday o->c < 0 | 277 | 73.6 | 2.80 | 55.0 | 4.2 | 92 / 3.36 | ~live |
(buckets overlap/partition the same 308 trades; subsets are not additive in the simulator.)
Findings: the web claim (small gaps recover, big gaps keep falling) is NOT supported on daily signal-day gaps: the deeper the signal-day gap-down in vol units, the HIGHER the PF (gap z<=-0.5: PF 3.96 vs 2.14 for the rest), the opposite direction of the source, but returns halve and the deep buckets are small (15-44 trades) and erratic by year (2022 PF 0, 2023 0.43-1.33). Other splits flip sign between full sample and last 12 months (gap>=0: PF 2.09 full, 15.2 L12; open<prior low: 3.0 full, 2.3 L12), the signature of noise. Nothing beats live on PF, return, L12 and all-but-one year together. The effect, if any, is another view of "sharp, capitulating drop reverts better", already captured by zreg/vol60.
Verdict: no promotion, not added to challenger.py. Live files untouched.
Next run: own idea (stock/market cross-section not yet tried: e.g. exit timing by days-in-trade pnl, or a non-reversion family).

## 2026-11-22 (run 68) - stock relative strength vs SPY (20d/60d/120d) and 60d up-day share as conditioners of the vol60>=1.75% live setup (own idea; no web this run, run 67 was web). Script: lab_rs60.py
Rules: live setup before zreg (308 trades, same simulator 10% x 12, 4/day); signal-day stock N-day return minus SPY's N-day return (N = 20, 60, 120), and share of up-closes in the last 60 days; split into terciles of the 308 trades, plus rs60 > 0 / > -5%. 21 variants tried (discount lucky ones). Terciles overlap-free per metric but not additive across metrics.
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| rs20 top third | 123 | 74.8 | 3.14 | 23.2 | 2.3 | 41 / 5.31 | 4.75/.26/1.30/5.18/1.20/10.1 |
| rs60 top third | 123 | 77.2 | 3.83 | 33.5 | 2.6 | 46 / 5.27 | n/a/-/1.90/3.83/1.94/7.91 |
| rs60 bottom third | 116 | 69.8 | 1.57 | 7.2 | 3.0 | 24 / 1.49 | .53/0/1.11/3.71/3.94/1.56 |
| rs120 top third | 122 | 76.2 | 3.78 | 36.1 | 2.0 | 47 / 5.15 | 3.41/.22/2.42/7.52/1.94/7.26 |
| up-day share top third (>0.55) | 92 | 75.0 | 4.89 | 23.0 | 0.9 | 30 / 6.07 | 4.41/-/2.79/5.26/6.06/4.85 |
| up-day share bottom third (<=0.50) | 129 | 70.5 | 1.71 | 11.1 | 3.4 | 41 / 1.97 | 1.82/0/1.49/2.97/.71/2.64 |
| rs60 > 0 (removes 45) | 263 | 74.5 | 2.84 | 53.4 | 4.2 | 85 / 3.48 | ~live |
Findings: dip-buys in stocks that have been stronger than SPY over 60-120 days, and whose last 60 days had many up-closes (steady uptrend, sharp dip), revert better (PF 3.8-4.9 vs 1.6-1.7 for the weakest third). This agrees with runs 64/66 (slow-bleed names are the weak ones) rather than adding a new edge, and run 16 already tested 126d momentum. Caveats: terciles of ~120 trades, thresholds chosen from the sample; as filters each keeps only 30-40% of the return (23-36% vs 61.7%) so the PF gain is bought by dropping trades; the best-looking cut (up-share top third, PF 4.89, DD 0.9) is the max over 21 variants and 2022 has no trades there; rs60 > 0 alone does nothing (PF 2.84). 2026 not sealed.
Verdict: no promotion, not added to challenger.py. Direction (prefer steady-uptrend names) is consistent with runs 64/66; could be tested as a size tilt on the run-59 stack once forward data accumulates. Live files untouched.
Next run: web (fetch a page with explicit stock-level rules).

## 2026-11-22 (run 69) - "Capitulation Stretch Reversion" sleeve (web idea). Script: lab_capstretch.py
Source: https://in.tradingview.com/script/WWuTjyDx-Capitulation-Stretch-Reversion-Jayadev-Rana/ (fetched; claimed SPY daily PF ~1.67, ~67% win, in-sample, unverified). A second page (quantifiedstrategies 3-days-down overnight) was paywalled, rules not readable.
Rules: close>SMA200, SPY>200d, ATR%<6%; bar i-1 closed >= k ATR below EMA5 after N consecutive lower closes; enter at close of bar i if it closes up; exit close>SMA5 (EMA5 proxy), stop 3 ATR, hold 10 (last two variants: prior-high exit, hold 7, stop 4 ATR); 3-day cooldown; simulator 10% x 12, 4/day; data through 2026-10-29. 6 variants x (standalone, +breadth>=10%, combined with LIVE) tried; discount winners.
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| k0.5 nd2 (paper defaults) | 2236 | 63.2 | 1.06 | 11.5 | 18.9 | 553 / 1.28 | 1.3/.35/.87/.96/1.14/1.38 |
| k1.0 nd2 | 870 | 62.1 | 1.04 | 3.1 | 13.2 | 198 / 1.37 | 1.77/.14/1.01/.92/.83/1.55 |
| k1.5 nd3 | 130 | 65.4 | 1.40 | 4.5 | 4.5 | 22 / 1.99 | 4.73/.34/.17/3.76/.56/1.98 |
| k1.0 nd2 + vol60>=1.75 | 398 | 64.6 | 1.39 | 18.5 | 7.3 | 117 / 1.82 | 3.49/.26/1.12/1.57/.87/2.19 |
| k1.0 nd2 + vol60>=1.75, prevhl, hold7, stop4 | 396 | 73.0 | 1.54 | 27.8 | 9.3 | 116 / 2.22 | 3.32/.37/1.29/1.88/.78/2.64 |
| + breadth>=10% (same) | 220 | 74.1 | 1.70 | 18.9 | 6.4 | 68 / 3.84 | 4.32/.37/.85/3.81/.67/8.53 |
| LIVE + k1.0 vol60 sleeve (breadth>=10%) | 453 | 72.6 | 2.01 | 60.3 | 7.5 | 144 / 3.04 | 2.21/.34/1.10/3.85/1.27/3.59 |
| LIVE + k1.5 nd3 vol60 sleeve | 328 | 73.5 | 2.63 | 61.1 | 5.2 | 106 / 3.42 | 2.41/2.08/1.41/4.66/1.85/3.5 |
Verdict: NOT a promotion candidate. As published (PF ~1.06, 19% drawdown, 2022 0.35) the rule has no edge on daily stocks; the paper's SPY result does not transfer. Vol60 + breadth + live-style exit lift it to PF 1.5-1.7 but that is the live filters doing the work, and the sleeve is overlapping with LIVE (combined PF falls 2.83 -> 2.0, 2025 and 2023 worse). Nothing added to challenger.py. Live files untouched.
Next run: own idea.

## 2026-11-23 (run 70) - steady-uptrend SIZE tilt (60d up-day share > 0.55; rs60 vs SPY > 0) as extra flag on the run-59 clipped stack (own idea; follow-up of run 68; no web this run, run 69 was web). Script: lab_uptilt.py
Rules: live vol60>=1.75% setup before zreg (308 trades, 10% x 12, 4/day). Flags: up-share>0.55, rs60>0. Multiplier 1.25x/0.75x per flag, product clipped to 0.5-1.5x, normalised to mean 1 (PF is size-weighted). 6 variants + 3x2 split-sample + 2000-shuffle placebo. Data through 2026-10-29 cache.
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| run-59 stack (3 flags) | 308 | 74.4 | 3.79 | 80.8 | 2.8 | 4.13 | 3.79/1.45/2.86/5.63/3.05/3.98 |
| up-share tilt alone | 308 | 74.4 | 3.13 | 68.0 | 3.9 | 3.66 | 2.61/.95/1.76/4.85/2.87/3.63 |
| rs60 tilt alone | 308 | 74.4 | 2.85 | 62.4 | 4.5 | 3.42 | ~live |
| 3 flags + up-share | 308 | 74.4 | 3.98 | 85.7 | 2.7 | 4.33 | 4.09/1.58/2.99/5.90/2.92/4.29 |
| 3 flags + rs60 | 308 | 74.4 | 3.71 | 78.5 | 2.9 | 4.12 | 3.62/1.45/2.74/5.37/3.20/3.90 |
| 3 flags + up + rs60 | 308 | 74.4 | 3.84 | 82.2 | 2.8 | 4.24 | 3.75/1.52/2.86/5.59/3.07/4.12 |
Split: <=2023 up-share alone PF 2.07 vs live 1.96 (stack+up 3.41 vs stack 3.19); >=2024 3.77 vs 3.48 (stack+up 4.24 vs 4.08). Placebo (shuffled up-share multipliers): median 2.85, p95 3.00, p99 3.07; real 3.09 - only just above p99, from one of ~6 variants.
Findings: rs60 adds nothing. Up-share tilt gives a small, same-direction gain in both halves (+0.1-0.25 PF), but 2025 is slightly worse inside the stack (3.05 -> 2.92) and the stack's gain over the run-59 reference is only +5%, within noise given the variants tried and that the three run-59 flags are themselves unproven forward. 2026 not sealed.
Verdict: no promotion, nothing added to challenger.py. Possible forward-data re-check only. Live files untouched.
Next run: web (find stock-level rules with a fetchable page; avoid more conditioners on the live setup - this family is saturated).

## 2026-11-23 (run 71) - residual (beta-adjusted) 12-1m momentum and low-volatility / low-beta monthly sleeves (web idea). Script: lab_resmom.py
Sources: https://quantpedia.com/strategies/residual-momentum-factor , https://quantpedia.com/strategies/low-volatility-factor-effect-in-stocks (search hits only, pages not fetched; published results are other eras/markets, treated as unverified).
Rules: monthly (first trading day), hold 21 bars, buy top-N of cached universe at close, 0.05% slip; SPY>200d gate where stated. resmom = sum of 12-1m residual returns (252d regression on SPY) / residual stdev; lowvol = lowest 60d return stdev; lowbeta = lowest 60d beta. Simulator 10% x 12; LIVE ref = vol60>=1.75% live setup (308 trades). 6 variants tried, each standalone and combined; discount any winner.
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 PF | PF 2021/22/23/24/25/26 | corr vs LIVE |
|---|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 | - |
| resmom top10 gate | 190 | 47.4 | 1.15 | 10.4 | 22.3 | 1.75 | .25/.05/1.38/1.23/2.51/2.09 | 0.03 |
| rawmom 12-1 top10 gate (control) | 182 | 49.5 | 1.64 | 69.9 | 21.0 | 2.72 | 1.01/.10/1.03/3.02/1.19/3.18 | 0.27 |
| lowvol60 top10 gate | 192 | 49.0 | 1.18 | 6.4 | 4.5 | 1.04 | 1.36/.96/1.27/.79/1.86/1.13 | -0.10 |
| lowvol60 top20 no gate | 244 | 52.9 | 1.19 | 11.0 | 7.9 | 0.97 | 1.36/.98/.91/2.46/1.02/1.08 | 0.10 |
| lowbeta60 top10 gate | 185 | 45.9 | 0.98 | -1.7 | 10.2 | 1.03 | 1.97/.43/.68/.92/1.27/1.10 | -0.03 |
| LIVE + resmom top10 | 444 | 62.8 | 1.51 | 60.8 | 18.6 | 2.21 | .82/.05/1.46/1.8/2.4/2.43 | |
| LIVE + rawmom top10 | 434 | 64.1 | 1.82 | 129.0 | 15.4 | 2.79 | 1.39/.11/1.19/3.25/1.41/3.0 | |
| LIVE + lowvol60 top10 gate | 474 | 65.4 | 1.93 | 70.7 | 5.4 | 2.44 | 1.7/1.17/1.42/2.08/2.15/2.53 | |
Findings: residual momentum is worse than plain momentum here (PF 1.15 vs 1.64, 2021-22 near zero) - the Blitz improvement does not appear on this small survivor universe. Low-vol/low-beta sleeves are near-zero-correlated with LIVE and keep max DD ~5%, but their standalone PF is 1.0-1.2 and L12 ~1.0, so combining only dilutes LIVE (PF 2.83 -> 1.93) for +10 points of return; the gain in 2022 (0.87 -> 1.17) comes from the sleeve being roughly flat that year, not an edge. Raw momentum adds return but with 15-21% drawdowns and a dead 2022.
Verdict: NOT a promotion candidate; nothing added to challenger.py. Live files untouched.
Next run: own idea; avoid more factor sleeves (momentum / low-vol are now tested in 5 forms). Untested: quarter-end/window-dressing calendar, Amihud illiquidity as selector.

## 2026-11-23 (run 72) - Amihud illiquidity conditioner on live vol60+zreg setup. Script: lab_amihud.py
LIVE n=238 PF 4.41 ret 63.6%. Liquid third PF 6.13 (ret 27.2), middle 3.74 (16.4), illiquid 2.51 (11.9; 2025 PF 0.48). Skip-illiquid: PF 5.01, ret 47.4%, DD 0.8, L12 PF 5.57 vs 5.03; early PF 4.10 vs 2.99, late 5.36 vs 5.25 (2024 weaker 9.2 vs 11.7). 4 variants tried, discount applies. Verdict: fails total-return bar; not a candidate; nothing added to challenger.py. Live files untouched.
Next run: quarter-end/window-dressing calendar, or earnings-proximity proxy.

## 2026-11-23 (run 73) - quarter-end / window-dressing calendar as conditioner of the live vol60+zreg setup (web seed: search hit only, not fetched, unverified: https://www.quantifiedstrategies.com/end-of-quarter-effect-strategy/ ). Script: lab_qend.py
Rules: live vol60>=1.75% + zreg20<-1.5 setup (238 trades, 10% x 12, 4/day); entries split by trading-day position inside the calendar quarter (last 5 / last 10 / first 5 / window / middle). 7 variants tried, discount any winner.
| Variant | Trades | Win % | PF | Ret % | L12 PF | PF by year |
|---|---|---|---|---|---|---|
| LIVE ref | 238 | 78.6 | 4.41 | 63.6 | 5.03 | 4.11/.12/2.70/11.74/3.10/4.75 |
| last 5 days of quarter | 10 | 80.0 | 7.57 | 1.8 | 5.14 (n=5) | 6.9/-/-/-/-/2.09 |
| last 10 days of quarter | 39 | 79.5 | 4.50 | 7.3 | 18.29 (n=12) | 29.9/-/1.07/6.68/16.58/6.63 |
| first 5 days of quarter | 26 | 84.6 | 6.40 | 4.8 | n=2 | 2022 0.12, 2024 26.6, 2025 2.28 |
| window last5+first5 | 35 | 82.9 | 6.54 | 6.5 | 8.19 (n=7) | 16.0/.12/-/26.6/4.23/5.15 |
| NOT window | 203 | 77.8 | 4.23 | 53.6 | 4.87 | 3.77/-/2.41/10.56/2.98/4.73 |
Split: <=2023 last5 PF 18.5 (n=5) vs rest 2.87; >=2024 last5 PF 5.14 (n=5) vs 5.25. 
Findings: window entries look slightly better (PF 6.5 vs 4.2) but n=35 total, 7 in the last 12 months, and the split halves have n=5 each; the gain is concentrated in single years (2024 first-5 PF 26.6). Excluding the window would cut return from 63.6% to 53.6%. No evidence of a calendar edge beyond noise, and no usable size-tilt (too few trades to fill 12 positions differently).
Verdict: NOT a promotion candidate; nothing added to challenger.py. Live files untouched.
Next run: own idea; earnings-proximity proxy (abnormal-volume gap days in the prior 10 days as an earnings-event flag) or exit-side ideas.

## 2026-11-23 (run 74) - news-driven-decline flag (volume>=2.5x avg20 AND gap<=-3% or day<=-5% inside the prior 5/10/20 sessions) on the live vol60+zreg setup (own idea; backward-looking earnings/news proxy, distinct from run 29's forward-looking earnings-window proxy). Script: lab_newsdrop.py
Rules: live setup (238 trades, 10% x 12, 4/day); flag = such a spike-down day within N sessions before the signal. 8 variants planned (3 windows x flag-only/skip, 2 tilts); tilts were no-ops (size key not applied, n too small to matter).
| Variant | Trades | Win % | PF | Ret % | L12 PF | PF by year |
|---|---|---|---|---|---|---|
| LIVE ref | 238 | 78.6 | 4.41 | 63.6 | 5.03 | 4.11/.12/2.70/11.74/3.10/4.75 |
| flagged 5d / 10d | 5 | - | - | - | none in L12 | - |
| skip flag 5d / 10d | 233 | 78.1 | 4.27 | 60.2 | 4.66 | 4.11/.12/2.70/11.71/2.73/4.59 |
| flagged 20d | 10 | 90.0 | 19.5 | 3.9 | n=4 | 2023 only |
| skip flag 20d | 228 | 77.6 | 4.12 | 56.9 | 4.35 | slightly worse every year |
Findings: the live vol60 + zreg20 setup already screens out news-driven declines: only 5 of 238 trades (2%) have a spike-down day in the last 10 sessions, 10 (4%) in 20. Skipping them lowers return and PF; the flagged trades are too few (and, at 20d, are winners) to support any rule. No evidence that news-driven drops revert worse here.
Verdict: NOT a promotion candidate; nothing added to challenger.py. Live files untouched.
Next run: web (find a fetchable page with concrete daily-bar rules; family of conditioners on the live setup is saturated, prefer an uncorrelated sleeve or exit-side idea).

## 2026-11-23 (run 75) - Donchian / Turtle-style long breakout sleeve (web idea). Script: lab_donch.py
Sources: https://strategyquant.com/blog/from-the-turtles-to-today-how-a-40-year-old-strategy-still-works/ (fetched; video-transcript demo, no rigorous numbers; 20d-high entry/10d-low exit, 55d/20d for stock baskets, trend filter) ; https://quantifiedstrategies.substack.com/p/donchian-channels-do-they-work-backtest (preview only: says channels work in commodities "but not in stocks"). Treated as unverified.
Rules: long, close > SMA50 > SMA200, SPY>200d gate, ATR/price<6%, 10-day cooldown, enter at close, stop 3 ATR, exit on close below prior M-day closing low, max hold 60; own slots 10% x 12, 4/day. 6 variants tried, discount any winner.
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref (vol60>=1.75) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| D20/exit10 | 722 | 38.0 | 1.24 | 47.0 | 23.7 | 1.30 | 1.64/.29/1.42/1.17/1.44/1.25 |
| D55/exit20 | 434 | 36.2 | 1.51 | 90.7 | 17.0 | 1.33 | 2.2/.53/1.48/1.88/2.11/1.21 |
| D20/exit10 vol>=1.5x | 586 | 40.6 | 1.41 | 76.7 | 22.0 | 1.46 | 1.85/.18/1.15/1.79/2.08/1.32 |
| D55 mom-ranked | 454 | 32.6 | 1.17 | 24.4 | 18.2 | 1.30 | - |
| D100/exit20 | 445 | 32.1 | 1.16 | 22.3 | 16.5 | 0.90 | - |
| LIVE + D55/exit20 | 552 | 43.1 | 1.45 | 88.4 | 15.4 | 1.26 | 1.89/.49/1.44/1.56/2.49/1.01 |
| LIVE + D20 vol>=1.5x | 784 | 50.1 | 1.46 | 108.4 | 17.8 | 1.26 | - |
Findings: breakouts give 32-40% win rate with 16-24% drawdowns and PF 1.2-1.5; early/late halves differ (D55 1.34 vs 1.73), 2022 loses in every variant. Adding any sleeve to LIVE cuts PF from 2.83 to ~1.3-1.5 and raises max DD 4x for extra return; 2026 is ~1.0 combined. Consistent with earlier runs (gap-up, 52wh, xsmom): this universe pays for reversion, not continuation.
Verdict: NOT a promotion candidate; nothing added to challenger.py. Live files untouched.
Next run: own idea (exit-side or position-management); continuation families are now exhausted (6 forms).

## 2026-11-23 (run 76) - tail-proneness (60d excess kurtosis; worst day in 60d / sigma) as conditioner of the live vol60+zreg setup (own idea, no web this run; run 75 was web). Script: lab_kurt.py
Rules: live setup (238 trades, 10% x 12, 4/day); split trades into terciles by 60d excess kurtosis or by worst-day z; tested each tercile, skip-high, skip-low, early (2021-23) vs late (2024-26) halves. 10 variants + splits tried, discount any winner.
| Variant | Trades | Win % | PF | Ret % | L12 PF | PF by year |
|---|---|---|---|---|---|---|
| LIVE ref | 238 | 78.6 | 4.41 | 63.6 | 5.03 | 4.11/.12/2.70/11.74/3.10/4.75 |
| kurtosis low / mid / high third | 88/86/85 | 79.5/76.7/76.5 | 4.42/3.59/3.83 | 20.9/16.7/16.8 | 6.45/6.04/3.00 | non-monotonic |
| kurtosis skip high third | 163 | 79.8 | 4.24 | 40.8 | 6.48 | 4.0/.22/1.47/11.7/3.98/5.28 |
| worst-day z low / mid / high | 90/89/88 | 77.8/74.2/78.4 | 3.55/3.42/4.40 | 18.2/17.3/19.7 | 5.82/6.89/3.17 | non-monotonic |
| worst-day z skip high third | 166 | 77.7 | 4.20 | 39.3 | 7.54 | 3.09/.12/1.30/18.9/2.69/7.96 |
Split: skip-high (worst-day z) early PF 1.83 vs ref 2.99 (worse), late 6.51 vs 5.25 (better); kurtosis early 2.25 vs 2.99, late 5.95 vs 5.25. Sign flips across halves.
Findings: no stable edge. The last-12-month improvement from skipping tail-prone names is offset by worse early years and a ~40% cut in total return (63.6 -> 39-41). Tercile PFs are non-monotonic, so this looks like noise.
Verdict: NOT a promotion candidate; nothing added to challenger.py. Live files untouched.
Next run: web (find fetchable page with concrete daily-bar rules); conditioner family on the live setup is thoroughly saturated, prefer an uncorrelated sleeve or portfolio-construction idea.

## 2026-11-23 (run 77) - Heston-Sadka same-calendar-month stock seasonality: monthly sleeve and conditioner of the live vol60+zreg setup (web idea). Script: lab_seasmo.py
Source: https://www.nber.org/papers/w20815 (Common Factors in Return Seasonalities; found by search, abstract level only, not fetched; claim = a stock's average return in the same calendar month of past years predicts its return that month; unverified, other markets/eras). Related search hits: https://www.nber.org/papers/w20815 , https://www.aqr.com/-/media/AQR/Documents/AQR-Insight-Award/2015/AllSeasons20141219pdf.pdf .
Rules: seasonal score = mean return of the stock in the same calendar month of all prior cached years (history starts 2018-11, so >=2 prior years means scores exist only from 2020/2023 on). (a) Sleeve: first trading day of each month from 2021, stocks with close>SMA50>SMA200 and SPY>200d, long top (or bottom) quintile by score, hold 21 days, stop 4 ATR, 10% x 12, 4/day. (b) Conditioner: split live setup entries (238 trades) by tercile of the seasonal score of the entry month. 8 variants tried, discount any winner.
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF by year |
|---|---|---|---|---|---|---|---|
| LIVE ref | 238 | 78.6 | 4.41 | 63.6 | 2.5 | 78 / 5.03 | 4.11/.12/2.70/11.74/3.10/4.75 |
| LIVE with seasonal data (2023+) | 203 | 78.8 | 4.60 | 55.0 | 2.5 | 78 / 5.03 | -/-/2.7/11.74/3.10/4.75 |
| seasonal low third | 68 | 77.9 | 3.23 | 11.0 | 1.7 | 17 / 5.59 | 2.47/12.13/.99/4.96 (2023-26) |
| seasonal mid third | 77 | 75.3 | 3.99 | 14.9 | 1.2 | 32 / 6.90 | 3.60/3.11/3.62/5.48 |
| seasonal high third | 78 | 79.5 | 5.02 | 23.3 | 1.5 | 32 / 4.08 | 1.57/34.97/2.28/4.36 |
| seasonal skip low third | 147 | 78.9 | 4.65 | 41.0 | 2.3 | 62 / 4.95 | 3.12/12.74/2.67/4.75 |
| seasonal > 0 | 133 | 81.2 | 5.97 | 42.2 | 1.5 | 57 / 6.11 | 3.54/13.11/3.78/6.40 |
| sleeve top quintile, hold 21 | 163 | 46.0 | 0.99 | -2.0 | 11.3 | 42 / 0.68 | 2022 0/1.07/1.36/.83/.91 |
| sleeve bottom quintile, hold 21 (control) | 167 | 55.7 | 1.17 | 8.3 | 14.2 | 44 / 0.65 | 2022 0/1.10/2.39/1.89/.51 |
| live + top sleeve | 353 | 64.9 | 1.48 | 44.0 | 10.4 | 99 / 1.22 | PF falls vs live every year |
Findings: no stock-level calendar-month seasonality in this universe: the top quintile sleeve earns PF 0.99 and the bottom quintile PF 1.17 (wrong sign), so the premise fails here (only 2-7 prior years per stock, very noisy score). As a conditioner, "seasonal > 0" lifts PF 4.6 to 5.97 but on a shorter sample (2021-22 lost for lack of history), cuts return 55 to 42, high third is worse than ref in 2023 and 2025, and the sleeve showing no effect means the lift is most likely selection noise (stocks with positive mean month are partly just stocks in uptrends). 8 comparisons, no clean monotone signal.
Verdict: NOT a promotion candidate; nothing added to challenger.py. Live files untouched.
Next run: own idea. Seasonality/calendar families (month of year, quarter-end, turn of month, opex, FOMC, same-month stock) are now all exhausted; try portfolio-construction (slot-recycling when positions exit early, or capital reserved for high-conviction days).

## 2026-11-23 (run 78) - long-term trend strength (distance above SMA200, SMA200 60d slope, trend age = days above SMA200 in last 252) as conditioners of the live vol60+zreg setup (own idea; run 77 was web). Script: lab_s200.py
Rules: live setup entries (breadth>=10%, vol60>=1.75%, zreg20<-1.5, hold 7, stop 4 ATR, 10% x 12, 4/day); needs 265 bars of history so the ref here is 221 trades (2021 thinned). Terciles by feature, skip-high / skip-low, early (2021-23) vs late (2024-26) halves. 15 variants + splits tried, discount any winner. Slot-recycling was also considered first but dropped: earlier runs (portcap, dipsize) show slots almost never bind, so there is nothing to recycle.
| Variant | Trades | Win % | PF | Ret % | L12 PF | PF by year |
|---|---|---|---|---|---|---|
| LIVE ref (n=221) | 221 | 78.7 | 4.77 | 61.2 | 5.03 | 52/.12/2.70/11.74/3.10/4.75 |
| dist>SMA200 low / mid / high third | 78/76/91 | 79.5/75.0/79.1 | 4.23/2.61/5.33 | 13.1/8.3/33.3 | 1.56/12.11/9.73 | non-monotonic |
| dist skip low third | 157 | 77.1 | 4.81 | 44.9 | 10.22 | early 2.18 vs ref 3.55 (worse), late 6.8 vs 5.25 |
| SMA200 slope low / mid / high | 77/70/89 | 81.8/71.4/78.7 | 4.63/2.67/5.32 | 15.5/8.9/29.3 | 3.63/3.28/10.91 | non-monotonic |
| slope skip low third | 150 | 77.3 | 4.81 | 40.4 | 6.40 | early 2.32 (worse), late 6.22 |
| trend age low / mid / high | 78/79/81 | 84.6/70.9/80.2 | 10.19/2.97/4.74 | 21.4/14.9/18.8 | 6.7/7.3/2.52 | U-shaped |
| trend age skip high | 154 | 78.6 | 4.71 | 39.2 | 6.91 | early 4.01 vs 3.55, late 5.13 vs 5.25 |
Findings: all three features give middle-third PF ~2.6-3.0 and outer thirds 4-10, a U-shape that is the signature of noise (and the middle tercile always loses in 2023). Every "skip" filter cuts return 61 -> 39-45 and sign-flips between early and late halves, except trend-age skip-high, which is flat in late (5.13 vs 5.25) and only +0.5 PF early on 55 trades; not enough to act on.
Verdict: NOT a promotion candidate; nothing added to challenger.py. Live files untouched.
Next run: web (find a fetchable page with concrete daily-bar rules). Conditioner family on the live setup is saturated (15+ features checked since run 44); prefer an uncorrelated sleeve or an exit-side idea.

## 2026-11-24 (run 79) - OBV / net volume-flow share (5d, 20d) as conditioner of the live vol60+zreg setup (web-seeded by search hits only: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/on-balance-volume-obv , https://quantpedia.com/short-term-return-reversals-and-intraday-transactions/ ; not fetched, unverified). Script: lab_obv.py
Rules: live setup (238 trades, 10% x 12, 4/day); flow_n = sum(sign(close change) x volume)/sum(volume) over the last n days (n=5, 20). Terciles, skip-low, skip-high, early (2021-23) vs late (2024-26) halves. 10 variants + splits tried, discount any winner.
| Variant | Trades | Win % | PF | Ret % | L12 PF | PF by year |
|---|---|---|---|---|---|---|
| LIVE ref | 238 | 78.6 | 4.41 | 63.6 | 5.03 | 4.11/.12/2.70/11.74/3.10/4.75 |
| flow5 low / mid / high third | 92/93/93 | 81.5/76.3/74.2 | 4.08/4.90/2.52 | 19.9/22.9/12.9 | 8.45/5.56/2.71 | high third weakest |
| flow5 skip high third | 170 | 77.6 | 4.45 | 43.7 | 6.62 | early 3.13 vs 2.99, late 5.25 vs 5.25 (flat) |
| flow20 low / mid / high third | 94/90/88 | 81.9/73.3/77.3 | 5.35/2.99/3.71 | 23.9/17.4/15.8 | 4.43/7.99/5.03 | U-shaped |
| flow20 skip low third | 165 | 75.2 | 3.61 | 35.1 | 6.20 | early 1.97 (worse), late 5.14 |
Findings: no stable signal. flow5 high third (net buying on the last 5 days) is weakest in L12 but skipping it only matches ref in the late half and cuts return 64 -> 44; flow20 is U-shaped (middle tercile worst), the usual noise signature. Both skip filters cost ~30% of return for no PF gain beyond noise.
Verdict: NOT a promotion candidate; nothing added to challenger.py. Live files untouched.
Next run: own idea; conditioner family is saturated (17+ features since run 44). Try an uncorrelated sleeve or portfolio-level idea (e.g. cash-yield on idle capital accounting, or exit-day-of-week alignment).

## 2026-11-24 (run 86) - saturation audit, no new backtest (web search + log review)
Web search ("short-term reversal ... market state / volume shock / idiosyncratic volatility") returned only academic/index pages already mapped to tested families: residual/idiosyncratic reversal (runs 14, 30, 47, lab_idio1/lab_resid/lab_resz), volume shock and turnover (lab_volx, lab_volratio, run 79 OBV/flow), market-state timing (runs 22, 24, 32, 58), Novy-Marx reversal/liquidity (run 80). Not fetched, unverified. URLs: https://business.columbia.edu/sites/default/files-efs/pubfiles/11568/str1.pdf , https://www.quantconnect.com/research/15311/short-term-reversal-strategy-in-stocks/ , https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr513.html , https://www.arxiv.org/pdf/2511.12490
Variants tried: 0. Verdict: nothing tested, nothing promoted; challenger.py and live files untouched.
Next run: only data-dependent directions remain (TLT/HYG/VIX in the bars cache - needs a cache-workflow edit, a note for Ori; real earnings dates for post-earnings drift).

## 2026-11-24 (run 87) - Parkinson range volatility (20d) and range-vol / close-vol ratio as conditioners of the live vol60+zreg setup (own idea; no range-based vol feature in the log before; run 86 was web). Script: lab_pk.py
Rules: live setup (238 trades, 10% x 12, 4/day); pk20 = sqrt(mean(ln(H/L)^2)/(4 ln2)) over 20d; pkratio = pk20 / stdev of 20d log returns. Terciles, skip-low, skip-high, early (2021-23) vs late (2024-26). 10 variants + splits tried, discount any winner.
| Variant | Trades | Win % | PF | Ret % | L12 PF | PF by year |
|---|---|---|---|---|---|---|
| LIVE ref | 238 | 78.6 | 4.41 | 63.6 | 5.03 | 4.11/.12/2.70/11.74/3.10/4.75 |
| pk20 low / mid / high third | 83/76/99 | 78.3/73.7/78.8 | 3.31/2.62/6.58 | 11.5/9.6/37.5 | 1.81/3.89/7.97 | non-monotonic (high third carries 2021 PF 133 on few trades) |
| pk20 skip low third | 166 | 77.1 | 4.87 | 49.1 | 6.31 | early 2.88 vs 2.99 (flat), late 6.18 vs 5.25 |
| pk20 skip high third | 152 | 77.6 | 3.01 | 21.3 | 2.77 | worse |
| pkratio low / mid / high | 85/90/91 | 76.5/77.8/81.3 | 2.60/5.32/4.65 | 11.2/24.9/22.1 | 3.08/8.76/4.65 | low third weakest |
| pkratio skip low third | 172 | 78.5 | 4.76 | 49.1 | 6.19 | early 3.09 vs 2.99, late 5.97 vs 5.25 |
Findings: no stable edge. pk20 is U/non-monotone (mid third worst), and its skip-low variant is flat early and costs 23% of return. pkratio skip-low is directionally consistent (early +0.1, late +0.7 PF) but only +0.35 PF overall, return 63.6 -> 49.1, and the tercile pattern (low worst, mid best, high middle) is the usual noise shape. Same saturation signature as runs 76-79.
Verdict: NOT a promotion candidate; nothing added to challenger.py. Live files untouched.
Next run: only data-dependent directions remain (TLT/HYG/VIX in bars cache; real earnings dates). Conditioner family is saturated (19+ features since run 44).

## 2026-11-25 (run 88) - web check + saturation note, no new backtest
Web search (multi-day-low / consecutive-lower-close / inside-day pullback rules on daily stock bars) returned only pages already mapped to tested families: 5-day mean reversion and lower-low washout (run 56), 3-days-down overnight (runs 5/18/37 overnight and streak tests), Double-7 (run 20), outside/reversal day (run 48), Tuesday reversal (run 56 / lab_dow). Not fetched, unverified. URLs: https://strategyquant.com/blog/tuesday-reversal-strategy-tested-on-nasdaq-100-and-sp-500-stocks/ , https://quantifiedstrategies.substack.com/p/3-days-down-overnight-trading-strategy-1db , https://quantifiedstrategies.substack.com/p/deep-pullback-strategy-only-14-drawdown , https://alex94s.github.io/ex-ante/pages/reversion.html
Variants tried: 0. Verdict: nothing tested, nothing promoted; challenger.py and live files untouched. Repeating a tested family would only add multiple-comparison noise.
Next run: only data-dependent directions remain (real earnings dates for PEAD; TLT/HYG/VIX in the bars cache needs a cache-workflow edit, a note for Ori).

## 2026-11-25 (run 89) - cache/coverage audit, no new backtest (own idea review)
Checked the bars cache (145 symbols, data through 2026-10-29, ~4 weeks old). Cross-asset ETFs present: IWM, QQQ, VIXY, XLP, XLU (+ sector ETFs). Absent: TLT, HYG, LQD, IEF, GLD, UUP. Every use of the present ones is already tested: IWM/QQQ vs SPY (run 37, lab_riskapp), XLP/XLU defensive leadership (run 35), VIXY regime (run 19), correlated stress (run 40), ETF reversion sleeve (run 56). Remaining untested candidates considered and rejected as likely noise: cash-yield accounting (accounting only, no edge), slot recycling (slots never bind, runs 29/78).
Variants tried: 0. Verdict: nothing promoted; challenger.py and live files untouched.
Note for Ori: the bars-cache is ~4 weeks stale (last SPY bar 2026-10-29); check the fetch-bars workflow. Adding TLT/HYG/GLD to scripts/fetch_bars.py would be the only way to open a new data-dependent direction (credit/rates stress filters); real earnings dates are the other.
Next run: web, but only if a fetchable page offers rules outside the tested families; otherwise do not log filler.

## 2026-11-25 (run 90) - cache freshness check, no new backtest
bars-cache is current again (last SPY bar 2026-11-24, branch updated 2026-11-25); the staleness flagged in run 89 is resolved. TLT/HYG/GLD still absent (145 symbols), so the credit/rates-filter direction stays closed unless scripts/fetch_bars.py adds them. No fetchable web page with rules outside tested families was found this run, so nothing was invented to fill the log.
Variants tried: 0. Verdict: nothing promoted; challenger.py and live files untouched.
Next run: web; if still nothing new, an exit-side or sleeve idea on the refreshed data.

## 2026-11-28 (run 91) - ACTION ITEM for the daily improvement round: live code skips about 40% of the champion's mean-reversion signals (live-vs-backtest gap); plus first backtest of the `small` profile. Own idea. Scripts: lab_stopcap.py, lab_smallacct.py
Data through 2026-11-24. Web: one search on position count / concentration for small accounts returned only generic pages (not fetched, unverified, nothing used): https://alphaarchitect.com/how-many-stocks-should-be-in-your-portfolio-a-practical-guide-to-portfolio-construction/ , https://setup4alpha.substack.com/p/low-drawdown-nasdaq-mean-reversion

### 1. The 12% stop cap
Mechanism: mr.detect sets stop = price - 4 x ATR14. bot._enter_signal passes it to risk.evaluate_entry as `override`; evaluate_entry returns "structure stop X% beyond max risk 12.0%" when it is farther than swing.long.max_stop_pct = 12. So live skips every mr signal with ATR14 > 3% of price. sweep.sim, used by every backtest, has no such cap. Combined with vol_min 1.75, live keeps only a narrow volatility band.
Reproduced end to end with the real Engine._mr_scan and a mock broker: ATR 0.9% entered; ATR 3.8% and 8.4% journaled "blocked ... beyond max risk 12.0%". The journal has no real mr signal blocked this way yet (3 such rows, all chart-pattern trades). Live ATR and sweep ATR agree on accept/reject for all 488 signals. Stop distance over signals: median 11.1%, p90 18.3%, max 36.7%, 40% above 12%.
Live gate accepts 291 of 488 signals, rejects 197 (2021 34/65, 2023 34/96, 2024 35/128, 2025 40/90, 2026 53/103).

Standard portfolio 10% x 12, 4/day, flat size (lab.portfolio; realized-only DD). 3 fix options tried (clamp 12, cap 16, cap 20); the other rows are existing behaviour or diagnostics.
| Variant | Trades | Win % | PF | Return % | Max DD % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| documented backtest (no cap) | 243 | 77.8 | 4.24 | 62.9 | 2.5 | 4.76 | 4.11/.12/2.70/11.74/3.10/4.10 |
| LIVE ACTUAL (reject ATR>3%) | 139 | 77.7 | 2.76 | 17.3 | 2.4 | 2.75 | 1.42/.26/2.49/6.38/2.81/2.13 |
| only the rejected signals | 120 | 77.5 | 5.90 | 42.2 | 1.5 | 6.42 | 71.5/0/2.42/32.7/3.28/5.63 |
| clamp stop to 12%, keep all | 243 | 77.8 | 3.82 | 60.2 | 2.5 | 3.47 | 4.11/.12/2.70/11.74/3.10/2.97 |
| reject only if stop >16% | 194 | 76.3 | 3.36 | 33.5 | 2.5 | 2.53 | 3.24/.12/2.23/8.96/3.98/1.89 |
| reject only if stop >20% | 224 | 76.8 | 3.65 | 47.0 | 2.5 | 3.51 | 3.24/.12/2.38/11.23/2.73/3.04 |
With the live clipped size tilt (PF size-weighted): no cap PF 5.07 / ret 71.9 / DD 2.0; live actual 3.53 / 19.7 / 1.5; clamp 12 4.42 / 68.5 / 2.3.
Dollar simulator with daily mark-to-market DD, $100k, flat: no cap ret 61.8, DD 3.0, worst trade -0.9% of equity; live actual 17.0, 2.4, -0.7; clamp 12 59.1, 3.4, -1.3.
Reading: in every non-2022 year no-cap beats live-actual on PF, and it holds in 2021-23 as well as 2024-25. The cap removes about 70% of return and saves almost no drawdown. Clamping the stop (tighter stop, same signals) also beats live-actual but is worse than no cap, mostly in 2026. All champion/challenger numbers in challengers.md describe the NO-CAP rule, which the bot is not running; live expectation as coded is roughly PF 2.6-2.8, not 3.3-4.4.
Caveats: the universe is today's watchlist (survivorship bias is probably strongest in the volatile names the cap removes, so their edge is likely overstated). One bad gap in a volatile name costs more without the cap; at 10% size a 37% stop is about 3.7% of equity before gaps.
Suggested fix for the daily round (a trading-rule change, so NOT applied here): exempt mr_* from the max_stop_pct rejection (e.g. an mr-specific max stop in rules.yaml passed to evaluate_entry; a 40% limit covers every backtest signal), keeping 10% sizing; add a test through Engine._mr_scan with a high-ATR stock. Note the same cap applies to the `small` profile.

### 2. Second gap: live market gate on mr entries (bot._gate), not in backtests (daily-close reconstruction; 6 variants)
| Variant (no stop cap unless stated) | Trades | PF | Return % | L12 PF |
|---|---|---|---|---|
| documented backtest | 243 | 4.24 | 62.9 | 4.76 |
| only the lagging-sector veto | 214 | 4.84 | 60.2 | 5.59 |
| only the kill-switch veto (SPY<=-2% or VIXY>=+10%) | 218 | 3.82 | 50.1 | 4.18 |
| all gate vetoes | 192 | 4.15 | 47.1 | 4.87 |
| LIVE as coded: stop cap AND gate | 105 | 2.58 | 12.2 | 2.33 |
Lagging-sector veto: removes weak signals (traded alone: PF 1.61, return 2.0). Keep. Kill switch: the signals it blocks were very good (alone: 30 trades, win 90%, PF 11.3, return 9.9), but few and clustered, and it is a safety device: not recommending removal on this evidence. Bear-regime veto: never fires on these signals. News veto and earnings blackout cannot be backtested here.

### 3. `small` profile ($1.5k, 25% x 4, 2/day, 95% gross, whole shares, no tilt), first test; 19 variants + sweeps
Assumes the stop cap is FIXED (no cap). Not modelled: news, scan and chart-pattern trades sharing the same slots, daily-loss halt, earnings/news vetoes, FX and transfer fees.
| Variant | Trades | Win % | PF ($) | Return % | MTM DD % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| standard $100k 10% x 12 | 243 | 77.8 | 4.18 | 61.8 | 3.0 | 4.57 | 4.15/.12/2.62/11.37/3.13/3.98 |
| small $1500 25% x 4 | 206 | 75.7 | 3.80 | 140.0 | 5.4 | 3.82 | 4.88/.14/2.38/11.47/2.49/3.39 |
| small, fractional shares | 214 | 76.2 | 3.65 | 169.2 | 6.0 | 3.56 | 4.49/.12/2.17/12.01/2.71/3.13 |
| $1500 33% x 3 | 198 | 75.3 | 3.35 | 190.3 | 7.7 | 2.92 | 4.58/.12/1.99/14.63/2.44/2.58 |
| $1500 50% x 2, 1/day | 145 | 69.7 | 2.20 | 123.8 | 11.1 | 1.81 | 3.57/.13/1.64/8.25/1.77/1.44 |
| $1500 20% x 5 | 203 | 75.4 | 3.74 | 91.2 | 4.2 | 3.58 | 4.08/.14/2.63/9.98/2.86/3.13 |
| $1500 12.5% x 8, 4/day | 179 | 77.1 | 3.93 | 43.2 | 2.9 | 4.26 | 4.90/.22/2.08/10.98/2.62/3.56 |
| $1500 10% x 12, 4/day | 141 | 74.5 | 3.11 | 20.8 | 2.7 | 3.45 | 3.24/.30/1.57/10.05/1.66/2.97 |
| small, no sector cap | 210 | 74.3 | 3.21 | 127.8 | 8.7 | 3.68 | 4.88/.14/1.68/11.13/1.82/3.33 |
| small, only 2 slots free for mr | 157 | 69.4 | 2.54 | 59.3 | 5.7 | 1.72 | 5.11/.14/1.64/11.01/1.82/1.31 |
| small $1500 AS CODED today (stop cap) | 115 | 75.7 | 2.51 | 28.2 | 4.9 | 2.68 | 1.41/.36/1.91/6.30/2.12/2.28 |
- Starting capital $1200-2000 (17 steps), 25% x 4: return 125-150%, PF 3.56-3.83, MTM DD 5.2-5.9%. Whole shares are not a serious handicap down to about $1,200 in this test.
- 300 random same-day pick orders, 25% x 4: return p5/med/p95 126/140/158, PF 3.38/3.72/4.05, DD 5.2/5.9/7.1.
- Fresh start each calendar year, small: 2021 +14.9, 2022 -0.7, 2023 +8.5, 2024 +35.9, 2025 +6.9, 2026 +21.1 (MTM DD 1.9-5.3%).
- Month bootstrap (12 months): p5 +4.7, median +16.9, p95 +33.0, 1% losing years. This only reshuffles months already seen, so it cannot show a regime worse than the sample; treat it as optimistic, not as a risk limit.
- 103 of 126 universe stocks fit a $375 slot at the latest close. Bars are split-adjusted, so historical affordability is overstated for stocks that split.
- 25% x 4 is reasonable; 50% x 2 is clearly worse. No change recommended to the profile sizes. Concern (code reading, not backtested): chart-pattern, scan and news swing trades share the 4 swing slots in `small`; if they leave only 2 for mr, results fall sharply. The daily round could consider reserving slots for mr in that profile.
Verdict: no new strategy, nothing added to challenger.py. Section 1 is the priority ACTION ITEM for the daily improvement round. Live files untouched (rules.yaml, bot.py, risk.py, mr.py unchanged). Added tests/test_lab_smallacct.py (229 tests pass).
Next run: web; also re-check that the daily round has acted on section 1.

## 2026-11-29 (run 92) - short-term momentum among high-turnover stocks, monthly sleeve (web idea: Medhat & Schmeling, RFS 2022). Script: lab_stmom.py
Sources (fetched): https://alphaarchitect.com/short-term-momentum/ , https://repec.cepr.org/repec/cpr/ceprdp/DP15857.pdf (2021 discussion paper, read in part). Paper claim (unverified; 1963-2018, value-weighted, ex-financials, true share turnover, long-short deciles): one-month winners keep winning among HIGH-turnover stocks (largest 500: +0.42%/month long-short) and reverse among LOW-turnover stocks.
First checked: the daily round acted on run 91's stop-cap action item (fix logged 2026-11-29 in improvement_log.md).
Rules: universe = non-ETF cached stocks (median 125). On the last session of each month: return = close / close 21 bars ago - 1; keep the top quintile; then keep the half with the highest ABNORMAL VOLUME (21d mean volume / mean of the 252 sessions before). Buy at that close (0.05% slip), sell at the next month-end close, 4 ATR stop, SPY>200d gate where stated. Sleeve alone: 10% x 10, sector cap 2; combined: shared 10% x 12, 4/day. DEVIATIONS: no shares outstanding in the cache, so turnover is proxied by abnormal volume (a change in a stock's own activity, NOT its turnover level; this is not a true replication); long leg only; quintile/half instead of double deciles; equal weight. 273 bars of warm-up, so the sleeve starts 2021-08 (62 months, 2021 = 5 months). Data through 2026-11-24, last entry month-end 2026-09-30.
8 variants tried, pre-specified (V1-V4 + 4 controls). Selection window 2021-23, confirm 2024-25; 2026 played no part in the verdict.
| Variant | Trades | Win % | PF | Return % | Max DD % (realized) | L12 PF | PF 2021/22/23/24/25/26 | excess vs universe %/month: 21-23 / 24-25 |
|---|---|---|---|---|---|---|---|---|
| LIVE ref (vol60+zreg) | 243 | 77.8 | 4.24 | 62.9 | 2.5 | 4.76 | 4.11/.12/2.70/11.74/3.10/4.10 | - |
| V1 winners x HIGH vol, gate | 437 | 54.0 | 1.31 | 53.0 | 27.9 | 1.54 | .99/.14/.88/1.47/2.95/1.42 | -0.41 / +1.50 |
| V2 same, no gate | 557 | 54.8 | 1.27 | 61.2 | 24.3 | 1.35 | .99/.86/.98/1.47/2.34/1.22 | -0.91 (t -2.2) / +1.52 |
| V3 V1 but skip last 3 days of formation | 446 | 54.7 | 1.35 | 65.0 | 18.0 | 1.18 | .97/.41/1.02/1.77/2.63/1.11 | -0.33 / +1.74 |
| V4 V1 ex-financials | 419 | 52.0 | 1.17 | 25.7 | 30.7 | 1.24 | .90/.14/.65/1.67/2.48/1.11 | -0.80 (t -2.3) / +2.08 |
| C1 winners x LOW vol | 454 | 52.2 | 1.43 | 85.7 | 18.3 | 1.38 | 1.82/.29/1.42/2.30/1.56/1.07 | +1.15 / +1.35 |
| C2 all winners (plain 1m momentum) | 488 | 52.5 | 1.42 | 92.0 | 19.2 | 1.40 | 1.75/.27/1.39/2.19/1.64/1.12 | +0.45 / +1.56 |
| C3 losers x LOW vol | 466 | 49.8 | 1.23 | 42.4 | 27.4 | 1.62 | .85/.04/1.96/1.57/.95/1.80 | -0.00 / -0.32 |
| C4 losers x HIGH vol | 454 | 52.0 | 1.03 | 2.5 | 30.0 | 1.40 | 1.13/.12/1.35/.89/1.38/1.33 | +0.03 / -0.70 |
| LIVE + V1 | 383 | 63.2 | 1.68 | 72.2 | 13.3 | 1.83 | 2.18/.14/.94/2.09/3.67/1.58 | |
| LIVE + V2 | 435 | 62.3 | 1.52 | 68.0 | 12.7 | 1.57 | 2.18/.68/1.00/2.09/2.92/1.34 | |
| LIVE + V3 | 378 | 67.2 | 1.89 | 93.5 | 8.5 | 2.16 | 2.73/.22/1.27/2.15/3.52/1.85 | |
Random-pick placebo (1000 draws, same months and pick counts): V1 PF beats 89% of draws (1.31 vs median 1.15, p95 1.37), return beats 86%; V3 beats 93% on both; V2 (no gate) beats only 60% PF / 50% return. None clears the 95th percentile, before allowing for 8 variants.
Daily mark-to-market ($100k simulator): V1 return 47.6%, DD 31.1%; V3 59.7% / 21.4%; LIVE 62.4% / 3.0%; LIVE+V3 90.8% / 9.9%. Monthly correlation with LIVE 0.08-0.12.
Findings: the paper's key interaction does not appear with this volume proxy. In the selection years 2021-23, high-volume winners LAGGED both the universe and low-volume winners (wrong sign); they led in 2024-25, mostly 2025 (+3.1%/month excess), which looks like one momentum-leadership episode. Over all months C1 and C2 beat V1, so the volume split adds nothing. V1's excess over the universe is +0.63%/month, t=0.9. The sleeve is nearly uncorrelated with LIVE, but adding it cuts PF from 4.24 to 1.5-1.9 and raises realized DD 3-5x for the extra return; it fails the PF bar. Caveats: proxy is not turnover level (a real test needs point-in-time shares outstanding); survivor-biased universe of today's watchlist flatters every long momentum row (the excess and placebo columns remove only part of that).
Verdict: NOT a promotion candidate; nothing added to challenger.py. Live files untouched. Added tests/test_lab_stmom.py.
Next run: own idea.

## 2026-11-29 (run 93) - partial-bar robustness: the bot decides ~15 min before the close, every backtest decides on the close (own idea; run 92 was web). Script: lab_partialbar.py
Code reading first: scale-out and trailing stops already skip mr_* positions (no gap there). But bot._mr_scan and the mr exit in bot.swing_pass run when <= 15 min remain, on an unfinished daily bar.
Method: no intraday history, so the DECISION price is perturbed: close x (1 + k x sd60 x z), z normal. k = remaining move as a share of one day's stdev (assumption: about 0.2 for 15 minutes by square-root-of-time with extra late-day activity; NOT measured). Indicators, breadth, vol60 and zreg are rebuilt on the perturbed bar; with k=0 this reproduces the documented backtest exactly (243 / PF 4.24 / ret 62.9). Fills at the official close. 200 seeds per row, median [p5, p95]. 8 noise settings + 3 fill-bound runs + 6 volume factors; this is a stress test, nothing was selected as a winner. Data through 2026-11-24.
Standard portfolio 10% x 12, 4/day, flat size (realized-only DD):
| Setting | Trades | Win % | PF | Return % | Max DD % | L12 PF | median PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| documented backtest (k=0) | 243 | 77.8 | 4.24 | 62.9 | 2.5 | 4.76 | 4.11/.12/2.70/11.74/3.10/4.10 |
| entry k=0.1 | 246 | 76.2 | 3.44 [2.85, 4.05] | 54.3 | 3.0 | 3.48 | 4.04/.12/2.35/8.61/2.55/3.03 |
| entry k=0.2 | 252 | 74.6 | 3.00 [2.40, 3.70] | 49.1 | 3.4 | 3.08 | 4.21/.14/1.94/7.91/2.25/2.74 |
| entry k=0.3 | 259 | 73.4 | 2.65 [2.10, 3.36] | 44.6 | 3.7 | 2.86 | 4.11/.75/1.46/6.94/2.12/2.59 |
| entry k=0.5 (stress) | 284 | 71.5 | 2.19 [1.82, 2.69] | 38.8 | 4.2 | 2.52 | 3.55/.52/1.11/4.82/1.83/2.32 |
| exit decision only k=0.2 | 243 | 76.1 | 3.86 [3.30, 4.38] | 59.4 | 2.4 | 4.61 | 3.98/.00/2.83/7.69/3.25/3.91 |
| entry+exit k=0.2 | 251 | 73.2 | 2.75 [2.21, 3.30] | 45.6 | 3.2 | 2.95 | 3.84/.12/1.91/5.37/2.27/2.55 |
| entry+exit k=0.3 | 260 | 71.6 | 2.42 [1.88, 3.02] | 40.7 | 3.4 | 2.55 | 3.94/.21/1.67/4.58/2.12/2.28 |
| entry+exit k=0.5 (stress) | 288 | 68.0 | 2.02 [1.56, 2.56] | 34.0 | 4.0 | 2.13 | 3.43/.32/1.29/3.54/1.84/1.94 |
Why: at k=0.2 only 75% of the documented trades are still taken. Those kept earn PF 4.41 (avg +2.07%); the replacements (near-misses that look like signals on the noisy price) earn PF 1.26 (avg +0.34%). Every non-2022 year loses PF except 2021. The edge is concentrated in states that qualify AT THE CLOSE; just-missing states are much weaker.
How to read it (important): this is a sensitivity bound, NOT a measurement of live results. The model assumes the reversal edge belongs to the closing-price state. If a state seen at 15:45 predicts as well as the same state at 16:00 (with no special role for the close), live would not lose this. Filling the same noisy signals at the decision price (biased up by construction) gives PF 3.55 / 3.28 / 3.35 at k=0.1/0.2/0.3, still under 4.24. So plan on live PF below the documented 4.24 (about 2.4-3.4 under this model for k 0.2-0.3), before the news, earnings and market-gate effects noted in run 91. The same dilution probably applies to the other filters and challengers, which were all measured on official closes. Only intraday (15:45) bars or enough live fills can settle it.

Part 2: live SPY volume tilt flag. mr.tilt_multiplier compares TODAY'S PARTIAL SPY volume (IEX feed) with 20 FULL prior days, while the backtest uses the full day. The flag therefore fires less often live. f = live ratio / full-day ratio (not measured; the journal has no tilted mr entry yet).
| f | flag on (entry days) | mean size mult | PF (size-weighted) | Return % | Max DD % | L12 PF |
|---|---|---|---|---|---|---|
| flat 10% | - | - | 4.24 | 62.9 | 2.5 | 4.76 |
| 1.0 (backtest) | 78/161 | 1.00 | 5.07 | 71.9 | 2.0 | 4.99 |
| 0.9 | 58/161 | - | 5.11 | 69.0 | 2.0 | 4.96 |
| 0.8 | 39/161 | 0.91 | 5.10 | 65.5 | 2.0 | 5.34 |
| 0.7 | 25/161 | - | 5.20 | 63.8 | 1.7 | 5.22 |
| 0.5 | 7/161 | 0.83 | 4.94 | 57.5 | 1.7 | 5.27 |
| 0.0 | 0/161 | 0.82 | 4.87 | 54.7 | 1.7 | 5.36 |
Share of all sessions with the flag on: 31% at f=1, 22% at .9, 13% at .8, 7% at .7, 2% at .5. Effect: PF barely moves, but average size shrinks (about 9% smaller at f=0.8, 17-18% at f<=0.5) and return falls with it.

NOTES FOR THE DAILY ROUND (no live change made here):
1. Treat PF 4.24 / 5.07 as an upper-end figure when judging live results.
2. At the next few mr entries, compare the journal's "SPY volume ratio x" with that date's full-day ratio to measure f. If f is well below 1, a fix (scaled threshold or time-matched volume) is a trading-rule change for the daily round.
3. Cheap way to settle part 1: log the 15:45 signal list daily and compare it with the signal list recomputed on official bars after the close (or pull Alpaca intraday history in an Actions job, where keys exist).
Verdict: robustness finding, no new strategy, nothing added to challenger.py. Live files untouched. Added tests/test_lab_partialbar.py.
Next run: web.

## 2026-11-29 (run 94) - "range band" pullback: close < 10-day high minus 2.5 x 25-day average range, plus IBS < 0.3 (web idea). Script: lab_hlband.py
Sources (fetched via summary agent, treated as unverified): https://www.quantitativo.com/p/a-mean-reversion-strategy-with-211 and https://github.com/idousse/mean-reversion-strategy (third-party replication). Published claim: QQQ Sharpe 2.11, max DD -20%. Per the replication that Sharpe counts invested days only (about 0.74-0.87 on calendar days), the instrument (QQQ) and SMA length were picked after testing, and no single stocks were tested.
Rules: band = max(high,10) - mult x mean(high-low,25); buy at the close if close < band and IBS < 0.3; sell on the first close above the prior day's high. V1 no filter / no stop (30-day cap is my addition); V2 entry only if close > SMA300; V3 V2 + exit if close < SMA300; V4 V2 + SPY > 200d, stop 4 ATR, hold 7; V5 +vol60>=1.75; V6 +breadth>=10%; V7/V8 V6 with mult 2.0 / 3.0. All start at bar 300. Portfolio 10% x 12, 4/day, same-day ties ranked by weakest sector peers; slippage as in sweep.py; close fills (the replication used next open); stock universe is today's watchlist incl. ETFs (survivor bias flatters long rows). LIVE ref = vol60+zreg setup. Data through 2026-11-24. Tried: 8 sleeves, 5 combinations, 2 conditioners.
| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n/PF | PF 2021/22/23/24/25/26 | PF 21-23 | PF 24-25 |
|---|---|---|---|---|---|---|---|---|---|
| LIVE ref | 243 | 77.8 | 4.24 | 62.9 | 2.5 | 73 / 4.76 | 4.11/.12/2.70/11.74/3.10/4.10 | 2.99 | 5.59 |
| V1 published base | 2736 | 62.2 | 1.12 | 52.9 | 20.4 | 587 / 1.10 | 2.74/.83/1.09/1.19/1.37/1.05 | 1.03 | 1.28 |
| V2 close>SMA300 | 2264 | 63.7 | 1.20 | 73.6 | 18.0 | 530 / 1.13 | 2.62/.81/1.34/1.03/1.66/1.08 | 1.17 | 1.31 |
| V3 dynamic SMA300 stop | 2452 | 61.0 | 1.15 | 54.9 | 19.1 | 581 / 1.14 | 2.73/.79/1.25/1.01/1.40/1.10 | 1.12 | 1.19 |
| V4 house gate/stop/hold | 2119 | 62.6 | 1.14 | 41.7 | 17.8 | 559 / 1.08 | 2.20/.20/1.27/1.05/1.44/1.05 | 1.09 | 1.22 |
| V5 +vol60 | 1316 | 62.2 | 1.13 | 31.3 | 17.0 | 431 / 1.25 | 1.73/.16/1.18/1.13/1.19/1.24 | 0.97 | 1.16 |
| V6 +breadth | 896 | 62.1 | 1.13 | 19.7 | 14.0 | 303 / 1.26 | 1.73/.21/1.05/1.14/1.46/1.26 | 0.87 | 1.26 |
| V7 mult 2.0 | 1046 | 62.3 | 1.15 | 26.2 | 13.4 | 341 / 1.09 | 2.67/.40/1.02/1.31/1.27/1.11 | 1.02 | 1.29 |
| V8 mult 3.0 | 740 | 61.1 | 1.10 | 12.4 | 11.9 | 262 / 1.15 | 1.20/.27/1.14/1.31/1.16/1.19 | 0.84 | 1.25 |
| LIVE + V4 | 2160 | 63.1 | 1.16 | 52.5 | 17.4 | 562 / 1.09 | 2.24/.20/1.28/1.10/1.46/1.06 | 1.13 | 1.26 |
| LIVE + V5 | 1364 | 62.9 | 1.17 | 42.4 | 15.6 | 435 / 1.25 | 1.83/.19/1.25/1.17/1.21/1.23 | 1.06 | 1.19 |
| LIVE + V6 | 953 | 63.4 | 1.19 | 31.3 | 13.2 | 310 / 1.28 | 1.89/.19/1.18/1.22/1.44/1.27 | 0.99 | 1.30 |
| LIVE + V7 | 1089 | 63.1 | 1.20 | 36.5 | 13.7 | 343 / 1.11 | 2.57/.39/1.11/1.37/1.26/1.13 | 1.11 | 1.32 |
| LIVE + V8 | 806 | 62.8 | 1.15 | 20.5 | 12.0 | 271 / 1.17 | 1.43/.19/1.35/1.34/1.24/1.19 | 0.95 | 1.30 |
| LIVE and band 2.0 (filter) | 169 | 78.1 | 4.70 | 44.9 | 2.3 | 58 / 6.10 | 7.11/-/3.39/9.46/2.70/5.24 (2022 "-": no PF reported) | 4.46 | 4.50 |
| LIVE and band 2.5 (filter) | 151 | 79.5 | 4.09 | 35.2 | 2.3 | 52 / 5.76 | 6.32/-/2.64/7.63/2.77/4.79 | 3.60 | 4.01 |
| LIVE and NOT band 2.0 | 105 | 73.3 | 2.30 | 12.9 | 2.7 | 21 / 1.79 | 1.82/.00/1.14/18.80/1.61/1.69 | 1.25 | 4.60 |
Single-stock sleeve (V1-V8): avg trade only +0.16% to +0.25% after slippage, hold ~4 days, worst trade -21% to -41%. The part of V4/V5/V6 that does not overlap LIVE (only 2-7% of band signals are LIVE signals) has PF 1.05-1.11, so it is different from LIVE but too weak to add: every combination drops PF to 1.15-1.20, lowers return and raises realized drawdown 5-7x.
Filter use: "LIVE and band 2.0" looks better in 2021-23 (4.46 vs 2.99) but is WORSE in the 2024-25 confirmation (4.50 vs 5.59) and gives up 18 points of return, so it fails. (Filter trade counts add to more than 243 because removing trades frees slots.)
Verdict: NOT a promotion candidate; the published QQQ edge does not carry over to this stock universe in any version tried. Nothing added to challenger.py. Live files untouched. Added tests/test_lab_hlband.py.
Next run: own idea.

## 2026-11-29 (run 95) - qualification MARGIN against the partial-bar loss of run 93 (own idea; run 94 was web). Script: lab_margin.py
Question: the bot decides ~15 min before the close (run 93: under simulated price noise the live setup loses PF). Can a rule computable at 15:45 win it back?
Rule: judge each signal (rules A/E/F AND zreg20<-1.5) on the observed price and on a shifted price obs x (1 + m x sd60). m>0 = stricter, must still qualify after a small bounce (observed AND shifted). m<0 = looser, observed OR shifted. m=0 = live. vol60 and breadth stay on the observed price. Same noise model as run 93 (decision = close x (1 + k x sd60 x z), fills at the official close, exit decided on the close). k is an ASSUMPTION, not measured.
Portfolio 10% x 12, 4/day, flat size, realized-only DD. Data through 2026-11-24. 100 seeds per noisy row (medians; all margins share the same noise, so comparisons are paired). k=0 m=0 reproduces the documented backtest (243 / PF 4.24 / ret 62.9). Tried: 5 non-zero margins x 4 noise levels. Choice made on 2021-23, checked on 2024-25.
| k / m | Trades | Win % | PF | Ret % | DD % | L12 PF | PF 21-23 | PF 24-25 | PF 2021/22/23/24/25/26 | seeds beating m=0: PF / ret / 24-25 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 / -0.1 | 264 | 73.9 | 2.96 | 52.8 | 3.2 | 2.64 | 2.70 | 3.90 | 4.40/.12/2.04/6.82/2.39/2.25 | - |
| 0 / 0 (documented) | 243 | 77.8 | 4.24 | 62.9 | 2.5 | 4.76 | 2.99 | 5.59 | 4.11/.12/2.70/11.74/3.10/4.10 | - |
| 0 / +0.1 | 213 | 78.4 | 4.33 | 54.4 | 2.0 | 5.21 | 3.42 | 5.18 | 3.92/.12/3.56/11.12/3.03/4.40 | - |
| 0 / +0.2 | 191 | 78.5 | 4.76 | 51.5 | 2.0 | 5.93 | 3.81 | 5.41 | 6.65/.12/3.10/15.26/2.79/5.11 | - |
| 0.1 / 0 | 246 | 76.3 | 3.44 | 54.2 | 3.0 | 3.46 | 2.80 | 4.40 | 4.05/.12/2.35/8.53/2.51/3.02 | - |
| 0.1 / +0.1 | 220 | 77.2 | 3.84 | 52.7 | 2.5 | 4.38 | 2.99 | 4.88 | 4.11/.12/2.67/11.75/2.67/3.81 | 93 / 39 / 75% |
| 0.1 / +0.2 | 193 | 77.7 | 4.21 | 47.8 | 2.4 | 5.85 | 3.09 | 4.76 | 5.36/.12/2.58/12.73/2.50/5.47 | 98 / 10 / 63% |
| 0.2 / -0.2 | 303 | 71.9 | 2.36 | 46.9 | 4.5 | 2.37 | 1.63 | 3.51 | 3.58/.81/1.15/6.20/2.25/2.09 | 5 / 35 / 33% |
| 0.2 / -0.1 | 278 | 73.3 | 2.63 | 48.6 | 4.0 | 2.59 | 2.07 | 3.80 | 3.92/.81/1.56/7.15/2.26/2.25 | 9 / 43 / 48% |
| 0.2 / 0 | 250 | 74.6 | 2.99 | 48.5 | 3.4 | 3.13 | 2.50 | 3.81 | 4.26/.12/1.97/7.83/2.19/2.76 | - |
| 0.2 / +0.05 | 237 | 75.3 | 3.15 | 47.8 | 3.2 | 3.33 | 2.59 | 4.02 | 4.24/.12/2.04/8.62/2.19/2.91 | 70 / 42 / 51% |
| 0.2 / +0.1 | 223 | 75.7 | 3.31 | 46.4 | 2.9 | 3.62 | 2.72 | 4.01 | 4.51/.12/2.25/9.63/2.16/3.32 | 85 / 33 / 58% |
| 0.2 / +0.2 | 195 | 76.8 | 3.70 | 43.3 | 2.5 | 4.39 | 3.02 | 4.17 | 5.12/.12/2.40/10.57/2.21/4.15 | 96 / 15 / 66% |
| 0.3 / 0 | 258 | 73.6 | 2.67 | 44.0 | 3.5 | 2.87 | 2.06 | 3.46 | 4.23/.81/1.52/7.04/2.13/2.62 | - |
| 0.3 / +0.1 | 230 | 74.7 | 2.94 | 43.2 | 3.2 | 3.32 | 2.33 | 3.63 | 4.45/.17/1.75/8.33/2.00/3.00 | 87 / 31 / 50% |
| 0.3 / +0.2 | 201 | 75.6 | 3.26 | 39.7 | 2.8 | 3.75 | 2.66 | 3.58 | 4.88/.12/1.94/8.80/1.95/3.58 | 93 / 14 / 51% |
(k=0.1 and 0.3 rows for m=-0.2/-0.1/+0.05 show the same ordering; run the script for the full grid.)
Findings:
1. LOOSER qualification (catching near-misses) is worse at every noise level and on clean closes. Do not loosen thresholds to make up for the 15:45 decision.
2. STRICTER qualification raises PF steadily and lowers drawdown, but takes fewer trades and earns less total return. At k=0.2, m=+0.2 gets back about half of the lost PF (2.99 -> 3.70 vs 4.24) and gives up about 5 return points.
3. Confirmation is weak. The gain is mainly in 2021-23 (the selection years). In 2024-25 it is small (paired wins 63-75% of seeds at k=0.1, 51-66% at k=0.2, about a coin flip at k=0.3), 2025 PF improves little or not at all, and on clean closes 2024-25 is slightly worse (5.41 vs 5.59). This looks like "deeper signals are a bit better per trade", with little evidence of a specific cure for decision noise.
Verdict: NOT a promotion candidate (fails the total-return bar; weak confirmation; rests on an unmeasured noise model). Nothing added to challenger.py (the weekly job uses official closes, so it could not test the live problem). No change suggested to the daily round beyond finding 1. The 15:45-vs-close signal log proposed in run 93 is still the way to measure the real gap. Added tests/test_lab_margin.py. Live files untouched.
Next run: web.

## 2026-11-29 (run 96) - monthly overnight / intraday return persistence, "tug of war" (web idea: Lou, Polk & Skouras, JFE 2019). Script: lab_tugofwar.py
Sources (fetched through a fetch agent): https://personal.lse.ac.uk/polk/research/TugOfWar.pdf (about the first third read verbatim, incl. the persistence design and Table 1) , https://alphaarchitect.com/2015/02/overnight-momentum-vs-intraday-momentum/ . Paper claim (unverified; 1993-2013, value-weighted deciles, ex-microcaps): last month's overnight winners keep winning OVERNIGHT and give it back intraday (and the mirror for intraday winners). It reports return COMPONENTS only, not a tradeable overnight-only strategy, and no cost analysis. Run 37 / run 18 only used the split on the signal-day decline; the cross-sectional monthly sort is new here.
Rules: overnight = open/prior close-1, intraday = close/open-1, compounded over the formation window. Universe = non-ETF cached stocks with 253 bars (median 126). Sort at each month-end close, quintile (about 25 stocks), hold to the next month-end close, 0.05% slip, 4 ATR stop, SPY>200d gate in sleeves; sleeve 10% x 10 (sector cap 2), combined shared 10% x 12, 4/day. DEVIATIONS: the daily bar open replaces the paper's 9:30-10:00 VWAP (the cached bars' open may be a thin first print), equal weight, today's survivor watchlist. Sample starts 2021-07; data through 2026-11-24. Selection 2021-23, confirm 2024-25, 2026 used for no choice (shown for the last-12-month bar).

A. Gross decomposition, next-month excess over the equal-weight universe, % per month (21-23 / 24-25):
| Sort (top quintile) | next overnight | next intraday | next close-to-close |
|---|---|---|---|
| overnight 1m | -0.39 (t -1.4) / +1.28 (t 3.0) | -0.67 / -1.22 | -1.02 (t -2.4) / +0.09 |
| overnight 12m | +0.24 (t 0.8) / +1.59 (t 3.5) | -0.64 / -0.62 | -0.39 / +0.91 |
| intraday 1m | -0.35 / +0.38 | +0.46 (t 1.4) / +0.83 (t 2.5) | +0.07 / +1.20 (t 2.3) |
(A uses every month; sleeve excess below uses gated months only, so the intraday-1m numbers differ.) Bottom overnight-12m stocks lagged overnight in both periods (-0.69 / -0.83). The paper's pattern is weak or wrong-signed for the 1-month overnight sort in 2021-23 and clearer in 2024-25.

B. Sleeves (6 pre-specified, incl. 1 control):
| Variant | Trades | Win % | PF | Return % | Max DD % (realized) | L12 PF | PF 2021/22/23/24/25/26 | random-pick placebo: PF / return beats |
|---|---|---|---|---|---|---|---|---|
| LIVE ref (vol60+zreg) | 243 | 77.8 | 4.24 | 62.9 | 2.5 | 4.76 | 4.11/.12/2.70/11.74/3.10/4.10 | - |
| V1 top overnight 1m | 500 | 50.2 | 1.28 | 65.6 | 30.4 | 2.07 | .94/.12/1.20/1.34/1.67/2.01 | 83% / 94% |
| V2 top overnight 12m | 500 | 48.2 | 1.17 | 40.5 | 33.1 | 1.30 | .93/.20/.99/2.04/1.13/1.27 | 53% / 73% |
| V3 top overnight-minus-intraday 1m | 499 | 42.5 | 1.02 | 0.3 | 41.0 | 2.36 | .47/.09/1.15/1.17/1.02/2.11 | 11% / 11% |
| V4 top intraday 1m | 499 | 56.3 | 1.54 | 138.7 | 14.4 | 1.04 | 1.65/.40/1.78/2.08/2.35/0.90 | 100% / 100% |
| V5 bottom intraday 1m | 500 | 44.6 | 0.99 | -7.5 | 46.5 | 2.37 | .58/.12/1.24/.86/.94/2.57 | 7% / 5% |
| C1 bottom overnight 1m (control) | 500 | 50.8 | 1.19 | 37.3 | 35.5 | 1.24 | .63/.09/1.73/1.17/2.35/1.16 | - |
| LIVE + V1 | 365 | 62.2 | 1.53 | 65.0 | 15.5 | 2.41 | 1.03/.17/1.28/1.44/3.31/1.95 | |
| LIVE + V2 | 379 | 63.3 | 1.58 | 85.7 | 13.6 | 2.00 | 1.57/.22/1.64/2.26/1.38/1.76 | |
| LIVE + V3 | 389 | 60.9 | 1.60 | 80.2 | 18.2 | 3.18 | .46/.22/1.64/2.06/1.67/3.03 | |
| LIVE + V4 | 382 | 66.2 | 1.78 | 88.4 | 6.8 | 1.54 | 1.57/.58/1.73/2.33/2.85/1.32 | |
Daily mark-to-market ($100k): LIVE 62.4% / DD 3.0; V4 alone 127.1% / DD 17.7; LIVE+V4 85.7% / DD 9.1. Monthly correlation V4 vs LIVE 0.12, vs SPY 0.44.

C. Overnight-only trading (buy every close, sell next open, 100% invested). Top overnight-12m basket, gate: +114% at 0 cost, +41% at 2bp per side, -25% at 5bp; 2022 and 2023 negative at every cost level. Top overnight-1m: +96% / +29% / -31%. Whole universe: +41% / -7% / -50%. A gross edge over the universe exists but depends entirely on near-zero costs and good auction fills, and the bot cannot assume either. Rejected.

D. LIVE trades split by the stock's cross-sectional rank (all with 252d history: n=229, PF 4.43, ret 60.5%): overnight-21d upper half n=131 PF 5.10 ret 35.7 DD 1.3 vs lower half PF 2.72 ret 19.9; overnight-252d upper 4.27 vs lower 3.16; intraday-252d upper 4.37 vs lower 3.21. Both halves stay profitable; any filter fails the total-return bar. No tilt tested (tilt family judged saturated).

Robustness of V4 (added AFTER seeing it; diagnostics only, nothing re-selected): month-end neighbours: decile / third PF 1.55 / 1.55; formation 10/42/63/126d PF 1.29/1.41/1.36/1.25 (21d is the peak); skip last 3 days PF 1.42. Plain 1m total-return momentum has the same PF (1.55) and more return (149.9%, DD 19.5). Rebalance every 21 sessions on 7 shifted calendars: V4 PF 1.24/1.42/1.41/1.34/1.20/1.22/1.54, median 1.34 (month-end 1.54 ties the best); excess over universe positive 6/7 offsets in 2021-23 and 4/7 in 2024-25, with no 2021-23 offset above t=1.5. V4 minus plain momentum on the same offset is mixed (return higher on 3 of 7). Dropping the 10 biggest winners (hindsight; AMD, MU, PLTR, NET, NVDA, ...) cuts PF to 1.23, return 45%, and 2024-25 excess t to 0.9. 2026 sleeve PF 0.90, L12 PF 1.04.

Multiple comparisons: 11 sleeve/conditioner variants (6 sleeves + 6 half-splits, one of which is the mirror of another; plus 18 overnight-only cost/gate cells and about 25 robustness diagnostics). V4's 100% placebo score and t=2.4 came from the month-end calendar, which shifted calendars show to be on the lucky side; the placebo does not test timing luck.
Verdict: NOT a promotion candidate. V4 is far below the champion on PF (1.54 vs 4.24, typical offset about 1.34), weak in the last 12 months, and adding it cuts PF to 1.78 and triples drawdown. The intraday-vs-total-momentum split does not show a reliable advantage here. Nothing added to challenger.py. Live files untouched. Added tests/test_lab_tugofwar.py.
Method note for later runs: test any monthly sleeve on shifted 21-session calendars as well as month-end (earlier monthly sleeves, e.g. runs 25, 71, 77, 92, were rejected anyway).
Next run: own idea.

## 2026-11-29 (run 97) - trigger ablation of the live mean-reversion setup, plus a hidden-cooldown flaw in the reference backtest (own idea; run 96 was web). Scripts: lab_trigabl.py, lab_cooldown.py
No web sources. Question: rules A/E/F were chosen before the breadth, vol60 and regression-z filters existed. Do they still carry the edge, or would a looser trigger give more trades under those filters?
Rules: every row keeps uptrend (close>SMA50>SMA200), SPY>200d, breadth>=10%, vol60>=1.75%, zreg20<-1.5, exit close > prior high, hold 7, 4 ATR stop, 10% x 12, 4/day, weakest-peer rank, flat size, realized-only DD. In the ablation rows ALL filters are applied first, then a 3-bar per-symbol cooldown, so every trigger is treated alike. Data through 2026-11-24. 2026 used for no choice (it is inside the full-period and L12 columns). Selection 2021-23, confirm 2024-25.

### A. Triggers (full period)
| Variant | Trades | Win % | PF | Return % | Max DD % | L12 PF | PF 2021/22/23/24/25/26 | PF 21-23 / 24-25 |
|---|---|---|---|---|---|---|---|---|
| V0 live A+E+F | 253 | 76.7 | 3.59 | 59.8 | 2.5 | 3.88 | 4.22/.12/2.65/12.19/1.97/3.50 | 3.00 / 4.08 |
| V1 no trigger (filters only) | 681 | 66.7 | 1.56 | 59.1 | 9.4 | 1.95 | 2.13/.47/.94/1.93/1.70/1.89 | 1.16 / 1.81 |
| V2 IBS<0.25 only | 513 | 64.5 | 1.41 | 33.3 | 9.6 | 1.74 | 1.71/.44/.99/1.62/2.07/1.65 | 1.04 / 1.82 |
| V3 RSI2<10, no extras | 409 | 69.4 | 2.06 | 53.7 | 5.8 | 2.38 | 2.41/.59/1.03/4.13/2.00/2.15 | 1.38 / 2.90 |
| V4 RSI2<15 | 517 | 69.6 | 1.69 | 50.3 | 7.8 | 2.41 | 1.68/.33/1.14/3.32/1.38/2.28 | 1.13 / 2.09 |
| V5 RSI2<25 | 634 | 67.7 | 1.64 | 60.9 | 8.8 | 2.21 | 1.56/.53/.99/2.71/1.60/2.16 | 1.06 / 2.07 |
| V6 no trigger, zreg<-2.0 | 376 | 66.5 | 1.40 | 22.2 | 11.0 | 2.05 | 2.52/.09/.67/3.31/.99/2.08 | 0.86 / 1.75 |
| V0 first, then IBS<0.25 | 568 | 66.2 | 1.55 | 49.6 | 10.1 | 1.81 | 1.99/.42/.93/2.60/1.77/1.72 | 1.05 / 2.16 |
| V0 first, then RSI2<10 | 411 | 70.3 | 2.15 | 57.2 | 5.8 | 2.45 | 2.32/.59/1.05/5.33/1.99/2.22 | 1.37 / 3.22 |
| V0 first, then RSI2<15 | 530 | 71.3 | 1.91 | 67.0 | 7.8 | 2.57 | 1.67/.33/1.16/5.09/1.71/2.46 | 1.14 / 2.79 |
Signals only the looser trigger adds, traded alone: PF 1.24-1.64 overall, 0.78-1.03 in 2021-23, 1.55-2.67 in 2024-25. The only gain anywhere is +7 return points for "V0 then RSI2<15", at about half the PF and 3x the drawdown.
Rule ablation (same method):
| Rules | Trades | PF | Return % | Max DD % | L12 PF |
|---|---|---|---|---|---|
| A only | 126 | 3.80 | 22.3 | 1.5 | 4.44 |
| E only | 105 | 4.13 | 23.9 | 2.4 | 3.45 |
| F only | 225 | 3.47 | 47.8 | 2.5 | 3.95 |
| E+F | 253 | 3.59 | 59.8 | 2.5 | 3.88 |
| A+F | 225 | 3.46 | 47.7 | 2.5 | 3.95 |
| A+E | 179 | 3.94 | 38.0 | 2.0 | 4.04 |
E+F equals A+E+F, and A+F is nearly F alone: A adds no signals under today's filters (it only changes priority). F supplies most of the return; E adds real extra trades. Keep the three rules.
Verdict A: the RSI(2) pullback trigger still carries the edge (extends run 39 to the zreg setup). Loosening is rejected.

### B. FLAW: the reference backtest has a cooldown the live bot does not have
sweep2.sig2 / portfolio_test.gen applies a 3-bar cooldown PER RULE on raw signals, BEFORE breadth / vol60 / zreg. So a raw signal that FAILS those filters hides a qualifying signal on the same stock in the next sessions. bot._mr_scan has no such rule (cooldown_minutes only follows an exit; read in code). The reference candidates are a strict subset: 321 vs 397.
| Variant | Trades | Win % | PF | Return % | Max DD % | L12 PF | PF 2021/22/23/24/25/26 | PF 21-23 / 24-25 |
|---|---|---|---|---|---|---|---|---|
| reference (cooldown before filters) | 243 | 77.8 | 4.24 | 62.9 | 2.5 | 4.76 | 4.11/.12/2.70/11.74/3.10/4.10 | 2.99 / 5.59 |
| filters first, cooldown 0 (closest to live) | 254 | 76.0 | 3.48 | 58.5 | 2.5 | 3.88 | 4.22/.12/2.27/12.06/1.97/3.50 | 2.74 / 4.05 |
| reference + live tilt (PF size-weighted) | 243 | 77.8 | 5.07 | 71.9 | 2.0 | 4.99 | 7.63/.20/4.58/11.74/3.27/4.27 | 5.25 / 5.61 |
| cooldown 0 + live tilt | 254 | 76.0 | 4.12 | 67.9 | 2.5 | 4.29 | 7.84/.20/3.95/12.19/2.02/3.83 | 4.88 / 3.95 |
Filters-first with cooldown 1/2/3/5/10: PF 3.48-3.59 (10: 3.55), return 57.5-59.8, so the result is about WHERE the cooldown sits, not its length. $100k simulator with daily mark-to-market: reference PF 4.18 / ret 61.8 / DD 3.0 / worst trade -0.9% of equity; cooldown 0: 3.41 / 57.3 / 2.9 / -2.0%.
The 76 hidden signals traded alone (no slot limits): win 75%, PF 1.83, +0.90% avg; by year 2021 6 trades all wins, 2023 PF 0.54, 2024 16.0, 2025 0.41, 2026 2.65. They are still profitable.
Should live adopt the suppression as a filter? Not on this evidence: vs the live-like row the reference is better on PF, return, L12 and 2023/2025/2026, but worse in 2021 and 2024 (fails "all but one non-2022 year"), it was found by accident (an artifact, not a hypothesis), and the hidden group's yearly PF swings widely on 6-24 trades. NOT a promotion candidate.
Who is affected: all lab rows built from PT.gen followed by post-filters, including "LIVE ref (vol60+zreg)" in recent runs and the filtered champion rows in challengers.md. Comparisons made against the same reference stay internally consistent, but their ABSOLUTE levels are optimistic, and a conditioner's measured gain was not checked on the live-like signal set. Any future candidate should be re-checked with lab_trigabl.trades(..., cooldown=0).
challenger.py left as is (changing the champion's definition would break week-to-week comparison; left for the daily round to decide).

Multiple comparisons: 15 trigger/rule variants (6 replacements, 3 unions, 6 rule subsets) + 5 cooldown settings beside the base 3. Nothing was picked as a winner. Caveats: survivor-biased watchlist; 2025/2026 differences rest on small groups.
NOTES FOR THE DAILY ROUND (no live change): (1) For live expectations use about PF 3.5 flat / 4.1 tilted as the official-close backtest, not 4.24 / 5.07; the partial-bar (run 93) and market-gate (run 91) effects come on top and were not re-measured on this signal set. (2) No trigger change recommended.
Verdict: no promotion candidate; nothing added to challenger.py. Live files untouched. Added tests/test_lab_cooldown.py (249 tests pass).
Next run: web.

## 2026-11-29 (run 98) - sectoral intramonth momentum cycle in sector ETFs (web idea: Quantpedia / Nathan, Suominen & Tasa). Script: lab_intramonth.py
Source (fetched through a fetch agent): https://quantpedia.com/sectoral-intramonth-momentum-cycle/ (Dujava, Aug 2026; cites Nathan/Suominen/Tasa 2026, SSRN 6426026, not fetched). Published claim (unverified; 1998-2026, gross, no cost figures, no out-of-sample test): composite Sharpe about 0.54-0.55, 3.8% a year (vs short SPY) / 6.0% (long-short), max DD 15-22%. Runs 10 (monthly sector rotation) and 2 / TOM runs did not test intramonth sector windows.
Rules: XLB XLE XLF XLI XLK XLP XLU XLV XLY ranked by 252-day return at each month-end close. D = last session of a month. PRE: buy top 3 at close D-10 (previous month-end ranking), sell close D-5. D1: re-rank, buy top 3 at close D, sell close D+1. REV: buy bottom 3 at close D+1, sell close D+3. COMPOSITE = all three, cash otherwise. Books: long-only, long-short (opposite third short), short-SPY hedge; controls = SPY and 9-sector equal weight in the SAME windows. DEVIATION / lookahead: D ranking uses close D and fills at close D (the lag-1 row removes this).
Data: cache through 2026-11-24; first trade 2021-07-30, so the sample sits almost entirely INSIDE the article's; only 13 windows are after it. 2021-23 vs 2024-25 shown; nothing was selected (published rules only).

A. Books at 100% per side, daily marked, 0.02% per side (win and PF are per window)
| Book | Windows | Win % | PF | Return % | Max DD % | L12 PF | PF 2021/22/23/24/25/26 | PF 21-23 / 24-25 | Return % at 0 / 5bp |
|---|---|---|---|---|---|---|---|---|---|
| COMPOSITE long-only | 191 | 55.0 | 0.93 | -9.8 | 26.3 | 2.06 | 2.50/.74/.72/.67/1.12/2.26 | .84 / .85 | -2.6 / -19.6 |
| COMPOSITE long-short | 191 | 52.4 | 1.03 | 1.3 | 16.2 | 1.02 | 1.87/1.08/1.05/.69/1.04/1.07 | 1.17 / .85 | 18.0 / -19.5 |
| COMPOSITE vs short SPY | 191 | 43.5 | 0.80 | -13.7 | 21.1 | 1.06 | 1.10/1.03/.64/.39/.68/1.22 | .88 / .51 | 0.6 / -31.4 |
| control: SPY, same windows | 191 | 54.5 | 0.92 | -10.8 | 24.3 | 1.39 | 2.55/.64/.74/.90/1.16/1.29 | .77 / 1.02 | -3.7 / -20.5 |
| control: equal weight, same windows | 191 | 51.3 | 0.86 | -14.9 | 27.5 | 1.87 | 2.36/.73/.59/.71/1.04/1.80 | .75 / .84 | -8.1 / -24.1 |
| PRE long-short | 63 | 54.0 | 1.15 | 5.2 | 12.6 | 1.85 | | .86 / 1.30 | 10.6 / -2.5 |
| D1 long-short | 64 | 54.7 | 0.93 | -2.4 | 12.8 | 0.63 | | 1.87 / .36 | 2.7 / -9.6 |
| REV long-short | 64 | 48.4 | 0.97 | -1.3 | 7.0 | 0.69 | | 1.17 / .91 | 3.9 / -8.6 |
SPY buy and hold over the same dates: +64.0%, max DD 25.4.

B. Does the sector choice add anything? Chosen basket minus equal weight, bp per window (t): composite 2021-23 +4.3 (0.48), 2024-25 -1.2 (-0.15), all +3.4 (0.60). D1 flips: +18.9 (1.6) then -18.8 (-1.9). Random 3-of-9 picks on the same calendar (2000 draws): the real composite beats 75%, PRE 80%, D1 62%, REV 48%. After the article's sample (13 windows, gross sum of window returns): long +8.0, equal weight +6.5, long-short +5.7, SPY-hedged +0.6: too few to mean anything.

C. Calendar placebo (all legs moved by 0..20 sessions, gross): composite excess +3.4bp ranks 8/21 (median shifted +1.8, range -8.0..9.6); long-short return ranks 4/21 (+18.0 vs median +0.4, range -28..35); long-only return ranks 15/21 (-2.6 vs median shifted +23.4). The published windows are not special.

D. Robustness (long-only / long-short return at 2bp): rank at close-1 -16.3 / -5.4; lookback 126d -11.3 / -3.8; 63d -23.8 / -27.1; top-2 -12.8 / 2.6; top-4 -12.3 / -4.1. All weaker than or about equal to the gross published setting; none rescues it.

E. Long-only sleeve in the champion simulator (10% x 12, 4/day, 0.05% slip, no stop, sleeve yields priority to the champion; PF per ETF position)
| Variant | Trades | Win % | PF | Return % | Max DD % (realized) | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref (documented) | 243 | 77.8 | 4.24 | 62.9 | 2.5 | 4.76 | 4.11/.12/2.70/11.74/3.10/4.10 |
| LIVE-like (cooldown 0, run 97) | 254 | 76.0 | 3.48 | 58.5 | 2.5 | 3.88 | 4.22/.12/2.27/12.06/1.97/3.50 |
| sleeve COMPOSITE | 573 | 51.3 | 0.87 | -5.8 | 9.7 | 1.32 | 1.71/.75/.69/.65/.99/1.37 |
| sleeve COMPOSITE, SPY>200d | 453 | 50.1 | 0.84 | -5.5 | 9.4 | 1.34 | 1.71/.28/.57/.65/1.02/1.40 |
| sleeve PRE / D1 / REV | 189/192/192 | 55/51/49 | .79/.91/.99 | -4.6/-1.1/-0.1 | 8.0/4.3/4.9 | 1.43/.87/2.20 | |
| LIVE ref + sleeve COMPOSITE | 799 | 59.3 | 1.72 | 53.6 | 5.4 | 2.78 | 2.88/.73/1.20/2.33/1.76/2.58 |
| LIVE-like + sleeve COMPOSITE | 808 | 58.9 | 1.63 | 48.9 | 5.4 | 2.50 | 2.94/.73/1.14/2.38/1.44/2.39 |
Monthly correlation with LIVE 0.03-0.17, but with no positive return there is nothing to diversify into: every sleeve lowers the combined return and PF.

Multiple comparisons: 12 books (4 leg sets x 3 constructions) at 3 cost levels, 5 robustness settings, 21 calendar offsets, 5 portfolio sleeves. Nothing was picked as a winner.
Caveats: about 5 years and 64 months is a weak test of a 28-year claim (a small real effect cannot be ruled out: the t-stats are near zero, not strongly negative); nine ETFs; ETF costs may be nearer 1bp than 5bp, but 0bp does not change the verdict on long-only; short borrow not charged.
Verdict: NOT a promotion candidate. Long-only loses money, long-short is about flat after 2bp per side, sector choice adds no reliable excess, and the published calendar is ordinary among shifted ones. Nothing added to challenger.py. Live files untouched. Added tests/test_lab_intramonth.py (252 tests pass).
Next run: own idea.

## 2026-11-29 (run 99) - audit of every live filter on the live-like signal set (own idea; run 98 was web). Script: lab_filteraudit.py
No web sources. Follow-up to run 97: the filters' gains were measured on the reference set with the pre-filter cooldown, never on the signals the bot can actually take. Rules: all A/E/F trigger days (15,821 raw), then all filters, no pre-filter cooldown (LIVE-like = uptrend close>SMA50>SMA200, SPY>200d, breadth>=10%, vol60>=1.75, zreg20<-1.5; exit close > prior high, hold 7, 4 ATR stop; 10% x 12, 4/day, sector cap 2, weakest-peer rank, flat size, realized-only DD). It reproduces run 97's cooldown-0 row. Data through 2026-11-24. 2021-23 = early, 2024-25 = check; 2026 appears in the full/L12/yearly columns but in no judgement or placebo.
IMPORTANT LIMIT: neither window is a true holdout. The live filters were picked over many earlier runs that saw all these years. This test asks "does each filter beat dropping the same number of signals at random?", not "will it work out of sample".

### A. Leave one filter out
| Variant | Trades | Win % | PF | Return % | Max DD % | L12 PF | PF 2021/22/23/24/25/26 | PF 21-23 / 24-25 |
|---|---|---|---|---|---|---|---|---|
| LIVE-like | 254 | 76.0 | 3.48 | 58.5 | 2.5 | 3.88 | 4.22/.12/2.27/12.06/1.97/3.50 | 2.74 / 4.05 |
| no zreg | 321 | 72.3 | 2.46 | 54.8 | 4.3 | 3.06 | 2.46/.87/1.54/4.79/1.70/2.74 | 1.86 / 2.83 |
| no vol60 | 532 | 70.9 | 2.02 | 57.2 | 3.7 | 2.89 | 2.11/.10/1.53/2.72/1.89/2.55 | 1.49 / 2.31 |
| no breadth | 298 | 75.2 | 2.57 | 55.2 | 3.7 | 1.81 | 5.06/.12/2.45/7.59/1.71/1.65 | 3.09 / 3.26 |
| no SPY>200d gate | 298 | 73.5 | 2.62 | 53.0 | 5.7 | 3.92 | 4.22/.35/2.58/12.06/1.97/3.55 | 1.47 / 4.05 |
| no stock trend filter | 907 | 65.4 | 1.29 | 45.8 | 12.9 | 1.74 | 1.59/.12/1.33/1.14/1.49/1.72 | 1.02 / 1.29 |
| trend = close>SMA200 only | 542 | 67.0 | 1.52 | 46.6 | 6.9 | 1.92 | 1.53/.09/1.55/1.87/1.15/2.00 | 1.24 / 1.50 |

### B. Placebo: real filter vs 1000 random thinnings of the pool without it (percentile of random draws beaten: PF / return)
| Filter | 2021-23 | 2024-25 | 2021-25 |
|---|---|---|---|
| zreg < -1.5 | 99 / 95 | 99 / 100 | 100 / 100 |
| vol60 >= 1.75 | 100 / 100 | 100 / 100 | 100 / 100 |
| stock uptrend | 100 / 98 | 100 / 100 | 100 / 100 |
| SPY > 200d (random whole days) | 100 / 99 | removes nothing | 100 / 100 |
| breadth >= 10% (random single signals) | 13 / 4 | 98 / 96 | 93 / 72 |
| breadth >= 10% (random whole days) | 20 / 11 | 98 / 94 | 89 / 65 |
Percentiles are rounded.

Breadth detail: the 19 trades it removes in 2021-23 were very good (PF 6.66, win 84%); the 28 removed in 2024-25 were bad (PF 0.75). On 2021-23 alone it would NOT have been chosen. Its full-period PF gain over "no breadth" comes from 2024, 2025 and 2026; "no breadth" has higher PF in 2021 and 2023. This is the weakest of the entry filters.

### C. Neighbours (one setting changed; 15 tried)
| Setting | Trades | PF | Return % | Max DD % | L12 PF | PF 2021/22/23/24/25/26 | PF 21-23 / 24-25 |
|---|---|---|---|---|---|---|---|
| zreg -1.0 / -1.25 | 294 / 283 | 2.72 / 2.87 | 55.8 / 56.5 | 3.6 / 3.6 | 2.97 / 3.05 | | 2.20/3.20 ; 2.41/3.32 |
| zreg -1.75 | 214 | 3.76 | 52.9 | 2.5 | 4.05 | 6.56/.12/2.43/14.64/1.93/3.71 | 3.26 / 4.16 |
| zreg -2.0 | 147 | 2.81 | 27.0 | 4.4 | 3.22 | 8.15/-/1.53/13.31/.92/3.27 | 2.73 / 2.62 |
| vol 1.25 | 414 | 2.17 | 52.2 | 3.4 | 2.80 | 2.86/.02/1.79/3.33/1.65/2.52 | 1.72 / 2.36 |
| vol 1.5 | 323 | 2.92 | 62.5 | 4.0 | 3.76 | 3.33/.04/2.42/5.35/1.81/3.40 | 2.38 / 3.01 |
| vol 2.0 | 193 | 3.88 | 51.1 | 2.8 | 4.37 | 90.8/0/1.87/13.05/1.93/3.98 | 3.64 / 3.96 |
| vol 2.25 | 153 | 3.78 | 41.3 | 2.0 | 3.84 | 77.7/-/2.33/12.91/1.90/3.47 | 4.59 / 3.61 |
| breadth 5% | 285 | 2.66 | 54.3 | 3.4 | 1.89 | 5.37/.12/2.00/13.14/1.76/1.67 | 2.85 / 3.79 |
| breadth 15% | 215 | 4.29 | 53.5 | 2.5 | 3.83 | 7.46/.26/2.22/11.64/4.06/3.26 | 3.20 / 6.56 |
| breadth 20% | 170 | 5.75 | 46.1 | 1.9 | 7.51 | 85.4/.26/2.93/8.30/4.46/6.54 | 5.29 / 5.76 |
| hold 5 / 10 | 254 / 253 | 3.16 / 3.43 | 52.5 / 58.2 | 2.9 / 3.1 | 2.75 / 4.21 | | 2.90/3.88 ; 2.72/3.72 |
| stop 3 / 6 ATR | 254 / 254 | 3.42 / 3.56 | 57.9 / 59.1 | 3.2 / 2.5 | 3.74 / 3.88 | | 2.59/4.15 ; 2.74/4.28 |
("-" = no PF reported. Huge 2021 PFs are from a handful of losing trades.)
Reading: hold and stop are flat, so they are not fragile. zreg is a real hump around -1.5 to -1.75. vol60 and breadth are a smooth trade-off: stricter = higher PF, fewer trades. Vol 2.0-2.25 costs return; vol 1.5 gains 4 return points but loses PF. Breadth 15-20% raises PF in BOTH windows (and lowers DD) but gives up 5-12 return points and does not improve enough years (15%: below live in 2023, 2024, 2026), so it fails the bar. Nothing meets all promotion criteria.

### D. Same-day ranking
Weakest-peer rank vs 500 random orders: PF percentile 46 (2021-23), 74 (2024-25), 74 (2021-25); return 30 / 65 / 57. No measurable value on this set (slots rarely bind). Harmless; do not count it as edge.

### E. Size tilt (PF size-weighted) vs the same daily multipliers shuffled across entry days (1000 draws)
| Tilt | PF | Return % | Max DD % | L12 PF | PF 2021/22/23/24/25/26 | beats shuffles PF/ret 21-23 | 24-25 | 21-25 |
|---|---|---|---|---|---|---|---|---|
| flat | 3.48 | 58.5 | 2.5 | 3.88 | 4.22/.12/2.27/12.06/1.97/3.50 | - | - | - |
| dispersion only | 3.62 | 65.8 | 3.0 | 3.98 | 5.86/.12/2.72/12.43/1.80/3.61 | 97/97 | 24/65 | 71/93 |
| SPY IBS only | 3.72 | 62.0 | 2.9 | 4.28 | 4.46/.20/3.23/12.47/1.91/3.73 | 99/99 | 33/71 | 82/95 |
| SPY volume only | 3.96 | 64.6 | 2.3 | 3.86 | 6.27/.12/2.78/11.94/2.36/3.55 | 99/99 | 83/84 | 99/97 |
| all three (live) | 4.12 | 67.9 | 2.5 | 4.29 | 7.84/.20/3.95/12.19/2.02/3.83 | 100/100 | 42/84 | 96/100 |
In 2024-25 the live tilt's PF is 3.95 vs 4.05 flat: no better than random day sizing on PF, mildly better on return (84th percentile, 26.6 vs 25.8 with average size 0.96). Dispersion and IBS flags show almost all their PF evidence in 2021-23; the SPY volume flag holds up best in both (and is the one live may under-fire on partial volume, run 93).

Multiple comparisons: 6 leave-one-out + 15 neighbours + 1 ranking test + 4 tilts, about 40 placebo cells. Nothing was picked as a winner; with this many cells a lone 95th-99th percentile means little, so only the filters at about 99+ in both windows are called solid. Caveats: today's watchlist (survivorship, probably strongest for the high-vol names vol60 keeps); official closes (partial-bar loss of run 93 and live gate vetoes of run 91 not included); random single-signal draws ignore same-day clustering and so can flatter stock-level filters (zreg, vol60, trend).

NOTES FOR THE DAILY ROUND (no live change made here):
1. Solid on the live-like set: stock uptrend, vol60, zreg, SPY>200d (the last rests on 2021-23 only). No change suggested; do not loosen them to get more trades.
2. Breadth>=10% has mixed evidence (negative 2021-23, positive 2024-25). Not enough to remove it or to move it to 15%.
3. Treat the size tilt's PF gain as uncertain: unconfirmed in 2024-25 apart from a small return gain. Size live expectations from the flat row (about PF 3.5 before live frictions). Not enough evidence to remove it.
4. Peer rank, hold length and stop width are not where the edge is; tuning them further is not worthwhile.
Verdict: robustness audit, NOT a promotion candidate; nothing added to challenger.py. Live files untouched. Added tests/test_lab_filteraudit.py (255 tests pass).
Next run: web.

## 2026-11-30 (run 100) - salience theory: monthly sleeve and conditioner of the live setup (web idea: Cosemans & Frehen). Script: lab_salience.py (`robust` argument = section D)
Sources: https://www.aaii.com/files/pdf/SalientStocks_FMA.pdf (July 2017 version; read through a fetch agent, only the first part verbatim, the rest as its summary); https://research.tilburguniversity.edu/en/publications/salience-theory-and-stock-prices-empirical-evidence/ (search hit only). https://alphaarchitect.com/salient-returns/ was also fetched: it covers a different paper (Sim & Kim, momentum screen), not used. Published claim (unverified; US 1931-2015, gross, no costs seen in the part read): low-ST stocks beat high-ST next month; spread 1.91%/month equal-weighted, 0.80% value-weighted.
Rules: per stock, day salience = |r - rm| / (|r| + |rm| + 0.1), rm = equal-weight mean of the universe that day; rank days (1 = most salient), weight 0.7^rank normalised to mean 1; ST = weighted mean return - plain mean return over the calendar month (>=15 sessions). 126 non-ETF stocks. Sort at month-end close, hold to next month-end. DEVIATIONS: large-cap watchlist only (paper says the effect is weaker there); quintiles, not deciles; signal and fill on the same close (D has a skip-1 row).
Data: cache through 2026-11-24; 65 months from 2021-05. Nothing was selected on any period (published settings); 2026 is shown only.

A. Next-month return minus equal-weight universe, % per month (t). LOW-HIGH positive = paper direction
| Sort | 2021-23 | 2024-25 | All | years 2021..2026 | rank IC all (t) |
|---|---|---|---|---|---|
| ST (paper) LOW-HIGH | +0.69 (1.1) | -1.01 (-1.2) | +0.05 (0.1) | -.82/1.34/1.05/-.59/-1.44/.60 | +.005 (0.3) |
| ST residual to 1m return | +0.63 (1.0) | +1.27 (1.8) | +0.74 (1.7) | .74/.70/.48/1.78/.76/-.29 | -.023 (-1.4) |
| ST residual to 1m return and MAX | +0.79 (1.4) | +1.09 (1.6) | +1.13 (2.3) | -.44/1.49/.92/1.50/.68/2.44 | -.027 (-1.6) |
| plain 1m return LOW-HIGH (reversal) | +0.72 (0.6) | -1.95 (-1.8) | -0.30 (-0.4) | -2.34/1.74/1.73/-1.43/-2.47/.48 | |
Rank correlation of ST with same-month return 0.68, with MAX 0.39. Raw ST fails: IC about zero and the sign flips in 2024-25 (both tails beat the universe by about 0.45%/month).

B. Monthly sleeves, SPY>200d, 10% x 10, 4 ATR stop (champion portfolio simulator, 0.05% slip)
| Variant | Trades | Win % | PF | Return % | Max DD % | L12 PF | PF 2021/22/23/24/25/26 | PF 21-23 / 24-25 |
|---|---|---|---|---|---|---|---|---|
| LIVE-like (cooldown 0, run 97), 10% x 12 | 254 | 76.0 | 3.48 | 58.5 | 2.5 | 3.88 | 4.22/.12/2.27/12.06/1.97/3.50 | 2.74 / 4.05 |
| S1 low ST (paper long side) | 519 | 48.7 | 1.13 | 27.2 | 36.4 | 1.57 | .86/.20/1.61/1.00/1.26/1.84 | 0.94 / 1.13 |
| S2 low ST residual (1m, MAX) | 520 | 52.7 | 1.28 | 74.8 | 35.5 | 1.80 | .73/.23/1.47/1.61/1.54/1.88 | 0.89 / 1.58 |
| control: high ST (paper short side) | 519 | 52.2 | 1.25 | 65.2 | 29.3 | 1.22 | 1.09/.09/1.24/1.78/2.04/1.14 | 0.87 / 1.90 |
| control: low 1m return | 520 | 49.0 | 0.98 | -8.9 | 42.7 | 1.21 | .77/.12/1.55/1.07/1.06/1.32 | 0.79 / 1.07 |
| LIVE-like + S1 (shared 12 slots) | 428 | 63.1 | 1.35 | 45.6 | 22.7 | 1.64 | .87/.18/1.82/1.79/1.53/1.61 | 1.02 / 1.65 |
| LIVE-like + S2 (shared 12 slots) | 406 | 62.6 | 1.30 | 41.0 | 22.1 | 1.53 | 1.02/.15/1.51/1.97/1.40/1.42 | 1.00 / 1.65 |
Random picks (same months and counts, 1000 draws; median PF 1.17, return 28.9%): S1 beats 37% PF / 47% return; S2 83% / 94%; high ST 78% / 91%; low 1m return 6% / 4%. SPY returned about +92% over the same months.
$100k simulator, daily mark-to-market: LIVE-like PF 3.42, ret 58.0%, DD 2.9%; S1 alone 1.10 / 21.0% / 37.8%; S2 alone 1.28 / 62.1% / 38.1%; LIVE+S1 1.34 / 42.8% / 23.6%; LIVE+S2 1.27 / 37.3% / 23.3%. Monthly correlation with LIVE 0.05 (S1) and 0.17 (S2). Low correlation, but adding either sleeve lowers return and raises drawdown about 8x, because it takes the champion's slots.

C. Conditioner on LIVE-like trades: stock's rolling ST rank at the signal close (21 / 10 / 63 days). Median rank of live signals 0.66 / 0.25 / 0.83.
| Filter | Trades | PF | Return % | PF 21-23 / 24-25 |
|---|---|---|---|---|
| ST21 rank<0.25 | 48 | 5.65 | 10.4 | fewer than 20 early trades (7, PF 0.72) / 13.61 |
| ST21 rank>=0.25 | 216 | 3.13 | 45.0 | 2.87 / 3.53 |
| ST10 rank<0.25 | 129 | 2.35 | 18.0 | 2.40 / 2.91 |
| ST10 rank>=0.50 | 91 | 4.60 | 21.7 | 4.38 / 3.84 |
| ST63 rank>=0.25 | 234 | 3.68 | 55.7 | 3.23 / 3.92 |
No stable rule: the 21d "low ST" tail looks high only in 2024+, the 10d rows are not monotone (rank<0.10 PF 4.54, <0.25 PF 2.35), the 63d filter adds 0.2 PF while losing 2.8 return points. Every filter gives up return.

D. Robustness of the residual spread (added AFTER seeing A, so post hoc; diagnostics only), all-months % per month (t):
- Settings, residual to (1m, MAX): delta 0.5 +0.76 (1.6); delta 0.9 +0.66 (1.5); theta 0.01 +0.59 (1.0; 2021-23 -0.33); skip 1 session +0.99 (2.2).
- Adding 21d volatility as a control: +0.05 (0.1) at base; range -0.15..+0.06 across delta/theta/skip.
- 7 shifted calendars (every 21 sessions), residual to (1m, MAX): +0.87/+0.58/+0.26/+0.03/+0.16/+0.06/+0.92; with 21d volatility too: +0.22/+0.19/+0.22/-0.45/-0.35/-0.36/-0.11.
So the t=2.3 result depends on the month-end calendar and disappears once volatility is controlled.

Multiple comparisons: 4 sorts + 2 IC-only controls, 4 sleeves + 2 combos, 12 conditioner filters, and about 48 post-hoc robustness cells. One t=2.3 among these is what chance gives.
Caveats: survivor-biased watchlist; 65 months is short against an 85-year claim (a small effect cannot be ruled out); large caps only; the paper was read only in part.
Verdict: NOT a promotion candidate, as a sleeve or a conditioner. Nothing added to challenger.py. Live files untouched. Added tests/test_lab_salience.py.
Next run: own idea.

## 2026-11-30 (run 101) - absolute vs market-relative volatility filter (own idea; run 100 was web). Script: lab_relvol.py (`all` argument prints every variant with 2026)
Sources: none. Question: the live cutoff vol60>=1.75% is a fixed number, so the share of stock-days that pass swings by year (2021 43%, 2022 72%, 2023 43%, 2024 39%, 2025 54%; median stock vol60 1.51-2.16%). Would a market-relative cutoff be better?
Rules: live-like signal set (all live filters first, no pre-filter cooldown; run 97), 10% x 12, 4/day, flat size. Only the vol test changes: (abs) vol60 >= %; (rank) the stock's percentile among the 126 stocks' vol60 that day >= q; (x_median) vol60 / that day's median stock vol60 >= k; (x_spy) vol60 / SPY vol60 >= k. Cache through 2026-11-24. Screen and choice on 2021-25 with 2026 not printed; 2026 opened only for live and the chosen variant.

| Variant | 21-23: n / PF / ret % | 24-25: n / PF / ret % | 21-25 PF / ret % / DD % | PF 2021/22/23/24/25 |
|---|---|---|---|---|
| no vol filter | 196 / 1.49 / 9.2 | 244 / 2.31 / 26.5 | 1.90 / 38.1 / 3.7 | 2.11/.10/1.53/2.72/1.89 |
| abs 1.5 | 100 / 2.38 / 10.8 | 144 / 3.01 / 26.2 | 2.76 / 39.8 / 4.0 | 3.33/.04/2.42/5.35/1.81 |
| abs 1.75 (LIVE) | 79 / 2.74 / 10.6 | 111 / 4.05 / 25.8 | 3.48 / 39.2 / 2.5 | 4.22/.12/2.27/12.06/1.97 |
| abs 2.0 | 57 / 3.64 / 10.9 | 86 / 3.96 / 20.5 | 3.83 / 33.6 / 2.8 | 90.8/0/1.87/13.05/1.93 |
| rank 0.5 | 97 / 2.30 / 10.4 | 129 / 3.66 / 26.7 | 3.03 / 39.8 / 2.6 | 2.63/.12/2.25/6.43/2.15 |
| rank 0.6 | 76 / 2.47 / 9.2 | 104 / 4.33 / 24.7 | 3.45 / 36.2 / 2.4 | 3.66/0/1.91/11.24/2.11 |
| rank 0.7 | 60 / 2.75 / 9.2 | 79 / 4.07 / 19.4 | 3.46 / 30.5 / 2.5 | 5.15/-/1.81/15.65/1.88 |
| rank 0.8 | 47 / 4.07 / 10.3 | 60 / 3.65 / 15.7 | 3.80 / 27.6 / 2.8 | 83.6/-/1.96/13.06/1.68 |
| x_median 1.0 / 1.15 | PF 2.30 / 2.62 | PF 3.67 / 4.11 | 3.04 / 39.9 ; 3.43 / 34.7 | |
| x_median 1.3 / 1.5 | PF 2.70 / 3.84 | PF 3.91 / 3.39 | 3.35 / 29.3 ; 3.56 / 23.9 | |
| x_spy 1.5 / 1.75 | PF 1.64 / 2.10 | PF 2.47 / 2.44 | 2.09 / 38.7 ; 2.31 / 37.9 | |
| x_spy 2.0 / 2.5 | PF 2.01 / 2.79 | PF 3.11 / 3.57 | 2.62 / 36.1 ; 3.25 / 32.3 | |
| rank 0.62 (matched count) | 74 / 2.59 / 9.4 | 101 / 4.37 / 24.1 | 3.54 / 35.8 / 2.4 | 4.32/0/1.87/12.77/2.04 |
| x_median 1.13 (matched) | 76 / 2.52 / 9.7 | 105 / 4.13 / 23.7 | 3.37 / 35.6 / 2.4 | 3.59/.28/2.00/10.01/2.04 |
| x_spy 2.23 (matched) | 77 / 2.47 / 9.9 | 121 / 3.03 / 22.3 | 2.81 / 34.4 / 3.7 | 3.64/0/1.94/5.44/1.78 |
| abs 1.75 AND rank 0.5 | 79 / 2.74 / 10.6 | 107 / 4.18 / 25.6 | 3.53 / 39.0 / 2.5 | 4.22/.12/2.27/12.06/2.01 |
| abs 1.75 OR rank 0.8 | identical to LIVE (every rank-0.8 pass already passes 1.75) | | | |
("-" = no PF reported. "Matched" thresholds give about the same number of 2021-23 signals as live. Huge 2021 PFs come from very few losing trades.)

2x2, trade level (LIVE vs rank 0.6): both pass 2021-23 n=106 PF 2.23, 2024-25 n=171 PF 3.71; both fail n=186 PF 0.86 / n=254 PF 1.42. The disagreement cells are tiny (only-absolute 11 / 15 trades, only-relative 14 / 5): the two filters pick nearly the same trades, so nothing can be concluded from the differences.

Choice on 2021-23 only (best PF among relative/hybrid variants keeping >=90% of live's 2021-23 return; 9 eligible): rank 0.8, PF 4.07 / ret 10.3 vs live 2.74 / 10.6. It FAILS the 2024-25 check: PF 3.65 / ret 15.7 vs 4.05 / 25.8.
Unsealed (all years): LIVE n=254 PF 3.48 ret 58.5 DD 2.5 L12 PF 3.88 (2026 PF 3.50); rank 0.8 n=131 PF 4.26 ret 39.9 DD 2.8 L12 PF 7.41 on only 30 trades (2026 PF 6.69). With the live size tilt: LIVE PF 4.12 / ret 67.9; rank 0.8 PF 4.99 / ret 47.7. Higher PF, but about 19-20 return points less; 2023 and 2025 are worse than live.

Multiple comparisons: 19 non-live variants (14 grid including abs 1.5/2.0, 3 matched, 2 hybrids) plus the no-filter control.
Caveats: today's watchlist (survivorship, strongest among high-vol names); the rank is over this watchlist, not the whole market; official closes. The calm and turbulent years here differ only moderately (no 2008/2017-type extremes), so this cannot say how the fixed cutoff behaves in a far calmer or wilder market: in a very calm one it would starve the strategy of signals, and rank >= about 0.6 would be the natural fallback to re-test.
Verdict: NOT a promotion candidate; nothing added to challenger.py. Evidence supports keeping the live absolute 1.75% cutoff: at matched trade counts relative versions are about equal (rank, median ratio) or worse (SPY ratio). Live files untouched. Added tests/test_lab_relvol.py (262 tests pass).
NOTE FOR THE DAILY ROUND: no change suggested. If signals dry up in a long calm market, a percentile-rank version is worth re-checking.
Next run: web.

## 2026-11-30 (run 102) - the "trend factor": moving averages of many lengths combined by cross-sectional regression (web idea: Han, Zhou & Zhu, JFE 2016). Script: lab_trendfactor.py
Sources (both secondary and read through a fetch agent; the original paper was NOT read): https://www.cxoadvisory.com/technical-trading/trend-factor-and-stock-returns/ (via https://cxoadvisory.com/?p=22343), https://core.ac.uk/download/162136972.pdf (2018 Aalto replication thesis, partly agent-summarised). Published claim (unverified): US common stocks 1926-2014, top-minus-bottom quintile 1.63%/month GROSS, turnover 66%/month.
Rules: month-end A(L) = mean of last L closes / close. Cross-sectional OLS with intercept of the month's return on A(L) from the previous month-end; expected coefficient = mean of the last 12 estimates; forecast = sum(coef x today's A(L)), no intercept. Long the top quintile, hold one month. 126 non-ETF stocks. DEVIATIONS: lags 3,5,10,20,50,100,200 only (400-1000 need more history); large-cap watchlist; signal and fill on the same close (A2 has skip rows).
Data: cache through 2026-11-24; 53 forecast months from 2022-05, so the "early" period is only 2022-2023 (20 months). Published settings, nothing chosen on any period; 2026 shown only.

A. Next-month return minus equal-weight universe, % per month (t)
| | 2022-23 | 2024-25 | All | years 2022..2026 |
|---|---|---|---|---|
| rank IC | -.046 (-0.9) | -.003 (-0.1) | -.020 (-0.6) | -.05/-.04/-.06/.06/-.01 |
| HIGH forecast excess | +0.08 (0.1) | -0.25 (-0.3) | -0.14 (-0.2) | .25/-.03/-1.29/.80/-.32 |
| LOW forecast excess | +0.42 (0.6) | +0.34 (0.5) | +0.45 (0.9) | .85/.13/.93/-.25/.80 |
| HIGH-LOW (paper direction positive) | -0.34 (-0.2) | -0.58 (-0.5) | -0.58 (-0.6) | -.60/-.17/-2.22/1.05/-1.12 |
Forecast is nearly unrelated to the same month's return (rank corr 0.06).
A2, 15 diagnostics (smoothing 6/18 months; 3 other lag sets; +400-day lag; skip 1/5 sessions; 7 shifted calendars): all-period HIGH-LOW between -1.17 and +0.41, 11 of 15 negative, no |t| above 1.2.

B. Sleeve, SPY>200d, 10% x 10, 4 ATR stop (champion portfolio simulator, 0.05% slip); first gated month 2022-11
| Variant | Trades | Win % | PF | Return % | Max DD % | L12 PF | PF 2022/23/24/25/26 | PF 22-23 / 24-25 |
|---|---|---|---|---|---|---|---|---|
| LIVE-like, flat, full history (2021-) | 254 | 76.0 | 3.48 | 58.5 | 2.5 | 3.88 | .12/2.27/12.06/1.97/3.50 (2021 4.22) | 2.74 (21-23) / 4.05 |
| LIVE-like, sleeve window | 218 | 75.7 | 3.48 | 49.9 | 2.5 | 3.88 | -/2.27/12.06/1.97/3.50 | 2.27 / 4.05 |
| top forecast quintile | 419 | 49.4 | 1.17 | 29.6 | 29.1 | 1.51 | .02/1.14/.97/1.63/1.34 | 0.87 / 1.27 |
| control: bottom quintile | 416 | 52.2 | 1.48 | 88.2 | 14.5 | 1.52 | .01/1.82/1.75/1.02/1.58 | 1.57 / 1.38 |
| LIVE-like + top (shared 12 slots) | 328 | 60.4 | 1.45 | 44.5 | 15.7 | 1.84 | .05/1.50/1.42/1.79/1.38 | 1.24 / 1.59 |
Top quintile vs 1000 random picks (same months and counts; median PF 1.26, return 36.8%): beats 26% on PF, 37% on return. SPY over the same window: +76%.
$100k simulator, daily mark-to-market, same window: LIVE-like PF 3.41, ret 49.5%, DD 2.9%; sleeve alone 1.21 / 39.0% / 30.9%; combined 1.46 / 47.5% / 16.4%. Monthly correlation 0.03. Uncorrelated, but adding it lowers return and multiplies drawdown about 6x.

C. Conditioner on LIVE-like stock signals (rank of the forecast across stocks, using coefficients from the last month-end before the signal day; n=218, PF 3.48, ret 49.9; median signal rank 0.53)
| Filter | Trades | PF | Return % | L12 PF | PF 2023/24/25/26 |
|---|---|---|---|---|---|
| rank>=0.50 / <0.50 | 133 / 99 | 3.00 / 3.85 | 25.2 / 20.5 | 4.34 / 2.12 | 101/3.72/1.97/3.87 ; 1.98/27.0/0.0/2.12 |
| rank>=0.80 / <0.80 | 86 / 150 | 2.99 / 3.27 | 18.1 / 26.5 | 6.93 / 1.87 | -/4.20/1.63/6.46 ; 2.21/13.33/2.07/1.60 |
| rank>=0.20 / <0.20 | 175 / 60 | 3.64 / 3.08 | 40.2 / 10.1 | 3.75 / 3.61 | 6.23/12.96/1.97/3.36 ; 1.59/13.13/-/3.61 |
(The two sides of a split can add to more than 218 because skipped same-day / slot-limited signals differ. Huge or "0.0" PFs come from very few trades.) No monotone or stable effect; every filter gives up 10-40 return points.

Data note found while checking: HON shows a -51% step on 2026-06-29. That date matches Honeywell's announced aerospace spin-off plus reverse split (https://www.honeywell.com/us/en/news/press-releases/2026/06/honeywell-board-of-directors-sets-record-date-and-announces-expected-timing-for-spin-off-of-honeywell-aerospace-and-honeywell-reverse-stock-split, search hit only, not opened). broker.py requests adjustment="split", which does not back-adjust for spin-offs, so this is the likely cause. Effect here: none (without HON: same sleeve PF/return, same all-period spread). No live-like HON trade in 2025-26.

Multiple comparisons: 1 published spec, 15 robustness diagnostics, 2 sleeves (one a control) + 1 combination, 6 conditioner splits.
Caveats: short sample against an 88-year claim; the paper's effect is reportedly stronger in hard-to-value stocks (small, volatile, low coverage) and this watchlist is large-cap and survivor-biased; no 400-1000 day lags; 126 stocks is a small cross-section for a 7-regressor fit. This does not refute the paper; it says there is no usable version of it on this universe.
Verdict: NOT a promotion candidate, as a sleeve or a conditioner. Nothing added to challenger.py. Live files untouched. Added tests/test_lab_trendfactor.py (272 tests pass).
NOTE FOR THE DAILY ROUND: no rule change suggested. Minor data caveat: spin-offs are not back-adjusted (HON 2026-06-29). By construction the inflated SMA200 would keep HON failing the uptrend filter until those old prices roll out of the window; a spin-off on a held position could also look like a crash through its stop.
Next run: own idea.

## 2026-11-30 (run 103) - parameter ENSEMBLE: 27 neighbouring configs instead of one hard cutoff per filter (own idea; run 102 was web). Script: lab_ensemble.py
Rules: live-like set (run 97/99: A+E+F, stock close>SMA50>SMA200, SPY>200d, no pre-filter cooldown, weakest-peer rank, hold 7, 4 ATR stop, exit close>prior high, 10% x 12, 4/day). Grid: vol60 >= {1.5, 1.75, 2.0} x zreg20 < {-1.25, -1.5, -1.75} x breadth >= {.07, .10, .13}. "Votes" = how many of the 27 configs accept a signal. Vote sizing = 10% x share / (mean share of the selected pool's 2021-23 signals), so the average bet is about 10%; largest bet about 16-17% (PF is then size-weighted). Chosen on 2021-23, checked on 2024-25. Data through 2026-11-24. No web source.

A. All 27 hard configs (flat size). Live = (1.75, -1.5, .10)
| | n min/med/max | PF min/med/max | Return % min/med/max | live PF (rank) | live return (rank) |
|---|---|---|---|---|---|
| 2021-23 | 46/79/120 | 1.78/2.91/4.17 | 9.3/10.9/12.8 | 2.74 (18/27) | 10.6 (17/27) |
| 2024-25 | 61/110/170 | 2.53/3.79/7.75 | 17.1/24.0/27.7 | 4.05 (8/27) | 25.8 (7/27) |
| 2021-25 | 107/190/290 | 2.21/3.48/5.56 | 28.9/37.2/42.2 | 3.48 (14/27) | 39.2 (8/27) |
The live cutoffs sit at the middle of their neighbourhood, so they are not a lucky peak WITHIN THIS GRID. All 27 stay above PF 1.7 in both periods. This does not remove selection bias in the filter family itself or survivorship. Rank correlation of config PF between periods 0.5 (configs overlap heavily, so not independent evidence). Best 2021-23 PF config (2.0, -1.25, .13; 4.17) gave 4.18 in 2024-25 (6th).

B. Ensemble variants, 2021-25 (5 variants + 2 flat controls)
| Variant | Trades | Win % | PF | Return % | Max DD % | PF 2021/22/23/24/25 | PF/ret 21-23 | PF/ret 24-25 |
|---|---|---|---|---|---|---|---|---|
| LIVE-like flat | 190 | 76.8 | 3.48 | 39.2 | 2.5 | 4.22/.12/2.27/12.06/1.97 | 2.74/10.6 | 4.05/25.8 |
| any vote, size by share | 290 | 72.1 | 3.32 | 63.1 | 4.7 | 5.99/.25/1.64/7.31/2.40 | 2.50/15.8 | 4.03/40.8 |
|   same trades flat (control) | 290 | 72.1 | 2.21 | 38.2 | 4.9 | 3.48/.19/1.52/4.70/1.49 | 1.80/9.8 | 2.53/25.8 |
| votes>=4, size by share | 280 | 73.9 | 3.42 | 61.0 | 4.3 | 6.09/.30/1.72/7.43/2.41 | 2.63/15.6 | 4.08/39.3 |
|   same trades flat (control) | 280 | 73.9 | 2.47 | 42.2 | 3.7 | 4.03/.32/1.92/4.75/1.52 | 2.30/12.7 | 2.58/26.1 |
| votes>=8, flat | 258 | 75.2 | 2.64 | 42.3 | 3.5 | 3.90/.42/2.98/4.52/1.46 | 3.00/14.7 | 2.47/24.0 |
| votes>=12, flat | identical trades to LIVE | | | | | | | |
| votes>=18, flat | 172 | 76.7 | 3.78 | 38.5 | 2.5 | 6.67/.12/2.23/12.85/2.07 | 3.04/11.2 | 4.38/24.6 |
(Very high yearly PFs come from very few losing trades.)

C. Trade level by votes (no portfolio), 2021-23 | 2024-25: 1-4 votes n=12 PF 0.04 | n=16 PF 1.66; 5-8: n=24 0.79 | n=31 2.00; 9-17: n=60 3.58 | n=113 1.25; 18-27: n=104 2.65 | n=164 3.53. Only the barely-qualifying signals (1-8 votes) are weak in both periods; above 8 there is no stable ordering.

D. Pre-set choice rule (best 2021-23 PF with >=90% of live 2021-23 return): votes>=18 flat. 2024-25: PF 4.38 vs 4.05 but return 24.6 vs 25.8.
All years incl. 2026
| | Trades | PF | Return % | DD % | L12 PF (n) | 2026 PF |
|---|---|---|---|---|---|---|
| LIVE-like flat | 254 | 3.48 | 58.5 | 2.5 | 3.88 (76) | 3.50 |
| LIVE-like + live tilt (champion) | 254 | 4.12 | 67.9 | 2.5 | 4.29 (76) | 3.83 |
| chosen votes>=18 flat | 232 | 3.67 | 56.4 | 2.5 | 3.72 (71) | 3.40 |
| chosen votes>=18 + tilt | 232 | 4.31 | 65.8 | 2.4 | 3.87 (71) | 3.50 |
| any vote, size by share + tilt (not chosen, see E) | 387 | 3.94 | 118.8 | 3.1 | 3.59 (112) | 3.14 |
| votes>=4, size by share + tilt (not chosen) | 374 | 3.99 | 112.7 | 2.8 | 3.47 (108) | 3.03 |
Disclosure: after seeing B, I also opened 2026 for the two vote-sized variants (last two rows), outside the choice rule.

E. Why vote sizing returns so much more (added after B). Over 2021-26 it takes 387 trades vs 254 and puts 376 size-units to work vs 254 (+48%), with about the same profit per unit of size (1.76% vs 1.82%; 2026 alone 1.84 vs 2.04). So the extra return is more money at work, NOT a better edge per dollar. The sizes do carry information: against the same trades with vote shares shuffled (1000 draws), real "any vote" sizing beats 98.5% (2021-23) / 99.9% (2024-25) of shuffles on PF; votes>=4 only 82.8% in 2021-23, 100% in 2024-25. That shows marginal signals deserve smaller size, not that the pool beats live. Against simply betting bigger on live (2021-25, flat): live x1.3 / x1.5 / x1.7 give return 53.6 / 64.0 / 75.0 with DD 3.3 / 3.8 / 4.3; flat vote sizing gives 63.1 with DD 4.7, i.e. WORSE return per drawdown. With the market tilt on top the picture flips (2021-25: vote 79.5 / DD 3.1 vs live 45.7 / DD 2.5), but DD here is realized-only and based on few losing clusters, and the simulator ignores the 90% gross-exposure cap while stacked vote x tilt bets can reach about 2.5x (25% of equity in one name), so that return is likely overstated.

Multiple comparisons: 5 ensemble variants + 2 flat controls; the 27 hard configs are a robustness spread, none is proposed.
Caveats: today's watchlist (survivorship); the grid is centred on cutoffs that were chosen on this same history; official closes (run 93 partial-bar issue applies); live market gate and news veto not modelled. An ensemble might help with the partial-bar problem (a near-miss would change size instead of flipping in/out), but that was NOT tested here.
Verdict: NOT a promotion candidate. Chosen variant has less return and a weaker last 12 months than the champion; vote sizing has lower PF and a weaker last 12 months and 2026, is worse than the champion in 2023 and 2024, and its extra return is mostly extra exposure. Nothing added to challenger.py. Useful finding: the live thresholds are mid-pack among their neighbours, so no re-tune is justified; a realistic neighbourhood expectation (2021-25 median) is PF about 3.5 before survivorship, fill and live-gate haircuts.
Live files untouched. Added tests/test_lab_ensemble.py (276 tests pass).
NOTE FOR THE DAILY ROUND: no rule change suggested; do not re-tune vol_min / zreg_max / breadth_min.
Next run: web.

## 2026-11-30 (run 104) - capital gains overhang / V-shaped disposition effect: monthly sleeve and conditioner of the live setup (web idea: Grinblatt & Han; An, RFS 2016). Script: lab_cgo.py (`final` argument = section D)
Sources (read through a fetch agent): https://www.pbcsf.tsinghua.edu.cn/__local/7/F2/46/2791B196CF976B77FC540000D33_75631A61_77521.pdf?e=.pdf (An; only the first third verbatim, the rest as the fetcher's summary), https://rpc.cfainstitute.org/research/cfa-digest/2016/07/asset-pricing-when-traders-sell-extreme-winners-and-losers-digest-summary, https://eng.pbcsf.tsinghua.edu.cn/info/1075/1547.htm (abstract), https://nber.org/papers/w8734 (Grinblatt-Han abstract only; their formula was not read). Published claim (unverified here): high VNSP beats low next month, alpha 0.5-1%/month, Sharpe 1.5, US 1963-2013. The effect is described as stronger in small, speculative stocks; the summary part says the gain side vanishes in large caps (not verified verbatim).
Rules: weight of day t-n = V(t-n) x product of (1-V) over the later days before t, normalised to 1; gain = weighted sum of max((P_t-P_{t-n})/P_t, 0), loss = same with min (<=0); CGO = gain+loss; VNSP = gain - 0.23 x loss. Primary (set before running): VNSP, assumed turnover 100%/yr, window 504 sessions (min 300). DEVIATIONS: no shares outstanding, so V = turnover/252 x volume / window mean volume; window 504 not 5 years; 126 large caps; month-end close signal and fill. Most symbols start 2020-07, so the primary measure begins 2021-10 (2021 = 3 months).
Data: cache through 2026-11-24. Screen on 2021-25; 2026 opened only for D.

A. Next month, top minus bottom quintile, % per month (t). Positive = paper direction
| Sort (primary settings) | 2021-23 | 2024-25 | years 2021..2025 | rank IC (t), 2021-25 |
|---|---|---|---|---|
| VNSP | +0.77 (0.8) | +1.52 (1.1) | -5.86/1.33/1.87/1.69/1.35 | +.042 (1.2) |
| CGO | -0.67 (-0.5) | +1.08 (0.9) | -3.43/-.30/-.35/1.91/.17 | +.014 (0.4) |
| VNSP residual to 12-1m momentum, 1m return, 21d vol | +0.55 (0.8) | +0.10 (0.1) | -2.12/.91/.87/.67/-.53 | +.012 (0.5) |
| control: 12-1m momentum | -0.49 (-0.4) | +0.90 (0.7) | -5.09/.19/-.02/2.56/-.91 | +.008 (0.2) |
Turnover 250% and window 252 give similar signs (VNSP 21-23 +0.66 / +0.88, 24-25 +1.70 / +1.63; no VNSP or CGO t above 1.4). VNSP rank correlation: 0.57 with momentum, 0.35 with volatility, 0.29 with 1m return.

B. Monthly sleeves, SPY>200d, top quintile, 10% x 10, 4 ATR stop, 0.05% slip, 2021-25. L12 column = calendar 2025
| Variant | Trades | Win % | PF | Return % | Max DD % | 2025 PF | PF 2021/22/23/24/25 | PF 21-23 / 24-25 | random picks beaten PF / ret |
|---|---|---|---|---|---|---|---|---|---|
| LIVE-like flat, 10% x 12 | 190 | 76.8 | 3.48 | 39.2 | 2.5 | 1.97 | 4.22/.12/2.27/12.06/1.97 | 2.74 / 4.05 | - |
| S1 high VNSP (primary) | 380 | 52.1 | 1.21 | 36.7 | 40.3 | 1.65 | .26/.12/1.30/2.13/1.65 | 0.72 / 1.93 | 89% / 96% |
| LIVE + S1 (shared 12 slots) | 282 | 64.5 | 1.29 | 26.3 | 20.3 | 1.55 | .49/.18/1.34/2.24/1.55 | 0.84 / 1.92 | - |
| S2 high CGO | 380 | 50.5 | 1.14 | 21.5 | 39.0 | 1.54 | .28/.10/1.10/2.08/1.54 | 0.63 / 1.84 | 77% / 85% |
| S3 high VNSP residual | 380 | 48.9 | 0.92 | -14.0 | 36.8 | 1.26 | .50/.10/1.21/1.16/1.26 | 0.69 / 1.20 | 14% / 11% |
| control: high 12-1m momentum | 380 | 51.3 | 1.18 | 29.5 | 36.5 | 0.92 | .26/.14/1.31/2.81/.92 | 0.70 / 1.85 | 84% / 93% |
| control: low VNSP | 380 | 49.2 | 0.93 | -7.3 | 21.4 | 1.38 | 1.44/.16/.87/.90/1.38 | 0.78 / 1.07 | 17% / 22% |
S1 loses 25.7% in 2021-23. Its edge over random picks is close to plain momentum's, and it disappears once momentum, 1m return and volatility are removed (S3 is below random).

C. Conditioner on LIVE-like trades (cross-sectional rank at the signal close). Median rank of live signals is 0.82 for both VNSP and CGO: the live uptrend filter already picks high-overhang stocks. Fair baseline = trades where the measure exists (165 of 190; from 2021-10)
| Filter | Trades | Win % | PF | Return % | DD % | 2025 PF | PF 2022/23/24/25 | PF/ret 21-23 | PF/ret 24-25 |
|---|---|---|---|---|---|---|---|---|---|
| baseline, measure available | 165 | 77.0 | 3.65 | 35.8 | 2.5 | 1.97 | .12/2.27/12.06/1.97 | 2.91 / 7.9 | 4.05 / 25.8 |
| VNSP rank>=0.5 | 149 | 76.5 | 3.50 | 32.3 | 2.5 | 1.97 | .12/1.93/13.16/1.97 | 2.59 / 6.7 | 4.01 / 24.0 |
| VNSP rank>=0.75 | 109 | 75.2 | 3.74 | 25.7 | 2.9 | 2.03 | .12/2.58/13.05/2.03 | 3.16 / 6.1 | 4.03 / 18.5 |
| VNSP rank<0.5 | 17 | 82.4 | 8.09 | 2.7 | 0.2 | 2.17 | -/none/6.85/2.17 | 5 trades | 5.23 / 1.6 |
| CGO rank>=0.5 | 146 | 75.3 | 3.39 | 31.3 | 2.5 | 1.93 | .12/1.86/12.85/1.93 | 2.52 / 6.4 | 3.88 / 23.4 |
| CGO rank>=0.75 | 108 | 74.1 | 3.65 | 25.5 | 2.9 | 1.91 | .12/2.22/11.82/1.91 | 2.85 / 5.2 | 4.03 / 19.3 |
| CGO rank<0.5 | 27 | 92.6 | 20.63 | 4.9 | 0.2 | no losers | -/none/10.82/none | 11 trades | 14.51 / 3.4 |
VNSP/CGO rank<0.25: 4 and 9 trades, not reported. Rule (best 2021-23 PF with >=90% of baseline 2021-23 return): NO filter passes. The very high PFs of the "<0.5" rows come from 17-27 trades with almost no losers.

D. All years incl. 2026, only the champion and the pre-set primary sleeve (data through 2026-11-24)
| Variant | Trades | Win % | PF | Return % | DD % | L12 PF (n) | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| CHAMPION (tilted, size-weighted PF) | 254 | 76.0 | 4.12 | 67.9 | 2.5 | 4.29 (76) | 7.84/.20/3.95/12.19/2.02/3.83 |
| LIVE-like flat | 254 | 76.0 | 3.48 | 58.5 | 2.5 | 3.88 (76) | 4.22/.12/2.27/12.06/1.97/3.50 |
| S1 high VNSP | 470 | 50.6 | 1.30 | 77.1 | 40.3 | 1.69 (100) | .26/.12/1.30/2.13/1.87/1.47 |
| CHAMPION + S1 | 360 | 63.9 | 1.44 | 56.9 | 20.0 | 1.79 (91) | .58/.18/1.41/2.28/1.76/1.63 |
| flat + S1 | 360 | 63.9 | 1.41 | 52.5 | 20.3 | 1.78 (91) | .49/.18/1.34/2.24/1.83/1.63 |
$100k simulator, daily mark-to-market: flat PF 3.42, ret 58.0%, DD 2.9%; S1 alone 1.29 / 60.2% / 44.2%; flat+S1 1.40 / 48.1% / 21.5%. Monthly correlation flat vs S1 0.31. S1's higher total return than the champion comes with about 15x the drawdown, and adding it lowers the champion's return and PF (it takes the champion's slots).

Multiple comparisons: 7 sorts x 3 settings (diagnostics), 5 sleeves + 1 combo, 8 filters. Nothing was tuned.
Caveats: survivor-biased watchlist (favours holding past winners); turnover is a proxy; only about 2 years of price memory against the paper's 5; 38 gated months; large caps are where the paper's effect is reportedly weakest. This does not refute the published effect.
Verdict: NOT a promotion candidate, as a sleeve or a conditioner. Nothing added to challenger.py. Live files untouched. Added tests/test_lab_cgo.py (282 tests pass).
NOTE FOR THE DAILY ROUND: no rule change suggested.
Data note: with most symbols starting 2020-07, ideas needing more than about 1 year of lookback lose part or all of 2021.
Next run: own idea.

## 2026-11-30 (run 105) - SLOT CROWDING: other strategies share the mean-reversion champion's 12 slots and its 2-per-sector cap (own idea; run 104 was web). Script: lab_slots.py
No web sources. Gap: in live, chart-pattern, scan, news and (at the scan time) day positions count toward max_open_positions_total 12, swing.max_positions 12 (swing only) and sector_cap 2 (bot._gate counts every stock position). Every backtest gives mr all 12 slots and all sector room. Run 91 tested this only in part, for the `small` profile.
LIVE EVIDENCE (data/reports, journal): open stock positions went 2 (11-03), 6-8 (11-06..11-11), 12 (11-12, 11-13, 11-16: every slot full), 11, then 7-9. Nearly all are non-mr. Chart-pattern entries since 11-05 were about $1.1k-2.1k each (about 1-2% of equity; one news trade about 4%), yet each uses a slot that an mr trade would fill with 10-15%. On the 11-27 report, XLV (ABBV, LLY) and XLP (COST, WMT) were at the cap, so any mr signal in those sectors would be rejected while the book stays like this. No journal row yet shows an mr signal rejected for this (rejections by _gate have only been logged since the 11-27 round).
Rules: live-like signal set (all live filters first, no pre-filter cooldown; run 97), 10% per position, 12 slots, 4/day, weakest-peer rank, hold 7, 4 ATR stop, exit close > prior high, realized-only DD. take() reproduces lab.portfolio exactly with no other positions (asserted). "Other positions" in C-F are RANDOM stocks, m at a time, mean life 15 sessions, max 2 per sector, 300 draws: they use slots and sector room and block their own symbol. Their own P&L is NOT modelled. Data through 2026-11-24. Nothing is chosen on any period.

A. Only k of 12 slots free for mr (no sector effect), flat size
| k | Trades | Win % | PF | Return % | DD % | L12 PF (n) | PF 2021/22/23/24/25/26 | PF/ret 21-23 | PF/ret 24-25 |
|---|---|---|---|---|---|---|---|---|---|
| 12 and 8 (identical) | 254 | 76.0 | 3.48 | 58.5 | 2.5 | 3.88 (76) | 4.22/.12/2.27/12.06/1.97/3.50 | 2.74/10.6 | 4.05/25.8 |
| 6 | 251 | 75.7 | 3.41 | 56.4 | 2.5 | 3.68 (75) | 4.22/.12/2.27/11.91/1.97/3.29 | 2.74/10.6 | 4.02/25.5 |
| 5 | 247 | 75.7 | 3.45 | 56.0 | 2.5 | 3.62 (74) | 4.11/.12/2.52/11.86/1.97/3.23 | 2.88/10.8 | 4.01/25.4 |
| 4 | 237 | 75.1 | 3.35 | 52.3 | 2.5 | 3.06 (69) | 4.46/.12/2.44/14.46/1.92/2.70 | 2.95/11.2 | 4.12/25.3 |
| 3 | 212 | 73.6 | 2.93 | 39.9 | 2.7 | 2.36 (62) | 4.20/.12/1.95/17.80/1.48/2.08 | 2.60/8.7 | 3.81/21.6 |
| 2 | 166 | 71.1 | 2.33 | 23.4 | 3.0 | 1.59 (47) | 4.42/.12/1.71/12.47/1.40/1.25 | 2.48/6.3 | 3.09/14.6 |
| 1 | 99 | 66.7 | 1.78 | 9.4 | 3.4 | 1.17 (27) | 3.54/.22/1.50/7.00/.88/1.11 | 2.24/3.7 | 1.95/5.2 |
With the live size tilt (PF size-weighted), k=12/6/4/3/2: PF 4.12/4.00/3.95/3.43/2.54, return 67.9/64.8/60.4/45.3/24.4.
mr never held more than 8 positions at once.

B. Why few slots hurt: trades by number of mr positions already open at entry (flat, k=12)
| Already open | Trades | Win % | PF | Sum of trade % | 21-23 n / PF | 24-25 n / PF |
|---|---|---|---|---|---|---|
| 0 | 80 | 63.8 | 1.30 | 33.3 | 24 / 1.78 | 38 / 1.33 |
| 1 | 69 | 73.9 | 3.16 | 105.0 | 22 / 2.42 | 28 / 7.96 |
| 2-3 | 81 | 86.4 | 13.59 | 261.8 | 25 / 5.56 | 36 / 17.63 |
| 4-5 | 20 | 85.0 | 7.40 | 47.2 | 8 / 1.75 | 6 / 3.38 |
| 6+ | 4 | 100 | no losers | 15.7 | none | 3 / - |
The first open mr trade is the weakest; the 2nd and later ones, taken while a dip cluster is under way, carry most of the profit in both periods (the 4+ groups are small). A slot-starved book keeps the weak first entries and drops the good later ones. (Descriptive, post hoc: not a new entry rule.)

C. Random other book from the 40-stock watchlist: median [p10, p90]
| m others | Sector cap | Trades | PF | Return % | L12 PF | ret 21-23 | ret 24-25 |
|---|---|---|---|---|---|---|---|
| 0 (every backtest) | - | 254 | 3.48 | 58.5 | 3.88 | 10.6 | 25.8 |
| 4 | shared (live) | 203 | 3.01 [2.70, 3.42] | 37.0 [32.0, 42.1] | 2.88 | 7.6 | 19.1 |
| 6 | shared | 174 | 2.83 [2.44, 3.35] | 28.9 [23.8, 34.4] | 2.71 | 6.1 | 14.8 |
| 8 | shared | 144 | 2.65 [2.25, 3.23] | 21.6 [16.8, 27.0] | 2.50 | 4.7 | 11.3 |
| 10 | shared | 104 | 2.33 [1.87, 3.04] | 13.4 [9.7, 17.5] | 1.82 | 4.0 | 7.0 |
| 11 | shared | 67 | 1.93 [1.46, 2.85] | 6.7 [3.6, 10.6] | 1.44 | 2.2 | 3.8 |
| 6 | mr counts only mr | 237 | 3.37 [3.20, 3.58] | 52.4 [48.6, 55.8] | 3.76 | 9.9 | 23.4 |
| 8 | mr counts only mr | 222 | 3.30 [3.07, 3.54] | 47.0 [43.6, 50.9] | 3.22 | 10.2 | 22.5 |
| 10 | mr counts only mr | 159 | 2.44 [2.21, 2.73] | 23.8 [20.7, 27.8] | 1.85 | 6.1 | 14.2 |
("mr counts only mr" = others still use slots and block their symbol, but not the sector cap.) DD stays 2.2-3.2%. Mean life 8 sessions gives nearly the same numbers.

F. Median PF by year (flat, mean life 15): 2021/22/23/24/25/26
- m=0: 4.22/.12/2.27/12.06/1.97/3.50
- m=4 shared: 3.53/.12/2.09/11.20/1.83/2.58
- m=6 shared: 3.41/.12/2.09/9.88/1.69/2.31
- m=8 shared: 3.10/.00/2.08/8.66/1.54/2.15
- m=6 mr-only sector count: 4.15/.12/2.19/11.57/1.86/3.34
- m=8 mr-only sector count: 4.46/.12/2.34/13.52/1.82/2.82

E. Where the random others come from (m=4/6/8, return %): shared cap: watchlist 37/29/22; all 126 stocks 47/40/33; watchlist with 25% outside the universe 42/35/29. mr-only sector count: 55/52/47; 57/54/49; 56/53/49. The size of the loss depends on how much the others overlap mr's sectors; the direction does not.

D. Gross exposure is not the binding limit ($100k, whole shares, daily mark-to-market, flat 10%): gross room left to mr 90/75/60/45/30% -> return 57.3/57.2/55.7/52.4/37.5, PF 3.41/3.40/3.35/3.28/2.76, DD 2.9-3.0. (Tilted sizes up to 15% were not run here; they need more room than flat.)

Reading: the biggest cost is the SHARED SECTOR CAP, then the slot count. Under a shared cap, a book of 6 unrelated positions cuts the champion's backtest return by about a third to a half (58.5 -> 29-40) and takes about 0.4-0.65 off PF, in 2021-23 as well as 2024-25. If mr counted only mr positions for both slots and sectors, it would be the m=0 row; mr never needed more than 8 slots, and 6 kept almost everything (56.4).
Limits: (1) the random book is unrelated to mr timing. Real pattern longs may be stopped out during washouts (freeing room, which would shrink the cost) or may be bought just before them (which would raise it); about 4 weeks of live history cannot tell which. m=4 is the lighter-book case. (2) The other trades' own profit or loss is not counted, so this does not show whether they are worth keeping; at 1-2% size and a documented holdout PF of about 1.2 (rules.yaml comment) their contribution should be small, but that was not re-measured. (3) Separate counting would allow up to 2 mr + 2 other names in one sector (about 2-4% extra exposure from the small ones; news/scan trades can be bigger) and more than 12 positions in total, risk that the realized-only DD here does not measure. (4) Today's watchlist (survivorship); official closes (run 93); market-gate vetoes (run 91) not included.
Multiple comparisons: 8 slot counts x 2 sizings, 5 depth buckets, 2 lifetimes x 9 book settings, 18 book-source cells, 6 yearly rows, 5 gross levels. Nothing was tuned or picked as a winner; this measures a constraint.

NOTES FOR THE DAILY ROUND (a live trading-rule change, so NOT applied here). Suggested, in order of effect:
1. For mr_* entries, count only mr positions toward sector_cap (bot._gate). In the m=6-8 cases this recovers most of the lost return.
2. Also protect slots: count only mr positions for mr's slot limit (risk.evaluate_entry: both the account-wide 12 and swing 12), keeping the 90% gross cap; or equivalently limit non-mr stock positions to 4-6 so that at least 6-8 slots stay free for mr. The second form keeps total position count at 12 but, on its own, does not fix the sector cap.
Either needs a test through Engine._mr_scan with a book full of non-mr positions.
Verdict: execution / portfolio-rule finding, not a new strategy; nothing added to challenger.py (the champion row already describes the no-crowding case, which live does not currently get). Live files untouched. Added tests/test_lab_slots.py.
Next run: web.

## 2026-11-30 (run 106) - high-volume return premium: sleeve and conditioner of the live setup (web idea: Gervais, Kaniel & Mingelgrin, J. Finance 2001). Script: lab_volprem.py (`checks`, `final`)
Source (read through a fetch agent; the 1998 working-paper version, first part verbatim, the rest a model summary): https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2014/04/9901.pdf
Paper: a day is HIGH volume if its dollar volume ranks in the top 5 of the last 50 days, LOW if bottom 5; price >= $5. High minus low earns more over the next 20 days, more strongly without an extreme return. NYSE 1963-96. For large firms 20-day high-minus-low was only about 0.5%, and the summary says it largely disappears after costs.
Untested here before as its own effect (runs 13/57/92 used signal-day volume, SPY volume and turnover momentum).
Rules: those classes every session (paper: one formation day per 50); "normal return" = day return in the middle 40% of that day's cross-section; no earnings/dividend exclusion (no dates cached); 126 stocks. Sleeves: SPY>200d, buy at the close, 4 ATR stop, time exit, ranked by volume / prior-49-day mean, 10% x 12, 4/day, 2 per sector. S1 (H, normal return, hold 20) was fixed as primary before any run. Screen is 2021-25 only (windows and trades finished by 2025-12-31); data through 2026-11-24.

A. Event study 2021-25, market-adjusted forward return %, mean of monthly means (t)
| Group | 1d | 5d | 10d | 20d | 20d, enter next close |
|---|---|---|---|---|---|
| H | +0.02 | +0.02 | -0.02 | -0.05 (-0.3) | -0.09 |
| L | +0.02 | -0.10 | -0.14 | -0.13 (-0.6) | -0.12 |
| H, normal return | -0.02 | -0.01 | -0.11 | -0.15 (-0.5) | -0.29 |
| H minus L | +0.00 (0.1) | +0.12 (1.0) | +0.11 (0.5) | +0.05 (0.1) | +0.00 |
| H minus L, normal | -0.01 | +0.19 (1.2) | +0.04 (0.2) | -0.04 (-0.1) | -0.08 |
20-day H-L normal by year 2021..2025: -1.54/+1.69/-0.83/-0.30/+0.77. No premium at any horizon.

B. Sleeves 2021-25 (L12 here = calendar 2025)
| Variant | Trades | Win % | PF | Return % | DD % | 2025 PF | PF 2021/22/23/24/25 | PF/ret 21-23 | PF/ret 24-25 | beats random picks PF / ret |
|---|---|---|---|---|---|---|---|---|---|---|
| LIVE-like flat | 190 | 76.8 | 3.48 | 39.2 | 2.5 | 1.97 | 4.22/.12/2.27/12.06/1.97 | 2.74/10.6 | 4.05/25.8 | - |
| S1 H normal, hold 20 (primary) | 644 | 51.9 | 1.20 | 37.8 | 26.3 | 1.52 | 1.59/.21/1.56/1.01/1.52 | 1.19/18.7 | 1.36/28.1 | 28% / 23% |
| LIVE + S1 (shared slots) | 704 | 54.0 | 1.32 | 69.6 | 21.4 | 1.27 | 1.96/.22/1.64/1.19/1.27 | 1.39/42.2 | 1.39/34.3 | - |
| S2 H any return, hold 20 | 659 | 53.7 | 1.30 | 74.3 | 23.5 | 1.22 | 1.86/.25/1.47/1.37/1.22 | 1.30/36.9 | 1.16/14.1 | 69% / 71% |
| S3 H and day return top 30% | 646 | 55.1 | 1.47 | 134.1 | 33.7 | 1.69 | 1.78/.16/1.33/2.23/1.69 | 1.21/27.0 | 1.52/51.5 | 97% / 98% |
| S4 H normal, hold 10 | 1111 | 51.1 | 1.12 | 29.4 | 21.2 | 1.05 | 1.42/.32/1.27/1.20/1.05 | 1.12/13.7 | 1.13/13.8 | 6% / 8% |
| S5 S1 entered next close | 630 | 53.2 | 1.31 | 61.1 | 22.7 | 1.25 | 1.86/.32/1.56/1.33/1.25 | 1.32/32.4 | 1.16/11.9 | 62% / 46% |
| C1 control: L normal, hold 20 | 632 | 51.9 | 1.09 | 16.2 | 26.7 | 1.09 | 1.34/.14/1.40/1.22/1.09 | 1.04/3.3 | 1.15/11.9 | 9% / 9% |
("2024-25" rows are run as their own portfolio, so their 2025 PF can differ slightly.) Random picks = same days and counts, random stocks, 300 draws.
S3 is the one that stands out, and it does not hold up (post-hoc controls): (a) the same sleeve with the same H-and-up candidates but RANDOM ranking has median PF 1.23, return 55.8, so most of 1.47/134 comes from the volume-ratio ordering inside a limited number of slots; (b) against random stocks it beats only 61%/65% in 2021-23 (85%/88% in 2024-25); (c) in the event study the same group has -0.17% market-adjusted at 20 days (-0.75 in 2025); (d) max drawdown 33.7%. Related controls: up top 30% without high volume, ranked by volume ratio, PF 1.07 / ret 13.5; up top 30% any volume, ranked by return, 1.25 / 84.2; random ranking without high volume, median 1.19 / 46.6.

C. Conditioner on LIVE-like trades 2021-25
| Filter | Trades | Win % | PF | Return % | DD % | 2025 PF | PF 2021/22/23/24/25 | PF/ret 21-23 | PF/ret 24-25 |
|---|---|---|---|---|---|---|---|---|---|
| baseline | 190 | 76.8 | 3.48 | 39.2 | 2.5 | 1.97 | 4.22/.12/2.27/12.06/1.97 | 2.74/10.6 | 4.05/25.8 |
| signal day is H | 40 | 67.5 | 2.16 | 5.1 | 2.5 | 0.84 | -(no losers or none)/-/1.27/9.66/.84 | 15 trades | 1.91/3.1 |
| signal day not H | 167 | 79.6 | 3.72 | 34.4 | 2.2 | 2.01 | 4.26/.12/2.81/13.51/2.01 | 3.14/11.0 | 4.19/21.1 |
| an H day in prior 1-20 | 148 | 76.4 | 3.74 | 31.4 | 2.6 | 2.86 | 4.98/.12/1.34/12.83/2.86 | 2.05/5.6 | 5.57/24.5 |
| no H day in prior 1-20 | 54 | 75.9 | 2.91 | 8.3 | 2.2 | 0.78 | 3.98/-/12.59/7.56/.78 | 7.01/6.6 | 1.49/1.5 |
| an H day in prior 1-5 | 59 | 74.6 | 2.96 | 11.3 | 2.4 | 2.14 | 107/-/.46/9.91/2.14 | 1.83/2.2 | 3.94/9.0 |
| an L day in prior 1-20 | 119 | 75.6 | 3.02 | 17.2 | 2.6 | 5.71 | 1.76/.00/1.67/9.82/5.71 | 1.59/3.4 | 7.05/13.3 |
Signal day is L: 12 trades, not reported.
Rule (best 2021-23 PF with >=90% of baseline 2021-23 return): "signal day not H" passes. Confirmation fails on return: 2024-25 PF 4.19 vs 4.05 but return 21.1 vs 25.8. Against dropping the same number of signals at random (1000 draws) it beats PF/return 91%/86% in 2021-23, 74%/31% in 2024-25, 84%/54% over 2021-25. One survivor out of 7 filters at that level is what chance gives. Its 2026 was not opened. Other rows flip between early and late.

D. All years incl. 2026, only the champion and the pre-set primary sleeve
| Variant | Trades | Win % | PF | Return % | DD % | L12 PF (n) | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| CHAMPION (tilted, size-weighted PF) | 254 | 76.0 | 4.12 | 67.9 | 2.5 | 4.29 (76) | 7.84/.20/3.95/12.19/2.02/3.83 |
| LIVE-like flat | 254 | 76.0 | 3.48 | 58.5 | 2.5 | 3.88 (76) | 4.22/.12/2.27/12.06/1.97/3.50 |
| S1 | 779 | 52.1 | 1.19 | 46.0 | 26.3 | 1.12 (138) | 1.59/.21/1.56/1.01/1.56/1.11 |
| CHAMPION + S1 | 862 | 54.6 | 1.31 | 92.3 | 21.4 | 1.32 (172) | 1.98/.22/1.63/1.17/1.28/1.31 |
| flat + S1 | 862 | 54.6 | 1.32 | 93.3 | 21.4 | 1.32 (172) | 1.96/.22/1.64/1.19/1.27/1.31 |
$100k simulator, daily mark-to-market (flat sizes): flat PF 3.42, ret 58.0, DD 2.9; S1 1.30 / 69.9 / 19.9; flat+S1 1.36 / 93.5 / 19.4. Monthly correlation flat vs S1 about 0.00. The combined return is higher because far more capital is invested, at about 7x the drawdown and much lower PF; S1's own stock picks are no better than random ones, so the low correlation is not a reason to add it.

Multiple comparisons: event study 8 groups/spreads x 5 horizon settings; 5 sleeves + 1 control + 1 combo; 7 filters; post-hoc about 5 S3 controls. Nothing was tuned.
Caveats: survivor-biased large caps (the paper says the effect is smallest in large firms); earnings days are not removed; the live bot would see a partial day's volume ~15 min before the close; every-day formation overlaps, so monthly t-stats are somewhat generous. This does not refute the published effect in its own universe and era.
Verdict: NOT a promotion candidate, as a sleeve or a filter. Nothing added to challenger.py. Live files untouched. Added tests/test_lab_volprem.py.
NOTE FOR THE DAILY ROUND: no rule change suggested from this run (run 105's slot / sector-cap crowding note still stands).
Next run: own idea.

## 2026-11-30 (run 107) - the live 2% DAILY-LOSS HALT on mean-reversion entries (own idea; run 106 was web). Script: lab_dayhalt.py
Why: risk.evaluate_entry refuses every new entry for the rest of the day once equity is down account.max_daily_loss_pct (2%) from the prior close. mr entries come ~15 min before the close, often on selloff days, and no backtest or earlier run modelled this (runs 91 and 105 list it as not modelled or leave it out). No web source. Data through 2026-11-24.
Rules: live-like signals (challenger.live_like, 397), dollar account with whole shares, daily mark-to-market. On each day, after that day's exits, day change = equity at the close / prior close equity - 1; if <= -limit, no entry that day. Without a limit the simulator matches lab_smallacct.simulate exactly (asserted). Standard: 10% x 12, 4/day, 90% gross. Small: $1500, 25% x 4, 2/day, 95% gross, flat. PF is in dollars and DD is mark-to-market, so these numbers differ from challengers.md (PF 4.17, data through 11-27). Variants: limits 3 / 2 (live) / 1.5 / 1% and an intraday upper bound at 3 / 2% (all held stocks at their day lows at once), on 3 profiles, plus 3 sizes of other-strategy book.

| Variant | Trades | Win % | PF $ | Return % | MTM DD % | L12 PF (n) | PF 2021/22/23/24/25/26 | 21-23 PF/ret | 24-25 PF/ret |
|---|---|---|---|---|---|---|---|---|---|
| standard TILT, no halt | 254 | 76.0 | 3.94 | 66.6 | 3.1 | 4.12 (76) | 8.04/.20/3.84/11.82/2.03/3.70 | 4.77/14.9 | 3.80/25.4 |
| standard TILT, halt 2% (LIVE) | 253 | 75.9 | 3.85 | 64.6 | 3.1 | 3.88 (75) | 8.04/.20/3.84/11.82/2.03/3.45 | 4.77/14.9 | 3.80/25.4 |
| standard TILT, halt 1.5% | 251 | 75.7 | 3.79 | 63.1 | 3.6 | 3.87 (75) | 8.04/.20/3.84/11.82/1.88/3.45 | 4.77/14.9 | 3.68/24.2 |
| standard TILT, halt 1% | 250 | 75.6 | 3.77 | 62.3 | 3.6 | 3.82 (75) | 7.85/.20/3.82/11.82/1.89/3.40 | 4.70/14.6 | 3.69/24.3 |
| standard TILT, 2% at all-lows mark (upper bound) | 251 | 75.7 | 3.79 | 63.1 | 3.6 | 3.87 (75) | 8.04/.20/3.84/11.82/1.88/3.45 | 4.77/14.9 | 3.68/24.2 |
| standard flat, no halt = halt 2% | 254 | 76.0 | 3.41 | 57.3 | 2.9 | 3.75 (76) | 4.26/.12/2.22/11.66/1.97/3.40 | 2.68/10.5 | 3.87/24.7 |
| small, no halt | 218 | 75.7 | 3.30 | 142.1 | 5.2 | 3.10 (63) | 4.88/.14/2.12/13.03/2.11/2.67 | 2.85/22.5 | 4.14/61.5 |
| small, halt 2% (LIVE) | 215 | 75.3 | 3.17 | 135.7 | 5.9 | 2.89 (62) | 5.14/.14/2.04/12.71/1.94/2.46 | 2.86/23.3 | 4.01/59.4 |
| small, 2% upper bound | 213 | 75.1 | 3.17 | 135.0 | 6.1 | 2.89 (62) | 5.07/.14/2.09/12.71/1.92/2.46 | 2.89/23.2 | 3.99/59.1 |

(3% limit: no effect on either standard book; small 3.23 PF / 137.9% return.)
- How often the mr book alone is down that much at the close (of 1373 sessions, no halt): standard tilted <=-1% 5, <=-2% 1 (worst -2.06); flat <=-1% 6, <=-2% 0; small <=-1% 21, <=-2% 5 (worst -3.15).
- Signals entered on halt-size days in the no-halt book: all winners at 2% (standard tilt n=1, small n=4 on 3 days); at 1%: standard tilt 5/5, small 10/11. Far too few to say these signals are better than others.
- Other strategies' longs also move the account (random watchlist books, 200 draws, no mr slots taken): at 12-18% extra gross, median 1 blocked signal (p90 3), tilted return 66.6 -> 64.6 [63.1, 64.6]; at 32% gross, median 3 blocked (p90 4), return -> 63.1, DD 3.1 -> 3.6. These books are long-only random stocks and leave out crypto, day trades and shorts.
Limits: daily bars only. The close stands in for the 15:45 decision. The intraday bound matters only if a news or day entry is evaluated near the low (that sets the halt for the whole day); lows of all holdings never line up exactly, and non-mr positions' lows were not included in the bound. The market gate / kill switch (run 91) would already block some of the same days, so the extra cost live is probably smaller still. Survivorship (today's watchlist) as in earlier runs.
Verdict: NOT a material live-vs-backtest gap. On the standard account the 2% halt costs at most a few trades in ~5.9 years (about 2 return points tilted, 0 flat); small profile about 6 points of 142 and 0.7 more DD. The halt did not lower drawdown in any row, but there are too few events to judge its value as a safety device. NO change recommended. Not a strategy; nothing added to challenger.py, no promotion candidate. Added tests/test_lab_dayhalt.py. Next run: web.

## 2026-12-01 (run 108) - peer lead-lag ("connected-firm" momentum) with price-only links (web idea). Script: lab_peerlead.py (`checks`, `final`)
Sources (fetch agent): https://www.nber.org/system/files/working_papers/w25201/w25201.pdf (Ali & Hirshleifer: firms sharing analysts; last month's linked-firm return predicts next month, value-weighted L/S 5-factor alpha 1.19%/month; only about the first 40k characters read verbatim), https://ideas.repec.org/a/oup/rfinst/v20y2007i4p1113-1138.html (Hou 2007 intra-industry lead-lag; abstract only). Search hits not read: https://jfqa.org/wp-content/uploads/2025/10/25681_Decoding_Spillover_JFQA_MS.pdf , https://arxiv.org/pdf/2301.11394
Rules (my PROXY, not the paper: no analyst data): peers = 10 stocks whose SPY-residual daily returns correlated most with the stock over the prior 252 sessions (positive only), data up to the formation close; windows with <=5% missing bars forward-filled (without this the cache's few holes dropped most stocks before 2023). CS = correlation-weighted 21d return of the peers. Sleeves: SPY>200d, month-end, top quintile, 10% x 10, 4 ATR stop, hold to next month-end. 126 stocks, data through 2026-11-24, first month 2021-07. The links look sensible for XOM / JPM / NVDA (0.3-0.8), weak for AAPL (about 0.2).

A. Cross-section 2021-25, top minus bottom quintile, next month: CS -1.23%/mo 2021-23, +0.67 2024-25 (all-period IC +0.007, t=0.2); residualised on own 21d/12-1m/sector/vol: -0.95 / +0.24; peers-minus-own gap +0.40 / -0.99. No monthly effect. Weekly (5d formation): residualised CS +0.18%/wk (t=1.6, positive all 5 years), gap +0.12 (t=1.7), raw CS 0.00.

B. Sleeves (2021-25; L12 on screen = 2025)
| Sleeve | Trades | Win % | PF | Return % | DD % | PF 2021/22/23/24/25 | 21-23 PF/ret | 24-25 PF/ret | beats random picks PF/ret |
|---|---|---|---|---|---|---|---|---|---|
| LIVE-like (flat) | 190 | 76.8 | 3.48 | 39.2 | 2.5 | 4.22/.12/2.27/12.06/1.97 | 2.74/10.6 | 4.05/25.8 | - |
| S1 high CS (primary) | 397 | 51.1 | 1.25 | 38.0 | 17.7 | 1.22/.28/1.41/1.99/1.05 | 1.07/4.3 | 1.49/32.3 | 91/94 |
| S2 high CS residualised | 410 | 49.8 | 1.06 | 7.2 | 30.0 | .89/.19/1.15/1.56/1.27 | 0.81/-16.4 | 1.42/28.1 | 43/46 |
| S3 high gap peers-own | 410 | 47.1 | 0.91 | -17.1 | 42.0 | .52/.12/1.42/.95/1.47 | 0.72/-25.7 | 1.16/11.6 | 6/3 |
| C1 sector ex-self 21d | 305 | 49.5 | 1.14 | 12.2 | 18.8 | .86/.49/.88/2.25/1.15 | 0.79/-10.5 | 1.63/25.4 | 68/58 |
| C2 own 12-1 momentum | 410 | 52.4 | 1.24 | 45.1 | 37.2 | .74/.14/1.31/2.81/.92 | 0.84/-16.1 | 1.85/73.0 | 90/97 |
| C3 low CS | 401 | 44.6 | 0.94 | -10.8 | 39.1 | .69/.05/1.57/1.56/.82 | 0.73/-21.3 | 1.20/13.3 | 10/9 |
| W1 weekly, high residual CS (post-hoc) | 1689 | 53.4 | 1.20 | 65.7 | 27.8 | 1.14/.24/1.19/1.47/1.25 | 1.02/1.9 | 1.36/62.7 | 94/96 |
| W2 weekly, high gap (post-hoc) | 1690 | 52.6 | 1.22 | 83.8 | 18.7 | 1.11/.22/1.38/1.31/1.31 | 1.11/15.6 | 1.31/59.0 | 96/99 |

C. All years incl. 2026, only the champion and the pre-set primary S1
| Variant | Trades | Win % | PF | Return % | DD % | L12 PF (n) | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| CHAMPION (tilted, size-weighted PF) | 254 | 76.0 | 4.12 | 67.9 | 2.5 | 4.29 (76) | 7.84/.20/3.95/12.19/2.02/3.83 |
| LIVE-like flat | 254 | 76.0 | 3.48 | 58.5 | 2.5 | 3.88 (76) | 4.22/.12/2.27/12.06/1.97/3.50 |
| S1 | 482 | 50.2 | 1.31 | 64.0 | 17.7 | 1.44 (95) | 1.22/.28/1.41/1.99/1.12/1.47 |
| CHAMPION + S1 (shared 12 slots) | 392 | 62.8 | 1.55 | 63.1 | 9.7 | 1.40 (100) | 1.33/.80/1.21/3.04/1.75/1.22 |
Daily mark-to-market (flat sizes): flat PF 3.42, ret 58.0, DD 2.9; S1 1.27/57.2/21.5; flat+S1 1.48/56.8/11.5. Monthly correlation 0.29. Adding S1 lowers PF and return and raises drawdown.

D. Conditioner on LIVE-like stock signals 2021-25 (8 filters pre-set; all in the screen output). Peer MOMENTUM does not help: "peer 21d rank>=.5" PF 2.45 vs 3.60 control (links available). The OPPOSITE half, weak peers (21d rank<.5), looked better: 92 trades, win 79.3, PF 5.04, ret 20.1 (baseline 175 / 3.60 / 36.8). As a FILTER it fails the selection rule (keeps only 75% of 2021-23 return, 49% of 2024-25), so it is not usable. Post-hoc checks:
- Versus random thinning of the same size: PF beats 93% (2021-23), 93% (2024-25), 98% (all); return 94/42/71%.
- Neighbours (k=5, k=20, 126d window, raw correlation): PF above the base in 2021-23 for all four (3.01-5.04 vs 2.85); in 2024-25 two are barely better or worse (look 126: 3.55, raw 4.19 vs 4.05).
- Controls: own 21d rank<.5 PF 4.47 all years; sector ex-self 21d rank<.5 3.78 (so it is not just the sector, but it overlaps with own-stock weakness).
- Size tilt on top of the live sizes (weak peers 1.25x, else 0.75x): 2021-25 PF 4.24 -> 4.78, ret 45.7 -> 47.6, DD 2.5 -> 1.8; per year 8.75/.20/4.32/14.31/2.18 vs 7.84/.20/3.95/12.19/2.02 (better in all 4 non-2022 years; 2025 PF 2.18 vs 2.02). Against random flags it beats PF/return 85/90% (2021-23), 90/59% (2024-25), 95/82% (all).
This tilt was found after seeing the screen, in the direction OPPOSITE to the hypothesis, as the best of 8 filters + a tilt; one result at the 95th percentile is about what that many looks produce, and the return gain is small. NOT a promotion candidate and NOT added to challenger.py. 2026 was deliberately NOT opened for it. WATCH ITEM: a later run may open 2026 ONCE for exactly this rule (k=10, 252d residual links, 21d, rank<.5, 1.25/0.75, clipped like the other tilts), with no re-tuning.

Multiple comparisons: 6 monthly + 6 weekly cross-section series, 6 monthly sleeves, 1 combo, 8 filters; post-hoc 4 neighbours, 2 controls, 1 tilt, 3 weekly sleeves. The gap-fill fix was made after the first screen (which started 2023-03); both versions gave the same verdict.
Limits: price correlation is a weaker link than shared analysts (it may just pick same-factor stocks, whose past return is factor momentum); 126 survivor large caps; long-only (the paper is long-short and far broader). This does not refute the published effect.
Verdict: REJECTED as a sleeve (monthly and weekly: PF 1.0-1.1 in 2021-23, drawdowns 18-42% vs champion 2.5%) and as a peer-momentum filter. Live files untouched. Added tests/test_lab_peerlead.py.
NOTE FOR THE DAILY ROUND: no rule change suggested.
Next run: own idea.

## 2026-12-01 (run 109) - the REAL chart-pattern swing book: what it earns, and what it costs the mean-reversion champion (own idea; run 108 was web). Script: lab_patternbook.py (`sensitivity`)
Closes the two limits of run 105, which used random "other positions" and ignored their P&L. No web strategy source.
Rules: all live daily + weekly long detectors on the 40-stock watchlist (35,685 raw signals -> 10,203 candidate stock-days), live market/sector veto, >=3 tools, confluence >=45, best signal per stock-day, 2 pattern entries/day by confluence, entry at the close, pattern stop/target (rejected beyond 12%; 2/4 ATR if on the wrong side), live size (4% x 0.5 x confluence multiplier), 33% off at 1R and 2R with the stop moved up, ATR breakeven/trail updated at each close, 21-session time stop, stop checked before target. mr runs first each day (as in bot._scan), 4/day, 10%. 12 slots, 2 per sector. PF is money-weighted; DD is daily mark-to-market. Data through 2026-11-24. NOT modelled: news veto, revenue filter, earnings blackout, kill switch, "most active" extra symbols, fundamental scan and news trades, structure trailing, whole shares. Detector on/off lists are today's backtest.json, chosen on this same history, so the pattern book is flattered.
Fidelity: simulated pattern positions held at the daily scan: median 8, p90 11, max 12. Live showed mostly 6-9, with 12 on three days.

A. Pattern book on its own
| Variant | Trades | Win % | PF | Return % | DD % | L12 PF | PF 2021/22/23/24/25/26 | 21-23 PF/ret | 24-25 PF/ret |
|---|---|---|---|---|---|---|---|---|---|
| live exits | 1619 | 43.5 | 1.11 | 6.5 | 6.4 | 1.02 | 1.03/0.50/1.38/1.41/1.45/0.94 | 0.95/-1.4 | 1.43/8.4 |
| plain bracket + 21d stop | 1247 | 50.7 | 1.20 | 13.8 | 6.1 | 1.12 | 1.05/0.63/1.55/1.56/1.32/1.12 | 1.06/1.3 | 1.45/10.5 |
Placebo (same entry days, stop/target distances and weights, RANDOM watchlist stock, 100 draws):
| Exits | Period | Pattern PF | Random PF median [p10, p90] | Pattern beats |
|---|---|---|---|---|
| live | all / 21-23 / 24-25 | 1.11 / 0.95 / 1.43 | 1.19 [1.10,1.29] / 1.17 [1.04,1.30] / 1.38 [1.19,1.58] | 11% / 1% / 68% |
| plain | all / 21-23 / 24-25 | 1.20 / 1.06 / 1.45 | 1.16 [1.07,1.26] / 1.15 [1.02,1.29] / 1.31 [1.12,1.49] | 69% / 18% / 88% |
Average invested 17.4% of equity; SPY at the same daily exposure made 7.6% (book: 6.5%). No reliable stock-selection skill, even with the flattering detector list.

B. Co-timing: pattern positions held when mr has a signal: mean 8.2 (7.2 on other days). Of 397 mr signals, 39 (10%) were already held by the pattern book and 79 (20%) had a sector already full of pattern positions. The overlap is NOT benign: the book is a bit fuller exactly when mr fires.

C. Joint book (mr alone weighted P&L: flat 46.3, tilt 52.2; under LIVE rules mr gets 23.2 / 26.8 and keeps 154 trades of 254)
FLAT mr size
| Variant | Trades | PF | Return % | DD % | L12 PF | PF 2021/22/23/24/25/26 | 21-23 PF/ret | 24-25 PF/ret |
|---|---|---|---|---|---|---|---|---|
| mr alone (every earlier backtest) | 254 | 3.48 | 58.0 | 2.9 | 3.88 | 4.22/.12/2.27/12.06/1.97/3.50 | 2.74/10.6 | 4.05/24.9 |
| LIVE: shared slots + sector cap | 1728 | 1.48 | 36.5 | 5.8 | 1.37 | 1.77/.53/1.41/2.39/1.54/1.33 | 1.19/5.7 | 1.96/22.2 |
| mr sector cap counts only mr | 1736 | 1.61 | 55.1 | 5.8 | 1.62 | 1.81/.53/1.58/2.64/1.43/1.60 | 1.29/8.9 | 1.96/29.1 |
| sector cap AND slots count only mr | 1752 | 1.63 | 58.3 | 5.8 | 1.77 | 1.82/.53/1.44/2.64/1.50/1.70 | 1.25/7.9 | 2.01/29.6 |
| shared, pattern capped at 6 | 1133 | 1.74 | 48.1 | 4.7 | 1.67 | 2.63/.48/1.84/3.28/1.45/1.56 | 1.47/10.4 | 2.21/22.7 |
| shared, pattern capped at 4 | 858 | 1.93 | 48.0 | 4.2 | 1.93 | 2.76/.44/1.77/3.56/2.02/1.74 | 1.45/7.8 | 2.71/24.7 |
| shared, pattern capped at 2 | 565 | 2.29 | 51.9 | 3.1 | 2.56 | 3.77/.62/1.73/5.13/1.50/2.30 | 1.83/10.0 | 2.71/22.5 |
| mr-only sector count + cap 6 | 1161 | 1.83 | 57.5 | 4.9 | 1.83 | 2.77/.46/1.64/3.34/1.80/1.69 | 1.42/10.0 | 2.41/28.8 |
LIVE TILT mr size
| Variant | PF | Return % | DD % | L12 PF | PF 2021/22/23/24/25/26 | 21-23 PF/ret | 24-25 PF/ret |
|---|---|---|---|---|---|---|---|
| mr alone | 4.12 | 67.2 | 2.8 | 4.29 | 7.84/.20/3.95/12.19/2.02/3.83 | 4.88/14.9 | 3.95/25.6 |
| LIVE shared | 1.54 | 41.4 | 5.8 | 1.44 | 1.98/.53/1.49/2.45/1.51/1.40 | 1.27/7.6 | 1.96/23.1 |
| mr sector cap counts only mr | 1.68 | 60.9 | 5.7 | 1.67 | 2.08/.53/1.77/2.65/1.42/1.66 | 1.41/11.8 | 1.95/29.6 |
| sector cap and slots only mr | 1.70 | 65.6 | 5.7 | 1.87 | 2.10/.53/1.61/2.63/1.51/1.79 | 1.37/11.2 | 1.99/29.7 |
| shared, cap 4 | 2.10 | 55.3 | 4.1 | 2.08 | 3.52/.44/2.07/3.75/2.07/1.86 | 1.65/10.3 | 2.80/26.3 |
| mr-only sector count + cap 6 | 1.95 | 65.9 | 4.8 | 1.93 | 3.40/.47/1.97/3.32/1.84/1.77 | 1.64/14.2 | 2.41/29.4 |
Money split (flat, mr / pattern weighted P&L): live 23.2/8.3; mr-only sector 36.7/8.0; both 40.1/6.6; cap 4 38.5/1.2; cap 0 46.3/0. Pattern alone by year: 2021 +0.2, 2022 -5.0, 2023 +3.5, 2024 +5.0, 2025 +3.7, 2026 -0.8.
Monthly return correlation mr vs pattern: 0.32.

Sensitivity (post hoc; plain-bracket exits, 1 pattern entry/day, random pattern priority; flat and tilt): "mr sector cap counts only mr" beats live shared in all 6 cells on total PF, total return, 2021-23 return, 2024-25 return and 2024-25 PF. (In the main run its 2024-25 PF is equal flat, 1.96, and slightly lower with the tilt, 1.96 -> 1.95.) Cap 0 (no pattern book) always has the highest PF and lowest DD of the book designs, and always returns more than the live shared book. Some other sharing rules return slightly more than cap 0: by up to 2.8 points flat (60.8 vs 58.0) and 1.7 with the tilt (68.9 vs 67.2).
Verdict: portfolio-rule finding, not a new strategy; nothing added to challenger.py. The champion row (mr alone) is what live does NOT currently get: in this reconstruction the live book makes about 36-41% vs 58-67% for mr alone, with twice the drawdown.

NOTES FOR THE DAILY ROUND (live rule changes, NOT applied here), supersedes run 105's list:
1. Lowest-risk first step: count only mr positions toward sector_cap for mr_* entries (bot._gate). Return +19 points in the main run, same DD. Combine with a cap on pattern positions if wanted.
2. Reduce or switch off the chart-pattern swing scan (signals.swing.scan_watchlist_patterns). It adds a little P&L (at most about 8 points of weighted P&L over six years) while under live rules displacing about 23-25 points of mr P&L, and its picks are not reliably better than random stocks. Not measured: news / fundamental-scan trades, which also use slots.

### Data bug fixed in this run: RWM logged as +74.2% (33R)
RWM did a 1-for-2 reverse split on 2026-11-19 while held (web search headline: https://news.futunn.com/en/post/1003469458/short-russell-2000-proshares-to-carry-out-1-for-2 ; the page itself did not load). Own evidence: TP1 filled at 14.72 on 11-16 and TP2 at 29.73 on 11-19 while IWM moved only a few percent. The paper account kept the old entry price, and the daily reports show the share count unadjusted (78 before, 41 after selling 37). Split-neutral trade: later legs halved -> exit 14.9101, +3.54%, 1.59R. Fixed that one row in data/trades.csv and regenerated the scorecard (test: tests/test_rwm_split_row.py). Scorecard ALL: PF 1.62 -> 0.28, average +2.5% -> -2.9% per trade (13 trades); swing PF 2.8 -> 0.38.
NOTES FOR THE DAILY ROUND:
- ESTIMATE, not checked against the account (no keys here): paper equity is probably overstated by about $1.2k (about 1.2%) since 11-19 (half of the post-split sale 37 x 29.73 plus half of the last 41 x ~30.24). Discount equity-based results by this. 
- The bot has no split handling: scale_out compared the post-split price with the pre-split entry and sold TP2 on a false gain, and meta entry/stop/ATR stay unadjusted. A split in a held watchlist stock could do the same (a forward split would look like a crash). Needs a guard (for example: skip software exits and alert when the price jumps by a split-like ratio, or check Alpaca corporate actions). Not changed here because it affects order logic.
Next run: web.

## 2026-12-01 (run 110) - cost of a missed session, and catching up on missed signals (own idea, daily round). Script: lab_missed.py
Flat size, live filters, 2021-25. Missed day = no entries and no software exits; broker stop still works.
Same signals filled late: on time PF 3.48 / ret 39.2 / DD 2.5 (n=190); 1 session late 2.63 / 27.7 / 4.7 (n=209; 2021-23 3.34 vs 2.74, 2024-25 2.30 vs 4.05); 1 late only if close <= signal close 2.95 / 10.2 (n=75); 2 late 2.20 / 26.2.
Random missed sessions (500 draws, median [p10,p90] return): 2% 38.9 [36.5,40.5]; 5% 37.8 [34.4,41.3]; 20% 33.1 [26.8,39.3] (PF 3.16). With a next-close catch-up: 39.1, 38.9, 36.7 (PF 3.46, 3.39, 3.01); paired difference at 20% missed +3.3 [-0.1,+7.5].
Reading: an occasional missed day costs little on average (one given day can matter more); frequent misses cost return. A catch-up adds a little return, not PF, and late fills are not consistently good across periods: not worth new order logic now.
Limits: random days (real outages may cluster); close fills; news veto and market gate not modelled. A first print let a few late fills dated 2026 into part A (one 2026 yearly PF, 2 sessions late, was shown); fixed and rerun; nothing was chosen from it.

## 2026-12-01 (run 111) - momentum ACCELERATION and price-path CONVEXITY (web idea). Script: lab_accel.py (`final`)
Sources (read through a fetch agent; summaries and abstract, not the full papers): https://cxoadvisory.com/momentum-investing/return-acceleration-more-effective-than-momentum , https://ideas.repec.org/p/chf/rpseri/rp1530.html (Ardila, Forro, Sornette 2015), https://www.cxoadvisory.com/momentum-investing/stock-price-acceleration-as-a-momentum-investing-enhancement/ (Chen & Yu 2013), https://rpc.cfainstitute.org/blogs/enterprising-investor/2016/dumb-alpha-accelerating-momentum
Published: gross long/short US all-stock results, 1962-2013; no long-only numbers on those pages.
Rules: acceleration = return over the last 126 sessions minus return over the 126 before. Convexity = t^2 coefficient of log close on (1, t, t^2), 231 sessions ending 21 ago. Sleeves: month-end, SPY>200d, 126 stocks, hold to next month-end, 4 ATR stop, 10% x 10. S1 (primary, set before running) top quintile acceleration; S2 top 30% by 12-1 momentum, then its more convex half; S3 acceleration residual on 12-1 momentum, 1m return, 20d vol; S4 3 vs 3 months; controls C1 12-1 momentum, C2 LOW acceleration. Conditioner: stock's rank at the live signal close, 8 filters. Pre-set filter bar: higher PF than the control in 2021-23 keeping >=40% of trades.
Variants: 6 sleeves (4 test, 2 control) + 8 filters = 14.

A. Next month, top minus bottom quintile, % per month (t), months formed from 2021-07, no gate (2021-23 n=30 / 2024-25 n=23):
acceleration +0.68 (0.6) / -0.05 (-0.1); residual +0.04 / +0.35 (0.6); 3v3 -1.74 (-1.7) / +0.93 (0.7); convexity -0.38 / -0.48; convex winners minus all winners +0.12 (0.3) / -0.11 (-0.4). Nothing near significant. Rank correlation acceleration vs convexity 0.82, vs 12-1 momentum -0.09.

B. Sleeves 2021-25 (realized-exit simulator; 'L12' = 2025):
| Book | Trades | Win % | PF | Return % | DD % | 2025 PF | PF 2021/22/23/24/25 | 21-23 PF/ret | 24-25 PF/ret |
|---|---|---|---|---|---|---|---|---|---|
| live-like mr (flat) | 190 | 76.8 | 3.48 | 39.2 | 2.5 | 1.97 | 4.22/.12/2.27/12.06/1.97 | 2.74/10.6 | 4.05/25.8 |
| S1 acceleration | 408 | 49.5 | 1.13 | 20.6 | 31.0 | 1.09 | .75/.36/1.52/1.41/1.09 | 1.01/-0.1 | 1.25/20.7 |
| S2 convex winners | 402 | 48.5 | 1.06 | 7.8 | 30.4 | 0.81 | .93/.30/1.47/1.38/.81 | 1.02/-0.2 | 1.11/8.0 |
| S3 residual accel | 410 | 48.8 | 1.13 | 20.6 | 34.0 | 1.59 | .75/.13/1.15/1.58/1.59 | 0.79/-19.2 | 1.59/49.2 |
| S4 accel 3v3 | 410 | 47.6 | 1.22 | 38.1 | 21.2 | 1.29 | 1.46/.25/1.03/1.71/1.29 | 0.97/-3.3 | 1.51/42.9 |
| C1 12-1 momentum | 410 | 52.4 | 1.24 | 45.1 | 37.2 | 0.92 | .74/.14/1.31/2.81/.92 | 0.84/-16.1 | 1.85/73.0 |
| C2 LOW acceleration | 408 | 49.8 | 1.08 | 11.0 | 35.5 | 1.24 | 1.11/.06/1.37/1.68/1.24 | 0.77/-20.8 | 1.50/40.1 |
| live + S1 | 299 | 61.5 | 1.27 | 24.1 | 17.2 | 1.13 | 1.10/.14/1.70/1.41/1.13 | 1.26/11.2 | 1.28/11.5 |
| live + S2 | 307 | 61.2 | 1.26 | 24.8 | 14.2 | 0.77 | 1.06/.85/1.38/2.08/.77 | 1.19/8.1 | 1.35/15.4 |
Placebo (1000 draws of random picks, same months and count): median PF 1.08 / return 8.9%. S1 beats 65% on PF and 74% on return: not distinguishable from random. (S3 has the same count, so same placebo; its identical total PF/return with S1 is a coincidence, checked: summed P&L 215.3 vs 215.8, 66% shared picks.)

C. Filters on live-like stock signals. Control (measure available): n=175, PF 3.60, 2021-23 2.85 (n=64), 2024-25 4.05.
| Filter | n | PF | Ret % | 2021-23 PF (n) | 2024-25 PF |
|---|---|---|---|---|---|
| acc rank>=.5 | 119 | 3.09 | 24.0 | 2.67 (41) | 3.33 |
| acc rank<.5 | 67 | 4.78 | 11.9 | 2.50 (26) | 7.93 |
| acc rank>=.75 | 96 | 4.25 | 23.9 | 2.55 (36) | 6.09 |
| acc rank<.25 | 44 | 9.43 | 10.0 | 3.93 (16) | 23.59 |
| curv rank>=.5 | 123 | 3.78 | 26.3 | 2.70 (45) | 4.70 |
| curv rank<.5 | 67 | 3.06 | 10.5 | 2.40 (23) | 3.37 |
| curv rank>=.75 | 89 | 4.00 | 21.2 | 2.82 (34) | 5.03 |
| curv rank<.25 | 43 | 3.07 | 7.8 | 3.94 (15) | 2.82 |
None passes the pre-set bar (the two that beat 2.85 keep only 25% / 23%). "acc rank<.25" is the lucky-looking one: 44 trades, 16 early, and both the top and the bottom of the ranking beat the middle, which reads as noise. All filters return far less than the control (36.8%).

Final (2026 opened only for champion and S1, the pre-set primary):
| Book | Trades | PF | Return % | DD % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|
| champion (tilted) | 254 | 4.12 | 67.9 | 2.5 | 4.29 | 7.84/.20/3.95/12.19/2.02/3.83 |
| S1 | 498 | 1.13 | 28.4 | 31.0 | 1.12 | .75/.36/1.52/1.41/1.24/1.02 |
| champion + S1 (shared slots) | 376 | 1.38 | 46.6 | 17.0 | 1.61 | 1.19/.14/1.83/1.44/1.31/1.42 |
Daily mark-to-market, flat size: champion-flat PF 3.42, ret 58.0, DD 2.9; S1 PF 1.09, ret 20.7, DD 35.7; both PF 1.31, ret 38.7, DD 19.0. Monthly correlation 0.26.
Verdict: REJECT. No cross-sectional effect for either definition, the sleeve is no better than random picks with a 31-36% drawdown, adding it lowers the champion's PF and return and multiplies drawdown about 7x, and no filter passes. Nothing added to challenger.py; no promotion candidate. Limits: 126 current large caps (survivor bias; the papers use all US stocks and a short leg), 53 months, one-month hold instead of the paper's 6, full papers not read.
Next run: own idea.

## 2026-12-01 (run 112) - ONE-TIME 2026 confirmation of run 108's watch item: size up live signals whose price-linked peers were WEAK (own idea / follow-up; run 111 was web). Script: lab_weakpeer.py (`open2026`)
Why: run 108 left one lead: a size tilt that beat the champion in all four non-2022 years of 2021-25. It was found after seeing the screen, as the best of 8 filters plus a tilt, so it needed a year it had not seen. No new web source (the link idea came from run 108's sources). Data through 2026-11-24.
Frozen rule: peers = 10 stocks with the highest positive correlation of SPY-residual daily returns over the prior 252 sessions; peer value = correlation-weighted 21d return; its rank in that day's cross-section < 0.5 -> 1.25x, else 0.75x, no links 1.0x. PRIMARY, as the watch item words it ("clipped like the other tilts"): the total multiplier of all tilts is clipped to 0.5-1.5x. SECONDARY: unclipped (0.375-1.875x), which is what run 108's screen actually computed (the two wordings in run 108 disagreed).
Bar, written in the script before 2026 was run: primary must beat the champion on return, PF, last-12-months PF, PF in all but at most one of 2021/23/24/25/26, PF in 2026, and beat random flags of the same count on PF and return in >=90% of draws.
Same trades in every row (sizing only); 10% x 12, 4/day; PF is size-weighted.

A. 2021-25 (run before 2026 was opened; 'L12' = 2025)
| Variant | Trades | Win % | PF | Return % | DD % | L12 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| champion | 190 | 76.8 | 4.24 | 45.7 | 2.5 | 2.02 | 7.84/.20/3.95/12.19/2.02 |
| PRIMARY (clipped) | 190 | 76.8 | 4.47 | 43.8 | 1.8 | 2.23 | 7.78/.20/3.58/13.09/2.23 |
| unclipped (reproduces run 108) | 190 | 76.8 | 4.78 | 47.6 | 1.8 | 2.18 | 8.75/.20/4.32/14.31/2.18 |
With the clip, the early-year gain disappears (2021 and 2023 get worse) and return drops, so the primary already failed the return test on 2021-25. Much of run 108's improvement came from letting sizes exceed the 0.5-1.5x limit.

B. 2026 opened (once)
| Variant | Trades | Win % | PF | Return % | DD % | L12 PF | PF 2021/22/23/24/25/26 | avg size mult |
|---|---|---|---|---|---|---|---|---|
| champion | 254 | 76.0 | 4.12 | 67.9 | 2.5 | 4.29 | 7.84/.20/3.95/12.19/2.02/3.83 | 0.97 |
| PRIMARY (clipped) | 254 | 76.0 | 4.20 | 62.5 | 1.8 | 4.08 | 7.78/.20/3.58/13.09/2.23/3.61 | 0.92 |
| unclipped | 254 | 76.0 | 4.45 | 67.9 | 1.8 | 4.17 | 8.75/.20/4.32/14.31/2.18/3.72 | 0.95 |
| primary rescaled to champion's avg size (diagnostic) | 254 | 76.0 | 4.20 | 66.7 | 1.9 | 4.08 | as primary | 0.97 |

C. Real flag vs 1000 random flags of the same count (share of draws beaten, PF / return)
| Version | 2021-25 | 2026 only | 2021-26 |
|---|---|---|---|
| clipped | 92 / 82 | 30 / 11 | 84 / 57 |
| unclipped | 95 / 82 | 35 / 20 | 90 / 67 |

D. Every linked signal at equal size
| Period | Weak peers: n, win %, PF, avg % | Other peers: n, win %, PF, avg % |
|---|---|---|
| 2021-25 | 136, 80.9, 4.50, 1.89 | 146, 74.0, 2.23, 1.17 |
| 2026 | 40, 72.5, 2.68, 1.51 | 54, 75.9, 4.27, 2.22 |
The signal-level gap REVERSED in 2026 (only 40 and 54 trades, on 27 and 36 entry days, so 2026 alone does not show that the opposite is true either).
A 90% gross cap does not change the tilted rows (peak wanted gross: champion 90%, primary 81%, unclipped 86%; champion capped PF 4.11 / ret 67.8).

Verdict: REJECT; the watch item is CLOSED. The primary passes only 1 of 6 bar tests (total PF). In the unseen year it lowers PF (3.61 vs 3.83) and does worse than most random flags; the unclipped version also lowers 2026 and last-12-months PF and only ties on return. The lower drawdown (2.5 -> 1.8, realized-exit basis, not placebo-tested) is not enough. Do not re-tune it on 2026. Nothing added to challenger.py; no promotion candidate; live files untouched. Added tests/test_lab_weakpeer.py.
Multiple comparisons: 2 pre-named versions plus 1 rescaled diagnostic this run; the rule itself was the survivor of run 108's many looks. 2026 has now been seen for this rule, and for the champion in many earlier runs.
Limits: survivor universe of current large caps; close fills; the news veto and market gate are not modelled; price correlation is only a proxy for linked firms (HON's 2026-06-29 spin-off step, noted in run 102, can distort its peer links).
NOTE FOR THE DAILY ROUND: no rule change suggested.
Next run: web.

## 2026-12-01 (run 113) - CONTINUING OVERREACTION: recency-weighted signed monthly volume, sleeve and conditioner (web idea: Byun, Lim & Yun, JFQA 2016). Script: lab_overreact.py (`final`)
Source (read through a fetch agent; first ~40k characters verbatim, 2012 working paper, 1965-2009): https://qiniu-images.datayes.com/MC20_92_p17e48oa301ctn1k8f20uqq1i031.pdf . Search hit only: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2023158 . Published claim (not trusted): decile long-short about 0.8-1.1%/month gross, K=3/6; profits larger in small and low book-to-market firms.
Rules: SV = +dollar volume / 0 / -dollar volume by the sign of the monthly return; CO = sum(w_j x SV of month t-j, j=1..12) / mean monthly volume of those months, w_j = 13-j (latest heaviest); month t skipped. Month-end sort, top quintile of 126 stocks, SPY>200d, one-month hold, 4 ATR stop, 10% x 10, 0.02% per side. DEVIATIONS: long-only large caps, quintiles, one-month hold, IEX-cache volume. First sleeve entry 2021-08-31 (needs 13 months), so "2021" is 4 months and 2021-23 is short. 2022 has few gated months.
Variants (pre-set before results): 4 sleeves (12m skip, no skip, residual on 12-1 momentum + 1m return + vol, 9m skip), 3 controls (same weights on the return SIGN only, 12-1 momentum, low CO), 4 conditioner cuts on live signals. Selection 2021-23, confirm 2024-25; 2026 opened only for the primary sleeve and champion. Added after seeing results: random-thinning placebo and momentum double cut for the low-CO conditioner (2021-25).

A. Cross-section, no market gate, 2021-25: no edge. CO top-minus-bottom quintile, next month: 21-23 -0.39%/mo (t -0.4), 24-25 +0.20 (t 0.3); IC -0.019 (t -0.8); top minus equal weight +0.07 (t 0.2). 3-month hold (overlapping): +0.95 / -0.29, t below 1. Residual CO is slightly NEGATIVE in 24-25. Rank correlation of CO with the volume-free sign score 0.95 (volume adds little), with 12-1 momentum 0.62.

B. Sleeves, 2021-25 (L12 here = calendar 2025)
| Variant | Trades | Win % | PF | Ret % | DD % | L12 PF | PF 2021/22/23/24/25 | 21-23 PF / ret | 24-25 PF / ret | random picks beaten (PF / ret) |
|---|---|---|---|---|---|---|---|---|---|---|
| LIVE-like, flat size | 190 | 76.8 | 3.48 | 39.2 | 2.5 | 1.97 | 4.22/.12/2.27/12.06/1.97 | 2.74 / 10.6 | 4.05 / 25.8 | - |
| S1 high CO 12m skip 1 (primary) | 400 | 52.5 | 1.24 | 34.4 | 31.0 | 1.41 | .57/.21/1.61/1.93/1.41 | 0.94 / -5.7 | 1.67 / 42.6 | 90 / 93% |
| S2 no skip | 400 | 50.5 | 1.16 | 20.5 | 25.2 | 1.40 | .70/.44/1.07/1.97/1.40 | 0.83 / -13.7 | 1.67 / 39.7 | 73 / 75% |
| S3 residual | 400 | 51.8 | 1.22 | 30.6 | 28.3 | 1.40 | 1.43/.16/1.32/1.53/1.40 | 1.03 / 0.9 | 1.46 / 29.4 | 86 / 90% |
| S4 9m skip 1 | 400 | 51.8 | 1.10 | 12.7 | 32.1 | 1.32 | .64/.21/1.23/1.75/1.32 | 0.83 / -14.8 | 1.53 / 32.4 | 58 / 61% |
| C0 sign only | 400 | 50.5 | 1.13 | 15.1 | 28.9 | 1.35 | .68/.18/1.52/1.39/1.35 | 0.93 / -6.0 | 1.37 / 22.4 | 67 / 66% |
| C1 12-1 momentum | 400 | 52.0 | 1.24 | 43.5 | 37.2 | 0.92 | .69/.14/1.31/2.81/0.92 | 0.83 / -17.0 | 1.85 / 73.0 | 90 / 96% |
| C2 low CO | 400 | 47.0 | 1.01 | 0.0 | 25.3 | 1.61 | .85/.23/1.04/1.25/1.61 | 0.74 / -18.6 | 1.39 / 22.8 | 31 / 33% |
| LIVE-like + S1, shared 12 slots | 314 | 62.7 | 1.32 | 25.5 | 15.3 | 1.55 | .64/.37/1.72/2.01/1.55 | 1.01 / -0.3 | 1.76 / 25.3 | - |

Full period, data through 2026-11-24 (last 12 months):
| Variant | Trades | Win % | PF | Ret % | DD % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| CHAMPION (tilted, PF size-weighted) | 254 | 76.0 | 4.12 | 67.9 | 2.5 | 4.29 | 7.84/.20/3.95/12.19/2.02/3.83 |
| LIVE-like flat | 254 | 76.0 | 3.48 | 58.5 | 2.5 | 3.88 | 4.22/.12/2.27/12.06/1.97/3.50 |
| S1 high CO | 490 | 52.0 | 1.33 | 67.9 | 31.0 | 1.58 | .57/.21/1.61/1.93/1.61/1.53 |
| CHAMPION + S1 | 398 | 62.3 | 1.39 | 41.8 | 15.0 | 1.62 | .67/.38/1.85/1.92/1.59/1.51 |
$100k daily mark-to-market: flat PF 3.42, ret 58.0%, DD 2.9%; S1 1.33 / 60.6% / 33.5%; flat+S1 1.38 / 38.7% / 16.7%. Monthly correlation 0.27.

C. Conditioner on live stock signals (2021-25; CO ranked at the last completed month BEFORE the signal month). Covered control: 169 trades, PF 3.68, ret 36.5, 21-23 3.00, 24-25 4.05.
| Cut | Trades | PF | Ret % | DD % | 2025 PF | 21-23 PF | 24-25 PF |
|---|---|---|---|---|---|---|---|
| CO rank >=0.5 | 116 | 3.18 | 23.2 | 4.4 | 1.37 | 2.99 | 3.27 |
| CO rank <0.5 | 64 | 6.00 | 13.2 | 0.7 | 9.06 | 3.97 (n=18) | 7.49 |
| CO rank >=0.75 | 68 | 2.84 | 12.2 | 3.5 | 0.80 | 2.69 | 2.90 |
| CO rank <0.25 | 21 | 11.34 | 5.8 | 0.3 | 7.30 | n=5 | 9.24 |
Placebo for CO<0.5 (1000 random thinnings of 91 of the 273 covered raw signals, before slot caps): PF beats 97.7% (21-23 86%, 24-25 97%), return only 59% (63%, 57%).

Verdict: NOT a promotion candidate; nothing added to challenger.py; no live change.
- Sleeve: primary loses money in the selection years (21-23 PF 0.94) and DD is 31%. Cross-section shows no ranking power (t about 0.2), so the 90th-percentile random-pick result is not supported. Sharing slots with it wrecks the champion (PF 3.48 -> 1.32, return 39 -> 26, DD 2.5 -> 15). Volume adds almost nothing over the sign of the return.
- Conditioner: the paper does not predict this for dip signals. Dips in LOW-CO names (past gains not volume-backed, or recent down months on volume) had higher PF in both windows and lower DD, but keeping only them gives up about two thirds of the return, and the early sample is 18 portfolio trades. 4 cuts here, after about 112 earlier runs: treat as a lucky-winner suspect. It points the OPPOSITE way to run 55 (higher 12-1 momentum dips looked better, PF 3.89 vs 2.14) despite CO-momentum correlation 0.62, which is more reason for caution. Watch item only; 2026 stays sealed for this cut.
Multiple comparisons: 8 sleeve variants/controls + 4 conditioner cuts + 3 post-hoc cuts; nothing selected.

## 2026-12-01 (run 114) - LIVE-CODE PARITY REPLAY: does the code that trades pick what the backtest champion picks? (own idea; run 113 was web). Script: lab_parity.py
No web sources. Earlier checks covered single parts (stop cap through Engine._mr_scan, run 91; mr.zreg equals the lab version; champion settings tied to rules.yaml). I found no end-to-end replay in the log.
Method: for every session from 2021, run the live Engine._mr_scan itself (mr.detect, breadth, vol60, zreg20, weakest-peer ranking, tilt_multiplier) on point-in-time slices with the live 900-calendar-day history window, no holdings, every qualified candidate recorded in live order. Side effects off (no orders, journal or alerts). Compare with challenger.live_like (lab_filteraudit). Same cached bars on both sides (through 2026-11-24, official closes), so this tests CODE parity, not live data. Entry days limited to those the backtest can score (>=205 bars of history, 2 bars of future).
NOT replayed (all can still make live differ): news/revenue veto, market-gate veto (run 91), partial bar ~15 min before the close (run 93), earnings blackout (see below), slots and sector room used by other strategies (run 105), whole shares, and the buying-power / 90% gross / daily-loss checks (runs 105, 107).

A. Qualified signals before slot limits: backtest 397, live code 397, in both 397, none missing on either side. Negative control (live zreg_max loosened to -1.4 against an unchanged backtest): 436 live, 39 live-only, 0 backtest-only, so the comparison does detect a one-setting difference.
B. Same ranking order on 91 of 91 days with 2+ candidates (same top 4 on all 9 days with more than 4).
C. Size tilt differs on 6 of 201 signal days (mean multiplier 0.936 live vs 0.941 backtest). On all 6 the cause is the dispersion flag: live measures dispersion over the 126 stocks, challenger.disp_rank over all 145 cached symbols including ETFs and VIXY (noted but not measured at the 11-30 champion reset, improvement_log). SPY IBS and volume ratio match; running mr.disp_pct on all 145 symbols reproduces the backtest percentile on all 6.
D. Two live exit details the backtest lacks: (1) the time stop counts weekdays including market holidays, so 55 of 397 signals get a shorter limit, but only 3 outcomes change (+0.9 sum of trade % points); (2) live brackets carry a take-profit at signal close + 8 ATR: it changes 0 of 397.

E. Portfolio, 10% x 12, 4/day (tilted rows: PF size-weighted). All rows: 254 trades, win 76.0%.
| Variant | PF | Return % | DD % | L12 PF (n=76) | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|
| CHAMPION backtest (tilted) | 4.12 | 67.9 | 2.5 | 4.29 | 7.84/.20/3.95/12.19/2.02/3.83 |
| live code: signals + order + tilt | 4.07 | 66.6 | 2.5 | 4.29 | 7.32/.20/3.95/12.21/1.99/3.83 |
| + weekday time stop | 4.12 | 67.0 | 2.4 | 4.29 | 7.32/.20/3.83/13.44/2.04/3.83 |
| + 8-ATR take-profit (as live) | 4.12 | 67.0 | 2.4 | 4.29 | 7.32/.20/3.83/13.44/2.04/3.83 |
| as live, but backtest tilt | 4.17 | 68.2 | 2.4 | 4.29 | 7.84/.20/3.83/13.42/2.07/3.83 |
| backtest flat | 3.48 | 58.5 | 2.5 | 3.88 | 4.22/.12/2.27/12.06/1.97/3.50 |
| as live, flat | 3.50 | 58.6 | 2.5 | 3.88 | 4.22/.12/2.21/12.83/2.00/3.50 |
The as-live and champion portfolios take the same 254 (day, symbol) trades.

Verdict: PARITY CONFIRMED for the parts replayed: same signals and order, sizes equal on 195 of 201 days, and the exit differences are negligible (return 67.9 -> 67.0, PF 4.12 both). No live bug found; no live change. This says nothing about whether the edge is real or will persist: same survivor universe, same in-sample filter choices. It narrows where a live-vs-backtest gap can come from to the NOT-replayed list above.
challenger.py left unchanged on purpose: switching its dispersion to stocks only would move the champion by about 0.05 PF and 1.3 return points and reset the baseline again, for 6 days in ~5.9 years. Use lab_parity.py after any change to mr.py, bot._mr_scan or the mr settings (about 100 s; expect section A to show 0 on both sides when the backtest was changed to match). Do not switch the live dispersion universe on this evidence: 6 days cannot separate the two.
Still unmodelled and not previously sized as a live rule: earnings.blackout_days=2 / exit_before=true apply to mr trades too (bot._earnings_block, swing_pass), and no historical earnings dates are cached, so no backtest includes them. (Run 29 used a volume/gap proxy for entry proximity only.)
Variants: 0 searched; 5 comparison rows plus 2 baselines and 1 negative control; nothing selected or tuned. 2026 appears only for the champion setup, seen in many earlier runs. Added tests/test_lab_parity.py (synthetic bars).
NOTE FOR THE DAILY ROUND: no rule change suggested. Run 105's slot / sector-cap note is a separate, much larger live gap.
Next run: web.

## 2026-12-01 (run 115) - MARKET FRAGILITY: absorption ratio, average correlation, financial turbulence (web idea). Script: lab_fragility.py (`checks`)
Sources: https://portfoliooptimizer.io/blog/the-absorption-ratio-measuring-financial-risk/ (fetched: Kritzman et al. absorption ratio; the page reports its own weekly timing version, Oct 2000-Mar 2022, Sharpe ~0.85 vs ~0.54 buy-and-hold, no costs, scaling method undisclosed) ; https://econpapers.repec.org/RePEc:eee:jfinec:v:96:y:2010:i:3:p:364-380 (abstract only: Pollet & Wilson, higher average stock correlation predicts higher quarterly market returns) ; https://alphaarchitect.com/2020/05/skulls-financial-turbulence-and-risk-management (summary only, no formula: Kritzman & Li turbulence; reduce risk when turbulent). Published claims not trusted.
Rules (all at the day's close, trailing data only): AR = variance share of the top 2 principal components of 11 sector-ETF daily returns, 120d window; flag "fragile" when (mean15 - mean250) / sd250 of AR > 1 (second flag: < 0). AVGCORR = mean pairwise 60d correlation of the 126 stocks, percentile vs previous 250d (>=0.5, >=0.75). TURB = Mahalanobis distance of today's 11 ETF returns vs the previous 250d (min 120), percentile (>=0.75, >=0.9). DEVIATIONS: the cache starts 2020-07, so shorter windows and daily data (first AR shift 2021-04, trailing stats use whatever history exists, min 60d; my recollection, not checked here, is that the original AR uses a 500d weighted window). Formulas for turbulence and average correlation are the standard textbook forms, not read from the sources.
Placebo: each flag series is circularly time-shifted (500 draws for tilts, 300 for filters): same share of days on and same clustering, wrong dates. Stricter than shuffling days. Selection 2021-23, confirm 2024-25. 2026 NOT opened.

A. SPY forward returns, non-overlapping, 2021-25: nothing predicts. All |t| of the on/off return difference <= 1.3 (7d and 21d). Avg correlation high had LOWER next returns (opposite of Pollet-Wilson, t -0.2 to -1.0; their horizon is quarterly over decades, far more data). Fragile-AR days had higher forward sd (1.07 vs 0.81 at 7d) and higher, not lower, return.

B. Filters on live-like flat signals (kept side; control = signals with a value). "beats" = PF / return vs time-shifted flags
| Filter | Trades | Win % | PF | Ret % | DD % | 2025 PF | 21-23 PF / n | 24-25 PF / n | beats 21-23 | beats 24-25 | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| control | 190 | 76.8 | 3.48 | 39.2 | 2.5 | 1.97 | 2.74 / 79 | 4.05 / 111 | - | - | 4.22/.12/2.27/12.06/1.97 |
| skip fragile AR | 171 | 76.6 | 4.08 | 38.9 | 2.5 | 2.69 | 2.74 / 79 | 5.68 / 92 | 47/73 | 88/82 | 4.22/.12/2.27/12.06/2.69 |
| only fragile AR | 19 | 78.9 | 1.08 | 0.2 | 2.0 | 1.08 | - / 0 | 1.08 / 19 | - | 20/19 | -/-/-/-/1.08 |
| only AR shift<0 | 150 | 76.0 | 3.94 | 34.0 | 2.5 | 2.69 | 2.73 / 68 | 5.33 / 82 | 49/70 | 81/81 | 4.22/.12/2.18/11.93/2.69 |
| only avgcorr<0.5 (control 180: PF 3.77, ret 39.7) | 149 | 77.2 | 3.53 | 29.2 | 2.5 | 2.24 | 2.94 / 60 | 3.93 / 89 | 56/70 | 53/72 | 8.05/-/2.15/10.92/2.24 |
| only avgcorr<0.75 (same control) | 168 | 77.4 | 3.85 | 36.7 | 2.5 | 2.16 | 2.79 / 65 | 4.61 / 103 | 29/44 | 76/94 | 8.05/.12/2.27/13.42/2.16 |
| only turb>=0.75 | 78 | 82.1 | 3.99 | 17.8 | 3.6 | 0.59 | 7.38 / 31 | 3.11 / 47 | 91/95 | 37/75 | 73.1/0/5.2/64.9/.59 |
| only turb<0.75 | 135 | 73.3 | 2.83 | 20.7 | 2.5 | 2.66 | 1.81 / 56 | 3.94 / 79 | 3/4 | 53/20 | 1.8/-/1.8/7.17/2.66 |
| only turb>=0.9 | 29 | 79.3 | 6.23 | 7.3 | 0.8 | 0.35 | 7.82 / 11 | 5.58 / 18 | 83/71 | 62/62 | -/0/-/39.6/.35 |
(Other kept sides: avgcorr>=0.5 36 trades PF 3.60, ret 8.2; >=0.75 only 13 portfolio trades; turb<0.9 PF 3.32; AR shift>=0 40 trades PF 2.12.)

C. Size tilts on top of the champion, each in its paper's direction (set before results). "Same size" = rescaled so the average multiplier equals the champion's (post-hoc diagnostic; it matters because T1's raw return is mostly extra size: fragile days hold only 24 of 303 signals, so nearly everything got 1.25x).
| Variant (2021-25) | Trades | Win % | PF | Ret % | DD % | 2025 PF | PF 2021/22/23/24/25 | raw beats PF/ret | same size: ret / beats PF, ret |
|---|---|---|---|---|---|---|---|---|---|
| CHAMPION | 190 | 76.8 | 4.24 | 45.7 | 2.5 | 2.02 | 7.84/.20/3.95/12.19/2.02 | - | 45.7 |
| T1 fragile AR 0.75x else 1.25x | 190 | 76.8 | 4.62 | 60.1 | 2.8 | 2.27 | 7.84/.20/3.95/12.19/2.27 | 93/89 | 47.6 / 93, 64 |
| T2 avgcorr>=0.5 1.25x else 0.75x | 190 | 76.8 | 4.07 | 38.4 | 2.5 | 1.70 | 8.1/.20/4.1/12.37/1.70 | 29/22 | 47.2 / 29, 63 (DD 3.0) |
| T3 turb>=0.75 0.75x else 1.25x | 190 | 76.8 | 4.06 | 46.0 | 1.9 | 2.42 | 5.68/.33/3.65/9.41/2.42 | 25/3 | 42.8 / 25, 12 |

D. AR parameter neighbours, T1 at same size (post-hoc): 2021-25 PF / return vs champion 4.24 / 45.7: primary 4.62 / 47.6; 1 component 4.67 / 49.0; 60d window 4.23 / 45.6 (nothing); 250d window 4.43 / 46.4 (2021-23 WORSE: 4.38 vs 4.88).

Verdict: NOT a promotion candidate; nothing added to challenger.py; 2026 stays sealed; no live change.
- T1 / skip fragile AR: the primary version never fires on a 2021-23 signal, so the selection years cannot support it. The whole gain is 2025 (PF 2.02 -> 2.27; no other year changes). Neighbours disagree (60d: nothing; 250d: worse early). One episode, not a repeatable effect.
- Turbulence: the paper direction (reduce risk) is wrong for this dip strategy in 2021-23 (T3 beats only 4% of shifted flags). The reverse (turbulent days better: PF 7.38 vs 1.81, beats 91-95%) was found there but did NOT confirm: 2024-25 turbulent-only PF 3.11 < control 4.05, and 2025 PF 0.59. Textbook failed confirmation.
- Average correlation: no usable effect in either direction on this sample.
- Limits: about 5 years, few independent market episodes, 120d windows instead of the long ones in the literature.
Multiple comparisons: 12 filter sides (6 flags) + 3 pre-set tilts + post-hoc: same-size rescale of the 3 tilts and 3 AR neighbours; after about 114 earlier runs. Nothing selected.
Next run: own idea.

## 2026-12-01 (run 117) - distance below the 20d volume-weighted average price (VWAP20), scaled by vol60, as conditioner of the live setup (own idea; run 115 was web). Script: lab_vwap.py
Sources: none (own idea; no earlier lab script uses a volume-weighted price level).
Rules: on the live-like set (SPY>200d gate, breadth>=10%, vol60>=1.75%, zreg20<-1.5, weakest-peer rank), x = (close / VWAP20 - 1) * 100 / vol60 at the signal close, VWAP20 = sum(close*volume)/sum(volume) over 20 days. Thirds by x (most negative = deepest below VWAP). Portfolio 10% x 12, 4/day, size tilt as challenger.DEF_PORT. Tercile cutoffs are in-sample over all years (a lenient choice).
| Variant | Trades | Win % | PF | Ret % | DD % | L12 PF (n) | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE-like reference | 243 | 77.8 | 4.24 | 62.9 | 2.5 | 4.76 (73) | 4.11/.12/2.70/11.74/3.10/4.10 |
| deepest third | 87 | 79.3 | 4.95 | 22.7 | 1.7 | 3.73 (32) | 28.1/-/2.38/18.1/2.70/3.49 |
| middle third | 97 | 78.4 | 3.69 | 15.9 | 1.4 | 4.76 (23) | 2.11/-/4.89/16.7/1.11/4.08 |
| shallowest third | 94 | 77.7 | 3.55 | 20.2 | 2.3 | 7.59 (26) | 2.0/0/1.98/10.0/2.95/5.94 |
| skip shallowest third | 166 | 78.3 | 4.36 | 38.6 | 2.3 | 4.03 (50) | 7.82/-/3.92/15.8/2.23/3.63 |
Split: early 2021-23 reference PF 2.99 (76 trades) vs skip-shallowest 5.30 (45); late 2024-26 reference 4.92 (167) vs skip-shallowest 4.13 (121).
Verdict: NO EFFECT / NOT A CANDIDATE. The early-year gain comes from dropping the 2022 losers; it reverses in 2024-26 (PF 4.92 -> 4.13), the last 12 months are worse (4.76 -> 4.03), and the shallowest third is the best in the last 12 months (7.59), so the sign is unstable. Skipping trades also cuts return from 62.9 to 38.6. Nothing added to challenger.py; no live change.
Variants: 4 splits + 1 early/late check, nothing selected. 2026 appears only inside the standard per-year print, not used for choosing.
Next run: web.

## 2026-12-02 (run 118) - Hou-Moskowitz "price delay" (slow reaction to market news) as conditioner of the live setup (web idea, search-seeded). Script: lab_delay.py
Sources: search hits only, not verified: https://business.columbia.edu/sites/default/files-efs/pubfiles/11568/str1.pdf , https://quantreturns.substack.com/p/overnight-mean-reversion (fetched; overnight CO-OC on futures/sector ETFs, hard to implement, no stock rules; overnight/intraday families already covered by runs 5, 18, 96). Not tested before: price delay (grep of the log found none).
Rules: on the live-like set (SPY>200d gate, breadth>=10%, vol60>=1.75%, zreg20<-1.5, weakest-peer rank), D = 1 - R2(stock ~ SPY_t) / R2(stock ~ SPY_t..t-4) over 120 daily returns ending at the signal close. Thirds by D (in-sample cutoffs 0.053 / 0.142). Portfolio 10% x 12, 4/day, size tilt as challenger.DEF_PORT.
| Variant | Trades | Win % | PF | Ret % | DD % | L12 PF (n) | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE-like reference | 243 | 77.8 | 4.24 | 62.9 | 2.5 | 4.76 (73) | 4.11/.12/2.70/11.74/3.10/4.10 |
| highest delay third | 94 | 71.3 | 2.88 | 17.6 | 2.5 | 5.57 (46) | 2.91/0/.42/11.55/1.47/4.70 |
| middle third | 89 | 78.7 | 4.11 | 17.9 | 1.5 | 5.62 (15) | 3.68/0/1.55/9.02/7.32/5.31 |
| lowest delay third | 85 | 82.4 | 5.16 | 19.2 | 1.4 | 2.73 (16) | -/-/44.6/15.3/2.30/2.25 |
| skip lowest third | 173 | 74.6 | 3.45 | 37.4 | 2.4 | 5.89 (58) | 3.21/0/1.14/9.75/2.22/5.19 |
Split: early 2021-23 reference PF 2.99 vs skip-lowest 1.73; late 2024-26 reference 4.92 vs skip-lowest 4.79.
Verdict: NO EFFECT / NOT A CANDIDATE. The best-looking bucket (lowest delay, PF 5.16) has no 2021-22 trades at all, so it is an era artifact (low-delay names only qualify later), and its last-12-month PF is the worst (2.73). Skipping it cuts PF and return in both halves. Nothing added to challenger.py; no live change.
Variants: 4 splits + 1 early/late check, nothing selected. 2026 appears only in the standard per-year print.
Next run: own idea (e.g. a non-mean-reversion complement to the champion; the family list is close to saturated).

## 2026-12-02 (run 119) - market STYLE leadership: QQQ-SPY and IWM-SPY 20d relative return as conditioners of the live setup (own idea; run 118 was web). Script: lab_style.py
Sources: none. Not tested before except IWM vs SPY as a regime proxy in run ~vixy (not as a signal-day conditioner of the vol60+zreg setup).
Rules: live-like set (SPY>200d gate, breadth>=10%, vol60>=1.75%, zreg20<-1.5, weakest-peer rank), x = 20d return of ETF minus 20d return of SPY at the signal close, thirds by x (in-sample cutoffs QQQ -0.3/+1.1 pts, IWM -2.0/+1.1 pts). Portfolio 10% x 12, 4/day, size tilt as challenger.DEF_PORT.
| Variant | Trades | Win % | PF | Ret % | DD % | L12 PF (n) | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE-like reference | 243 | 77.8 | 4.24 | 62.9 | 2.5 | 4.76 (73) | 4.11/.12/2.70/11.74/3.10/4.10 |
| QQQ-SPY low third | 94 | 78.7 | 5.47 | 27.7 | 0.8 | 6.83 (40) | 2.77/.12/6.03/19.76/3.66/5.48 |
| QQQ-SPY mid third | 77 | 75.3 | 3.39 | 13.8 | 1.9 | 5.25 (21) | -/-/.44/10.39/2.02/5.07 |
| QQQ-SPY high third | 76 | 78.9 | 3.46 | 13.1 | 1.3 | 2.04 (14) | 4.64/-/2.83/5.12/4.45/2.04 |
| QQQ-SPY skip high third | 168 | 76.8 | 4.28 | 42.9 | 2.2 | 6.03 (59) | 2.77/.12/1.84/13.22/2.75/5.11 |
| IWM-SPY low third | 94 | 75.5 | 2.87 | 15.4 | 2.3 | 1.92 (20) | -/-/2.06/9.77/1.49/1.92 |
| IWM-SPY mid third | 89 | 77.5 | 6.24 | 27.3 | 0.6 | 4.68 (27) | 1.22/.12/13.45/17.42/6.70/4.38 |
| IWM-SPY high third | 69 | 79.7 | 4.03 | 11.2 | 1.3 | 7.20 (29) | 1.13/-/2.55/6.31/23.35/5.08 |
| IWM-SPY skip low third | 156 | 78.8 | 5.40 | 41.5 | 1.3 | 5.87 (55) | 1.15/.12/5.26/12.21/9.51/4.92 |
Early/late: QQQ skip-high early 2021-23 PF 1.78 vs ref 2.99 (worse), late 5.54 vs 4.92 (better); IWM skip-low early 2.12 vs 2.99 (worse), late 7.46 vs 4.92 (better). Both flip sign between halves.
Verdict: NO EFFECT / NOT A CANDIDATE. IWM is non-monotonic (low 2.9 / mid 6.2 / high 4.0), QQQ low third looks best (5.5) but the best slices cut return by a third or more and the early-period result reverses. Nothing added to challenger.py; no live change.
Variants: 5 splits per ETF (10) + early/late checks, nothing selected, so the lucky-looking slices are discounted. 2026 only appears in the standard per-year print.
Next run: web idea (the family list is nearly saturated; consider a genuinely uncorrelated sleeve rather than another conditioner).

## 2026-12-02 (run 120) - web check, no new backtest (duplicate found)
Sources: https://www.nber.org/papers/w35840 (fetched abstract: Asymmetric Idiosyncratic Reversal, residual shocks reverse, negative ones faster than positive); other search hits not fetched: https://alphaarchitect.com/daily-stock-returns/ , https://arxiv.org/html/2511.12490v1 (drift-regime factor, unverified), https://pyquantnews.substack.com/p/your-monthly-alpha-lab-deep-dive-d3d
Finding: the AIR signal was already tested in run 39 (lab_resz.py, beta-adjusted residual z) and run 47 (lab_idio1.py, 1-day residual drop); the live zreg20<-1.5 filter is the surviving form. The abstract gives no new price-only rule beyond those. Nothing re-run, nothing added to challenger.py, no live change.
Variants: 0.
Next run: own idea; the conditioner family is saturated (runs 118, 119 and this one all found nothing new). Only a genuinely uncorrelated sleeve is worth testing; ideas not yet in the log: multi-day exposure-cap sizing of the sleeve book, or a bear-regime sleeve on non-equity ETFs (needs ETF bars in the cache; check coverage first).

## 2026-12-02 (run 121) - coverage check for non-equity ETF ideas, no new backtest (own idea review)
Sources: none.
Finding: the bars cache (145 symbols, SPY through 2026-11-24) holds only equity ETFs (SPY, QQQ, IWM, DIA, XLE/XLF/XLK/XLP/XLU/XLV). No TLT, IEF, HYG, GLD, UUP or other cross-asset series, so the "bear-regime sleeve on non-equity ETFs" idea from run 120 and the old TLT/HYG cross-asset filter cannot be tested here. Other leftover ideas were checked against the log and scripts (defensive-vs-cyclical rotation: lab_defens.py; exposure-cap sizing: lab_slots.py / lab_portcap.py; next-open entry, trailing exits, targets, re-entry, clustering, gaps, streaks, calendar: all have scripts). Slot crowding is not binding for the champion (about 50 trades a year), so exposure-cap sizing adds nothing.
Action item for the daily improvement round (not done here, it touches the bars-cache workflow): add TLT, HYG, GLD, UUP to the symbols the bars-cache job fetches. That unlocks the only untested family left (cross-asset risk-off filters and a bond/gold bear-regime sleeve).
Variants: 0. Nothing added to challenger.py; no live change.
Next run: web idea, focused on strategies that need only the existing universe and are uncorrelated with mean reversion; if none is new, stop logging empty runs and wait for the cross-asset data.

## 2026-12-02 (run 122) - web check, no new backtest (duplicate found)
Sources: https://delphicalpha.substack.com/p/us-equity-cross-sectional-mean-reversion (fetched; results behind paywall, claims unverified; other hits not fetched: https://algotr.substack.com/p/the-mean-reversion-portfolio-that , https://algomatictrading.substack.com/p/strategy-9-the-5-day-mean-reversion).
Finding: long-worst/short-best N-bar cross-sectional reversal, enter next open, exit next close, no filters. Covered by the live-family work (lab_nextopen.py, lab_intraday.py, lab_ovnintra.py, lab_xsmom.py, lab_short.py); the short leg has never been proven and the unfiltered form is the weak base of the champion (PF about 1.3 before filters). No new price-only rule. Page content treated as data only.
Variants: 0. Nothing added to challenger.py; no live change.
Next run: skip logging empty web runs; only log when there is a new testable rule or when TLT/HYG/GLD/UUP appear in the bars cache.

## 2026-12-02 (run 123) - turn-of-the-year / tax-loss-selling rebound: buy December's year-to-date losers (web idea). Script: lab_toy.py
Sources: https://www.lehigh.edu/~xuy219/research/ToY.pdf (fetched via summary; CRSP: last 10 days of Dec vs first 10 of Jan, losers rebound, driven almost entirely by SMALL stocks, weak in large caps; text and table disagree on the large-cap sign). Search hits only, not read: https://quantpedia.com/strategies/january-effect-in-stocks/ , https://alphaarchitect.com/tis-the-season-for-strange-effects-in-the-stock-market/ . Not tested before (runs on month/day seasonality only conditioned the champion).
Rules (primary, fixed before running): at the close of the 10th-last December session rank all cached stocks by year-to-date return (close / previous year's last close), buy the 12 lowest with a negative return, sell at the close of the 10th January session; no stop; costs as in sweep.sim. Needs >= 50 stocks with a full YTD.
DATA LIMIT (important for any calendar or long-lookback idea): the cache starts 2020-07-27 for about 137 of 145 symbols, so only 4 usable year-turns (Dec 2021-Dec 2024) plus the sealed Dec 2025 one. The result cannot be statistically meaningful either way.
| December of | Basket % | Equal-weight universe % | SPY % | Excess vs universe |
|---|---|---|---|---|
| 2021 | +0.85 | +2.03 | +1.03 | -1.18 |
| 2022 | +8.78 | +4.82 | +3.76 | +3.96 |
| 2023 | -0.19 | +0.23 | +1.17 | -0.42 |
| 2024 | -3.71 | -1.15 | -2.08 | -2.56 |
Primary trades: 48, win 54.2%, PF 1.39, avg +1.43%. Random 12-stock baskets in the same windows: the losers beat 78% of them in 2021-22, 11% in 2023-24, 49% overall.
Variants (12 tried: primary, 8 other entry/exit days, drop >= 10% only, 4 ATR stop, bottom 4): confirm-year excess ranged -4.7 to +2.0. The large averages (exit 20th January, PF about 2) come almost entirely from the Dec 2022 turn (2022's crashed growth names, +20 to +27%); those variants lost to the universe in both 2023-24 turns. "Exit 5th January" was positive in both confirm turns but negative or about flat in selection, so it is not selectable.
Placebo months (same rule at other month-ends, trailing 235 sessions): December excess +0.10 (1/4 positive), nothing special against other months (-4.2 to +3.5).
Portfolio, entries before 2025-12-01 (10% x 12, 4/day; L12 = from 2024-12-01, so these numbers differ from challengers.md):
| Variant | Trades | Win % | PF | Ret % | DD % | L12 PF (n) | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| champion | 178 | 77.0 | 4.04 | 41.2 | 2.5 | 1.70 (48) | 7.84/0.20/3.95/12.19/1.57 |
| sleeve alone (4 of 12 enter) | 16 | 37.5 | 1.28 | 2.0 | 3.6 | 0.00 (4) | 0.11/28.5/4.47/0.00/- |
| champion + sleeve | 192 | 74.5 | 2.97 | 44.7 | 5.1 | 1.22 (51) | 1.80/19.1/4.05/4.35/1.57 |
| sleeve alone, all 12 enter | 48 | 54.2 | 1.39 | 6.7 | 7.3 | 0.33 (12) | 1.20/5.94/0.94/0.33/- |
(Per-year labels are the year of the December entry.)
Verdict: NOT A CANDIDATE. No excess return in the confirm turns, one lucky turn carries the averages, survivorship (today's large caps) flatters buying losers, and adding the sleeve cuts champion PF and doubles drawdown. Do not buy the losers this December on this evidence. Dec 2025 turn not looked at. Nothing added to challenger.py; no live change.
Next run: own idea. Calendar and long-lookback ideas stay underpowered until the cache has history before mid-2020.

## 2026-12-03 (run 124) - exit when price gets back to its 20d trend line, instead of "close > prior high" (own idea). Script: lab_fitexit.py
Sources: none. Not tested before: exit runs 22, 25, 28, 42 and 49 used price highs, moving averages, RSI2, targets and stops, never the regression line the live entry filter (zreg20<-1.5) measures the stretch from.
Rules: live-like signals (all filters first, no pre-filter cooldown), buy at close, 4 ATR stop, same-close fills, 10% x 12, 4/day. Only the close exit changes. "z" = 20d regression-residual z on the day (data up to that close). "Frozen target" = value of the signal day's fitted line at the signal day. 2026 entries dropped (sealed), so "last 12m" here is calendar 2025. Data through 2026-11-24. 303 signals, 7 variants plus reference, each flat and size-tilted.
Flat size:
| Variant | Trades | Win % | PF | Ret % | DD % | Avg days | PF 21-23 / 24-25 | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| LIVE ref: prior high, hold 7 | 190 | 76.8 | 3.48 | 39.2 | 2.5 | 3.1 | 2.74 / 4.05 | 4.22/.12/2.27/12.06/1.97 |
| back to line z>=0, hold 7 | 184 | 67.4 | 2.42 | 36.9 | 2.5 | 4.8 | 2.00 / 2.79 | 2.23/0/2.61/4.21/1.87 |
| back to line z>=0, hold 10 | 180 | 69.4 | 2.24 | 35.5 | 3.1 | 5.3 | 1.85 / 2.56 | 2.41/0/2.17/3.97/1.75 |
| half way z>=-0.5 | 186 | 69.9 | 2.71 | 37.7 | 2.6 | 3.9 | 2.21 / 3.12 | 2.66/0/2.56/5.98/1.79 |
| prior high OR z>=0 | 190 | 76.3 | 3.33 | 37.4 | 2.5 | 3.0 | 2.65 / 3.85 | 4.22/.12/2.13/10.40/1.94 |
| prior high AND z>=0 | 184 | 69.0 | 2.65 | 42.1 | 2.5 | 5.0 | 2.09 / 3.16 | 2.22/0/2.86/4.87/2.09 |
| frozen line target | 183 | 63.4 | 2.16 | 35.4 | 3.5 | 5.9 | 1.52 / 2.78 | 1.55/0/1.98/3.84/2.06 |
| prior high OR frozen target | 190 | 76.8 | 3.46 | 38.9 | 2.5 | 3.1 | 2.70 / 4.05 | 4.22/.12/2.22/12.06/1.97 |
Size-tilted (PF size-weighted): reference PF 4.24, ret 45.7, DD 2.5; best alternative on PF 4.21 (OR frozen), best on return 45.3; "AND" 2.68 / 41.6.
Verdict: NOT A CANDIDATE. Every variant has lower PF than the current exit in both the selection years (2021-23) and the check years (2024-25), flat and tilted. "Prior high AND z>=0" returns 2.9 points more at flat size (but 4.1 less with the live tilt) while holding trades about 60% longer, so it earns less per day of capital used; that single better number among 14 rows is not evidence. Keep the live exit. Nothing added to challenger.py; no live change.
Still open for the daily improvement round (from run 121): add TLT, HYG, GLD, UUP to the bars-cache symbols; the cache is also still the 11-25 build (data through 11-24).
Next run: web idea.

## 2026-12-03 (run 125) - same-weekday momentum: sleeve and conditioner of the live setup (web idea: Da & Zhang). Script: lab_weekday.py
Sources: https://www.paris-december.eu/sites/default/files//papers/2024/paper-xiao-zhang.pdf (fetched via summary: 1963-2021, past 11 months skipping one, long-short deciles rebalanced daily, 2.05%/month before costs, no cost analysis). Search hits only, not read: https://www.nber.org/papers/w20815.pdf , https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4806275 . Claims unverified. Per-stock weekday seasonality was not tested before (run 35 only looked at the signal's weekday).
Rules (primary, fixed before running): score of a stock for session d = its mean close-to-close return on d's weekday over sessions i-252+1 .. i-21 (>= 30 observations). Sleeve: buy the 12 highest scores at the previous close, sell at the close of d. Conditioner: the stock's cross-sectional percentile of that score, for the next session or averaged over the next 3. Returns need the prior year, so tests run 2021-07-28 to 2025-12-31; 2026 sealed. About 130 survivor large caps. Data through 2026-11-24.
Gross replication (bp per day, top 12 minus universe; t-stat):
| Variant | all | 2021-23 | 2024-25 | by year 21/22/23/24/25 |
|---|---|---|---|---|
| same weekday (primary) | 6.0 (1.83) | 3.7 (0.86) | 8.8 (1.75) | 2.1/-0.6/8.7/3.4/14.3 |
| control: OTHER weekdays | 4.7 (1.24) | 2.0 (0.44) | 7.9 (1.28) | -0.9/2.5/2.8/11.0/4.9 |
| same weekday, no skip | 5.5 (1.65) | 1.3 (0.30) | 10.5 (2.08) | -3.6/-4.6/9.4/4.2/16.9 |
| same weekday, 6 months | 1.2 (0.37) | -2.1 (-0.48) | 5.3 (1.06) | -7.5/-6.1/4.3/-0.8/11.3 |
Top minus bottom: primary 2.6 bp (t=0.51), control 4.8 bp. So there is no weekday-specific effect here beyond ordinary momentum. 86% of the basket changes each day.
Sleeve portfolio (10% x 12):
| Slippage per side | Trades | Win % | PF | Ret % | DD % | L12 (2025) PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| 0 (gross) | 9617 | 51.6 | 1.11 | 151.3 | 29.5 | 1.21 | 1.08/.94/1.27/1.11/1.21 |
| 0.02% | 9617 | 50.9 | 1.06 | 71.0 | 33.2 | 1.16 | 1.04/.91/1.21/1.07/1.16 |
| 0.05% (lab standard) | 9617 | 49.5 | 1.00 | -4.0 | 41.5 | 1.09 | .97/.86/1.13/1.00/1.09 |
Conditioner of the live setup (flat size, signals with a score):
| Variant | Trades | Win % | PF | Ret % | DD % | PF 21-23 / 24-25 | L12 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| live reference | 175 | 76.6 | 3.60 | 36.8 | 2.5 | 2.85/4.05 | 1.97 | 8.51/.12/2.27/12.06/1.97 |
| next-day pct >= .5 | 118 | 73.7 | 2.77 | 22.3 | 3.8 | 2.17/3.15 | 1.31 | 6.15/0/1.77/12.36/1.31 |
| next-day pct < .5 | 93 | 81.7 | 3.69 | 13.7 | 1.7 | 2.70/4.57 | 2.66 | -/-/1.61/13.74/2.66 |
| 3-day pct >= .5 | 139 | 76.3 | 3.73 | 32.1 | 2.7 | 2.62/4.46 | 2.01 | 7.61/0/2.07/16.96/2.01 |
| 3-day pct >= .67 | 71 | 70.4 | 3.18 | 15.4 | 2.8 | 0.86/7.23 | 3.49 | 1.53/0/.81/19.70/3.49 |
| size 1.25/.75 by 3-day pct | 175 | 76.6 | 3.68 | 44.5 | 2.9 | 2.75/4.29 | 2.04 | 7.98/.07/2.20/13.34/2.04 |
(Rows below 175 trades with "-" years had no losing trade or no trade that year.)
The 3-day size tilt's extra return is mostly more money at work (mean multiplier 1.12); against 500 shuffles of the same multipliers it beats 67% on PF and 90% on return, and it is lower on PF in 2021-23. Per-signal correlation of percentile with trade P&L: 0.04-0.05 (n=282).
Variants: 17 (4 formations, 3 slippage levels of one sleeve, 10 conditioner/tilt rows).
Verdict: NOT A CANDIDATE. The sleeve is flat after the lab's standard costs, the control with other weekdays does about as well, and no conditioner improves both periods. Nothing added to challenger.py; no live change.
Next run: own idea. Bars cache is still the 11-25 build (data through 11-24); a refresh and TLT/HYG/GLD/UUP symbols remain open for the daily round.

## 2026-12-03 (run 126, daily round) - cross-asset risk-off state (credit, bonds, gold, dollar). Script: lab_crossasset.py
Data: cache rebuilt today (through 12-02) plus the new bars_cache/cross.json.gz (GLD HYG IEF LQD SHY TLT UUP, from 2020-07, price only, no dividends). Resolves the action item of run 121. 2026 dropped. Rules fixed before the first run.
Live reference 2021-25: n=189, win 76.7, PF 4.22, ret 45.4, DD 2.5; PF 2021-23 4.81, 2024-25 3.95.
Filter "only when risk on" (ret / PF 21-23 / PF 24-25): HYG/IEF above 50d 17.6 / 1.98 / 3.65; HYG/IEF 20d > -1% 32.2 / 3.56 / 4.01; TLT above 50d 23.1 / 13.73 / 2.21; gold 20d <= SPY 20d 16.5 / 6.69 / 1.72; UUP 20d < +1% 20.6 / 5.80 / 3.91. All lose return; none better in both periods (the complements are often as good or better).
Size tilt 1.25/0.75 (ret / PF): HYG 50d 43.3 / 3.87; HYG 20d 51.0 / 4.03; TLT 46.8 / 4.23; gold 43.3 / 4.13; UUP 45.1 / 4.27. No gain beyond the change in money at work; PF and DD not better.
Bear sleeve (SPY<200d, ETF above own 100d; 5-year sum of % returns at 100% sleeve size): TLT -12.1; GLD +21.9 (2022 -1.6, 2023 +12.0, 2025 +11.5); UUP +10.8 (all from 2022); equal thirds +6.9. Few bear days, and picking the winner of three after the fact is selection.
Variants: 5 filters, 5 tilts, 4 sleeves. Verdict: no candidate; nothing added to challenger.py.

## 2026-12-03 (run 127) - short-term mean reversion on non-equity ETFs as an uncorrelated sleeve (own idea). Script: lab_xmr.py
Sources: none. Not tested before: run 126 used these ETFs only as risk-off filters and a bear-regime trend sleeve.
Rules (primary, fixed before running): GLD, TLT, IEF, LQD, HYG, UUP. Buy at the close when RSI2 < 10 and close > SMA200; exit on close > prior high, max 7 days, 4 ATR stop (champion exit); one open trade per ETF; 0.05% slip per side; 10% x 12, 4/day. SHY left out (moves smaller than costs). Entries May 2021 to Dec 2025; 2026 sealed (a late-Dec trade may exit in early January). Data through 12-02. Bars are split-adjusted PRICE only: no dividends, and monthly distributions of bond ETFs can look like dips.
Sleeve alone:
| Variant | Trades | Win % | PF | Avg % | Ret % | DD % | PF 21-23 / 24-25 | L12 (2025) | PF 2021/22/23/24/25 | PF at zero slip |
|---|---|---|---|---|---|---|---|---|---|---|
| PRIMARY RSI2<10 | 154 | 65.6 | 1.23 | .06 | 0.9 | 0.8 | 1.24 / 1.22 | 2.82 | 1.04/6.68/.81/.80/2.82 | 1.67 |
| RSI2<5 | 68 | 70.6 | 2.33 | .24 | 1.6 | 0.4 | 1.77 / 2.63 | 4.60 | 1.16/10.8/2.14/1.79/4.60 | 3.33 |
| RSI2<5 & IBS<.25 | 52 | 73.1 | 2.23 | .26 | 1.3 | 0.4 | 1.46 / 2.71 | 3.82 | 1.16/-/.75/2.27/3.82 | 3.06 |
| IBS<.25 | 541 | 55.5 | 0.82 | -.07 | -3.6 | 4.7 | 0.63 / 1.06 | 1.14 | .57/.84/.58/.99/1.14 | 1.09 |
| RSI2<10, >1.5 ATR under SMA10 | 89 | 68.5 | 2.26 | .23 | 2.1 | 0.4 | 1.83 / 2.58 | 3.41 | .62/8.2/2.44/2.08/3.41 | 3.20 |
| RSI2<10, no trend filter | 407 | 62.4 | 0.97 | -.01 | -0.6 | 3.7 | 0.79 / 1.54 | 2.39 | 1.47/.73/.70/1.12/2.39 | 1.24 |
| RSI2<10, close>SMA50>SMA200 | 63 | 68.3 | 2.01 | .20 | 1.3 | 0.5 | 2.21 / 1.88 | 1.49 | 39/13.7/.69/2.29/1.49 | 2.76 |
| RSI2<10, exit close>SMA5 | 151 | 64.9 | 1.26 | .09 | 1.3 | 1.2 | 1.15 / 1.38 | 2.97 | 1.19/12.9/.50/.92/2.97 | 1.60 |
Primary by ETF (PF; avg % per trade vs the same exit on every uptrend day): GLD 1.54 (.215 vs .119), TLT 1.11 (.048 vs -.237), IEF 0.53 (-.131 vs -.144), LQD 0.65 (-.124 vs -.116), HYG 1.58 (.069 vs -.087), UUP 2.62 (.168 vs -.048).
Placebo (2000 draws of random uptrend days, same count per ETF): primary average beats 96% overall, 93% in 2021-23, 82% in 2024-25.
Combined with the champion (champion keeps slot priority; size-weighted PF; 2021-25):
| Book | Trades | PF | Ret % | DD % | L12 (2025) | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|
| champion | 189 | 4.22 | 45.4 | 2.5 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| + primary | 338 | 3.56 | 47.4 | 2.4 | 2.07 | 4.79/2.01/2.99/7.39/2.07 |
| + RSI2<5 | 257 | 4.04 | 47.7 | 2.4 | 2.11 | 6.29/.76/3.86/9.40/2.11 |
| + RSI2<5 & IBS | 241 | 4.05 | 47.3 | 2.4 | 2.07 | 6.29/.82/3.79/9.84/2.07 |
Monthly P&L correlation with the champion: -0.05 to 0.05.
Verdict: NOT A PROMOTION CANDIDATE; WATCH. There is a small dip-buying effect (above random days in both periods) and it is uncorrelated with the champion, but it adds only about 2 return points in 5 years, lowers combined PF and the 2021/2023/2024 PF, and depends on costs (primary PF 1.23 at 0.05% slip, 1.67 at zero). The stronger variants (RSI2<5, ATR stretch) were seen after the fact among 8 definitions. Not added to challenger.py; no live change. A larger position for these low-volatility ETFs would be leverage and was not tested.
Variants: 8 signal definitions x 2 cost levels, 3 combined books.
Possible follow-up (needs a data change by the daily round): fetch cross.json.gz with adjustment="all" so dividends are in the price, then re-run only RSI2<5 and the primary, unchanged.
Next run: web idea.

## 2026-12-03 (run 128) - end-of-month reversal: SPY timing, stock sleeve, conditioner (web idea). Script: lab_eom.py
Sources: https://csef.it/wp-content/uploads/JMP_GG_02Nov2024.pdf (Graziani, "Time Series Reversal: An End-of-the-Month Perspective"; fetched via summary, first ~75%: S&P 500 1975-2019, Sharpe 0.40 vs 0.27 for the market, index prices, no net-of-cost backtest, break-even ~16bp). Search hit only, not read: https://orbilu.uni.lu/bitstream/10993/21145/1/Dash4Cash.pdf . Claims unverified. Not tested before (run 2 TOM and run 73 quarter-end were calendar entry filters).
Rules (primary, fixed before running): signal = return from the close of the 4th Friday to the month's last close. SPY: long next month if negative (else cash; also long/short). Stock sleeve (own cross-sectional extension, not in the paper): at the month-end close buy the 12 weakest, sell at the next month-end close; 10% each; 0.05% slip per side; no stop. Placebo: window moved 5/10/15 sessions earlier. Holding months to 2025-12 (2026 sealed); data from 2020-07 (so the sleeve has a few 2020 months), through 12-02. About 130 survivor large caps.
SPY (65 months). Buy and hold: ret 150.9%, DD 24.8, Sharpe 0.98.
| Window | next month after neg / pos | long-or-cash ret / DD / Sharpe | long/short ret / Sharpe |
|---|---|---|---|
| EOM (primary) | +2.44 / +0.95 | 82.1 / 17.6 / 0.97 | 15.5 / 0.24 |
| shift 5 | +2.79 / +0.35 | 72.5 / 9.7 / 1.13 | 40.3 / 0.48 |
| shift 10 | +0.78 / +1.33 | 13.0 / 17.4 / 0.27 | -39.6 / -0.51 |
| shift 15 | +1.34 / +1.05 | 28.9 / 19.1 / 0.53 | -21.7 / -0.21 |
Stock sleeve (PF after costs; excess = gross basket minus universe, % per month):
| Variant | Trades | Win % | PF | Ret % | DD % | L12 (2025) | PF 21-23 / 24-25 | PF 2021/22/23/24/25 | excess all (t) / 21-23 / 24-25 |
|---|---|---|---|---|---|---|---|---|---|
| EOM (primary) | 598 | 55.7 | 1.70 | 291 | 29.4 | 2.08 | 1.41/1.79 | 1.96/1.03/1.60/1.59/2.08 | +.86 (1.6) / +.26 / +1.19 |
| shift 5 | 624 | 49.5 | 1.37 | 124 | 33.8 | 1.34 | 1.18/1.28 | 1.17/1.26/1.11/1.24/1.34 | +.23 / -.17 / +.14 |
| shift 10 | 597 | 54.1 | 1.65 | 247 | 31.5 | 1.35 | 1.63/1.31 | 1.92/1.39/1.70/1.27/1.35 | +.73 / +1.02 / -.45 |
| shift 15 | 587 | 53.5 | 1.42 | 129 | 41.2 | 2.25 | 1.05/2.13 | .98/.93/1.32/2.04/2.25 | +.03 / -.73 / +1.07 |
| plain 21d reversal | 604 | 54.5 | 1.46 | 161 | 40.4 | 1.00 | 1.42/1.15 | 1.48/1.02/2.46/1.29/1.00 | +.22 / +.46 / -.60 |
| plain 5d reversal | 598 | 56.9 | 1.94 | 444 | 26.8 | 2.08 | 1.76/1.90 | 1.87/1.34/2.35/1.74/2.08 | +1.16 (1.9) / +1.04 / +1.18 |
| EOM winners | 618 | 49.8 | 1.34 | 98 | 30.8 | 1.51 | 1.20/1.53 | 1.07/.95/1.71/1.54/1.51 | -.53 / -.70 / -.19 |
Beta: EOM sleeve beta 1.23 to the universe, alpha +0.54%/mo (t=1.0; 2021-23 +0.12, t=0.17). Plain 5d: beta 1.35, alpha +0.66 (t=1.1). 5d reversal held 21 sessions from 21 different start days: median excess +0.60, range -0.44..+1.68; month-end version beats 19/21. Sleeve returns are mostly market and high-beta exposure of survivors, not comparable with the champion's mostly-cash book. DD is from realized exits only.
Combined (2021-25): champion PF 4.22, ret 45.4, DD 2.5, L12 2.02. Sharing 12 slots, the sleeve crowds the champion out (86 champion trades left of about 190): PF 1.74, ret 332, DD 29.2. Monthly exit-dated correlation 0.05 (not marked to market, so understates shared market risk).
Conditioner of the live setup (flat; reference n=189, PF 3.46, ret 38.9): only after negative SPY EOM n=35, PF 4.89, ret 8.9, L12 1.47; after positive PF 3.20. Size 1.25/.75: PF 3.60, ret 33.4 (champion-tilted version 4.29 vs 4.22, ret 36.8 vs 45.4). Stock's own EOM below/above median: PF 3.74 / 3.56, and which is better flips between 2021-23 and 2024-25.
Variants: about 25 rows plus 21 start offsets.
Verdict: NOT A CANDIDATE. The SPY rule does no better than the same window one week earlier and earns less than holding SPY. The stock sleeve has much lower PF and much larger drawdown than the champion, its edge over the universe is not significant (almost none in 2021-23) and the 4th-Friday definition is no better than a plain 5-day reversal. The month-end 5d reversal result was seen after the fact; not a watch item without longer history. Nothing added to challenger.py; no live change. 348 tests pass.
Next run: own idea.

## 2026-12-03 (run 129) - where and how to take the exit: resting limit at the prior high, first-profit exit, scale-out (own idea). Script: lab_limitexit.py
Sources: none (run 128 was web). Not tested before: earlier exit runs used ATR targets, trailing/structural stops, indicator exits and next-open exits, not a resting limit at yesterday's high or selling in two halves.
Rules (E1 primary, fixed before running; no parameter was re-picked after): entries = live-like signal set (all filters first, no cooldown), same size tilt, 4 ATR stop, hold 7, 10% x 12, 4/day, 0.05% slip per side; only the exit changes. E1: from the day after entry a sell limit rests at the previous day's high; gap above fills at the open; stop is checked first; sell at the close on day 7. E6/E7: half leaves on the live signal, the other half stays until close < prior low (E6) or to day 10 (E7), max day 10, same stop. 2026 sealed; data through 12-02.
Size tilt (as live):
| Variant | Trades | Win % | PF | Avg % | Ret % | DD % | PF 21-23 / 24-25 | L12 (2025) | PF 2021/22/23/24/25 | days held |
|---|---|---|---|---|---|---|---|---|---|---|
| E0 live (= champion) | 189 | 76.7 | 4.22 | 1.99 | 45.4 | 2.5 | 4.81/3.95 | 2.02 | 7.63/.20/3.95/12.19/2.02 | 3.1 |
| E1 resting limit at prior high | 203 | 79.8 | 4.58 | 1.35 | 31.3 | 1.9 | 5.79/4.17 | 2.76 | 5.56/.11/10.33/6.58/2.76 | 2.0 |
| E1b fill only 0.1% through | 203 | 79.3 | 4.53 | 1.35 | 31.2 | 1.9 | 5.80/4.11 | 2.76 | 5.57/.11/10.31/6.33/2.76 | 2.1 |
| E2 limit at prior high + 0.25 ATR | 194 | 74.7 | 2.97 | 1.43 | 31.7 | 2.8 | 3.35/2.79 | 1.88 | 5.92/.31/2.93/4.38/1.88 | 2.9 |
| E3 half limit, half live | 189 | 73.5 | 4.75 | 1.68 | 37.2 | 1.9 | 5.64/4.40 | 2.37 | 8.84/.14/5.46/11.06/2.37 | 3.1 |
| E4 first close above entry | 194 | 89.7 | 6.36 | 1.31 | 28.8 | 1.2 | 3.29/12.15 | 6.30 | 4.30/.07/4.01/295/6.30 | 2.2 |
| E5 first close above prior close | 194 | 76.8 | 4.23 | 1.10 | 23.6 | 1.2 | 3.87/4.44 | 3.92 | 4.55/.13/4.48/5.16/3.92 | 1.6 |
| E6 half runs to close < prior low | 186 | 72.0 | 3.83 | 2.12 | 47.7 | 3.3 | 3.41/4.04 | 2.20 | 4.61/0/3.49/15.70/2.20 | 6.9 |
| E7 half runs to day 10 | 174 | 64.9 | 2.80 | 2.01 | 41.2 | 4.1 | 2.09/3.24 | 2.14 | 2.28/0/2.72/6.88/2.14 | 9.7 |
Flat size gives the same ordering (E0 PF 3.46 / ret 38.9; E1 3.96 / 28.3; E3 3.92 / 32.3; E4 4.46 / 26.8; E6 3.44 / 43.8). (days held for E6/E7 = until the second half is sold.)
Paired difference vs the live exit, % per signal, all 302 signals (90% interval, bootstrap over entry days): E1 -0.48 [-0.81,-0.08] (2021-23 -0.30, 2024-25 -0.60); E3 -0.24 [-0.40,-0.04]; E4 -0.41 [-0.71,-0.11]; E5 -0.58 [-0.91,-0.22]; E6 +0.54 [+0.17,+0.86] (2021-23 +0.03, 2024-25 +0.86); E7 +0.69 [+0.26,+1.06] (2021-23 -0.02, 2024-25 +1.13).
Slippage, flat: E0 PF 3.69/3.46/3.25 at 0/0.05/0.10% (ret 41.6/38.9/36.3); E1 4.37/3.96/3.59 (ret 30.9/28.3/25.7).
Reading: selling earlier (limit, first profit, first up close) raises win rate or PF and lowers drawdown but gives up 0.4-0.6% per signal: waiting for the CLOSE above the prior high is where much of the profit comes from. The freed slot-days are worth little because slots rarely bind. Holding half longer adds per-trade gain only in 2024-25 (nothing in 2021-23), with about twice the time in the market, lower PF, higher drawdown and fewer trades; it looks like drift of high-beta names in a strong market, not a better exit.
Caveats: daily bars cannot order the stop and the limit inside a day (stop assumed first); limit fills are assumed when touched; realized-only drawdown; survivor-biased universe.
Verdict: NOT A CANDIDATE. No variant beats the champion on PF, return, last 12 months and years together; keep the live exit and do not add a resting sell limit. Nothing added to challenger.py; no live change.
Variants: 8 alternatives (x flat/tilted) + 2 slippage levels of E0/E1.
Next run: web idea.

## 2026-12-03 (run 130) - slow monthly cross-asset trend / momentum rotation as a second sleeve (web idea). Script: lab_gtaa.py
Sources (rules only; claimed results not trusted): https://alphaarchitect.com/2014/09/are-uber-simple-asset-allocation-systems-robust/ (10-month SMA timing, SPY-TLT paired switching; the author finds weak out-of-sample support for the latter), https://indexswingtrader.blogspot.com/2017/07/breadth-momentum-and-vigilant-asset.html (Keller VAA, 13612W), https://concretumgroup.substack.com/p/global-tactical-asset-allocation (GTAA update, summary only). Dual momentum (Antonacci GEM) is written from its well-known form, not from a fetched page.
Rules (6 variants fixed before running): decide and trade at the close of the last session of each month, 0.05% slip on traded value, rest in cash at 0%. GTAA-5 proxy (PRIMARY): SPY, IWM, IEF, GLD, HYG, 20% each if above its 10-month average. GTAA-7 adds TLT, UUP. Dual momentum: better 12m of SPY/IWM if it beats SHY, else IEF. VAA-G4 proxy: best 13612W of SPY/QQQ/IWM/HYG if all four are positive, else best of SHY/IEF/LQD. Top3: three best 6m returns of SPY/QQQ/IWM/GLD/TLT/UUP, equal thirds, only if positive. Paired: better 3m of SPY/TLT. Window 2021-07-30 to 2025-12-31 (12 months of warm-up); 2026 sealed. PRICE bars only (no dividends or coupons, which understates the bond ETFs); no foreign stocks, REITs or commodities except gold.
Sleeves alone (daily marked; mPF = monthly profit factor, not comparable with the champion's per-trade PF):
| Variant | Ret % | CAGR % | Max DD % | Sharpe | mPF | Ret 21-23 / 24-25 | Ret % by year 2021(5m)/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| GTAA-5 proxy (primary) | 15.7 | 3.4 | 12.7 | 0.54 | 1.53 | -9.3 / 27.6 | -1.0/-7.1/-1.5/10.5/15.5 |
| GTAA-7 | 5.9 | 1.3 | 10.6 | 0.30 | 1.25 | -7.8 / 14.9 | -0.7/-4.5/-2.8/5.1/9.4 |
| dual momentum | 21.8 | 4.6 | 32.5 | 0.36 | 1.30 | -9.3 / 34.4 | 2.6/-25.7/18.9/15.5/16.3 |
| VAA-G4 proxy | -8.7 | -2.0 | 29.2 | -0.10 | 0.89 | -17.4 / 10.6 | -3.5/-18.8/5.4/-0.4/11.1 |
| top3 6m | 57.3 | 10.8 | 11.7 | 1.01 | 2.21 | 11.5 / 41.0 | 6.1/-10.7/17.6/17.9/19.6 |
| paired SPY/TLT | 1.0 | 0.2 | 33.7 | 0.10 | 1.06 | -7.3 / 8.9 | -0.1/-23.9/22.0/4.2/4.5 |
| static EW GTAA-5 (no timing) | 27.3 | 5.6 | 20.5 | 0.58 | 1.50 | -3.3 / 31.7 | 1.2/-14.6/11.8/11.4/18.3 |
| static EW of the top3 six | 31.9 | - | 20.2 | 0.63 | - | 0.4 / 31.4 | |
| SPY buy and hold | 55.4 | 10.5 | 25.4 | 0.66 | 1.63 | 8.4 / 43.4 | 8.3/-19.5/24.3/23.3/16.3 |
| GLD buy and hold | 133.3 | 21.2 | 21.0 | 1.30 | 3.01 | 12.5 / 107.4 | 0.6/-0.8/12.7/26.7/63.7 |
Primary checks: loses to its own static mix on return (smaller drawdown only); negative in 2021-23 for SMA 6/8/10/12 months; without GLD it makes 0.5% in 4.4 years. FAILED.
Top3 checks (picked after seeing the table, so discount): 6m lookback return/Sharpe 57.3/1.01; 1m 22.7/0.46, 3m 34.9/0.65, 9m 55.7/0.92, 12m 52.8/0.82, 13612W 34.5/0.65; N=1/2/4: 124.2/51.8/49.9. Rebalance day +4/+8/+12/+16 sessions: 45-57%, Sharpe 0.83-0.98. Dropping any one ETF other than GLD: 49-75%. Without GLD: 33.7 (static of the same five 16.4). Placebo (2000 random picks with the same number of holdings): return beats 97% (21-23 86%, 24-25 95%); without GLD 98% (97% / 86%).
With the champion (champion marked to market daily; sleeve funded only from cash the champion leaves free; champion invested 4.8% on average, 80% max):
| Book | Ret % | CAGR % | Max DD % | Sharpe | mPF | Ret 21-23 / 24-25 | L12 (2025) % | Ret % by year 2021(5m)/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| champion (189 trades) | 41.5 | 8.2 | 3.1 | 1.85 | 8.55 | 12.6 / 25.6 | 6.1 | 5.8/-0.2/6.7/18.5/6.1 |
| + 30% primary | 48.0 | 9.3 | 3.4 | 1.75 | 6.06 | 9.4 / 35.3 | 10.8 | 5.5/-2.4/6.3/22.1/10.8 |
| + 30% top3 | 62.7 | 11.7 | 4.5 | 1.83 | 5.34 | 16.6 / 39.6 | 12.0 | 7.7/-3.5/12.1/24.6/12.0 |
| + 60% top3 | 85.1 | 15.0 | 7.4 | 1.64 | 3.81 | 20.3 / 53.8 | 18.0 | 9.6/-6.7/17.6/30.3/18.0 |
| + 30% static GTAA-5 | 52.8 | 10.1 | 6.3 | 1.69 | 3.84 | 11.8 / 36.7 | 11.6 | 6.2/-4.6/10.4/22.4/11.6 |
Monthly correlation of the sleeves with the champion 0.11-0.23. (Champion figures differ from the trade-based table in challengers.md: window starts 2021-07-30 and open trades are marked daily.)
Verdict: NOT A PROMOTION CANDIDATE; WATCH (top3 6m only). It adds return in 2021, 2023, 2024 and 2025 with idle cash and its momentum ranking beats random picking, but it raises drawdown, leaves Sharpe flat at 30% (lower at 60%), lowers monthly PF and loses more in 2022. The extra return is mostly extra money at work in a period that favoured stocks and especially gold. Limits: only 4.4 years, one rate shock, no dividends, the best of 6 variants. Not added to challenger.py (its trade simulator cannot hold a weighted monthly sleeve); no live change.
Variants: 6 pre-registered rules; about 25 follow-up/robustness rows (lookbacks, N, drop-one, offsets, slippage); 2 placebo sets.
Possible follow-up (needs data changes by the daily round): cross.json.gz with adjustment="all" and history back to 2016 or earlier, then re-run top3 6m unchanged.
Next run: own idea.

## 2026-12-03 (run 131) - a second, smaller-size tier of near-miss signals for the idle cash (own idea). Script: lab_tier2.py
Sources: none (run 130 was web). Not tested before: filter neighbours and leave-one-out (run 99) replaced the live setting at full size; no run kept the live signals and added the near-misses underneath them.
Rules (primary fixed before running): tier 1 = live setup (10% x size tilt). Tier 2 = A/E/F signal with stock uptrend and SPY>200d that misses exactly ONE of zreg<-1.5 / vol60>=1.75% / breadth>=10%, by a little (zreg < -1.0, or vol60 >= 1.25%, or breadth >= 5%); size 5% or 3% flat, ranked behind all tier-1 signals of the day, shares the 12 slots / 4 per day / sector cap 2. Same exit, 4 ATR stop, hold 7, 0.05% slip. Control: champion alone with every position multiplied to the same average invested share. 2021-01 to 2025-12, data through 12-02, 2026 sealed (so "L12" = 2025). Return/DD/Sharpe marked to market daily; PF size-weighted. n = trades (tier1+tier2).
| Variant | n | Win % | PF | Return % | Max DD % | Sharpe | avg / max invested % | PF 21-23 / 24-25 | L12 | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|---|
| champion | 189 | 76.7 | 4.22 | 44.1 | 3.1 | 1.79 | 4.4/75 | 4.81/3.95 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| + near-miss @3% (PRIMARY size a) | 169+209 | 70.9 | 3.31 | 42.5 | 2.7 | 1.70 | 5.7/81 | 2.83/3.67 | 2.28 | 5.54/.14/2.20/6.36/2.28 |
| + near-miss @5% (PRIMARY size b) | 169+209 | 70.9 | 2.83 | 43.4 | 3.2 | 1.61 | 6.8/85 | 2.47/3.11 | 1.96 | 4.90/.14/1.96/5.20/1.96 |
| control: champion x1.54 (same exposure as @5%) | 189 | 76.7 | 4.22 | 75.2 | 4.8 | 1.79 | 6.8/116 | 4.81/3.95 | 2.02 | same as champion |
| + miss one by any amount @3% | 165+345 | 69.0 | 2.84 | 42.3 | 3.0 | 1.65 | 6.7/87 | 2.35/3.26 | 2.21 | 3.38/.19/2.13/4.81/2.21 |
| + near zreg only @3% | 179+38 | 74.2 | 3.68 | 41.3 | 3.0 | 1.69 | 4.4/75 | 3.77/3.62 | 1.95 | 6.25/.52/2.88/9.62/1.95 |
| + near vol only @3% | 182+146 | 71.0 | 3.02 | 36.2 | 3.1 | 1.61 | 5.5/81 | 3.25/2.89 | 1.91 | 5.98/.05/2.86/5.36/1.91 |
| + near breadth only @3% | 180+33 | 77.5 | 4.85 | 47.1 | 2.5 | 1.92 | 4.5/75 | 4.74/4.92 | 2.60 | 8.19/.20/3.62/12.52/2.60 |
Tier 2 alone at 5%: PF 1.34 (near-miss), 1.23 (any amount), 1.30 zreg, 1.34 vol, 1.51 breadth (36 trades; 21-23 4.27, 24-25 1.02); 2022 PF about 0-0.2.
Reading: near-misses are much weaker than live signals. Adding them leaves return flat, because they take slots, symbol and sector room from better trades, and lowers PF and Sharpe.
The breadth-only row passes the promotion test on paper, so it was taken apart: (a) it pushed out 9 champion trades (sum of weighted trade P&L -15.8 points, of it -18.3 in 2025 and +2.5 in 2023) and let in none; (b) added WITHOUT displacing anything it gives PF 3.97 (champion 4.22), DD 3.9 (3.1), return 45.0 (44.1), 2025 PF 1.82 (2.02); (c) the PF "gain" grows as its size shrinks (1%: 5.13, 3%: 4.85, 10%: 4.14), so it comes from blocking, not from the new trades. Floors 0/3/7% give the same picture. A placebo of 41 other one-miss signals (500 draws) does not reproduce it (median PF 3.93), but that only shows these particular 33 positions blocked those particular 9 losers.
Verdict: NOT A PROMOTION CANDIDATE, any variant. Idle cash is not a reason to loosen the filters. Not added to challenger.py; no live change. (Sizing the champion up earns more per added exposure than any tier-2, but that is leverage with the same Sharpe, the max invested share passes 100% from about x1.35, and survivor-biased history understates its risk; no recommendation to change size.)
Variants: 5 tier-2 definitions x 2 sizes + 7 follow-up rows, 1 placebo set.
Next run: web idea.

## 2026-12-03 (run 132) - earnings announcement premium with report dates guessed from price/volume (web idea: Frazzini & Lamont). Script: lab_annprem.py (`followup()` = post-hoc checks)
Sources: https://www.nber.org/system/files/working_papers/w13090/w13090.pdf (fetched; US stocks to 2004: buy names expected to announce this month, stronger where volume concentrates in announcement months). Claimed premium not trusted. Different from runs 15/29/74, which used spike proxies as a conditioner or as post-event drift.
Rules (6 variants fixed before running; 126 stocks; entries 2021-2025; 2026 sealed; 0.05% slip): "announcement-like day" = volume >= 1.8x prior 20d average AND |daily move| >= 1.5x prior 60d stdev, 40-day cooldown (3.6 per stock-year). Monthly sleeve: hold equal-weight every stock that had such a day in the same calendar month a year earlier (PRIMARY); or only the third with the most volume concentrated in such months. Window trades: buy at the close 5 sessions before the day + 252 (hold 10, or 4 = exit before the date; or with close>SMA200) or day + 63 (last quarter's day, hold 10); 4 ATR stop, 10% x 12, 4/day.
Date proxy is weak: a predicted +/-5 day window holds a new spike 27.9% (lag 252) / 25.6% (lag 63) vs 15.7% for any window. This tests a noisy guess, not real earnings dates.
| Variant | Trades | Win % | PF | Ret % | Max DD % | 2025 | PF (monthly sleeves: monthly PF) 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| CHAMPION (to 2025) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | PF 2.02 | 7.63/.20/3.95/12.19/2.02 |
| monthly: expected announcers (PRIMARY) | 1876 | 50.7 | mPF 1.55 | 50.4 | 30.7 | +15.1% | 2.07/.60/2.67/2.99/2.39 |
| monthly: high volume concentration | 626 | 49.7 | mPF 1.20 | 13.2 | 40.7 | +3.8% | .88/.47/2.48/2.22/1.34 |
| monthly control: NOT expected | 5668 | 54.3 | mPF 1.88 | 86.6 | 22.3 | +20.5% | 5.95/.69/2.64/2.05/4.35 |
| window: day+252, hold 10 | 1003 | 49.0 | 0.96 | -13.4 | 46.4 | PF 1.22 | .87/.65/1.09/1.16/1.22 |
| window: day+252, exit before date | 1465 | 50.0 | 0.96 | -12.5 | 36.2 | PF 1.31 | 1.68/.68/.98/.92/1.31 |
| window: day+252, hold 10, >SMA200 | 702 | 49.7 | 0.92 | -15.4 | 37.8 | PF 1.52 | .56/.57/.68/1.12/1.52 |
| window: day+63, hold 10 | 1073 | 53.5 | 1.46 | 190.8 | 21.8 | PF 1.67 | 1.64/1.27/1.84/1.17/1.67 |
| champion + day+63 window | 1186 | 55.9 | 1.53 | 256.4 | 23.2 | PF 1.78 | 1.81/1.24/1.87/1.28/1.78 |
Findings:
- The paper's own method fails here. Expected announcers trailed non-announcers by 0.33%/month (t -1.07; 2021-23 -0.74, 2024-25 +0.27); high concentration was worse (-0.77, t -1.70). All three day+252 window forms lose money and are below wrong-date placebos.
- One variant of six worked: day+63 (53 sessions after to 5 after the expected quarterly date). Post-hoc checks: same stock and year with random entry days, avg 0.88% per trade vs 0.43% (beats 99.8% of 2000 draws; 2021-23 97.8%, 2024-25 98.1%; but 2024 alone 38%). Entry-offset profile (k = 23..108 sessions after the day) peaks at k=58 (0.88%), k=53 0.71%, most others 0.25-0.58%. Lead 3/8 and hold 5/15 all PF 1.28-1.43; lead 1 hold 3 (tight around the date) is flat, PF 1.03, which argues against a pure announcement-day effect. Dropping the 5 best names: PF 1.34, 2024 0.98. Monthly correlation with the champion 0.00.
- Daily marked: day+63 sleeve ret 177%, max DD 24.5%, Sharpe 1.23 at 82% average exposure, vs the universe held at the same exposure 81%, DD 19.9%, Sharpe 0.90. Most of the 190% is market exposure on a survivor universe.
Multiple comparisons: 6 variants plus post-hoc checks; the winner is the secondary variant, the primary (and the source's method) failed, so discount it heavily.
Verdict: NOT a promotion candidate (PF 1.46 vs 4.22, combined PF and 2025 PF below the champion, drawdown about 9x). Not added to challenger.py. WATCH: day+63 window.
Pre-registered one-time 2026 check for a later run, rules frozen as above (lag 63, lead 5, hold 10, 4 ATR): pass only if 2026 avg per trade beats >=90% of same-stock same-year random-entry draws AND PF > 1.3. If it fails, close the idea. If it passes, the next step is real earnings dates, not a live change. Live files untouched.
Next run: own idea (B), or that one-time 2026 check.

## 2026-12-04 (run 133) - one-time 2026 check of run 132's "day+63" announcement window (follow-up). Script: lab_annprem26.py
Sources: none new (idea from run 132, Frazzini & Lamont). Rules frozen as pre-registered: buy at the close 5 sessions before announcement-like day + 63, hold 10, 4 ATR stop, 10% x 12, 4/day, 0.05% slip. Pass only if the 2026 average per trade beats >= 90% of same-stock same-year random-entry draws (2000) AND PF > 1.3. Fixed in code before 2026 was printed: placebo on all signals (as in run 132), PF = portfolio PF; trades cut short by the end of data are dropped.
Reproduction of 2021-25 first: n=1073, PF 1.46, ret 190.8, DD 21.8 (identical to run 132). 126 stocks, data through 2026-12-02.
| 2026 (entries 01-02..11-17) | Trades | Win % | PF | Avg % | Ret % | DD % |
|---|---|---|---|---|---|---|
| portfolio | 221 | 48.9 | 1.02 | 0.05 | 0.3 | 8.5 |
| all signals | 381 | 53.3 | 1.29 | 0.81 | - | - |
Placebo: random-entry median 0.46% per trade (5-95%: -0.28 to 1.16); the real 0.81% beats 79.8% (needed 90%).
Last 12 months (entries from 2025-12-01): n=243, PF 1.04, ret 2.2, DD 8.5.
PF per year, portfolio: 2021 1.64 / 2022 1.27 / 2023 1.84 / 2024 1.17 / 2025 1.67 (run 132) / 2026 1.02.
Verdict: FAIL on both conditions (the all-signal PF 1.29 is also under 1.3). Idea CLOSED: do not re-tune it and do not buy earnings dates for it on this evidence. Not added to challenger.py; no live change. The champion was not printed for 2026. 2026 is now used up for this rule family.
Variants: 1 (pre-registered).
Next run: web idea.

## 2026-12-04 (run 134) - classic market-timing signals as conditioners of the live setup: IBD distribution days, follow-through day, Zweig breadth thrust (web idea). Script: lab_distdays.py
Sources (rules only; no claimed result trusted): https://www.luxalgo.com/library/concept/distribution-days/ , https://www.luxalgo.com/library/concept/follow-through-day/ (both fetched). Breadth-thrust levels are Zweig's well-known 0.40 / 0.615 within 10 days (search hits only, not fetched). Not tested before: run 57 used only the signal day's SPY volume.
Rules (fixed before running): distribution day = SPY close down >=0.2% on higher volume than the day before, counted 25 sessions, dropped once SPY closes 5% above that close. PRIMARY: skip live signals when the count at the signal close is >=5. Follow-through (FTD): correction starts at close 7% under the 63d high close; ends on rally day 4+ with +1.25% on higher volume; a close under the rally low restarts it. Thrust: 10d EMA of the advancing share of the cached stocks (not NYSE) from <0.40 to >0.615 within 10 days; flag the next 63 sessions. Live signal set, 10% x 12, 4/day, 2021-2025, 2026 sealed, data through 12-02.
Caveats: SPY volume is the feed's partial volume, not consolidated (a second run used the universe's summed dollar volume); cached history effectively starts 2020-07-27; 189 trades; 2022 has 3.
| Variant (size tilt) | Trades | Win % | PF | Ret % | DD % | PF 21-23 / 24-25 | L12 (2025) | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| champion | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 4.81/3.95 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| skip count>=5 (PRIMARY) | 78 | 89.7 | 6.24 | 17.9 | 2.5 | 165/3.04 | 1.48 | 66/-/534/9.73/1.48 |
| half size when count>=5 | 189 | 76.7 | 4.63 | 30.8 | 2.4 | 7.45/3.69 | 1.87 | 9.85/.20/7.08/11.51/1.87 |
| skip count>=3 | 16 | 87.5 | 7.24 | 1.5 | 0.2 | 102/1.71 | none | -/-/99/1.19/- |
| skip count>=4 | 45 | 88.9 | 2.14 | 3.3 | 2.5 | 266/0.91 | 0.14 | -/-/188/7.22/.14 |
| skip count>=6 | 114 | 83.3 | 5.76 | 31.3 | 2.5 | 9.69/4.74 | 1.73 | 4.71/.20/167/11.9/1.73 |
| skip count>=5, universe $ volume | 106 | 80.2 | 3.94 | 19.7 | 2.4 | 5.02/3.48 | 2.00 | 1.45/.20/11.6/7.5/2.00 |
| skip FTD correction | 189 | 76.7 | 4.22 | 45.4 | 2.5 | same | 2.02 | same |
| skip 63d after a thrust | 148 | 77.7 | 4.19 | 35.2 | 2.5 | 7.76/3.15 | 2.02 | 7.63/.20/10.87/12.05/2.02 |
| POST-HOC skip count>=7 | 146 | 81.5 | 5.34 | 37.3 | 2.4 | 6.51/4.89 | 2.07 | 4.71/.20/12.05/13.1/2.07 |
| POST-HOC skip count>=8 | 172 | 79.7 | 5.14 | 46.0 | 2.4 | 6.21/4.73 | 2.52 | 6.52/.20/7.37/12.19/2.52 |
| POST-HOC skip count>=9 | 184 | 76.6 | 4.51 | 46.0 | 2.4 | 4.64/4.44 | 2.33 | 7.63/.20/3.69/12.19/2.33 |
Findings:
- PRIMARY fails: higher PF (flat size 6.52 vs 3.46, above 99% of random day-thinnings) but return falls to under half, 2025 is worse, and 4+ vs 5+ swings PF 2.14 / 6.24, so the threshold is not stable. As a SPY timer the count is useless 2020-07..2025: SPY's 10d and 21d forward returns were HIGHER after count>=5 (0.71 / 1.53%) than on average (0.59 / 1.22%), and sitting out lost most of the return (14.5% vs 110.8%).
- Inside the live signals the weak spot is a very high count: flat size, count 8 n=23 PF 0.21, avg -2.63%; count 9 n=9 PF 0.86. Almost all of it is two episodes, Sep 2023 and Feb-Mar 2025.
- FTD is redundant: not one of the 302 live-like signals falls in a "correction" state (the stock trend and z filters already exclude them).
- Thrust: no effect (flagged PF 4.34 vs 4.19 rest; all trades 2023-24).
Multiple comparisons: about 30 variants including definition neighbours (drop .1/.4, window 20/30, no 5% expiry). skip>=8 was picked AFTER seeing the per-count table.
Verdict: NOT A PROMOTION CANDIDATE. skip>=8 also misses the bar (2021 is worse, 2024 only ties) and rests on two episodes. WATCH only. Nothing added to challenger.py; no live change.
Pre-registered one-time 2026 check for a later run, rule frozen (drop 0.2, window 25, expiry 5%, skip count>=8, flat size): pass only if 2026 has >=15 skipped signals, their avg trade is below zero, and the kept list's PF beats the champion's. Fewer than 15 skipped = inconclusive, close it.
Next run: own idea (B), or that one-time 2026 check.

## 2026-12-04 (run 135, daily round) - one-time 2026 check of run 134's "skip distribution-day count >= 8". Script: lab_distdays26.py
Rule and pass test frozen as pre-registered in run 134 (flat size; >= 15 skipped signals, their average < 0, kept PF above champion). Data through 2026-12-02. Reproduction 2021-25: champion PF 3.46 / ret 38.9; skip>=8 PF 4.23 / ret 40.4.
| 2026 (flat size) | Trades | Win % | PF | Ret % | DD % |
|---|---|---|---|---|---|
| champion | 65 | 75.4 | 3.67 | 14.4 | 0.7 |
| skip count>=8 | 48 | 79.2 | 4.48 | 12.4 | 0.9 |
Skipped signals: 28, average +0.97% per trade (needed below zero).
Verdict: FAIL. The skipped trades made money in 2026 and skipping them lowers return. Idea CLOSED; do not re-tune. Not added to challenger.py; no live change. Variants: 1 (pre-registered).
Next run: web or own idea.

## 2026-12-04 (run 136) - per-stock dynamic volume-return relation: do heavy-volume moves in this stock reverse or continue? (web idea: Llorente, Michaely, Saar & Wang, RFS 2002). Script: lab_lmsw.py
Sources: https://archive.nyu.edu/jspui/bitstream/2451/26698/1/FIN-00-032.pdf (fetched), https://www.nber.org/papers/w8312 (fetched, abstract). The paper explains return autocorrelation (NYSE/AMEX, 1993-98), it is not a trading backtest. Not tested here before.
Rules (primary fixed before the first run): per stock, OLS R[t+1] = c0 + c1*R[t] + c2*R[t]*V[t] on the last 250 days up to the signal; V = ln(volume) minus its prior 200-day mean (log volume instead of turnover: no share counts). PRIMARY: keep live signals only if c2 < 0. Sleeve: close down >= 1.5 x 60d stdev on V>0, SPY>200d, c2<0, hold 5, 4 ATR stop. 10% x 12, 4/day, entries 2021-2025, 2026 sealed, 0.05% slip, data through 12-02.
Coverage limit: the cache starts 2020-07, so 250+200 days leaves no c2 before 2022 (49 of 302 live-like signals lack it); the short warm-up rows were added after the first run to cover 2021.
Premise check (all stocks, heavy-volume falls, forward return minus same-day all-stock mean): 5d excess c2<0 vs >=0: 2020-23 -0.21% vs +0.08%; 2024-25 +0.05% vs +0.07%. The expected bounce edge for c2<0 is not there. c2 itself barely persists: correlation with the next non-overlapping year 0.08 (market-excess returns 0.10).
| Variant | Trades | Win % | PF | Ret % | DD % | PF 21-23 / 24-25 | L12 (2025) | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| champion (all signals) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 4.81/3.95 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| champion, signals with c2 only | 154 | 76.6 | 3.95 | 35.1 | 2.5 | 3.95/3.95 | 2.02 | -/-/3.95/12.19/2.02 |
| keep c2<0 (PRIMARY) | 95 | 75.8 | 3.16 | 17.0 | 3.0 | 4.34/2.89 | 1.45 | -/-/4.34/8.01/1.45 |
| complement c2>=0 | 78 | 75.6 | 3.97 | 16.9 | 2.0 | 1.72/6.52 | 2.99 | -/-/1.72/36.2/2.99 |
| size 1.25x c2<0 else 0.75x | 154 | 76.6 | 3.62 | 34.4 | 3.4 | 3.93/3.54 | 1.84 | -/-/3.93/10.4/1.84 |
| rank by most negative c2 | 158 | 77.8 | 4.20 | 38.3 | 2.5 | 4.47/4.13 | 2.02 | -/-/4.47/13.6/2.02 |
| c2 below that day's median | 86 | 74.4 | 2.90 | 14.0 | 3.0 | 5.72/2.44 | 1.43 | -/-/5.72/6.04/1.43 |
| predicted next day > 0 | 64 | 73.4 | 2.41 | 7.7 | 2.7 | 1.45/2.91 | 1.52 | -/-/1.45/32.6/1.52 |
| market-excess c2<0 | 86 | 76.7 | 2.91 | 14.1 | 3.0 | 4.68/2.54 | 1.07 | -/-/4.68/7.76/1.07 |
| window 125 (vol mean 200), c2<0 | 94 | 77.7 | 4.24 | 21.8 | 2.4 | 4.67/4.02 | 1.07 | -/-/2.83/14.3/1.07 |
| window 375, c2<0 | 91 | 76.9 | 4.15 | 17.1 | 1.3 | 3.70/4.37 | 2.43 | -/-/3.7/7.5/2.43 |
| short warm-up 125/60, c2<0 | 110 | 80.0 | 4.90 | 26.6 | 2.4 | 6.24/4.19 | 1.08 | 24.9/-/3.22/14.6/1.08 |
| short warm-up 250/60, c2<0 | 97 | 73.2 | 3.20 | 19.1 | 2.7 | 4.36/2.87 | 1.34 | -/.43/3.18/8.65/1.34 |
| sleeve c2<0 | 1009 | 51.0 | 1.16 | 26.8 | 14.5 | 1.39/1.07 | 1.03 | -/0.0/1.46/1.11/1.03 |
| sleeve control c2>=0 | 914 | 51.1 | 1.09 | 13.1 | 15.5 | 1.14/1.08 | 0.95 | -/0.0/1.17/1.22/.95 |
| sleeve control, no c2 filter | 1288 | 50.2 | 1.07 | 12.1 | 21.9 | 1.26/.99 | 0.88 | -/0.0/1.33/1.09/.88 |
| champion + sleeve c2<0 | 1093 | 53.2 | 1.25 | 46.1 | 14.8 | 1.55/1.13 | 1.05 | 7.63/.02/1.47/1.21/1.05 |
Multiple comparisons: about 17 variants. The two rows with higher PF than their reference (125/60: 4.90, ranking tweak) keep or return less money and 125/60 flips to the opposite result at 250/60: noise.
Verdict: NOT A PROMOTION CANDIDATE. PRIMARY fails (lower PF, half the return, worse 2025). The sleeve is weak and drags the combined PF from 4.22 to 1.25. Idea CLOSED. Not added to challenger.py; no live change.
Next run: own idea (B).

## 2026-12-04 (run 137) - add a second unit when a held stock fires the live setup again (own idea). Script: lab_addon.py
Sources: none (run 136 was web). Not tested before: run 22 scale-in added on the next lower close with half-size legs on an older setup; run 23 was about re-entry after a closed trade. Live and lab.portfolio skip every signal for a held symbol.
Rules (primary fixed in the script before the first run): one add-on at most, on any later live signal while the first unit is open; same size and tilt as a normal entry, own 4 ATR stop, 7-day hold, prior-high exit; the add-on uses one of 12 slots and counts toward the 2-per-sector cap. Live signal set, 10% x 12, 4/day, entries 2021-2025, 2026 sealed, data through 12-02. Pass needs PF, return, last 12 months, all but one non-2022 year, AND more return than the champion sized up to the same capital.
| Variant (tilted, as live) | Trades | Win % | PF | Ret % | DD % | Add-ons | PF 21-23 / 24-25 | L12 (2025) | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|
| champion | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 0 | 4.81/3.95 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| PRIMARY one add-on | 210 | 78.1 | 3.79 | 46.4 | 3.2 | 28 | 3.67/3.86 | 1.96 | 7.80/.52/2.59/12.71/1.96 |
| add only if close below first entry | 208 | 78.4 | 3.88 | 46.8 | 3.2 | 26 | 3.93/3.85 | 1.94 | 7.80/.52/2.85/12.71/1.94 |
| add only if close at/above first entry | 191 | 76.4 | 4.11 | 45.0 | 2.5 | 2 | 4.40/3.96 | 2.03 | 7.63/.20/3.43/12.19/2.03 |
| add only 2+ days after the last unit | 193 | 77.2 | 4.27 | 46.3 | 2.4 | 5 | 4.95/3.97 | 2.03 | 8.06/.20/3.95/12.26/2.03 |
| add-on at half size | 210 | 78.1 | 4.09 | 45.9 | 2.6 | 28 | 4.10/4.09 | 2.11 | 7.56/.36/3.10/12.38/2.11 |
| add-on ignores sector cap | 235 | 77.9 | 3.73 | 51.2 | 3.6 | 47 | 3.86/3.65 | 1.80 | 7.89/.52/2.71/11.94/1.80 |
| champion sized x1.107 (same capital as PRIMARY) | 189 | 76.7 | 4.22 | 51.2 | 2.7 | 0 | 4.81/3.95 | 2.02 | same as champion |
Flat size: champion PF 3.46 / ret 38.9 / DD 2.5; PRIMARY 3.34 / 41.7 / 3.6; champion x1.111 3.46 / 44.0 / 2.8. The add-on units alone: n=28, win 82%, PF 2.17 flat, 1.23 tilted, 2023 PF 0.58, 2025 0.61 tilted (1.35 flat). "Up to 3 units" equals PRIMARY (the sector cap blocks a third).
All signals, no portfolio (flat): first signals n=219 avg +1.60% PF 3.07; repeat signals while the first is open n=83 avg +1.32% PF 2.86 (difference -0.28%, 90% day-block interval -1.19..+0.48; 48 entry dates).
Daily mark-to-market, 90% gross cap: tilted champion ret 44.0 / DD 3.1 / largest single name 15% of equity; one add-on 45.0 / 3.8 / 30%; champion sized x1.2 54.8 / 3.7 / 15->18%. Flat: 37.8 / 2.9; add-on 40.5 / 4.3; x1.2 46.7 / 3.5.
Reading: a repeat signal is about as good as a first one (no sign it is a falling knife, and no sign it is better), so doubling up only concentrates the same edge in one name. It adds less return than raising every position by about 11% and costs more drawdown.
Caveats: 28 add-ons is a tiny sample; survivor-biased universe (flatters averaging down); each unit is simulated as its own bracket, which the live bot cannot do without code changes.
Verdict: NOT A CANDIDATE. Keep one position per symbol. Nothing added to challenger.py; no live change.
Variants: 7 add-on rules (x tilted/flat) + the same-capital control.
Next run: web idea.

## 2026-12-04 (run 138) - ETF-residual "s-score" statistical arbitrage (web idea: Avellaneda & Lee). Script: lab_sscore.py
Source: https://math.nyu.edu/~avellane/AvellanedaLeeStatArb071008.pdf (fetched). The paper reports average Sharpe about 1.1 for the ETF version (1997-2007) after 5 bps per trade, lower in the later years. Not tested here before (run 27 was stock-vs-stock pairs; runs 30/39/47 used SPY residuals as conditioners).
Rules (primary fixed before the first run): 60-day OLS of each stock's daily returns on its sector ETF; cumulative residual X; AR(1) X' = a + bX; keep b < 0.9672; s = -(m - day's mean m)/sigma_eq, m = a/(1-b). Long stock / short beta x ETF at s < -1.25, close at s > -0.50; short stock / long ETF at s > +1.25, close at s < +0.75; trade at the close, 0.05% slip per side per leg, 30-day safety cap (ours). 126 mapped stocks, 10% x 12, 4/day, entries 2021-2025, 2026 sealed, data through 12-02. Borrow fees and dividends ignored; hedged positions would need more gross exposure than the live cap.
| Variant (PF in % of the stock leg) | Trades | Win % | PF | Ret % | DD % | PF 21-23 / 24-25 | L12 (2025) | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| PRIMARY long+short, hedged | 1362 | 58.7 | 0.96 | -9.9 | 20.6 | .97/.95 | 0.94 | .97/.94/1.0/.95/.94 |
| long side hedged | 1139 | 58.5 | 1.01 | 0.2 | 15.3 | 1.01/1.01 | 1.00 | .95/.88/1.25/1.02/1.0 |
| short side hedged | 1456 | 57.5 | 0.99 | -3.2 | 31.1 | .83/1.30 | 1.46 | .92/.79/.78/1.14/1.46 |
| long+short hedged, zero slippage | 1362 | 61.5 | 1.09 | 17.7 | 14.2 | 1.10/1.06 | 1.05 | 1.10/1.08/1.13/1.07/1.05 |
| long+short hedged, entry 2.0 | 1007 | 57.2 | 1.05 | 7.8 | 15.0 | .94/1.23 | 1.09 | 1.09/.82/.93/1.37/1.09 |
| long hedged, entry 2.0 | 671 | 59.5 | 1.13 | 15.2 | 13.0 | 1.05/1.25 | 1.13 | 1.16/.93/1.1/1.36/1.13 |
| long+short hedged, cap 10 days | 2010 | 52.6 | 0.87 | -35.3 | 43.4 | .82/.96 | 1.11 | .85/.64/1.02/.81/1.11 |
| long+short hedged, volume time | 1420 | 57.9 | 0.97 | -9.2 | 21.2 | .89/1.07 | 0.84 | .69/1.07/.95/1.39/.84 |
| long+short hedged, window 120 | 915 | 57.0 | 0.85 | -29.8 | 42.6 | .84/.87 | 1.30 | .6/.91/1.11/.56/1.30 |
| long stock only, no hedge | 1139 | 60.0 | 1.39 | 148.2 | 32.0 | 1.28/1.59 | 1.50 | 1.53/.88/1.88/1.69/1.50 |
| long stock only, no hedge, >SMA200 | 867 | 60.9 | 1.27 | 62.1 | 18.8 | 1.08/1.53 | 1.32 | 1.11/.88/1.26/1.73/1.32 |
| champion (tilted) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 4.81/3.95 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| champion + primary | 1454 | 62.2 | 1.20 | 51.6 | 18.4 | 1.12/1.33 | 1.25 | 1.09/1.16/1.12/1.41/1.25 |
| champion + long hedged | 1194 | 58.9 | 1.04 | 6.7 | 15.0 | 1.00/1.10 | 1.01 | 1.03/.85/1.16/1.19/1.01 |
All signals, no portfolio, avg per trade after costs: long hedged -0.03% (n=2575), short hedged -0.13% (n=2869), long unhedged +0.82%.
Placebo for the unhedged long (the big return): a random mapped stock bought and sold on the same dates averaged +0.83% vs +0.82% for the signal (beats 48% of 500 draws; 31% in 2021-23, 75% in 2024-25). It is market exposure in a survivor-picked universe, not stock selection.
Champion conditioner (flat size; base n=189 PF 3.46 ret 38.9): keep s<-1.25 n=25 PF 5.91 ret 6.2 (complement PF 3.18); keep s<-0.5 n=79 PF 3.95 ret 19.4; rank by lowest s PF 3.30, ret 39.3, DD 3.8, 2025 1.61.
Correlation of monthly P&L with the champion: primary -0.09, long hedged -0.02. Uncorrelated, but there is no return to diversify with.
Caveats: single sector ETF per stock (ours, hand-mapped), no market-cap filter, today's universe, realized-only drawdown.
Multiple comparisons: about 17 variants. The s<-1.25 conditioner (25 trades) is too small to count.
Verdict: NOT A PROMOTION CANDIDATE. The paper's edge is absent here after costs (gross PF only 1.09). Idea CLOSED. Not added to challenger.py; no live change.
Next run: own idea (B).

## 2026-12-04 (run 139) - how overfit is the champion's filter choice? CSCV "probability of backtest overfitting" + deflated Sharpe (own audit after 138 runs). Script: lab_cscv.py
Method source (search hits only, not fetched): Bailey, Borwein, Lopez de Prado & Zhu, https://papers.ssrn.com/abstract=2326253. Not done before (run 99 audited filters one at a time, run 103 a 27-config ensemble).
Rules (grid fixed before the first run): vol60 {off,1.5,1.75,2.0} x zreg {off,-1,-1.5,-2} x breadth {off,5,10,15%} x SPY>200d {off,on} x hold {5,7,10} x peer rank {off,on} x size tilt {off,on} = 1536 configs; 10% x 12, 4/day; entries and exits 2021-2025, 2026 sealed; data through 12-02. CSCV: 10 blocks of 6 months (by exit month), 252 half/half splits: pick the best config on one half, see its rank on the other. PBO = share of splits where it lands below the median (about 50% = selection is worthless).
Live config on 2021-25: n=186, PF 4.20, return 37.0%, monthly Sharpe (annualised) 1.76. Median grid config: PF 2.03, return 27.4%, Sharpe 1.20. Live beats 93-96% of the grid, but it was chosen on these same years, so that rank is in-sample.
| Selection metric | PBO | best on half A: score A -> score B | median config on B | walk-forward 2022-25 (re-pick yearly) vs fixed live |
|---|---|---|---|---|
| Sharpe | 38.5% | 2.30 -> 1.32 | 1.24 | 1.02 vs 1.70 |
| return (6-month blocks) | 40.5% | 22.7 -> 14.2 | 13.6 | 20.4 vs 29.4 |
| profit factor | 14.3% | 7.95 -> 3.88 | 2.01 | 2.18 vs 3.82 |
Control: 200 skill-less sign-flipped copies of the live path give median PBO 44% (20 draws).
Average effect of each choice over all other settings (account % over 5 years / pooled PF / median Sharpe):
| Choice | off or alternative | live value | Holds up? |
|---|---|---|---|
| zreg < -1.5 | off 28.4 / 1.83 / 1.20 | 31.5 / 2.31 / 1.38 | yes; -2.0 is clearly worse (16.4 / 1.83) |
| vol60 >= 1.75 | off 25.3 / 1.55 / 0.98 | 29.1 / 2.49 / 1.38 | yes; 1.5 and 2.0 close (plateau) |
| SPY > 200d | off 25.0 / 1.77 / 1.09 | 27.8 / 2.23 / 1.32 | yes, almost all from 2022 (-1.0 vs -5.3) |
| peer rank | off 25.3 / 1.91 / 1.16 | 27.6 / 2.01 / 1.25 | small but better in all 5 years |
| size tilt | off 24.0 / 1.83 / 1.18 | 28.8 / 2.10 / 1.25 | better 4/5 years (not exposure-adjusted here) |
| breadth >= 10% | off 26.9 / 1.85 / 1.17 | 25.6 / 1.94 / 1.16 | NO average effect; 15% is 26.0 / 2.21 / 1.34 |
| hold 7 | 5: 26.7 / 1.99 / 1.24, 10: 25.9 / 1.93 / 1.14 | 26.6 / 1.97 / 1.24 | does not matter |
PF per year of the live config: see champion row in challengers.md; every grid average loses in 2022 (pooled PF 0.2-0.6).
Deflated Sharpe, probability the live Sharpe beats the best expected from N skill-less tries: with the grid's own Sharpe spread 0.998 / 0.984 / 0.933 for N = 100 / 1000 / 10000; with the wider null spread 1/sqrt(60) 0.978 / 0.836 / 0.543. The lab has tried very roughly a thousand or more variants (estimate, not counted).
Reading: (1) picking the best return or Sharpe config from a backtest is close to useless here: out of sample it is about a median config. Do not expect parameter re-tuning to add anything. (2) Quality (PF) differences do persist, so the filters are not pure noise. (3) A fair forward expectation is between the median grid config (PF about 2) and the live backtest (PF about 4), nearer the lower end if in doubt. (4) The 10% breadth cutoff is the least supported live choice on average; it is not a reason to change it (run 99 audited it at the live setting).
Caveats: the grid was designed knowing what won, so PBO and deflated Sharpe UNDERSTATE overfitting; survivor-picked universe; 60 months and few independent episodes; trials are correlated; breadth/z/vol effects interact, so averages differ from leave-one-out.
Multiple comparisons: an audit, nothing selected from it.
Verdict: no candidate (audit). Nothing added to challenger.py; no live change.
For the daily improvement round: treat gains from further threshold tuning as noise unless shown on new data; judge live mr results against PF about 2, not 4.
Next run: web idea.

## 2026-12-04 (run 140) - pension "rebalancing pressure": stocks lagging bonds in a 60/40 book (web idea: Harvey, Mazzoleni & Melone). Scripts: lab_rebal.py, lab_rebal2.py
Source: https://www.edhec.edu/sites/default/files/2026-03/Scientific%20paper.%20ssrn-5122748.pdf (SSRN 5122748 / https://www.nber.org/papers/w33554 ; fetched via summary: S&P and 10-year Treasury futures 1997-09..2023-03, gross Sharpe 1.11, "close to 1" after costs). Claims unverified. Not tested before (run 126 cross-asset states, run 128 end-of-month reversal are different signals).
Rules (fixed before the first run; the paper's calendar sign convention in the reversal day is my reading of its text): SPY and IEF daily closes, price only. Threshold = average over rebalancing bands 0..2.5% (0.1% steps) of the 60/40 book's stock weight minus 60%; position = -Threshold/1.5%. Calendar = same deviation since the last month-end; last 5 sessions position = -sign, first session of next month = +sign of 4 days earlier. Primary = average of the two, long/short SPY minus IEF, next day. Data 2020-07..2025-12 (2026 sealed). Paper sample ends 2023-03, so later data is out of sample.
| SPY-IEF position, 1bp per leg | Ret % | DD % | Sharpe all | to 2023-03 | after 2023-03 | 2025 | 5bp Sharpe | 1 day late Sharpe |
|---|---|---|---|---|---|---|---|---|
| threshold | 7.4 | 12.8 | .24 | .85 | -.29 | -.09 | -.24 | -.07 |
| calendar | 47.9 | 9.9 | .86 | .81 | .95 | -.40 | .39 | .29 |
| combined (primary) | 27.2 | 6.3 | .81 | 1.07 | .51 | -.31 | .21 | .20 |
By year (combined Sharpe) 2020..2025: 1.1 / 0.5 / 1.4 / 1.8 / 0.5 / -0.3. Circular-shift placebo: 100% all, 98% after 2023-03. SPY-only: long/short Sharpe .57; "1 + position, clipped 0..1" 1.00 vs buy-and-hold .90. Champion + 0.25 x spread (monthly): return 52.0 vs 44.0, DD 3.1 vs 1.9, Sharpe 1.88 vs 1.76 (correlation .17); needs a bond short and fades with costs and a one-day delay.
Conditioner of the live setup (state at the signal day's close; "on" = threshold < 0, stocks underweight). 10% x 12, 4/day, 2021-25:
| Variant | Trades | Win % | PF | Ret % | DD % | L12 (2025) | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| champion | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| size 1.25 on / 0.75 off | 189 | 76.7 | 4.97 | 47.8 | 2.0 | 2.53 | 10.14/.20/5.58/12.16/2.53 |
| same, as a 4th flag inside the live 0.5-1.5 clip | 189 | 76.7 | 4.64 | 43.1 | 1.8 | 2.51 | 8.2/.20/4.25/11.98/2.51 |
| size tilt using the PREVIOUS close's state | 189 | 76.7 | 4.03 | 34.7 | 2.4 | 2.01 | 8.13/.20/3.84/9.72/2.01 |
| clipped 4th flag, previous close | 189 | 76.7 | 4.00 | 34.2 | 2.1 | 2.05 | 7.0/.20/3.39/10.58/2.05 |
| only trade when on | 62 | 83.9 | 6.87 | 19.1 | 1.5 | 3.86 | 91(13)/-/8.69/11.9/3.86 |
| only trade when off | 135 | 72.6 | 2.38 | 17.4 | 3.2 | 0.76 | 2.37/.12/1.28/11.98/0.76 |
Robustness (added after seeing the table): champion's taken trades on/off PF 10.78 (55) / 2.64 (134), same direction before and after 2023-03; circular-shift placebo on the taken trades beats 99.8% (no portfolio limits 97.4%); month bootstrap share<=0 .004. Random slot priority (300 draws): PF gain +9..+18%. Other bond leg TLT / SHY similar; LQD or no bond leg weaker. Plain "SPY/IEF 10d change < 0" does about as well (tilt PF 5.11 on all signals).
Against it: (1) on ALL signals the gap is small (PF 3.39 vs 2.86, month bootstrap share<=0 .20); repeat signals on already-held names show the opposite. (2) With the previous close's state the effect vanishes (on PF 2.56 vs off 4.61): it lives in the signal day's own move, while the live bot decides about 15 minutes before that close and the paper's effect should not be that knife-edge. (3) The clipped version, the one that could be implemented, returns LESS than the champion (43.1 vs 45.4). (4) About 40 variants here after ~139 earlier runs.
Verdict: NOT A PROMOTION CANDIDATE. WATCH ITEM only. The unclipped tilt passes the mechanical rule, but not "clearly beats": the implementable and lagged forms fail. Standalone spread: not a candidate (shorting, cost- and delay-sensitive, 2025 negative). Not added to challenger.py; no live change.
Pre-registered follow-up (one time, a later run): on 2026 champion trades, compare "threshold < 0 at the signal close" on vs off, and the x1.25/0.75 tilt, same-day and previous-close; drop the idea unless same-day "on" beats "off" in average % per trade.
Next run: own idea (B).

## 2026-12-06 (run 141) - one-time 2026 check of run 140's rebalancing-pressure state (follow-up, no new idea, no web this run). Script: lab_rebal26.py
Rule fixed in run 140: SPY/IEF 60/40 book, threshold signal averaged over bands 0..2.5%, "on" = stock weight < 60% at the signal day's close; drop the idea unless same-day "on" beats "off" in average % per trade on 2026 champion trades. Data through 2026-12-02. Variants: 1 (no tuning, 2 sample cuts reported).
| 2026 (n) | on: n, avg %/trade, PF | off: n, avg %/trade, PF |
|---|---|---|
| same-day, all flat signals | 22, 1.48, 2.44 | 72, 2.07, 4.11 |
| same-day, trades the portfolio takes (n=65, champion PF 4.09) | 16, 2.72, 4.64 | 49, 2.12, 3.90 |
| previous close, all flat signals | 7, 1.08, 2.06 | 87, 2.01, 3.74 |
| previous close, taken trades | 6, 2.06, 3.57 | 59, 2.29, 4.15 |
Reproduction 2021-25: champion n=189, PF 4.22, ret 45.4; same-day tilt x1.25/0.75 on taken trades PF 4.97, previous-close tilt PF 4.03 (matches run 140).
2026 tilt on taken trades: same-day PF 4.17 vs champion 4.09, but size-weighted return 13.2 vs 14.7 (lower); previous-close PF 4.05, return 11.7 (lower). "On" days occurred in only 5 of 11 months (Mar, Jun, Oct, Nov mostly), so the sample is thin and clustered.
Verdict: NOT CONFIRMED, drop. Mixed on the pre-registered metric (taken trades: on beats off 2.72 vs 2.12; all signals: on loses 1.48 vs 2.07), the tilt gives up return in 2026 and the lagged (tradable) version has no edge. Not a promotion candidate; nothing added to challenger.py; no live change. Idea closed; do not re-test.
Next run: web idea (A).

## 2026-12-07 (run 156) - Chaikin money flow (CLV x volume; 5d and 20d) as conditioner of the live setup (own idea; no CMF/accumulation-distribution feature in the log; OBV was run 79). Script: lab_cmf.py
Rules: CMF(n) = sum(CLV*volume)/sum(volume) over n days at the signal close, CLV=(2c-h-l)/(h-l). Cuts = terciles of the live-setup signals (vol60>=1.75, zreg20<-1.5, breadth>=10%, 10% x 12, 4/day). Variants tried: 2 features x 5 cuts (+ early/late splits) = 10; ~155 earlier runs on this setup, so discount any winner heavily. Data from the bars-cache (through 2026-12-02).
| Variant | n | win % | PF | ret % | DD % | L12 n / PF | PF per year 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE reference | 243 | 78.2 | 4.29 | 63.3 | 2.5 | 73 / 4.95 | 4.11/.12/2.70/11.74/3.10/4.27 |
| CMF5 low third only | 82 | 81.7 | 5.90 | 20.6 | 0.7 | 27 / 6.56 | 82/-/6.05/5.07/6.10/4.31 |
| CMF5 mid third | 96 | 77.1 | 3.60 | 19.5 | 1.7 | 30 / 5.31 | 2.51/.28/1.67/31.6/2.58/5.14 |
| CMF5 high third | 97 | 73.2 | 3.15 | 16.7 | 1.8 | 23 / 2.44 | 5.39/0/3.11/21.7/.63/2.34 |
| CMF5 skip high third | 168 | 78.6 | 4.26 | 40.7 | 1.8 | 54 / 5.64 | 3.74/.50/1.94/9.43/4.19/4.73 |
| CMF20 low third only | 88 | 78.4 | 3.76 | 16.6 | 1.0 | 32 / 3.85 | 6.61/-/1.44/16.5/3.12/2.47 |
| CMF20 mid third | 99 | 74.7 | 3.43 | 19.8 | 2.6 | 27 / 5.53 | 1.69/.22/.81/8.32/41.1/5.24 |
| CMF20 high third | 83 | 79.5 | 4.77 | 20.2 | 1.9 | 20 / 6.79 | 50.3/0/4.27/13.95/.53/6.79 |
| CMF20 skip low third | 167 | 77.8 | 4.27 | 41.3 | 2.6 | 46 / 5.73 | 3.51/.12/2.39/10.93/2.74/5.54 |
Early (2021-23) / late (2024-26): CMF5 skip-high PF 2.49 vs ref 2.99 early, 5.36 vs 5.01 late (early worse). CMF20 is non-monotone (low 3.76, mid 3.43, high 4.77).
Reading: CMF5 shows a gradient (low 5.90 > mid 3.60 > high 3.15), i.e. stocks closing weak on heavy volume revert best, but it is the same "capitulation" information already carried by vol60/zreg/RSI2, and any cut halves trades and cuts return by 60-70% (20.6 vs 63.3). Early years are worse for the CMF5 filters, 2024 falls from 11.7 to 5.1 for low third. CMF20 is noise.
Verdict: NOT A PROMOTION CANDIDATE (fails on total return and early years). Optional WATCH item: size tilt toward CMF5 low third (untested as a tilt). Not added to challenger.py; no live change.
Next run: web idea (A).

## 2026-12-07 (run 157) - Ulcer index (14d drawdown depth x duration) and days-since-20d-closing-low (Aroon-style) as conditioners of the live setup (web-seeded by search hits only, not fetched, unverified: https://en.wikipedia.org/wiki/Ulcer_index , https://www.arxiv.org/pdf/1403.8125). Script: lab_ulcer.py
Rules: ulcer14 = sqrt(mean over 14d of (100*(close/rolling-14d-max-close - 1))^2); lowage20 = days since the 20d closing low. Cuts = terciles of live-setup signals (vol60>=1.75, zreg20<-1.5, breadth>=10%, 10% x 12, 4/day). Variants tried: 2 features x 5 cuts = 10 (+ early/late splits); ~156 earlier runs on this setup, discount any winner heavily. Data through 2026-12-02.
| Variant | n | win % | PF | ret % | DD % | L12 n / PF | PF per year 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE reference | 243 | 78.2 | 4.29 | 63.3 | 2.5 | 73 / 4.95 | 4.11/.12/2.70/11.74/3.10/4.27 |
| ulcer14 low third | 83 | 78.3 | 3.46 | 12.3 | 1.0 | 17 / 3.87 | 1.38/-/3.89/5.65/2.82/3.58 |
| ulcer14 mid third | 93 | 74.2 | 3.28 | 17.6 | 2.1 | 22 / 3.83 | 6.18/.12/1.43/98/2.06/2.76 |
| ulcer14 high third | 100 | 83.0 | 5.72 | 29.5 | 1.4 | 42 / 5.09 | -/-/-/19.8/2.67/4.47 |
| ulcer14 skip low third | 177 | 78.5 | 4.81 | 50.6 | 2.0 | 59 / 5.13 | 12.9/.12/2.26/35.0/3.13/4.39 |
| lowage20 low third | 84 | 79.8 | 4.60 | 19.2 | 1.0 | 25 / 3.69 | 6.15/-/4.42/15.4/2.93/3.40 |
| lowage20 mid third | 104 | 76.9 | 3.60 | 20.1 | 2.3 | 31 / 7.02 | 2.81/.26/1.39/21.8/1.91/5.60 |
| lowage20 high third | 79 | 78.5 | 3.89 | 16.5 | 1.1 | 22 / 5.69 | 3.67/0/2.75/7.56/2.66/4.98 |
| lowage20 skip low / skip high | 168 / 184 | 77.4 / 77.7 | 4.04 / 3.92 | 38.3 / 41.7 | 2.7 / 2.4 | 51 / 6.19, 55 / 5.00 | non-monotone |
Early (2021-23) / late (2024-26): ulcer14 skip-low PF 3.53 vs ref 2.99 early, 5.43 vs 5.01 late (better in both, but return 50.6 < 63.3). lowage20 is non-monotone (low 4.60, mid 3.60, high 3.89), noise.
Reading: ulcer14 high third (deep, persistent drawdowns) has the best PF (5.72) but is a subset that also carries the same capitulation information as vol60/zreg; the skip-low-third filter lifts PF only mildly and cuts total return by 20%. No cut passes on total return.
Verdict: NOT A PROMOTION CANDIDATE (fails on return; gradient mostly redundant with live filters). Nothing added to challenger.py; no live change. Idea closed.
Next run: own idea (B).

## 2026-12-07 (run 158) - Lo-MacKinlay variance ratio VR(5) over 60d and 120d (mean-reverting character of the stock) as conditioner of the live setup (own idea; no variance-ratio/Hurst feature in the log). Script: lab_vratio.py
Live vol60+zreg setup, 243 signals, PF 4.29, return 63.3%. Thirds of VR60 / VR120 and skip-low / skip-high versions, with early (2021-23) / late (2024-26) splits.
Result: no candidate. Every skip variant cuts return by 30-45% (34-43% vs 63%); skipping the low (most mean-reverting) VR60 third gives PF 3.94 (worse), skipping the high third PF 4.00 (worse). VR120 skip-low gives PF 4.52 but is driven by one 2021 year (PF 23.6 on 48 early trades) and falls to 4.48 vs 5.01 in the late split. Direction is not stable between early and late. Not added to challenger.py (10 variants, selection noise only). Idea closed.

## 2026-12-07 (run 159) - round-number proximity of the signal close as conditioner of the live setup (own idea; no round-number/price-grid feature in the log). Script: lab_roundnum.py
Rules: grid step = $10 (close>=50), $5 (>=20), $1 (below); feature 1 = position inside the step (frac), feature 2 = % above the round number below. Thirds of the live-setup signals (vol60>=1.75, zreg20<-1.5, breadth>=10%, 10% x 12, 4/day), skip-low/skip-high, early (2021-23) / late (2024-26) splits. 10 variants + splits; ~158 earlier runs, discount any winner heavily. Data through 2026-12-02.
| Variant | n | win % | PF | ret % | DD % | L12 n / PF |
|---|---|---|---|---|---|---|
| LIVE reference | 243 | 78.2 | 4.29 | 63.3 | 2.5 | 73 / 4.95 |
| frac low / mid / high third | 95 / 97 / 95 | 75.8 / 80.4 / 76.8 | 3.63 / 4.14 / 3.53 | 17.8 / 21.2 / 19.4 | 2.1 / 3.0 / 1.5 | 35 / 25 / 28 |
| frac skip low | 173 | 80.3 | 4.47 | 44.7 | 2.8 | 48 / 5.25 |
| pctabove low / mid / high | 98 / 100 / 87 | 73.5 / 81.0 / 77.0 | 3.02 / 5.79 / 2.65 | 14.6 / 27.8 / 13.5 | 1.9 / 1.5 / 2.2 | 39 / 30 / 12 |
| pctabove skip low / skip high | 169 / 182 | 80.5 / 76.9 | 4.55 / 4.32 | 44.8 / 43.6 | 2.8 / 2.8 | 40 / 5.77, 64 / 5.33 |
Reading: non-monotone (the middle third of pctabove is best, PF 5.79, both ends worse), which is the signature of noise, not an effect. Every skip variant cuts return by 30% and more (44-45% vs 63%); the PF lifts (4.3-4.5) are small. 2022 stays ~0 in all cuts.
Verdict: NOT A PROMOTION CANDIDATE. Nothing added to challenger.py; no live change. Idea closed.
Next run: web idea (A), pick a non-conditioner topic (the last four runs were all feature filters on the same 243 signals; they keep cutting return; consider sleeves/sizing instead).

## 2026-12-07 (run 160) - "drift regime" gate (share of up days in the prior 63 sessions) as conditioner of the live setup (web idea, fetched: https://arxiv.org/html/2511.12490v1 ; its claims, Sharpe 13 on survivorship-biased S&P 500, 3 OOS years, are not trusted). Script: lab_drift.py
Rules: UpFrac63 = fraction of up closes in sessions t-63..t-1 (paper regime = UpFrac > 0.60). Applied to the 243 live vol60+zreg signals (PF 4.29, return 63.3%). 8 variants + early (2021-23) / late (2024-26) splits; data through 2026-12-02. Discount any winner.
| Variant | n | win % | PF | ret % | L12 n / PF | PF per year 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|
| LIVE reference | 243 | 78.2 | 4.29 | 63.3 | 73 / 4.95 | 4.11/.12/2.70/11.74/3.10/4.27 |
| UpFrac>0.60 (paper) | 38 | 76.3 | 6.57 | 8.1 | 11 / 30.98 | 4.26/-/-/3.17/6.47/28.46 |
| UpFrac<=0.60 | 212 | 78.3 | 4.00 | 52.1 | 63 / 4.50 | 4.09/0/2.64/13.92/2.24/3.84 |
| UpFrac>0.55 | 119 | 74.8 | 4.40 | 29.3 | 35 / 6.53 | 4.35/.26/.83/13.42/3.66/5.63 |
| high third | 82 | 76.8 | 5.40 | 23.0 | 24 / 9.65 | 2.44/-/1.34/24.25/2.78/8.27 |
| low third | 91 | 78.0 | 2.82 | 15.9 | 30 / 4.02 | 4.79/0/2.70/14.29/.75/3.82 |
| skip low third | 171 | 76.6 | 4.46 | 42.2 | 48 / 6.78 | 4.31/.26/1.33/11.15/3.88/5.55 |
Reading: PF rises with UpFrac (2.8 / 3.1 / 5.4 by third) but only in 2024-26 (high third late PF 6.94, early PF 1.84 on 18 trades); in 2021-23 the high third is the weakest. Every cut loses 30-85% of the return (the paper regime keeps only 38 trades, 8.1%). 2022 stays ~0. Direction is not stable across eras.
Verdict: NOT A PROMOTION CANDIDATE. Nothing added to challenger.py; no live change. Watch item only: late-period high-UpFrac PF.
Next run: own idea; avoid more conditioners on the same 243 signals (they keep cutting return); try sleeves/sizing.

## 2026-12-07 (run 161) - downside beta (60d, on SPY down days) and Corwin-Schultz high-low spread (20d) as SIZE TILTS of the live setup (own idea; neither feature is in the log; previous run-160 advice was to try sizing, not more skip-filters). Script: lab_dbeta.py
Rules: live vol60>=1.75 + zreg20<-1.5 + breadth>=10% setup (243 trades in the 10% x 12, 4/day simulator, before the live size tilt). Tilt = 1.25x for the top (or bottom) third of the feature, else 0.75x, normalised to mean size 1. Variants: 4 tilts + 6 single thirds (+ early 2021-23 / late 2024-26 splits); ~160 earlier runs on this setup, discount any winner heavily. 2026 not held out separately (included in the data through 2026-12-02; per-year PF shown).
| Variant | n | win % | PF | ret % | DD % | L12 PF | PF per year 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE reference | 243 | 78.2 | 4.29 | 63.3 | 2.5 | 4.95 | 4.11/.12/2.70/11.74/3.10/4.27 |
| downside-beta tilt, top third 1.25x | 243 | 78.2 | 4.77 | 72.7 | 2.8 | 5.63 | 4.24/.12/2.39/16.28/3.44/4.86 |
| downside-beta tilt, bottom third 1.25x | 243 | 78.2 | 4.30 | 61.1 | 2.3 | 5.03 | 4.36/.12/2.82/9.51/3.27/4.37 |
| CS-spread tilt, top third 1.25x | 243 | 78.2 | 4.46 | 70.4 | 2.9 | 5.36 | 5.65/.14/2.49/13.11/2.98/4.63 |
| CS-spread tilt, bottom third 1.25x | 243 | 78.2 | 4.42 | 61.5 | 2.1 | 4.53 | 3.81/.09/3.17/12.38/3.40/3.83 |
Thirds alone (PF): downside beta low / mid / high = 4.48 / 2.28 / 4.86; CS spread low / mid / high = 4.49 / 2.67 / 4.62. Early (2021-23) / late (2024-26): beta top-third tilt PF 2.92 vs ref 2.99 early (no help), 5.95 vs 5.01 late; CS top-third tilt 3.17 vs 2.99 early, 5.15 vs 5.01 late.
Reading: both features are U-shaped (low and high thirds good, middle third weak), the signature of noise rather than a monotone effect. The only visible lift (beta top third, +0.5 PF, +9 pts return) comes entirely from 2024-26 (2024 PF 16 on a handful of trades) and is absent in 2021-23 (2023 worse). The PF gain is below what a placebo tilt on 243 trades typically shows (see run 70 placebo).
Verdict: NOT A PROMOTION CANDIDATE. Nothing added to challenger.py; no live change. Idea closed.
Next run: web idea (A); prefer a non-conditioner family (sleeve or exit) since conditioners/tilts on these 243 signals are exhausted.

## 2026-12-07 (run 162) - PCA-eigenportfolio residual reversion (Avellaneda & Lee PCA variant): long-only sleeve, champion ranker and conditioner (web idea; ETF variant was run 138). Script: lab_pca.py
Sources (search hits, paper not re-fetched this run): https://math.nyu.edu/~avellane/AvellanedaLeeStatArb071008.pdf , https://www.tandfonline.com/doi/abs/10.1080/14697680903124632 , https://www.quantconnect.com/research/15355/mean-reversion-statistical-arbitrage-strategy-in-stocks/p1 (claims unverified).
Rules (PRIMARY fixed before the first run): each day, PCA (SVD) of the 126-stock universe's standardised 252d returns; top K=10 PCs as factors; 60d OLS of each stock on them; z = 3-day sum of residuals / (residual sd x sqrt3). Long when z < -2.0 and close > SMA200; exit at the first close above the prior high or after 5 sessions; entry at signal close; 0.05% slip per side; 10% x 12, 4/day; entries 2021-2025, 2026 sealed; data through 2026-12-02. 13 variants/rows; discount any winner.
| Variant | n | win % | PF | ret % | DD % | PF 21-23 / 24-25 | L12 (2025) PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| PRIMARY z<-2, >SMA200, hold5/prior-high | 575 | 62.8 | 1.18 | 11.4 | 4.6 | 1.45/1.06 | 1.24 | 1.73/1.02/1.39/.93/1.24 |
| z<-2.5 | 200 | 64.5 | 1.32 | 7.0 | 2.3 | 1.75/1.12 | 1.31 | 2.54/.89/1.53/.99/1.31 |
| z<-1.5 | 1442 | 62.5 | 1.08 | 13.0 | 10.4 | 1.17/1.02 | 0.91 | 1.2/.7/1.38/1.13/.91 |
| no trend filter | 1058 | 62.0 | 1.11 | 15.0 | 7.7 | 1.09/1.14 | 1.34 | 1.3/.84/1.25/.95/1.34 |
| hold 3 | 586 | 56.0 | 1.02 | 0.9 | 6.1 | 1.09/.98 | 1.10 | 1.39/.49/1.11/.89/1.10 |
| hold 10, no prior-high exit | 495 | 52.3 | 1.30 | 30.3 | 6.4 | 1.50/1.17 | 0.92 | 1.16/1.34/1.77/1.42/.92 |
| champion (tilted) reference | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 4.81/3.95 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| champion + PCA sleeve | 724 | 66.0 | 1.55 | 47.3 | 6.1 | 1.95/1.36 | 1.25 | 2.63/.94/1.79/1.46/1.25 |
Champion conditioner (flat size, 163 signals with a z, PF 3.47): keep z<-1 n=48 PF 3.05 ret 9.3 (complement PF 3.26); rank by lowest z PF 3.19 ret 32.4 DD 3.8 (worse than 3.47 / 34.2). Avg per sleeve signal +0.195% after costs (n=585). Monthly P&L correlation with the champion 0.13.
Reading: gross edge is thin (PF 1.0-1.3, 2024 below 1 in most rows), the same as the ETF version (run 138). It is only weakly correlated with the champion but adds no return worth the extra drawdown: combined PF 1.55 vs champion alone 4.22. As a ranker or conditioner it does nothing.
Verdict: NOT A PROMOTION CANDIDATE. Nothing added to challenger.py; no live change. Idea CLOSED (residual-reversion stat-arb, ETF and PCA, both dead on this universe).
Next run: own idea (B); a sleeve or exit family, not another conditioner.

## 2026-12-07 (run 163) - inside-day / volume-dry-up "selling exhaustion" reversal after a pullback: long-only sleeve and combined with the champion (own idea; no inside-day or volume-dry-up trigger in the log; run 162 was web). Script: lab_inside.py
Rules (PRIMARY fixed before the first run): stock close > SMA200 and SPY > SPY SMA200; close[t] < close[t-3] with >=2 down closes in the last 3 sessions; day t is an inside day (high < prior high, low > prior low) and volume < 0.7 x 20d mean; entry at the signal close; exit at first close above the prior high or after 5 sessions; 0.05% slip per side; 10% x 12, 4/day; entries 2021-2025, 2026 sealed; data through 2026-12-02. No web source this run. 8 sleeve variants + 2 combined rows = 10 variants; discount any winner.
| Variant | n | win % | PF | ret % | DD % | PF 21-23 / 24-25 | L12 (2025) PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| PRIMARY inside + vol<0.7 + pullback | 895 | 68.5 | 1.17 | 14.9 | 9.0 | 0.98/1.39 | 1.40 | 1.27/.44/.90/1.38/1.40 |
| no volume condition (= inside day only) | 1811 | 66.2 | 1.08 | 13.6 | 14.9 | 1.02/1.12 | 1.14 | 1.26/.35/1.09/1.11/1.14 |
| volume dry-up only, no inside day | 2227 | 65.2 | 1.09 | 20.7 | 13.6 | 1.05/1.12 | 1.06 | 1.24/.59/1.04/1.18/1.06 |
| vol < 0.5 | 325 | 67.4 | 1.19 | 6.0 | 4.2 | 1.07/1.35 | 1.83 | 1.62/.47/.87/1.19/1.83 |
| hold 3 / hold 8 | 924 / 874 | 62.2 / 70.7 | 1.05 / 1.16 | 4.1 / 14.5 | 8.4 / 10.0 | - | 1.01 / 1.25 | - |
| no SPY gate | 1022 | 68.8 | 1.17 | 17.5 | 9.6 | 1.10/1.25 | 1.08 | 1.27/1.10/.98/1.38/1.08 |
| champion (tilted) reference | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 4.81/3.95 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| champion + inside-day sleeve | 1008 | 69.8 | 1.47 | 53.1 | 8.3 | 1.24/1.71 | 1.50 | 1.64/.43/1.15/1.89/1.50 |
Average +0.18% per signal after costs (n=1050, no portfolio limits). Monthly P&L correlation with the champion 0.34.
Reading: gross edge is thin (PF 1.05-1.19), below 1 in 2021-23 and in 2022 for every row. An inside day and low volume add almost nothing to a plain pullback in an uptrend. The sleeve dilutes the champion: combined PF 1.47 vs 4.22 alone, drawdown 8.3% vs 2.5%, for +8 points of return.
Verdict: NOT A PROMOTION CANDIDATE. Nothing added to challenger.py; no live change. Idea CLOSED (inside-day / volume dry-up exhaustion triggers).
Next run: web idea (A), not a conditioner or another daily-bar pullback trigger; those families all land at PF 1.0-1.3 against the champion's 4.

## 2026-12-07 (run 164) - Clenow "Stocks on the Move" regression momentum as a weekly-rebalanced long sleeve, and combined with the champion (web idea; run 163 was own). Script: lab_clenow.py
Sources (rules fetched from the first; others are search hits only, claims unverified): https://turingtrader-com.web.app/portfolios/clenow-stocks-on-the-move , https://www.quantconnect.com/forum/discussion/3136/andreas-f-clenow-momentum/p1 , https://chrischow.github.io/dataandstuff/2018-11-10-how-not-to-invest-clenow-momentum . The page gives no performance numbers.
Rules (PRIMARY fixed before the first run): score = (exp(90d slope of ln close)^252 - 1) x R^2; eligible = close > SMA100 and no |daily move| > 15% in the last 90 sessions. Every week on the first session on/after Wednesday: sell holdings that are no longer eligible or have dropped out of the top 20% by score; if SPY > SMA200, fill up to K=10 holdings with the best-ranked eligible names. Trades at that day's close; 0.05% slip per side; equal weight (Clenow's ATR sizing not modelled). Each holding spell = one trade, run through the same simulator (10% x 12, 4/day, sector cap 2). Entries 2021-2025, 2026 sealed; data through 2026-12-02. 7 sleeve variants + 1 combined row = 8 variants; discount any winner.
| Variant | n | win % | PF | ret % | DD % | PF 21-23 / 24-25 | L12 (2025) PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| PRIMARY 90d, K10, keep top 20%, weekly, SPY gate | 134 | 46.3 | 2.31 | 106.3 | 16.0 | 1.89/2.80 | 7.58 | 3.91/.20/1.94/.85/7.58 |
| lookback 60d | 185 | 40.5 | 1.33 | 28.1 | 19.0 | .96/2.09 | 2.55 | 1.18/.67/.90/1.75/2.55 |
| lookback 125d | 130 | 41.5 | 1.50 | 33.4 | 14.6 | 1.30/1.76 | 3.83 | 1.01/.29/2.63/.91/3.83 |
| strict: keep only the top K | 214 | 48.1 | 2.06 | 91.8 | 11.8 | 1.61/2.57 | 5.68 | 2.37/.27/1.78/.97/5.68 |
| biweekly rebalance | 123 | 46.3 | 2.17 | 78.9 | 15.6 | 1.78/2.63 | 4.04 | 4.28/.20/1.43/1.41/4.04 |
| no SPY gate | 179 | 46.9 | 2.14 | 126.8 | 13.6 | 1.78/2.68 | 5.71 | 2.21/.80/2.89/.85/5.71 |
| K=5 | 90 | 44.4 | 2.28 | 79.4 | 11.4 | 1.55/3.17 | 10.26 | 2.73/.38/1.49/.69/10.26 |
| champion (tilted) reference | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 4.81/3.95 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| champion + Clenow sleeve (champion first) | 242 | 59.9 | 1.80 | 67.6 | 12.4 | 1.97/1.63 | 2.39 | 3.36/.19/2.26/1.14/2.39 |
Other checks: monthly P&L correlation with the champion 0.33. SPY buy-and-hold 2021-2025 +84.8% (the sleeve is ~fully invested, so +106% is only ~20 points above holding the index, with a 16% drawdown measured at exit dates, so the true intra-trade drawdown is larger). Concentration: of the PRIMARY sleeve's net +1215 trade-%, MU (entered 2025-10-22, +304%) and the top 5 spells give 48%; without the top 5, PF 1.79. Leak: spells entered in late 2025 (MU, AMAT, LRCX) are closed in 2026 or at the last bar, so 2025's PF of 7.6 partly uses sealed-2026 prices.
Reading: the edge depends on the lookback (60d PF 1.33, 125d PF 1.50, 90d PF 2.31: the published 90d is a lucky point here), on a few semiconductor winners, and on 2021/2025; 2022 and 2024 are below 1 in almost every row. The cached universe is today's names (survivorship bias), which flatters any momentum book. Combined with the champion it takes slots and drawdown: PF 1.80 vs 4.22, DD 12.4% vs 2.5%, for +22 points of return. This matches the earlier momentum sleeves (12-1m xsmom run 25, rotation, 52wh): momentum on this universe is a near-index beta book, not an edge.
Verdict: NOT A PROMOTION CANDIDATE. Nothing added to challenger.py; no live change. Idea CLOSED (Clenow regression momentum).
Next run: own idea (B). Momentum sleeves keep losing to the champion; prefer something that uses idle cash without taking champion slots, or an audit.

## 2026-12-08 (run 165) - park the champion's IDLE CASH in SPY OVERNIGHT only (buy at the close, sell at the next open), with SPY close-location filters (own idea; run 164 was web; no earlier run held SPY overnight on idle cash: run 5 was per-stock overnight, run 47's cashspy held SPY full days). Script: lab_ovnspy.py
Rules (PRIMARY fixed before the first run): on day i, if SPY > its 200d SMA and SPY's day IBS = (close-low)/(high-low) < 0.3, put the cash the champion is not using (1 - 10% x open positions) into SPY at the close and sell at the next open. Cost 0.05% per side (lab default); 0.01% per side shown as a low-cost check (SPY spread ~1bp, zero commission, MOC/MOO orders). Champion = challenger.live_like (live filters + size tilt), 10% x 12, 4/day, P&L booked on exit date. Nights and entries 2021-2025; 2026 sealed; data through 2026-12-02. Opens are from the cached (IEX-feed) bars. 7 conditions x 2 cost levels = 14 variants; discount any winner.
Overlay alone (100% of capital, per night):
| Condition | cost/side | nights | win % | PF | avg % | ret % | DD % | PF 21-23 / 24-25 | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|
| always | 0.05 | 1166 | 46.3 | 0.72 | -0.073 | -58.5 | 59.8 | .65/.83 | .77/.62/.66/.93/.75 |
| SPY>200d | 0.05 | 885 | 47.3 | 0.73 | -0.055 | -39.3 | 40.2 | .61/.86 | .77/.30/.61/.93/.77 |
| PRIMARY IBS<0.3 & SPY>200d | 0.05 | 229 | 55.5 | 0.95 | -0.011 | -2.7 | 10.4 | .86/1.04 | 1.10/.26/.86/1.23/.85 |
| IBS<0.2 & SPY>200d (post hoc) | 0.05 | 162 | 59.3 | 1.19 | 0.033 | 5.3 | 4.6 | 1.05/1.40 | 1.46/.28/.97/1.73/.99 |
| always | 0.01 | 1166 | 54.5 | 1.03 | 0.007 | 5.5 | 25.7 | .92/1.23 | 1.24/.79/1.01/1.47/1.07 |
| SPY>200d | 0.01 | 885 | 56.5 | 1.15 | 0.025 | 23.2 | 14.3 | .97/1.36 | 1.24/.45/.95/1.47/1.23 |
| PRIMARY IBS<0.3 & SPY>200d | 0.01 | 229 | 61.6 | 1.43 | 0.069 | 16.9 | 5.5 | 1.31/1.56 | 1.55/.42/1.43/1.87/1.27 |
| IBS<0.3, no gate | 0.01 | 327 | 58.1 | 1.15 | 0.036 | 11.6 | 11.3 | 1.10/1.25 | 1.55/.92/1.31/1.87/.95 |
| IBS<0.2 & SPY>200d (post hoc) | 0.01 | 162 | 64.8 | 1.79 | 0.113 | 19.9 | 2.3 | 1.57/2.14 | 2.01/.44/1.56/2.71/1.48 |
| SPY down day & SPY>200d | 0.01 | 370 | 58.9 | 1.19 | 0.035 | 13.0 | 10.4 | 1.09/1.28 | 1.29/.20/1.32/1.27/1.30 |
| placebo IBS>0.7 & SPY>200d | 0.01 | 389 | 53.0 | 0.96 | -0.006 | -2.9 | 10.5 | .76/1.28 | .90/.50/.77/1.49/1.08 |
Combined with the champion (daily series, 2021-2025; monthly PF because overlay P&L is not per trade):
| Variant | ret % | DD % | Sharpe (monthly) | monthly PF | return 2021/22/23/24/25 | corr(overlay, champion) |
|---|---|---|---|---|---|---|
| champion alone | 44.3 | 2.5 | 1.76 | 9.11 | 7.8/-0.2/6.7/18.5/6.1 | - |
| + PRIMARY, 0.05% | 39.4 | 6.5 | 1.33 | 3.46 | 8.4/-2.7/5.5/20.5/4.0 | 0.02 |
| + PRIMARY, 0.01% | 64.2 | 5.6 | 1.93 | 6.85 | 12.0/-1.8/9.8/26.0/7.9 | 0.07 |
| + IBS<0.2 (post hoc), 0.05% | 50.4 | 3.3 | 1.68 | 5.20 | 10.7/-2.1/6.5/23.4/5.5 | 0.10 |
| + IBS<0.2 (post hoc), 0.01% | 68.5 | 2.9 | 2.10 | 8.78 | 13.7/-1.4/9.9/27.5/7.3 | 0.15 |
| + SPY>200d every night, 0.01% | 68.1 | 12.9 | 1.37 | 3.11 | 13.6/-6.5/4.2/35.3/12.3 | 0.23 |
SPY buy-and-hold 2021-2025: +82.4%, DD 25.4%.
Reading: the effect is real in direction (weak SPY closes are followed by better nights than strong closes: placebo IBS>0.7 PF 0.96 vs IBS<0.3 PF 1.43 at the same cost; dose-response 0.3 -> 0.2 improves), and the overlay is nearly uncorrelated with the champion (0.02-0.15). But the whole edge is about the size of the trading cost: the PRIMARY's gross gain is ~0.09% per night, so it breaks even at ~0.045% per side and LOSES at the lab's standard 0.05% (PF 0.95; combined return 39.4 vs 44.3 alone, DD 6.5 vs 2.5). Only at 0.01% per side does it add (+20 pts return, but DD 2.5 -> 5.6 and lower monthly PF). The better IBS<0.2 cut was picked after seeing 7 conditions. 2022 is below 1 in every row. Caveats: opens are IEX-feed bars (official open auction may differ); live would need MOC orders sent before 15:50 ET, so IBS would be estimated ~15:45, not at the true close; nothing on 2026.
Verdict: NOT A PROMOTION CANDIDATE (fails at standard costs; does not beat the champion's PF or drawdown at any cost). WATCH only: "IBS<0.2 & SPY>200d overnight on idle cash" if real MOC/MOO fills on paper ever show <=0.01% per side slippage vs the bar close/open. Cannot be added to challenger.py (its simulator tracks per-trade lists, not a cash overlay). No live change.
Next run: web idea (A).

## 2026-12-08 (run 166) - Larry Connors "R3" RSI(2) rule on single stocks: long-only sleeve and combined with the champion (web idea; run 165 was own; "R3" had no earlier entry in the log; nearest earlier tests were cumulative RSI(2) run 4, Connors RSI lab_crsi, Double 7 run 20). Script: lab_r3.py
Sources (fetched): https://www.whselfinvest.de/en/trading-platform/free-trading-strategies/tradingsystem/81-r3-larry-connors (rules; broker marketing with 11-17 trade single-stock examples, not trusted); https://quantifiedstrategies.substack.com/p/larry-connors-r3-strategy-it-still-795 (ETF test, paywalled, no numbers visible).
Rules (PRIMARY fixed before the first run): stock close > SMA200, SPY close > SPY SMA200, Wilder RSI(2) fell three sessions in a row (rsi[i] < rsi[i-1] < rsi[i-2] < rsi[i-3]), RSI(2) on the first day of the drop (i-2) < 60, RSI(2)[i] < 10; buy at the close; exit at the first close with RSI(2) > 70, or after 10 sessions (cap added, the published rule has none); no stop (published); slip 0.05%/side; 10% x 12, 4/day, lowest RSI(2) first. Entries 2021-2025; 2026 sealed; data through 2026-12-02. The published short side was not tested (shorts unproven). 12 variants this run; discount any winner.
| Variant | trades | win % | PF | avg % | ret % | DD % | PF 21-23 / 24-25 | 2025 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|
| PRIMARY R3 | 1121 | 65.2 | 1.23 | 0.28 | 35.7 | 17.6 | 0.93/1.55 | 1.32 | 1.50/.14/.98/1.74/1.32 |
| exit RSI2>50 | 1292 | 64.8 | 1.19 | 0.19 | 26.1 | 13.9 | 0.92/1.49 | 1.28 | 1.25/.11/1.17/1.64/1.28 |
| cap 5 sessions | 1317 | 61.3 | 1.28 | 0.33 | 52.0 | 14.0 | 1.08/1.47 | 1.32 | 1.51/.10/1.28/1.59/1.32 |
| stop 4 ATR | 1154 | 65.5 | 1.21 | 0.26 | 33.6 | 18.2 | 0.94/1.49 | 1.35 | 1.57/.14/.99/1.60/1.35 |
| no SPY gate | 1339 | 66.0 | 1.27 | 0.33 | 54.3 | 11.6 | 1.04/1.60 | 1.44 | 1.50/.80/1.04/1.74/1.44 |
| + vol60>=1.75% | 555 | 66.3 | 1.32 | 0.53 | 33.1 | 11.6 | 0.97/1.70 | 1.29 | 1.61/.18/1.00/2.15/1.29 |
| + breadth>=10% | 842 | 65.0 | 1.07 | 0.09 | 7.4 | 20.9 | 0.88/1.27 | 1.04 | 1.78/.16/.78/1.48/1.04 |
| + vol60>=1.75% + breadth>=10% | 456 | 64.9 | 1.17 | 0.30 | 14.0 | 14.0 | 0.90/1.47 | 1.00 | 1.56/.18/.89/2.03/1.00 |
| RSI(2) < 5 (deeper) | 821 | 65.7 | 1.21 | 0.29 | 25.7 | 11.5 | 1.11/1.29 | 1.09 | 1.73/.22/1.08/1.46/1.09 |
| champion (tilted) reference | 189 | 76.7 | 4.22 | 1.99 | 45.4 | 2.5 | 4.81/3.95 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| champion + R3 PRIMARY (champion first) | 1144 | 66.1 | 1.32 | 0.37 | 51.5 | 16.4 | 0.99/1.67 | 1.42 | 1.68/.19/.95/1.89/1.42 |
| champion + R3 vol+breadth (champion first) | 484 | 66.7 | 1.37 | 0.58 | 31.1 | 10.9 | 0.96/1.87 | 1.11 | 1.64/.22/.89/2.97/1.11 |
Other checks: all 2121 PRIMARY signals average +0.39% per trade before the slot limit; only 109 of them are also champion signals, yet the monthly P&L correlation with the champion is 0.49 (same market-dip days), so it is not a diversifier.
Reading: R3 is a plain RSI(2) pullback with a "three falling RSI days" pattern; on this universe it behaves like the earlier unfiltered RSI(2) sleeves: PF ~1.2, early years (2021-23) at or below 1, 2022 PF 0.10-0.22 in every gated row, drawdowns 11-21% vs the champion's 2.5%. Adding the live vol60 and breadth filters does not rescue it (PF 1.17-1.32). Combined with the champion it takes the free slots with weak trades and cuts PF 4.22 -> 1.32 with DD 2.5 -> 16.4. The "no SPY gate" row looking better (2022 PF 0.80) only reflects that the gated version trades the few 2022 bull-gate days, which were bad; it is not a reason to drop the gate. No variant comes close to the champion's PF or drawdown, so the multiple-comparison discount does not matter here.
Verdict: NOT A PROMOTION CANDIDATE. Nothing added to challenger.py; no live change. Idea CLOSED (Connors R3).
Next run: own idea (B).

## 2026-12-08 (run 167, daily round) - signal-day lower and upper shadow (intraday rejection of the low / high) as conditioners of the live setup (own idea; no shadow/hammer feature in the log; run 30 tested lower-low, inside day, body, range). Script: lab_shadow.py
Rules: live vol60>=1.75% + zreg20<-1.5 trades (breadth>=10%, weakest-peer rank, flat size, hold 7, stop 4 ATR, 10% x 12), split by lower shadow (min(o,c)-low)/range and upper shadow (high-max(o,c))/range terciles. Pre-registered: pick on 2021-23 PF, confirm on 2024-25, 2026 not used. 4 skip rules.
| Variant | n | PF | Return % | 21-23 PF | 24-25 PF |
|---|---|---|---|---|---|
| reference | 243 | 4.29 | 63.3 | 2.99 | 5.59 |
| skip top-third lower shadow (early pick) | 156 | 3.92 | 33.7 | 3.92 | 3.08 |
| skip bottom-third lower shadow | 183 | 3.69 | 38.3 | 1.91 | 5.80 |
| skip bottom-third upper shadow (early pick) | 170 | 3.59 | 34.5 | 3.41 | 4.87 |
| skip top-third upper shadow | 186 | 4.02 | 44.1 | 2.27 | 6.40 |
Verdict: REJECTED. Both early-period picks reverse on 2024-25 and every skip rule loses 30-47% of return; the direction flips between halves, so the effect is noise. Not added to challenger.py. Live files untouched. Test: tests/test_lab_shadow.py.

## 2026-12-08 (run 168) - McClellan breadth oscillator and summation index (built from the universe's advances/declines) as size tilt and skip filter of the live setup, plus a SPY next-week diagnostic (web idea; run 167 was own; no McClellan entry in the log before). Scripts: lab_mcclellan.py (pre-registered rows), lab_mcclellan2.py (post-hoc robustness)
Sources: https://www.cxoadvisory.com/technical-trading/testing-the-mcclellan-oscillator-and-summation-index (fetched: NYSE A/D 1965-2012 vs SPY 1993-2012; no useful prediction; oscillator vs next-5d return correlation -0.08, i.e. faintly contrarian; "buy above zero" signals did WORSE than sell periods). Search hits only, not fetched: https://sentimentrader.com/blog/the-mcclellan-indicators-join-the-breadth-parade , https://capital.com/en-gb/learn/technical-analysis/mcclellan-oscillator . Prior from the web was negative; tested as a contrarian (oversold) conditioner, which fits our mean-reversion setup.
Rules: RANA = (advancers - decliners)/(advancers + decliners) x 1000 over cached universe stocks (close vs prior close); oscillator = EMA19 - EMA39 of RANA (alpha 0.10 / 0.05); summation = running sum. Live setup = challenger.live_like (all live filters incl. breadth>=10%, vol60, zreg, weakest-peer rank, live size tilt), 10% x 12, 4/day. PRIMARY fixed before the first run: extra size factor 1.25x if oscillator < 0 on the signal day else 0.75x, multiplied with the live tilt and clipped 0.5-1.5x. Entries 2021-2025 only; 2026 sealed; data through 2026-12-02 (so "L12" = the 2025-12 trades only, tiny n). 81% of live signals already have oscillator < 0 (median -30). Early-period (2021-23) terciles of the oscillator on signals: -47 / -19.
Pre-registered rows (lab_mcclellan.py):
| Variant | trades | win % | PF | ret % | DD % | L12 n/PF | PF 21-23/24-25 | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| champion (live tilt) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 12/13.9 | 4.81/3.95 | 7.63/0.2/3.95/12.19/2.02 |
| PRIMARY tilt 1.25x if osc<0 else 0.75x | 189 | 76.7 | 4.16 | 50.6 | 3.0 | 12/16.31 | 4.49/4.0 | 7.66/0.33/3.32/12.64/2.07 |
| tilt 1.25x if osc in early bottom third | 189 | 76.7 | 4.59 | 42.3 | 1.8 | 12/13.9 | 4.78/4.49 | 8.91/0.2/3.38/11.82/2.34 |
| skip osc in early top third (> -19) | 131 | 80.9 | 7.88 | 40.8 | 1.3 | 3/5.91 | 9.47/7.14 | 89.87/-/5.0/11.87/4.48 |
| skip summation index < 0 | 189 | identical to champion (the summation index never goes negative on this survivor universe; useless as built) |
| placebo tilt 1.25x if osc>=0 | 189 | 76.7 | 3.91 | 33.9 | 2.2 | 12/11.33 | 4.15/3.79 | 6.16/0.12/3.75/11.47/1.91 |
SPY next-5-session mean return by oscillator quintile 2021-25 (low -> high): +0.68 / +0.35 / -0.04 / -0.05 / +0.40 % (U-shaped; only the most oversold fifth stands out).
Post-hoc robustness (lab_mcclellan2.py; 13 more variants, so 18 total this run):
| Variant | trades | win % | PF | ret % | DD % | L12 n/PF | PF 21-23/24-25 | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| skip osc > 0 | 164 | 79.3 | 4.32 | 43.3 | 2.9 | 8/22.7 | 5.63/3.84 | 12.55/-/3.39/14.73/1.89 |
| skip osc > -10 | 157 | 80.9 | 6.10 | 46.8 | 2.5 | 7/22.65 | 7.46/5.53 | 12.73/-/4.96/13.72/3.12 |
| skip osc > -15 | 144 | 80.6 | 6.48 | 43.3 | 1.9 | 3/5.91 | 7.44/6.0 | 12.73/-/4.96/13.24/3.21 |
| skip osc > -25 | 127 | 80.3 | 7.88 | 40.8 | 1.3 | 3/5.91 | 9.68/7.03 | 93.71/-/5.0/11.87/4.31 |
| skip osc > -30 | 116 | 79.3 | 9.03 | 38.4 | 0.9 | 3/5.91 | 9.25/8.88 | 90.44/-/4.73/10.51/7.29 |
| skip osc > -40 | 91 | 79.1 | 9.23 | 31.2 | 0.4 | 3/5.91 | 10.2/8.77 | 97.07/-/2.35/9.98/7.54 |
| tilt 0.75x if osc>-19 else 1.25x | 189 | 76.7 | 4.66 | 48.2 | 1.8 | 12/11.72 | 4.98/4.49 | 9.49/0.2/3.58/11.62/2.42 |
| tilt 0.5x if osc>-19 else 1.25x | 189 | 76.7 | 4.91 | 46.6 | 1.6 | 12/9.54 | 4.91/4.91 | 9.47/0.14/3.52/11.09/2.75 |
| skip summation 20d change > 0 | 89 | 75.3 | 7.06 | 29.3 | 1.0 | 2/5.29 | 4.38/9.75 | 9.74/-/0.59/15.22/6.55 |
| skip RSI2-breadth < 15% (for comparison) | 166 | 78.9 | 5.92 | 47.2 | 1.8 | 12/15.74 | 5.64/6.09 | 11.31/0.43/4.15/11.97/3.65 |
| skip RSI2-breadth < 20% | 140 | 80.7 | 6.31 | 40.8 | 1.8 | 11/15.71 | 9.14/5.21 | 95.47/0.43/5.29/8.05/3.91 |
| same count as breadth<20% but lowest osc | 153 | 81.7 | 6.93 | 47.6 | 1.9 | 7/22.65 | 7.46/6.66 | 12.73/-/4.96/13.69/3.95 |
Correlation of oscillator with the live RSI2-breadth on signal days: -0.56.
Reading: the pre-registered PRIMARY fails (PF 4.16 < 4.22; it adds return only by sizing up almost every trade, since 81% of signals already have osc < 0). The real effect is in the deep tail: requiring a more oversold market raises PF smoothly and in BOTH halves (21-23 and 24-25) as the threshold deepens, cuts DD, removes all 2022 trades, and the placebo (size up when osc >= 0) is worst, so the direction is real. But it is the same smooth PF-for-return trade-off that run 99 found for a stricter RSI2-breadth filter (breadth 15-20%: higher PF, fewer trades, failed the bar because it lost in 2023/2024/2026), and at matched trade counts the oscillator and a stricter breadth are about equal (osc slightly better at the 20% match, worse at 15%). "skip osc > -10" is the only row that passes every promotion test on 2021-25 (PF 6.10, ret 46.8 vs 45.4, DD equal, better in 2021/23/24/25, L12 7 trades PF 22.7), but it was picked after seeing 7 thresholds, its return edge (+1.4 pts) is noise-sized, and the same-family breadth-15% filter already failed on 2026 in run 99. With 18 variants this run, treat it as a hypothesis, not a finding.
Verdict: NOT A PROMOTION CANDIDATE. Nothing added to challenger.py; no live change. WATCH: "skip live signals when the universe McClellan oscillator > -10" (or, equivalently, a stricter washout requirement). Follow-up for a later run: ONE-TIME 2026 check of exactly that rule (no re-tuning) against the champion, like runs 133/135; if it beats the champion on 2026 PF and return, then add it to challenger.py for weekly tracking. Tests: tests/test_lab_mcclellan.py.
Next run: own idea (B).

## 2026-12-08 (run 169) - ONE-TIME 2026 check of run 168's watch item "skip live signals when the universe McClellan oscillator > -10" (own idea / pre-registered follow-up; run 168 was web; no web source this run). Script: lab_mcclellan26.py
Rules (exactly run 168's, no re-tuning): oscillator = EMA19 - EMA39 of ratio-adjusted net advances over the cached universe; skip a live signal if oscillator > -10 on the signal day; everything else = challenger.live_like + live size tilt (stack3cap), 10% x 12, 4/day. Pass rule fixed in the script before 2026 was looked at: INCONCLUSIVE if < 8 of 2026's signals are skipped; PASS only if the kept list beats the champion on 2026 portfolio PF AND return; else FAIL. Data through 2026-12-02. 1 variant tested (the pre-registered one), so no multiple-comparison discount beyond run 168's 18.
| Variant | trades | win % | PF | ret % | DD % | L12 n/PF | PF 21-23 / 24-25 | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| reproduction 2021-25 champion | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 12/13.9 | 4.81/3.95 | 7.63/0.2/3.95/12.19/2.02 |
| reproduction 2021-25 skip osc > -10 | 157 | 80.9 | 6.10 | 46.8 | 2.5 | 7/22.65 | 7.46/5.53 | 12.73/-/4.96/13.72/3.12 |
| 2026 champion (tilted) | 65 | 75.4 | 4.09 | 15.8 | 1.1 | - | - | 2026 only |
| 2026 skip osc > -10 | 45 | 82.2 | 7.67 | 14.5 | 0.7 | - | - | 2026 only |
| full 2021-2026 champion (informational) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | - | - | - |
| full 2021-2026 skip osc > -10 (informational) | 201 | 81.1 | 6.41 | 67.7 | 2.5 | - | - | - |
2026 skipped signals: 34 (before slot limits), average +1.11% per trade, win 67.6%.
Reading: the out-of-sample year repeats run 168's pattern exactly: a higher PF and win rate with fewer trades, but the skipped signals are still profitable (+1.11% average), so cutting them gives up return (14.5% vs 15.8% in 2026; 67.7% vs 68.0% over 2021-26). This is the same PF-for-return trade-off as the stricter RSI2-breadth filter (run 99); there is no evidence the oscillator removes losing trades, only weaker winners. The pre-registered rule required both PF and return, so it fails.
Verdict: FAIL (pre-registered). NOT A PROMOTION CANDIDATE. Nothing added to challenger.py; no live change. Watch item CLOSED (McClellan oscillator skip filter). Note for the improvement round: if Ori ever prefers smoother returns over total return (higher PF, lower DD at equal capital), "oscillator <= -10" or a stricter breadth washout is the family to revisit, but neither raises return.
Test: tests/test_lab_mcclellan26.py (locks the pre-registered verdict rule).
Next run: web idea (A).

## 2026-12-08 (run 170) - Larry Williams "Oops!" gap-reversal entry on single stocks (gap open below the prior low, buy stop back at the prior low): long-only sleeve and combined with the champion (web idea; run 169 was own; no "Oops"/Larry Williams entry in the log; nearest earlier tests: run 5 gap-down-then-close-above-open bought at the CLOSE, run 67 signal-day gap as conditioner). Script: lab_oops.py (`posthoc` = post-hoc rows)
Sources (fetched, claims unverified): https://ungeracademy.com/?p=7737 (DAX futures 2010-2025, long side stronger, equity curve falling since late 2022; no costs stated); https://cn.tradingview.com/script/7Gqs0Sqn-Larry-Williams-Oops-Strategy (rules: prior bar bearish, open beyond prior low, buy stop at prior low, exit at session close). Search hits only: https://roguequant.substack.com/p/i-backtested-larry-williams-trading , https://oxfordstrat.com/?p=4503 .
Rules (PRIMARY fixed before the first run): prior bar bearish (close < open), stock close[i-1] > SMA200, SPY close[i-1] > SPY SMA200; day i opens below the prior low AND its high reaches the prior low; buy at the prior low x (1+0.05%); exit at the first later open above the entry ("first profitable open", Williams), else at the close of session i+5; no stop; 0.05%/side; 10% x 12, 4/day, deeper gap (in ATR14) first. Entries 2021-2025; 2026 sealed; data through 2026-12-02. Caveat: opens come from the cached IEX-feed bars, which can misstate the true opening print. 9 pre-registered + 6 post-hoc = 15 variants this run; discount any winner.
| Variant | trades | win % | PF | avg % | ret % | DD % | PF 21-23 / 24-25 | 2025 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|
| PRIMARY oops, first profitable open, cap 5 | 2195 | 73.2 | 1.14 | 0.11 | 25.8 | 12.1 | 1.02/1.26 | 1.39 | 1.25/.67/1.00/1.16/1.39 |
| exit same-day close (published day trade) | 2357 | 47.1 | 0.76 | -0.13 | -26.7 | 27.0 | 0.78/0.74 | 0.83 | .77/.62/.82/.66/.83 |
| champion-style exit (close > prior high, cap 7) | 1967 | 64.7 | 1.12 | 0.14 | 29.7 | 13.9 | 1.09/1.16 | 1.31 | 1.25/.64/1.11/1.04/1.31 |
| no bearish-prior-bar condition | 2438 | 73.5 | 1.13 | 0.11 | 28.0 | 11.4 | 1.05/1.22 | 1.16 | 1.24/.65/1.06/1.28/1.16 |
| gap >= 0.5 ATR below prior low | 309 | 79.0 | 1.50 | 0.36 | 11.7 | 4.2 | 1.57/1.45 | 1.17 | 2.21/1.12/1.47/1.88/1.17 |
| no SPY gate | 2650 | 73.8 | 1.10 | 0.09 | 24.6 | 16.7 | 1.06/1.16 | 1.16 | 1.25/1.01/1.01/1.16/1.16 |
| no SMA200 trend filter | 2568 | 73.3 | 1.10 | 0.08 | 22.9 | 13.3 | 1.07/1.13 | 1.17 | 1.17/.56/1.18/1.10/1.17 |
| champion (tilted) reference | 189 | 76.7 | 4.22 | 1.99 | 45.4 | 2.5 | 4.81/3.95 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| champion + oops PRIMARY (champion first) | 2221 | 73.8 | 1.28 | 0.22 | 60.5 | 10.0 | 1.11/1.46 | 1.47 | 1.42/.70/1.05/1.45/1.47 |
| post hoc: gap >= 0.25 ATR | 929 | 74.1 | 1.28 | 0.20 | 19.8 | 8.9 | 0.98/1.70 | 1.68 | 1.39/.54/.99/1.71/1.68 |
| post hoc: gap >= 0.75 ATR | 90 | 76.7 | 1.20 | 0.18 | 1.6 | 3.2 | 3.87/0.87 | 0.54 | 32.5/.18/2.49/1.41/.54 |
| post hoc: gap >= 1.0 ATR | 38 | 81.6 | 1.43 | 0.38 | 1.4 | 1.7 | 425/1.04 | 1.02 | 140/-/-/1.06/1.02 |
| post hoc: gap >= 0.5 ATR, champion-style exit | 306 | 64.7 | 1.32 | 0.39 | 12.2 | 5.6 | 1.26/1.38 | 1.21 | 1.52/.33/1.72/1.58/1.21 |
| post hoc: gap >= 0.5 ATR, no SPY gate | 389 | 78.7 | 1.36 | 0.29 | 11.7 | 7.9 | 1.63/1.18 | 0.88 | 2.21/1.52/1.53/1.88/.88 |
| post hoc: champion + oops gap>=0.5 ATR (champion first) | 472 | 78.4 | 2.32 | 0.92 | 53.9 | 5.9 | 2.16/2.41 | 1.60 | 3.93/.78/1.75/4.23/1.60 |
Other checks: all 4658 PRIMARY signals average +0.24% per trade (win 76.4%) before slot limits; monthly P&L correlation with the champion 0.25 (PRIMARY) / 0.18 (gap >= 0.5 ATR); only 7 of 401 gap>=0.5 ATR signals are also champion entries, so it is a genuinely different entry.
Reading: the published rule (buy the recovery to the prior low, sell at the close) LOSES on US single stocks 2021-25 (PF 0.76 every year below 1), matching the DAX source's own finding that the day-trade edge has decayed. Holding to the first profitable open turns it into a high-win-rate (73%), thin-edge reversion (+0.11% per taken trade, PF 1.14, 2022 PF 0.67, 2023 PF 1.00) with 12% drawdown. The only good-looking row, gap >= 0.5 ATR (PF 1.50, all years > 1 incl. 2022), fails its own robustness check: 0.25 ATR (PF 1.28, 2021-23 < 1), 0.75 ATR (PF 1.20, 2025 PF 0.54) and 1.0 ATR (38 trades) do not rise with gap depth, so 0.5 is a lucky threshold among 15 variants. Combined with the champion, every version raises total return (53.9-60.5 vs 45.4) only by filling idle slots with weak trades: PF falls 4.22 -> 1.28-2.32, DD rises 2.5 -> 5.9-10.0, and 2025 PF falls 2.02 -> 1.47-1.60. Fails the bar on PF, last 12 months and drawdown.
Verdict: NOT A PROMOTION CANDIDATE. Nothing added to challenger.py; no live change. Idea CLOSED (Larry Williams Oops, long side; short side not tested, shorts unproven). Test: tests/test_lab_oops.py.
Next run: own idea (B).

## 2026-12-08 (run 171) - SHAPE of the pullback: retracement of the prior rally, days since the 20d high, and undercut of the prior swing low as skip filters / size tilt of the live champion (own idea; run 170 was web; no retracement, swing-low or days-since-high feature in the log). Script: lab_retrace.py
Rules (fixed before the first run): on the tilted champion trade list (challenger.live_like, 253 portfolio trades), at the signal bar i: retrace = (H20 - close)/(H20 - Lpre), H20 = highest high of the last 20 sessions (bar kh), Lpre = lowest low of the 40 sessions before kh; age = i - kh; broke = signal-day low < lowest low of sessions i-30..i-6. 6 skip rules (skip low/high tercile of retrace and of age; skip broke / skip held). Pick on 2021-23 PF, confirm on 2024-25; the pick also tried as a 1.25x/0.75x size tilt multiplied into the live tilt and clipped 0.5-1.5x. 2026 not used. Terciles: retrace 0.296/0.392, age 5/8 sessions; only 1% of signals undercut the swing low, so that rule is untestable. 8 variants this run (6 skip + 1 tilt + 1 post-hoc tilt); 10% x 12, 4/day.
| Variant | n | win % | PF | ret % | DD % | L12 PF | 21-23 PF | 24-25 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 4.81 | 3.95 | 7.63/.20/3.95/12.19/2.02 |
| bucket: shallow retrace (low third) | 94 | 81.9 | 8.40 | 25.3 | 0.6 | 5.85 | - | - | 6.85/-/16.48/12.32/3.62 |
| bucket: mid retrace | 106 | 76.4 | 2.73 | 15.9 | 2.7 | 6.56 | - | - | 13.07/.20/2.24/15.86/.94 |
| bucket: deep retrace (high third) | 104 | 74.0 | 3.10 | 23.7 | 3.5 | 3.58 | - | - | 10.24/-/1.09/12.41/1.68 |
| skip shallow retrace | 187 | 74.3 | 3.07 | 38.8 | 3.6 | 4.06 | 3.31 | 2.69 | 8.66/.20/1.98/12.41/1.63 |
| skip deep retrace | 176 | 78.4 | 4.58 | 40.9 | 2.4 | 8.15 | 4.68 | 3.78 | 8.45/.20/4.12/13.01/1.46 |
| skip young pullback (age <= 5) = EARLY PICK | 165 | 73.9 | 3.20 | 33.1 | 2.4 | 2.35 | 5.06 | 3.22 | 6.80/.43/4.22/12.16/1.47 |
| skip old pullback (age > 8) | 181 | 76.8 | 4.16 | 45.8 | 3.4 | 8.11 | 3.70 | 3.27 | 5.90/.36/3.14/13.06/1.70 |
| skip broke swing low | 250 | 76.4 | 4.16 | 67.2 | 2.5 | 4.63 | 4.81 | 3.88 | same as champion |
| TILT on early pick (age > 5 1.25x else 0.75x) | 253 | 76.3 | 3.84 | 64.2 | 3.0 | 3.75 | - | - | 6.52/.25/3.84/12.08/1.93 |
| POST HOC tilt: shallow retrace 1.25x else 0.75x | 253 | 76.3 | 4.34 | 60.0 | 1.9 | 4.54 | 4.93 | 4.22 | 6.97/.20/4.29/11.74/2.06 |
Reading: the pre-registered early pick (skip pullbacks only 0-5 sessions old) edges the 2021-23 reference (PF 5.06 vs 4.81) and reverses on 2024-25 (3.22 vs 3.95); as a tilt it lowers PF, return and L12. Every skip rule cuts return by a third or more. The one interesting pattern is post hoc: signals that gave back less than ~30% of the prior rally have PF 8.4 and win 82% (all years > 3.6), but the mid third is worse than the deep third, so the relation is not monotonic, and as a tilt it buys +0.17 PF and lower DD (1.9) by giving up 8 points of return; 2021 and 2024 PF fall. Chosen after looking, among 8 variants: noise until shown otherwise.
Verdict: REJECTED. Not a promotion candidate (fails return and the pre-registered confirmation). Nothing added to challenger.py; live files untouched. Possible watch item only: "shallow retrace (< 0.30) tilt" - if it is ever retested, use a fresh pre-registration and a holdout; do not re-pick the threshold. Test: tests/test_lab_retrace.py.
Next run: web idea (A).

## 2026-12-08 (run 172) - Tom DeMark "TD Sequential" buy setup (9 consecutive closes below the close 4 bars earlier) on single stocks: long-only sleeve, combined with the champion, and TD count as a size tilt of the champion (web idea; run 171 was own; no TD/DeMark entry in the log before). Script: lab_td.py
Sources (fetched, claims unverified): https://oxfordstrat.com/?p=8760 (TD Sequential on 42 futures 1980-2013, results only as charts, no stated PF/win rate); https://abouttrading.substack.com/p/technical-pattern-recognition-tom (setup definition; calls TD9 a warning signal, no backtest). Search hits only: https://www.wealth-lab.com/Strategy/RunBacktestPublished?strategyID=37 , https://oxfordstrat.com/indicators/td-sequential-3/ .
Rules (PRIMARY fixed before the first run): count[i] = consecutive bars with close < close 4 bars earlier; signal when count[i] == 9 (completion bar only); perfection min(low[i], low[i-1]) <= min(low[i-2], low[i-3]); stock close > SMA200 and SPY close > SMA200 at bar i; buy at the close of bar i; exit first close > prior day's high, else close of i+7; no stop; 0.05%/side; 10% x 12, 4/day, deeper 9-bar drop in ATR first. Tilt (pre-registered): champion x1.25 if TD count at its signal bar >= the median champion count (3, from counts only) else x0.75, multiplied into the live tilt, clipped 0.5-1.5x. Entries 2021-2025; 2026 sealed; data through 2026-12-02. 11 variants this run (all pre-registered, no post-hoc rows).
| Variant | trades | win % | PF | avg % | ret % | DD % | PF 21-23 / 24-25 | 2025 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|
| PRIMARY TD9 perfected, trend + SPY gate | 343 | 60.3 | 0.88 | -0.15 | -5.1 | 11.7 | 0.62/1.19 | 1.39 | 1.33/.19/.44/1.04/1.39 |
| TD9 without perfection | 450 | 61.1 | 0.83 | -0.21 | -9.3 | 15.7 | 0.61/1.11 | 1.08 | 1.01/.13/.57/1.13/1.08 |
| TD9 no stock SMA200 filter | 668 | 61.7 | 0.87 | -0.16 | -10.7 | 21.4 | 0.70/1.06 | 1.53 | 1.30/.43/.54/.82/1.53 |
| TD9 no SPY gate | 409 | 61.6 | 1.05 | 0.06 | 2.0 | 8.1 | 0.87/1.31 | 1.69 | 1.33/.87/.62/1.04/1.69 |
| TD count 7 (earlier), perfected | 690 | 66.5 | 1.02 | 0.02 | 1.2 | 14.1 | 0.95/1.08 | 1.15 | 1.07/.49/.95/1.04/1.15 |
| TD count 13 consecutive (long run) | 131 | 67.9 | 1.37 | 0.32 | 4.2 | 2.3 | 1.23/1.57 | 1.70 | 1.56/.00/1.37/1.52/1.70 |
| champion (tilted) reference | 189 | 76.7 | 4.22 | 1.99 | 45.4 | 2.5 | 4.81/3.95 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| champion + TD9 PRIMARY (champion first) | 494 | 65.6 | 1.50 | 0.54 | 29.7 | 7.5 | 1.11/1.87 | 1.63 | 2.36/.19/.89/2.13/1.63 |
| TILT champion 1.25x if TD count >= 3 else 0.75x | 189 | 76.7 | 3.88 | 1.97 | 44.7 | 3.4 | 4.17/3.74 | 1.96 | 6.55/.20/3.50/12.84/1.96 |
| bucket: champion signals with count >= 3 | 147 | 76.2 | 3.08 | 1.52 | 24.9 | 4.7 | 3.77/2.76 | 1.63 | 6.49/.20/3.18/11.23/1.63 |
| bucket: champion signals with count < 3 | 59 | 67.8 | 3.09 | 1.96 | 12.1 | 2.6 | 3.37/2.99 | 0.86 | 10.89/-/1.31/9.41/.86 |
Other checks: monthly P&L correlation of the TD9 sleeve with the champion 0.26; 0 of 390 TD9 signals are also champion entries (the champion fires on short, sharp pullbacks: median TD count 3 at its signal, only 1% reach 9).
Reading: the completed, perfected TD buy setup LOSES on US single stocks 2021-25 (PF 0.88; 2022 0.19, 2023 0.44) - nine slow lower closes are a grinding downtrend, not a washout, and the reversion bounce is too weak. Dropping perfection or the trend filter is worse; only the no-SPY-gate row (PF 1.05) and the 13-in-a-row row (PF 1.37, 131 trades, 2022 PF 0.00, +4% in 5 years) get above 1, both far below the champion and the latter a best-of-11 pick. Combining with the champion fills idle slots with losers (PF 4.22 -> 1.50, return 45 -> 30, DD 2.5 -> 7.5). As a tilt the TD count lowers PF and 2021-23 PF; longer down-runs at the champion signal are not better.
Verdict: REJECTED. Not a promotion candidate; nothing added to challenger.py; live files untouched. Idea CLOSED (TD Sequential setup 9 / count as sleeve or tilt; the 13-bar countdown was not tested). Test: tests/test_lab_td.py.
Next run: own idea (B).

## 2026-12-08 (run 173) - the stock's CORRELATION WITH SPY (60d and 250d daily returns, signal day excluded) as skip filter / size tilt of the live champion (own idea; run 172 was web; no stock-vs-SPY correlation / R^2 feature in the log: run 42 was correlation between open positions, beta runs mixed correlation with volatility). Script: lab_spycorr.py
Hypothesis: a dip in a stock that normally moves with the market is market-driven and reverts; a dip in a stock that moves on its own is stock-specific news that may persist.
Rules (fixed before the first run): on the tilted champion trade list (challenger.live_like), rho60 / rho250 = Pearson correlation of the stock's and SPY's daily close-to-close returns over sessions i-N..i-1 (dates aligned, >= 90% coverage). 4 skip rules (skip low / high tercile of rho60 and rho250), picked on 2021-23 PF, confirmed on 2024-25; the pick then tried as a 1.25x/0.75x size tilt multiplied into the live tilt and clipped 0.5-1.5x. 2026 not used for the choice. Terciles rho60 0.392/0.573, rho250 0.455/0.596. 239 of 253 champion portfolio trades have both features (short history for the rest), so the reference below is the 239-trade subset. 5 variants this run (4 skip + 1 tilt); 10% x 12, 4/day.
| Variant | n | win % | PF | ret % | DD % | L12 PF | 21-23 PF | 24-25 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|
| champion (tilted, subset with features) | 239 | 76.2 | 4.22 | 64.9 | 2.5 | 4.52 | 5.26 | 3.95 | 18.64/.20/3.95/12.19/2.02 |
| bucket: rho60 low third | 86 | 70.9 | 2.12 | 9.5 | 4.7 | 3.09 | - | - | 43.99/.00/2.36/26.14/.27 |
| bucket: rho60 mid | 94 | 73.4 | 5.29 | 27.5 | 1.6 | 4.16 | - | - | 40.85/.00/1.66/9.06/18.49 |
| bucket: rho60 high third | 84 | 82.1 | 4.46 | 19.4 | 2.2 | 5.50 | - | - | 4.51/-/8.97/24.68/2.05 |
| bucket: rho250 low third | 89 | 71.9 | 3.27 | 15.8 | 2.2 | 4.27 | - | - | 72.49/.00/.60/6.10/.31 |
| bucket: rho250 high third | 81 | 82.7 | 7.92 | 22.1 | 0.9 | 9.19 | - | - | .28/-/8.49/8.05/9.97 |
| skip low rho60 | 164 | 78.7 | 4.98 | 48.8 | 2.3 | 4.81 | 4.56 | 5.73 | 9.22/.36/4.23/11.41/3.43 |
| skip high rho60 | 172 | 71.5 | 3.32 | 37.6 | 3.4 | 3.46 | 3.69 | 3.27 | 58.39/.00/1.71/10.29/1.36 |
| skip low rho250 = EARLY PICK | 156 | 78.2 | 4.16 | 41.0 | 2.6 | 5.02 | 5.04 | 4.01 | 8.96/-/4.46/16.75/2.07 |
| skip high rho250 | 162 | 72.2 | 3.35 | 36.2 | 4.2 | 3.81 | 4.04 | 2.89 | 70.30/.00/1.29/11.38/.53 |
| TILT early pick (rho250 > 0.455 1.25x else 0.75x) | 239 | 76.2 | 4.19 | 66.7 | 3.0 | 4.54 | 4.76 | 4.13 | 14.56/.33/3.71/12.86/2.17 |
Reading: in the early years NO skip rule beats the early reference (best 5.04 vs 5.26), so the pre-registered selection fails before confirmation; low-correlation signals were the best ones in 2021 (PF 44-72) and the worst in 2023-25. Over the whole period the hypothesis direction does show (high-correlation signals win 82-83% vs 71-72%; rho250 high third PF 7.9), which is the familiar "2024-25 favours semis/tech that move with the index" pattern from run 41, not a stable effect. Every skip rule cuts return by 16-29 points; the tilt is flat (PF 4.22 -> 4.19, ret +1.8, DD 2.5 -> 3.0) and lowers 2021-23 PF.
Verdict: REJECTED. Not a promotion candidate; nothing added to challenger.py; live files untouched. Idea CLOSED (stock-vs-SPY return correlation, 60d/250d, as skip or tilt). Test: tests/test_lab_spycorr.py.
Next run: web idea (A).

## 2026-12-09 (run 174) - TREND STRENGTH / CHOPPINESS: Wilder ADX(14) of the stock, Kaufman efficiency ratio ER20, and SPY's ADX(14) as skip filters / size tilt of the live champion (web idea; run 173 was own; no ADX / efficiency-ratio / choppiness feature in the log before). Script: lab_adx.py (`posthoc` argument = post-hoc rows)
Sources (unverified, contradictory hypotheses): https://algotr.substack.com/p/stop-trading-in-chop-start-using (ADX14 as a regime filter: low ADX = range-bound "noise dominates"; results only for a breakout model, metric unstated, mostly paywalled) and https://quantifiedstrategies.substack.com/p/rsi-and-adx-trading-strategies-backtest (fetched; no usable ADX rules). Chop-favours-reversion says skip HIGH ADX; Connors-style "pullback in a strong trend" says skip LOW ADX. Both directions were tested.
Rules (fixed before the first run): on the tilted champion trade list (challenger.live_like), adx = Wilder ADX(14) of the stock at the signal bar; er20 = |c[i]-c[i-20]| / sum of |daily close changes| over the 20 bars; sadx = SPY Wilder ADX(14) on the signal date. 6 skip rules (skip low / high tercile of each), picked on 2021-23 PF, confirmed on 2024-25; the pick then tried as a 1.25x/0.75x size tilt multiplied into the live tilt, clipped 0.5-1.5x. 2026 not used for the choice. All 253 champion portfolio trades have the features. Terciles: adx 25.3/34.6, er20 0.080/0.187, sadx 17.6/27.1. 7 pre-registered variants + 3 post-hoc = 10 this run; 10% x 12, 4/day.
| Variant | n | win % | PF | ret % | DD % | L12 PF | 21-23 PF | 24-25 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 4.81 | 3.95 | 7.63/.20/3.95/12.19/2.02/4.05 |
| bucket: stock ADX low third | 105 | 71.4 | 2.31 | 13.0 | 1.8 | 1.51 | - | - | 3.63/.00/1.30/24.49/1.83/1.08 |
| bucket: stock ADX mid | 101 | 81.2 | 7.38 | 32.1 | 1.2 | 9.06 | - | - | 105/.00/27.6/8.27/2.73/8.13 |
| bucket: stock ADX high third | 75 | 73.3 | 3.22 | 14.8 | 3.7 | 6.79 | - | - | 15.8/-/5.14/10.5/.98/7.16 |
| bucket: SPY ADX low third | 95 | 67.4 | 2.50 | 13.1 | 1.9 | 3.22 | - | - | .76/-/3.43/-/2.62/2.34 |
| skip low stock ADX = EARLY PICK | 163 | 76.7 | 4.70 | 47.3 | 4.1 | 8.27 | 10.78 | 2.85 | 31.3/.43/7.55/8.71/1.41/7.89 |
| skip high stock ADX | 196 | 77.0 | 4.16 | 48.2 | 2.7 | 4.19 | 4.11 | 4.63 | 6.22/.00/3.61/12.75/2.32/3.61 |
| skip low ER20 | 180 | 76.1 | 3.63 | 39.4 | 3.5 | 5.67 | 4.19 | 2.60 | 7.55/.20/3.53/9.88/.80/5.48 |
| skip high ER20 | 191 | 77.0 | 3.88 | 51.3 | 3.7 | 3.90 | 5.86 | 3.46 | 7.30/.97/5.41/15.81/1.76/3.31 |
| skip low SPY ADX | 161 | 82.0 | 5.95 | 49.8 | 2.4 | 7.08 | 10.54 | 4.60 | 93.4/.00/4.99/11.83/1.65/7.08 |
| skip high SPY ADX | 189 | 74.1 | 3.82 | 41.9 | 2.0 | 3.59 | 4.55 | 4.03 | 6.96/.20/3.78/8.98/2.30/2.98 |
| TILT on early pick (stock ADX > 25.3 1.25x else 0.75x) | 253 | 76.3 | 4.07 | 69.0 | 3.5 | 5.11 | 4.92 | 3.45 | 8.55/.25/3.83/10.99/1.74/4.64 |
| POST-HOC tilt SPY ADX > 17.6 | 253 | 76.3 | 4.29 | 71.2 | 3.0 | 4.69 | 5.02 | 3.96 | 9.65/.12/3.74/12.20/1.83/4.32 |
| POST-HOC skip SPY ADX <= 15 | 202 | 79.2 | 5.10 | 59.2 | 2.4 | 4.58 | - | - | 94.6/.20/4.85/12.19/2.00/4.66 |
| POST-HOC skip SPY ADX <= 20 | 129 | 82.2 | 5.41 | 38.3 | 2.4 | 5.98 | - | - | 52.7/-/5.41/14.36/1.52/5.98 |
Reading: the pre-registered early pick (skip low stock ADX, the Connors "strong-trend pullback" direction) doubles 2021-23 PF (10.8 vs 4.8) and then FAILS confirmation (2024-25 PF 2.85 vs 3.95; 2025 1.41 vs 2.02); its tilt lowers PF (4.17 -> 4.07) and raises DD 2.5 -> 3.5. The "chop helps reversion" direction (skip high ADX / high ER20) does nothing useful either. The stock-ADX buckets are non-monotone (mid third best), i.e. noise around a flat relation. Post-hoc, the SPY-ADX runner-up (skip signals when SPY ADX is in its low third) passes both halves, but: it was chosen after seeing the results among 6 rules, almost all of its lift is 2021 (PF 93 on a handful of trades), 2024 and 2025 are slightly WORSE than the champion, and it cuts return 68 -> 50. The threshold variants keep the same shape (<=15: PF 5.1 but return 59, 2024/2025 equal; <=20: return 38). The SPY-ADX tilt is a rounding error (+0.12 PF, +3.2 return, DD +0.5).
Verdict: REJECTED. No variant beats the champion on PF, return, last 12 months and the non-2022 years together; not a promotion candidate; nothing added to challenger.py; live files untouched. Idea CLOSED (ADX14 / efficiency ratio of the stock and SPY ADX14 as skip or tilt). Weak watch note only: "SPY ADX(14) <= 15 at the signal" marks lower-quality signals mostly through 2021; do not re-test unless a new year of data changes 2024-26. Test: tests/test_lab_adx.py.
Next run: own idea (B).

## 2026-12-09 (run 175) - VOLATILITY OF VOLATILITY of the stock and of SPY (how unstable the 20d volatility has been) as skip filters / size tilt of the live champion (own idea; run 174 was web; no vol-of-vol feature in the log: runs 8/9/12/29/65/87 used vol levels or short/long vol ratios only). Script: lab_volvol.py
Hypothesis: a stock with stable volatility has a well-defined normal range, so a deep zreg20 dip is an overreaction that reverts; a stock whose volatility jumps around has news-driven dips that persist. Market version: unstable SPY volatility (VVIX-like proxy) = stress.
Rules (fixed before the first run): on the tilted champion trade list (challenger.live_like), vov = coefficient of variation (stdev/mean) of the stock's rolling 20-session return stdev sampled at the 100 window ends i-100..i-1 (signal day excluded); svov = the same for SPY on the signal date. 4 skip rules (skip low / high tercile of vov and svov), picked on 2021-23 PF, confirmed on 2024-25; the pick then tried as a 1.25x/0.75x size tilt multiplied into the live tilt, clipped 0.5-1.5x. 2026 not used for the choice. All 253 champion portfolio trades have both features. Terciles vov 0.218/0.286, svov 0.198/0.249. 5 variants this run (4 skip + 1 tilt); 10% x 12, 4/day.
| Variant | n | win % | PF | ret % | DD % | L12 PF | 21-23 PF | 24-25 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 4.81 | 3.95 | 7.63/.20/3.95/12.19/2.02/4.05 |
| bucket: stock vov low third | 86 | 77.9 | 2.99 | 16.7 | 3.4 | 3.00 | - | - | 46.7/-/1.70/78.7/1.62/2.48 |
| bucket: stock vov mid | 89 | 70.8 | 3.63 | 18.6 | 2.2 | 3.26 | - | - | 13.3/-/3.13/8.59/1.20/2.91 |
| bucket: stock vov high third | 99 | 77.8 | 3.68 | 19.9 | 2.4 | 8.06 | - | - | 3.76/.20/6.31/10.92/1.43/7.45 |
| bucket: SPY vov low third | 65 | 75.4 | 3.99 | 8.4 | 1.5 | 1.98 | - | - | .80/-/1.96/18.96/-/1.98 |
| bucket: SPY vov high third | 100 | 80.0 | 5.65 | 32.6 | 2.4 | 10.09 | - | - | 131/.20/-/8.26/3.06/8.24 |
| skip low stock vov | 182 | 74.2 | 3.60 | 41.0 | 3.8 | 4.74 | 4.48 | 2.92 | 5.87/.20/4.26/9.39/1.26/4.38 |
| skip high stock vov | 166 | 75.3 | 3.85 | 40.3 | 4.4 | 3.80 | 4.47 | 3.96 | 18.89/-/2.44/13.61/1.80/3.30 |
| skip low SPY vov = EARLY PICK | 190 | 76.3 | 4.18 | 55.2 | 2.5 | 4.80 | 7.56 | 3.27 | 9.00/.20/8.52/10.19/2.02/4.29 |
| skip high SPY vov | 154 | 74.0 | 3.32 | 27.0 | 1.8 | 3.29 | 3.41 | 3.39 | 2.31/-/3.95/25.47/.57/3.20 |
| TILT on early pick (SPY vov > 0.198 1.25x else 0.75x) | 253 | 76.3 | 3.92 | 72.0 | 3.0 | 4.42 | 4.69 | 3.58 | 7.25/.20/3.83/11.29/1.99/3.92 |
Reading: the stock-level hypothesis has no support: neither skip rule beats the early reference (4.48/4.47 vs 4.81), and the buckets are flat (PF 3.0-3.7, no monotone pattern). The market-level early pick (skip signals when SPY's volatility has been unusually STABLE) lifts 2021-23 PF to 7.56, but that lift is 2023 alone (8.52 vs 3.95), and it FAILS confirmation (2024-25 PF 3.27 vs 3.95; 2024 10.19 vs 12.19); over the full period it is a wash on PF (4.18 vs 4.17) and costs 13 points of return. The tilt lowers PF (4.17 -> 3.92), the last 12 months (4.52 -> 4.42) and raises DD 2.5 -> 3.0 for +4 return. The "high SPY vov third" bucket (PF 5.65) is mostly 2021 (PF 131 on a few trades) and is the same calm-vs-stressed-market pattern that runs 38/40/115 already rejected. With 5 variants tried, nothing survives a multiple-comparison discount.
Verdict: REJECTED. Not a promotion candidate; nothing added to challenger.py; live files untouched. Idea CLOSED (stock and SPY vol-of-vol, CV of rolling 20d vol over 100 sessions, as skip or tilt). Test: tests/test_lab_volvol.py.
Next run: web idea (A).

## 2026-12-09 (run 176) - MULTI-HORIZON RANGE POSITION (Williams %R(50) style) and WEEKLY-SAMPLED RSI of the stock, plus SPY's 50-day range position, as skip filters / size tilt of the live champion (web-seeded by search hits only, not fetched, unverified: https://quantpedia.com/testing-an-ai-assisted-research-workflow-for-multi-asset-pullback-strategy-discovery/ , https://algomatictrading.substack.com/p/strategy-9-the-5-day-mean-reversion ; run 175 was own). Script: lab_range.py
Rules (fixed before the first run): on the tilted champion trade list (challenger.live_like), pr50 = (close-lowest low)/(highest high-lowest low) over the last 50 bars; wrsi = RSI over 4 weekly-sampled (every 5th bar) closes ending at the signal bar; spr = SPY pr50 on the signal date. 6 skip rules (skip low / high tercile of each), picked on 2021-23 PF, confirmed 2024-25; pick then tried as 1.25x/0.75x tilt multiplied into the live tilt, clipped 0.5-1.5x. 2026 not used for choice. All 253 trades have features. Terciles: pr50 0.611/0.704, wrsi 49.7/62.2, spr 0.689/0.859. 7 variants; 10% x 12, 4/day.
| Variant | n | win % | PF | ret % | DD % | L12 PF | 21-23 PF | 24-25 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 4.81 | 3.95 | 7.63/.20/3.95/12.19/2.02/4.05 |
| bucket: stock pr50 low / mid / high | 106/108/91 | 73.6/77.8/80.2 | 2.65/3.36/6.61 | 20/19/24 | | 2.35/7.82/5.96 | - | - | high third: 81.9/-/7.18/11.4/1.84/5.44 |
| bucket: weekly RSI low / mid / high | 101/101/97 | 80.2/77.2/71.1 | 4.34/3.05/2.66 | 26/19/14 | | 3.16/3.83/5.05 | - | - | non-monotone |
| bucket: SPY pr50 low / mid / high | 98/98/76 | 69.4/88.8/72.4 | 3.52/13.18/1.37 | 23/38/2.4 | | 3.02/8.72/1.26 | - | - | high: 1.08/0/69/10.5/.37/1.21 |
| skip low stock pr50 | 174 | 78.7 | 5.00 | 42.6 | 2.4 | 8.92 | 6.32 | 3.63 | 8.17/.20/6.87/11.87/1.51/8.29 |
| skip high SPY pr50 = EARLY PICK (SPY within top ~14% of its 50d range) | 189 | 78.3 | 5.58 | 65.0 | 2.4 | 5.53 | 7.15 | 5.38 | 227/-/3.56/13.28/3.08/4.90 |
| skip low SPY pr50 | 165 | 80.6 | 4.55 | 38.5 | 2.4 | 5.78 | 6.38 | 3.08 | 4.26/0/15.95/16.42/1.19/5.90 |
| skip low weekly RSI | 177 | 73.4 | 3.20 | 34.1 | 2.4 | 3.89 | 3.03 | 3.05 | - |
| skip high weekly RSI | 184 | 78.8 | 3.85 | 47.5 | 3.2 | 4.63 | 4.73 | 3.41 | - |
| TILT on early pick (SPY pr50 <= 0.859 1.25x else 0.75x) | 253 | 76.3 | 4.49 | 77.8 | 1.9 | 4.64 | 4.78 | 4.61 | 9.65/.33/3.38/12.16/2.53/4.11 |
Reading: the stock-level features are noise (non-monotone buckets; weekly RSI skip rules lower PF). The market-level feature is the only one with a story: signals taken when SPY already sits at the top of its 50d range (i.e. a pullback in a stock while the index is extended/near highs) are the weak ones (PF 1.37, 76 trades, 2025 PF 0.37); a SPY mid-range band (13.2) is the strong one but is a U-shape and not usable as a rule. The tilt on the early pick beats the champion on PF (4.49 vs 4.17), return (77.8 vs 68.0), DD (1.9 vs 2.5), last 12 months (4.64 vs 4.52), 2021, 2022, 2025 and 2026, but is WORSE in 2023 (3.38 vs 3.95) and level in 2024 (12.16 vs 12.19), so it misses the rule "all but one non-2022 year" (2 of 4 non-2022 years not better). The skip version (PF 5.58) keeps return at 65.0 but 2021 PF 227 is a handful of trades. Same family as the earlier SPY-state tilts (runs 19/20/30/38/40/115: calm/extended-market vs stressed-market), so it is not independent information, and with 7 variants it does not survive a multiple-comparison discount.
Verdict: REJECTED as promotion candidate (fails the year rule; overlaps earlier SPY-state tilts). Nothing added to challenger.py; live files untouched. Weak WATCH note: "SPY in top 14% of its 50d range at the signal" marks weaker signals (PF 1.37, n=76); re-check only after a further year of data. Idea CLOSED (stock %R50 / weekly-sampled RSI; SPY 50d range position as tilt/skip). Test: tests/test_lab_range.py.
Next run: own idea (B).

## 2026-12-09 (run 177) - ULTIMATE OSCILLATOR (Williams 7/14/28) and ELDER FORCE INDEX(2) of the stock, plus SPY's Ultimate Oscillator, as skip filters / size tilt of the live champion (web-seeded by search hit only, not fetched, unverified: https://quantifiedstrategies.substack.com/p/ultimate-oscillator-indicator-trading ; run 176 was web-seeded too, so this run counts as web). Script: lab_uofi.py
Rules (fixed before the first run): on the tilted champion trade list (challenger.live_like), uo = 100*(4*A7+2*A14+A28)/7, Ak = sum(close - min(low, prior close)) / sum(true range) over k bars; fi = 2-day EMA of (close change x volume) over the last 10 bars, divided by (50d mean volume x close); suo = SPY uo on the signal date. 6 skip rules (skip low / high tercile of uo, fi, suo), picked on 2021-23 PF, confirmed 2024-25; the pick then tried as 1.25x/0.75x tilt times the live tilt, clipped 0.5-1.5x. 2026 not used for the choice. Terciles: uo 40.8/47.4, fi -0.029/-0.014 (negative = selling push), suo 47.8/56.0. 7 variants this run; 10% x 12, 4/day.
| Variant | n | win % | PF | ret % | DD % | L12 PF | 21-23 PF | 24-25 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 4.81 | 3.95 | 7.63/.20/3.95/12.19/2.02/4.05 |
| skip low stock UO | 181 | 76.2 | 5.43 | 51.0 | 1.5 | 6.14 | 4.84 | 6.15 | 7.89/.00/4.26/18.38/2.78/5.29 |
| skip high stock UO | 185 | 76.8 | 3.39 | 42.0 | 2.7 | 3.62 | 4.70 | 3.11 | 6.24/-/3.51/7.72/2.02/3.10 |
| skip low Force Index | 175 | 76.0 | 2.70 | 22.5 | 2.4 | 2.22 | 2.78 | 3.47 | worse |
| skip high Force Index | 192 | 76.6 | 4.31 | 57.3 | 2.8 | 5.52 | 4.95 | 3.78 | 17.21/-/2.32/11.89/1.93/4.94 |
| skip low SPY UO | 166 | 75.9 | 2.66 | 20.0 | 2.6 | 1.97 | 6.32 | 1.92 | worse |
| skip high SPY UO = EARLY PICK (SPY UO > 55.956) | 191 | 78.5 | 5.47 | 69.1 | 2.5 | 5.64 | 6.46 | 5.29 | 12.97/-/4.32/15.40/2.81/4.92 |
| TILT on early pick (1.25x/0.75x, clipped with live tilt) | 253 | 76.3 | 4.36 | 75.7 | 1.9 | 4.60 | 4.36 | 4.57 | 7.15/.33/3.36/12.38/2.49/4.05 |
Bucket PF (low/mid/high third): stock UO 2.4/4.7/4.7; Force Index 4.3/2.6/3.6; SPY UO 6.2/3.9/1.7 (high third mostly 2025: PF 0.27, 25 trades).
Reading: stock-level features are flat/non-monotone (Force Index worse either way; stock UO "skip low" has PF 5.43 but lower return 51 and sits in a U-shaped bucket pattern). The market-level feature is the only monotone one: signals taken while SPY is already overbought on the Ultimate Oscillator (top third, > 55.96) are the weak ones (PF 1.7), skipping them gives PF 5.47 (vs 4.17), return 69.1 (vs 68.0), DD 2.5 (equal), last 12 months PF 5.64 (vs 4.52), and it beats the champion in EVERY non-2022 year (2021 12.97 vs 7.63, 2023 4.32 vs 3.95, 2024 15.40 vs 12.19, 2025 2.81 vs 2.02, 2026 4.92 vs 4.05); 2022 has no trades left (champion PF 0.20), and it passes both the early (6.46 vs 4.81) and late (5.29 vs 3.95) halves. It is the first SPY-state skip to beat the champion on all of PF, return, last 12 months and all non-2022 years at the same time. Caveats: (1) it is the same family as run 176's "SPY at the top of its 50d range" and runs 19/20/30/38/40/115 (extended-market vs washed-out-market), so it is probably the same information, not an independent one; (2) 7 variants this run and ~170 earlier runs of SPY-state features, so the pick is discounted for multiple comparisons; (3) it removes 62 of 253 trades, the return gain is only +1 point (the gain is quality, not quantity: freed slots are not refilled by weaker signals in this sample); (4) the tilt version is weaker than the skip (PF 4.36, 2023 worse); (5) the 2026 numbers are consistent with it (4.92 vs 4.05) but 2026 was not used for the choice.
Verdict: PROMOTION CANDIDATE (weak, family overlap): added to challenger.py as "lab run177: live setup, skip signals when SPY Ultimate Oscillator > 55.956" so the weekly job tracks it; needs 3 consecutive weekly confirmations and a review against runs 176/38/40 before anyone changes the live rules. Live files untouched (rules.yaml, bot.py, mr.py). Test: tests/test_lab_uofi.py. The same-family overlap should be checked next (does UO add anything beyond the SPY 50d range or SPY IBS tilt already live?).
Next run: own idea (B).

## 2026-12-09 (run 178) - is run 177's "skip when SPY Ultimate Oscillator is high" just "SPY is extended"? Overlap and incremental test (own idea / follow-up to the run 177 next-step note; no web source this run). Script: lab_uooverlap.py
Rules (fixed before the first run): on the tilted champion trade list (challenger.live_like, 396 signals, 253 traded), SPY state at the signal date: UO(7/14/28), RSI(14), close/SMA20-1, 50d range position, 20d return. Skip the upper tercile of each (cut taken over all 396 signals; 2026 not used to choose anything, there is no choice, all five are reported). Then Jaccard overlap of the skipped sets with UO's, and incremental tests (skip UO-high on top of each other feature, and the trades UO alone removes). 9 looks this run; 10% x 12, 4/day.
| Variant | n | win % | PF | ret % | DD % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 7.63/.20/3.95/12.19/2.02/4.05 |
| skip high SPY UO (>55.96) = run 177 | 191 | 78.5 | 5.47 | 69.1 | 2.5 | 5.64 | 12.97/-/4.32/15.40/2.81/4.92 |
| skip high SPY RSI14 (>57.2) | 190 | 80.0 | 6.03 | 65.2 | 2.4 | 7.41 | 227/-/3.31/12.87/3.23/6.38 |
| skip SPY close > SMA20 by >0.6% | 184 | 79.3 | 5.67 | 62.3 | 2.5 | 6.93 | 227/-/3.01/12.95/2.94/6.16 |
| skip SPY 50d range position > 0.86 | 189 | 78.3 | 5.58 | 65.0 | 2.4 | 5.53 | 227/-/3.56/13.28/3.08/4.90 |
| skip SPY 20d return > 2.4% | 194 | 76.3 | 5.19 | 60.3 | 2.0 | 5.60 | 10.79/-/2.81/11.90/3.24/4.97 |
Overlap of skipped sets with UO's (Jaccard): RSI14 0.52, close/SMA20 0.50, range position 0.46, 20d return 0.37. Trades that UO alone removes (high UO but not high on the other feature): n 34-42, PF 1.8-2.1 (still above 1, but mostly 0-2 trades per year, so noise). Adding the UO skip on top of any other feature: PF 6.23 vs 6.03 (RSI14), 5.85 vs 5.67 (SMA20 dist), 5.88 vs 5.58 (range), 5.16 vs 5.19 (20d return), with lower return each time (62.1 vs 65.2, 59.5 vs 62.3, 62.8 vs 65.0, 54.6 vs 60.3).
Reading: UO has no special information. Every "SPY already extended / overbought" feature gives the same result (PF 5.2-6.0 vs 4.17, L12 PF 5.5-7.4, better in nearly every non-2022 year), which is one family of evidence, not five confirmations. Run 177's PF 5.47 is not an outlier of the family; RSI14 is nominally higher on PF and L12 but all of them lose or tie the champion on return (60-69% vs 68.0%) because they skip 25-30% of trades that are still profitable at PF ~2-3. UO adds nothing beyond the others (incremental PF change within +-0.4 at lower return). Nothing here is more than the same finding as runs 38/40/176/177: signals taken while SPY is stretched upward are weaker. The 2021 "227" PF is a few tiny losers removed, not meaningful. 2022 has no trades left in any skip row (champion 0.20), so the 2022 improvement is trade removal, as in run 177.
Verdict: NO NEW PROMOTION. Recommendation to the daily round: do not stack several SPY-extension skips; if this family is ever promoted, use ONE simple feature (SPY RSI14 or close/SMA20 are simpler than UO and no worse) as a size tilt, not a hard skip, since hard skips cut return. The run 177 challenger row stays tracked but its "needs review" note should say it is interchangeable with simpler variants. Live files untouched. Test: tests/test_lab_uooverlap.py.
Next run: web idea (A).

## 2026-12-09 (run 179) - Ichimoku distance (Kijun26 and Senkou-B52 proxy) as skip filters of the live setup (own idea; the web search this run returned only generic short-term-reversal pages, nothing new to translate). Script: lab_ichi.py
Rules (fixed before the first run): at the signal bar, kj = (close - Kijun26)/mean 14d true range, sb = (close - SenkouB52)/close (Kijun = midpoint of 26d high/low, SenkouB = midpoint of 52d high/low, unshifted). Skip the low or high tercile of each (4 rules), choose on 2021-23 PF, confirm on 2024-25, 2026 not used. 4 variants tried, 10% x 12, 4/day, on the tilted champion list (396 signals, 253 traded).
| Variant | n | win % | PF | ret % | DD % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 7.63/.20/3.95/12.19/2.02/4.05 |
| skip low kj | 178 | 75.3 | 3.67 | 38.5 | 2.6 | 4.24 | 6.55/.20/3.56/9.60/1.47/3.67 |
| skip high kj | 183 | 77.0 | 3.17 | 39.2 | 4.0 | 4.47 | 10.65/-/2.37/12.20/1.56/3.89 |
| skip low sb (early pick) | 166 | 77.7 | 4.37 | 40.9 | 2.5 | 6.96 | 15.45/.36/3.71/14.10/1.21/6.64 |
| skip high sb | 190 | 74.7 | 3.46 | 40.3 | 3.6 | 3.39 | 5.47/.20/4.42/8.08/2.21/2.82 |
Reading: no feature separates winners from losers consistently (tercile PFs 2.3-4.9 with n about 100, non-monotone for kj). The early pick (skip low sb) wins on 2021-23 (PF 5.51 vs 4.81) but fails confirmation on 2024-25 (3.32 vs 3.95) and every skip rule cuts return from 68% to 38-41%. Its better full-sample PF/L12 (6.96) comes from 2021/2026 small-n years and is within what 4 tries at ~250 trades produce by chance. Ichimoku midpoints also overlap runs 171/176 (range position).
Verdict: REJECTED, no promotion, no challenger row. Live files untouched. Test: tests/test_lab_ichi.py.
Next run: web idea (A), pick something other than a conditioner (new sleeve family).

## 2026-12-09 (run 180) - OVERNIGHT-INTRADAY REVERSAL: buy the biggest overnight losers at the open, sell at the same close; long, hedged and short versions (web idea; no open-to-close strategy in the log before). Script: lab_ovnrev.py
Sources (fetched, claims unverified): https://www.mcgill.ca/desautels/files/desautels/dkw_2016.pdf (Della Corte & Kosowski, US 1993-2014: gross 0.43%/day on S&P 500 stocks long-short, no net-of-cost figures, profit falls to 0.11%/day if trading starts one minute after the open) ; https://www.cxoadvisory.com/technical-trading/overnightintraday-return-reversal-trading/ . Also read, not tested: https://quantpedia.com/testing-an-ai-assisted-research-workflow-for-multi-asset-pullback-strategy-discovery/ (ETF 3-down-days, 1-day hold; overlaps runs 56/127).
Rules (PRIMARY fixed before the first run): single stocks; gap = open/prior close - 1; z = (gap - universe median gap that day) / 60d std of daily returns (through the day before); z <= -1; up to 4/day, lowest z first, 10% each; buy at the open, sell at that day's close; 0.05%/side. Entries 2021-2025; 2026 sealed; data through 2026-12-02 (IEX daily bars). The signal uses the same open it buys at, so even these numbers are an optimistic upper bound. 7 variants (plus cost / data-quality diagnostics).
Last 12m column = calendar 2025 (2026 sealed).
| Variant | n | win % | PF | ret % | DD % | last 12m PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| PRIMARY long z<=-1 | 2293 | 48.6 | 0.91 | -19.3 | 23.2 | 0.86 | .63/1.06/1.01/.86/.86 |
| z<=-2 | 747 | 45.9 | 0.82 | -16.0 | 19.2 | 0.67 | .71/.83/1.14/.78/.67 |
| raw gap, not market-adjusted | 2235 | 48.3 | 0.91 | -19.0 | 22.7 | 0.92 | .61/1.00/1.07/.82/.92 |
| stock and SPY uptrend | 1346 | 47.6 | 0.78 | -24.5 | 28.3 | 0.75 | .50/.66/.95/.88/.75 |
| only days SPY gaps <= -0.5% | 409 | 46.2 | 1.04 | 1.9 | 6.4 | 1.05 | .79/1.17/.91/1.04/1.05 |
| hedged with SPY intraday short | 2293 | 45.1 | 0.77 | -40.0 | 42.8 | 0.74 | .54/.89/.83/.78/.74 |
| SHORT gap-ups z>=+1 | 2193 | 49.2 | 0.88 | -23.5 | 24.8 | 0.93 | .72/1.04/.71/.97/.93 |
| PRIMARY, zero slippage | 2293 | 51.2 | 1.01 | 1.4 | 13.2 | 0.95 | .71/1.16/1.14/.98/.95 |
| PRIMARY, 0.10% per side | 2293 | 46.4 | 0.81 | -35.8 | 38.2 | 0.78 | .55/.97/.90/.75/.78 |
| PRIMARY, liquid half | 1346 | 51.1 | 1.04 | 4.8 | 9.8 | 1.12 | .69/1.09/1.17/.99/1.12 |
| champion (tilted, 2021-25) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| champion first + PRIMARY, shared slots | 2392 | 51.0 | 1.11 | 25.4 | 12.6 | 1.02 | .93/1.06/1.24/1.25/1.02 |
Combined as separate books: monthly correlation 0.08, but the sleeve loses (-20.7 sum of monthly %), so it only adds drawdown (1.9 -> 12.6).
Reading: no edge in this 126-stock large-cap universe, even before costs (PF 1.01 at zero slippage), on the long, short or hedged side, in any year consistently. The published effect does not show up on these names and years.
Verdict: REJECTED. No challenger row, live files untouched. Idea CLOSED (open-to-close reversal on the overnight gap; do not retry with other thresholds). Test: tests/test_lab_ovnrev.py.
Next run: own idea (B).

## 2026-12-09 (run 181) - DIP-BUYING THERMOMETER: has buying pullbacks been paying across the whole universe lately? (own idea; no web source). Script: lab_dipthermo.py
Difference from runs 21/44 (equity-curve / self-timing): those used the live setup's own few trades; this uses EVERY raw A/E/F trigger day in the universe (stock trend filter only, no market/breadth/vol/z filters; 1672 closed trades), with the live exit.
Rules (fixed before the first run): thermo(d, W) = mean pnl of raw trades that closed in the W sessions strictly before d (>= 10 trades), W = 20 and 60. Skip live signals in the low or high tercile, or when thermo < 0 (6 rules). Pick on 2021-23 PF, confirm 2024-25, 2026 not used to choose. Terciles from 2021-25: W20 0.11% / 1.70%.
One handling fix after the first run: 60 signals with no W20 reading had been dropped, which changed the champion baseline; they are now kept at neutral (as a live bot would). Same pick before and after. Data through 2026-12-02; 10% x 12, 4/day; champion = tilted live_like (396 signals).
| Variant | n | win % | PF | ret % | DD % | L12 PF | 21-23 PF | 24-25 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 4.81 | 3.95 | 7.63/.20/3.95/12.19/2.02/4.05 |
| skip low W20 = EARLY PICK | 187 | 78.6 | 5.76 | 55.7 | 1.1 | 5.03 | 10.52 | 5.82 | 19.12/.20/11.11/13.85/2.80/4.25 |
| skip high W20 | 206 | 76.7 | 4.18 | 58.2 | 2.5 | 4.47 | 5.22 | 3.88 | 7.05/-/4.12/15.11/1.91/3.94 |
| skip W20 < 0 | 190 | 76.3 | 5.19 | 53.4 | 1.1 | 4.79 | 6.34 | 5.55 | 4.97/.20/11.11/13.85/2.53/4.25 |
| skip low W60 | 166 | 78.3 | 4.66 | 43.9 | 2.4 | 3.77 | 9.06 | 4.93 | -/.20/11.49/16.92/1.93/3.09 |
| skip high W60 | 165 | 74.5 | 3.88 | 40.1 | 2.7 | 9.28 | 3.68 | 3.29 | 7.63/-/1.65/8.88/2.00/7.98 |
| skip W60 < 0 | 182 | 76.4 | 4.17 | 44.9 | 2.4 | 3.47 | 5.61 | 4.64 | 2.87/.20/11.41/12.19/2.02/2.85 |
| TILT on early pick (1.25x/0.75x, clipped with live tilt) | 253 | 76.3 | 4.36 | 73.0 | 2.0 | 4.59 | | | 8.17/.16/3.94/12.31/2.24/4.03 |
Diagnostics (not candidates): same skip rule with W = 10/15/20/30/40 gives PF 3.79/4.41/5.76/6.11/4.76, return 53.2/53.5/55.7/47.4/44.3, DD 2.6/2.4/1.1/1.1/2.6. Circular-shift placebo (500 draws, same autocorrelated series on wrong dates): only 2.4% reach PF 5.76 (median 4.03); 24% reach return 55.7.
Reading: the first conditioner in a while that is about the strategy's own environment rather than "SPY is extended": when dips across the universe have recently paid little or lost (W20 <= 0.11%), live signals are weaker (PF 2.17 vs 7.21 middle and 4.20 high third). It holds in both halves for the skip rules on W20. But: (1) the removed trades are still profitable on average in 2021, 2024, 2025 and 2026 (+1.5%, +4.0%, +1.0%, +0.3%; only 2023 -0.7%), so a hard skip loses 12 points of return; (2) the buckets are not monotone and W60 does not clearly confirm; W10 is worse than the champion; (3) placebo p 0.024 times 6 rules is about 0.14 after a multiple-comparison discount, before counting 180 earlier runs; (4) the tilt adds only +0.19 PF / +5 return and is marginally lower in 2023 and 2026.
Verdict: NOT a promotion candidate (skip loses return; tilt gain too small). No challenger row; live files untouched. WATCH: "W20 <= 0.11% = weaker signals"; do not retune window or threshold, re-check only with new data (about 6+ months). Test: tests/test_lab_dipthermo.py. 462 tests pass.
Next run: web idea (A).

## 2026-12-10 (run 182) - KAKUSHADZE "101 FORMULAIC ALPHAS" price-volume signals as a long sleeve and as a filter of the live setup (web idea; new family, not in the log before). Script: lab_alpha101.py
Source (fetched, claims unverified): https://arxiv.org/pdf/1601.00991 (Kakushadze 2015: formulas used in production; average holding 0.6-6.4 days; sample 2010-2013; performance is GROSS of all costs; universe not specified).
Rules (fixed before the first run): alphas #4, #6, #12 (price change divided by close so stocks compare), #33, #54, #101 with published signs, cross-sectional percentiles each day over single stocks. PRIMARY = mean of the six. Sleeve: SPY>200d, buy the best ranked at the close, 0.05%/side, hold 5, stop 4 ATR, 10% x 12, 4/day. Entries 2021-2025, 2026 sealed, data to 2026-12-02. Last 12m column = calendar 2025. 10 variants (7 sleeves, next-open entry, 2 filters) plus a 300-draw random-ranking placebo and diagnostics.
| Variant | n | win % | PF | ret % | DD % | last 12m PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| champion (tilted, 2021-25) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| PRIMARY composite | 2386 | 50.8 | 1.07 | 29.6 | 44.0 | 1.23 | 1.18/.18/.99/1.35/1.23 |
| alpha 4 alone | 2389 | 51.9 | 1.14 | 61.8 | 30.6 | 1.19 | 1.25/.26/1.24/1.22/1.19 |
| alpha 6 alone | 2384 | 50.7 | 1.11 | 40.0 | 23.8 | 1.30 | 1.43/.30/1.16/.90/1.30 |
| alpha 12 alone | 2381 | 50.8 | 1.09 | 46.9 | 44.5 | 1.09 | 1.29/.19/1.22/1.15/1.09 |
| alpha 33 alone | 2388 | 51.8 | 1.14 | 86.1 | 38.1 | 1.28 | 1.28/.26/1.21/1.15/1.28 |
| alpha 54 alone | 2389 | 52.7 | 1.18 | 84.0 | 21.6 | 1.23 | 1.52/.35/1.35/1.02/1.23 |
| alpha 101 alone | 2392 | 51.9 | 1.09 | 37.4 | 28.0 | 0.98 | 1.29/.48/1.13/1.21/.98 |
| composite, next-open entry | 2386 | 49.8 | 1.03 | 10.5 | 42.4 | 1.15 | 1.15/.24/.99/1.21/1.15 |
| RANDOM ranking (median of 300) | - | - | 1.12 | 46.3 | - | - | - |
| champion, skip low composite third | 145 | 74.5 | 3.75 | 32.5 | 2.6 | 1.82 | 5.53/.20/4.01/14.86/1.82 |
| champion, skip high composite third | 136 | 76.5 | 2.65 | 20.6 | 3.4 | 1.24 | 6.20/.43/2.20/7.22/1.24 |
| shared slots: champion first + composite | 2414 | 51.5 | 1.11 | 50.8 | 39.1 | 1.41 | 1.20/.19/1.11/1.19/1.41 |
Selection-skill check (top 4 minus universe mean, 5-day close-to-close, before costs): composite +0.12% (t 0.69), single alphas -0.06% to +0.07% (|t| <= 0.52); none positive in all five years.
Reading: no stock-picking skill in this universe. Random ranking does as well or better than the composite (81% of random draws reach its PF, 74% its return); the best single alpha (#54, PF 1.18) is below the placebo 95th percentile (1.21) even before discounting 7 tries. The returns shown are just long exposure in an uptrend, with 22-45% drawdown. As separate books it only adds drawdown (1.9 -> 48.0 on monthly sums; monthly correlation 0.21). Skipping either composite tercile of live signals is worse than the champion. Only 6 of the 101 alphas were tried (the ones needing no VWAP/industry data and little nesting); mining the other 95 on 126 names would be pure multiple-comparison risk.
Verdict: REJECTED. No challenger row, live files untouched. Idea CLOSED (do not retry other formulaic alphas on this universe). Test: tests/test_lab_alpha101.py.
Next run: own idea (B).

## 2026-12-10 (run 183) - PARTICIPATION BREADTH: share of stocks above their own SMA50 / SMA200 as filter, size tilt and market gate of the live setup (own idea; no web source). Script: lab_participation.py
Difference from earlier breadth runs: those used short-term washouts (RSI2<10, 5d lows) and McClellan advances/declines, not the level of medium/long-term participation.
Rules (fixed before the first run): p50 / p200 = share of single stocks closing above their own SMA50 / SMA200 on the signal day. Skip the low or high third (cuts from 2021-23: p50 0.484 / 0.616, p200 0.619 / 0.712), or require p200 > 0.5 on top of SPY>200d, or use p200 > 0.5 instead of SPY>200d. Pick on 2021-23 PF, confirm 2024-25. 2026 sealed (dropped). 6 variants plus one tilt on the pick. 10% x 12, 4/day; data through 2026-12-02. Last 12m column = calendar 2025.
| Variant | n | win % | PF | ret % | DD % | last 12m PF | 21-23 PF | 24-25 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|
| champion (tilted, 2021-25) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 4.81 | 3.95 | 7.63/.20/3.95/12.19/2.02 |
| skip low p50 | 140 | 81.4 | 4.55 | 31.3 | 2.4 | 2.11 | 4.67 | 4.52 | 4.26/.20/8.62/17.42/2.11 |
| skip high p50 = EARLY PICK | 129 | 76.7 | 4.78 | 36.2 | 2.4 | 2.98 | 5.40 | 4.43 | 102.7/-/2.55/9.46/2.98 |
| skip low p200 | 135 | 77.8 | 4.27 | 28.7 | 3.6 | 1.62 | 4.57 | 4.17 | 5.65/.20/4.54/15.18/1.62 |
| skip high p200 | 121 | 74.4 | 3.43 | 28.8 | 2.5 | 2.01 | 4.42 | 3.04 | 133.9/-/2.86/9.79/2.01 |
| SPY>200d AND p200>0.5 | 187 | 77.0 | 4.56 | 46.4 | 2.4 | 2.36 | 4.76 | 4.46 | 7.63/.20/3.85/12.19/2.36 |
| p200>0.5 INSTEAD of SPY>200d | 203 | 75.9 | 3.88 | 44.7 | 2.4 | 2.36 | 3.16 | 4.46 | 7.63/.34/3.94/12.19/2.36 |
| TILT on early pick (0.75x when p50 > 0.616 else 1.25x, clipped with live tilt) | 189 | 76.7 | 4.59 | 48.7 | 1.9 | 2.51 | 4.96 | 4.41 | 9.75/.33/3.48/11.56/2.51 |
Placebo for the early pick (1000 draws of whole entry days, same signal count): 20% of draws reach its PF (median null 3.81), 4% reach its return.
Reading: no clear edge. Hard skips all lose 9-17 points of return. The p50 buckets are not monotone (low 4.0, middle 5.92, high 2.02). The tilt improves PF, return, drawdown and 2025 but is worse in 2023 and 2024, so it misses the year bar, and it is the best of 7 tries. p50 correlates 0.60 with SPY's distance above its 20d average on signal days, so this is partly the "market already extended" family of runs 177-178. "SPY>200d AND p200>0.5" changes only 2 of 189 trades (noise); replacing the SPY gate with p200 adds trades mainly at lower quality in 2021-23. The live SPY>200d gate stays.
Verdict: NOT a promotion candidate. No challenger row; live files untouched. Idea CLOSED (do not retune the cuts). Test: tests/test_lab_participation.py. 467 tests pass.
Next run: web idea (A).

## 2026-12-10 (daily round, not a numbered run) - walk-forward check of run 177. Script: lab_uowf.py
The 55.956 cut used 2024-26 signals. Cut from 2021-23 only: PF 5.24 / ret 63.5; expanding past-signal cut: 5.16 / 67.1; SPY trailing-252d tercile: 4.19 / 68.0; champion 4.17 / 68.0. No causal version beats the champion on return. 55.956 row is now reference only in challenger.py; the expanding-cut row is tracked.

## 2026-12-10 (run 184) - CHRONOLOGICAL RETURN ORDERING (web idea; new, not in the log before). Script: lab_cro.py
Sources: https://www.sciencedirect.com/science/article/abs/pii/S0378426621000224 (Mohrschladt, JBF 2021; abstract only), https://econpapers.repec.org/RePEc:eee:jbfina:v:125:y:2021:i:c:s0378426621000224 , https://www.evidenceinvestor.com/post/the-impact-of-recency-bias-on-equity-markets (summary of Cakici & Zaremba). Unverified claims: high CRO earns more, stronger after crashes and in high volatility.
Rules (fixed before the first run): CRO_n = correlation, over the last n daily returns up to the signal close, between the return and how many days ago it happened (high = old days good, recent days weak). n = 21, 63, 252. (a) skip the low or high third of live signals (cuts from 2021-23), (b) rank same-day signals by high CRO instead of weakest peers, (c) monthly sleeve: top quintile of single stocks, month-end close to next month-end close, 4 ATR stop, SPY>200d gate. 15 variants (6 filters, 1 tilt on the early pick, 3 rankers, 5 sleeves incl. no-gate and CRO21 stripped of the 1-month return) plus 4 controls. 2026 sealed (dropped). 10% x 12, 4/day (sleeves alone 10% x 10); data through 2026-12-02. Last 12m = calendar 2025.
| Variant | n | win % | PF | ret % | DD % | last 12m PF | 21-23 PF | 24-25 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|
| champion (tilted, 2021-25) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 4.81 | 3.95 | 7.63/.20/3.95/12.19/2.02 |
| skip low CRO21 = EARLY PICK | 129 | 79.8 | 3.96 | 31.5 | 5.1 | 1.36 | 11.03 | 2.71 | 32.46/-/6.44/9.43/1.36 |
| TILT on early pick | 189 | 76.7 | 4.18 | 45.3 | 3.1 | 1.97 | 5.06 | 3.79 | 8.79/.33/3.89/11.81/1.97 |
| rank by CRO252 (best ranker) | 188 | 75.5 | 4.17 | 46.0 | 2.5 | 2.02 | 4.66 | 3.93 | 7.63/.20/3.78/11.59/2.02 |
| sleeve top CRO21 | 410 | 52.7 | 1.33 | 44.6 | 18.2 | 1.48 | - | - | 1.66/.46/1.20/1.52/1.48 |
| sleeve top CRO63 | 410 | 49.0 | 1.09 | 11.1 | 28.7 | 1.30 | - | - | .83/.08/1.45/1.37/1.30 |
| sleeve top CRO252 | 409 | 49.9 | 1.25 | 36.0 | 21.1 | 1.34 | - | - | 1.29/.20/1.98/1.41/1.34 |
| sleeve CRO21 without 1m return | 410 | 51.2 | 1.15 | 20.1 | 19.1 | 1.29 | - | - | 1.89/.71/.84/1.24/1.29 |
| control: sleeve BOTTOM CRO21 | 410 | 49.5 | 1.00 | -2.2 | 27.1 | 1.07 | - | - | .67/.15/1.38/1.33/1.07 |
| champion + sleeve CRO252 (shared slots) | 336 | 65.2 | 1.94 | 71.5 | 6.7 | 1.91 | 1.89 | 1.97 | 2.85/.37/2.68/2.03/1.91 |
Sleeve excess over the equal-weight universe, %/month (t): CRO21 +0.62 (1.65), early +0.40 (0.84), late +0.83 (1.42); CRO63 -0.01; CRO252 +0.15 (0.41); CRO21 without 1m return +0.12 (0.36); bottom CRO21 -0.44 (-1.12). Plain 1-month losers (control) -0.34 (-0.77). Monthly correlation of the sleeves with the champion 0.15-0.29.
Placebo for the early pick filter: 46% of random day samples reach its PF.
Reading: as a filter or ranker CRO does nothing; the early pick's 2021-23 PF 11.0 falls to 2.7 in 2024-25, a textbook lucky cut. The CRO21 sleeve has the sign the papers predict (top beats bottom by about 1%/month) but is not significant, is the best of 5 sleeves, and mostly disappears once the 1-month return is removed (though plain 1-month losers do not earn here either). Adding a sleeve to the champion raises total return only by using idle cash: PF falls from 4.2 to 1.5-1.9 and drawdown roughly doubles or more.
Verdict: NOT a promotion candidate. No challenger row; live files untouched. Idea CLOSED (do not retune windows or cuts). Test: tests/test_lab_cro.py. 475 tests pass.
Next run: own idea (B).

## 2026-12-10 (run 185) - STOP MECHANICS: what triggers the stop, not how far it is (own idea; no web source). Script: lab_stopbasis.py
Difference from earlier runs: those varied stop distance, structural stops and profit locks; every one used a resting stop hit by any intraday print.
Rules (fixed before the first run, V1 primary): live-like signals; only the stop changes. V1 sell only if the daily CLOSE is <= entry - 4 ATR; V2 close stop 3 ATR + resting 6 ATR; V3 close 4 + resting 6; V4 as V1 but fill next open; V5 resting 4 ATR active from day 2; V6 no stop (control). 6 variants. 2026 sealed (dropped). 10% x 12, 4/day, live size tilt; data through 2026-12-02. Last 12m = calendar 2025.
| Variant | n | win % | PF | ret % | DD % | last 12m PF | 21-23 PF | 24-25 PF | PF 2021/22/23/24/25 | flat $100k marked daily ret / DD |
|---|---|---|---|---|---|---|---|---|---|---|
| champion: resting 4 ATR | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 4.81 | 3.95 | 7.63/.20/3.95/12.19/2.02 | 37.6 / 2.9 |
| V1 close-only 4 ATR (primary) | 189 | 76.7 | 4.40 | 46.1 | 2.0 | 2.18 | 4.81 | 4.20 | 7.63/.20/3.95/12.19/2.18 | 38.1 / 2.9 |
| V2 close 3 + resting 6 | 189 | 76.7 | 4.04 | 44.6 | 2.8 | 1.92 | 4.60 | 3.78 | 6.66/.20/3.95/12.19/1.92 | 36.8 / 3.0 |
| V3 close 4 + resting 6 | 189 | 76.7 | 4.40 | 46.1 | 2.0 | 2.18 | 4.81 | 4.20 | same as V1 | 38.1 / 2.9 |
| V4 close-only 4, next open | 189 | 76.7 | 4.40 | 46.1 | 2.0 | 2.18 | 4.81 | 4.20 | same as V1 | 38.1 / 2.9 |
| V5 resting 4 from day 2 | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 4.81 | 3.95 | same as champion | 37.6 / 2.9 |
| V6 no stop (control) | 189 | 76.7 | 4.40 | 46.1 | 2.0 | 2.18 | 4.81 | 4.20 | same as V1 | 38.1 / 2.9 |
Exits of all 302 signals (champion): 278 close > prior high, 23 time, 1 stop. V1/V3/V4/V6 differ from the champion in exactly that one 2025 trade (-20.5% with the stop, -16.3% without), so their "gain" is one observation. V2's 3 ATR close stop changes 3 trades (1 better, 2 worse). Worst five champion trades: -20.5, -11.9, -9.0, -8.5, -8.2%.
Reading: inside a 7-day hold the 4 ATR stop almost never triggers, so how it triggers cannot be measured and does not matter. It is disaster insurance, not part of the edge. 2021-25 on today's survivor universe has few collapses, so this is NOT evidence that the stop can be removed. What limits the tail in practice is position size (a -20% trade at 10-15% size costs 2-3% of equity).
Verdict: NOT a promotion candidate; keep the resting stop. No challenger row; live files untouched. Idea CLOSED. Test: tests/test_lab_stopbasis.py.
Next run: web idea (A).

## 2026-12-10 (run 186) - RECENCY OF THE 52-WEEK HIGH: how long ago the high was made, not how far below it (web idea; new, not in the log before). Script: lab_recency.py
Source (summary page fetched, full paper paywalled, claim unverified): https://ideas.repec.org/a/eee/jbfina/v37y2013i10p3773-3782.html (Bhootra & Hur, J. Banking & Finance 2013: recent 52-week highs beat old ones by about 0.70%/month). The page does not define the measure, so the definition below is mine.
Rules (fixed before the first run): days = sessions since the highest CLOSE of the last 252. (a) skip live signals in the oldest or most recent third (cuts from 2021-23: <= 6 and > 29 sessions), (b) rank same-day signals by recent or old high instead of weakest peers, (c) monthly sleeve: top quintile of single stocks by recency, month-end close to next month-end close, 4 ATR stop, SPY>200d. 9 variants (2 filters, 1 tilt on the early pick, 2 rankers, 4 sleeves) plus 4 sleeve controls. Pick on 2021-23, confirm 2024-25. 2026 sealed (dropped). 10% x 12, 4/day (sleeves alone 10% x 10); data through 2026-12-02. Last 12m = calendar 2025.
| Variant | n | win % | PF | ret % | DD % | last 12m PF | 21-23 PF | 24-25 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|
| champion (tilted, 2021-25) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 4.81 | 3.95 | 7.63/.20/3.95/12.19/2.02 |
| skip old high | 145 | 73.8 | 3.56 | 31.9 | 4.6 | 1.56 | 3.78 | 3.48 | 9.06/.20/1.74/16.55/1.56 |
| skip recent high = EARLY PICK | 142 | 78.2 | 3.53 | 27.3 | 2.4 | 1.52 | 4.65 | 2.85 | 7.26/.43/3.73/7.50/1.52 |
| TILT on early pick | 189 | 76.7 | 4.07 | 44.9 | 3.0 | 1.93 | 4.77 | 3.73 | 6.98/.25/3.99/10.91/1.93 |
| rank by recent high | 190 | 75.8 | 3.97 | 43.7 | 3.1 | 1.87 | 4.47 | 3.74 | 7.63/.20/3.48/11.83/1.87 |
| rank by old high | 189 | 75.7 | 4.19 | 46.4 | 2.5 | 2.02 | 4.66 | 3.96 | 7.63/.20/3.81/12.21/2.02 |
| sleeve recent high | 410 | 51.5 | 1.31 | 36.5 | 14.1 | 0.98 | - | - | 1.71/.80/1.05/2.01/.98 |
| sleeve recent high among 12-1m winners | 410 | 50.7 | 1.26 | 33.5 | 19.6 | 1.17 | - | - | 1.48/.56/.99/1.85/1.17 |
| sleeve recency net of distance below high | 410 | 43.4 | 0.74 | -42.8 | 58.9 | 0.87 | - | - | .85/.17/.99/.72/.87 |
| sleeve recent high, no SPY gate | 530 | 50.4 | 1.28 | 45.1 | 16.4 | 0.84 | - | - | 1.71/1.04/1.31/2.01/.84 |
| control: sleeve OLD high | 410 | 46.3 | 0.98 | -5.3 | 39.4 | 1.53 | - | - | 1.40/.03/.89/1.24/1.53 |
| champion + recent-high sleeve (shared slots) | 320 | 64.1 | 1.58 | 34.3 | 9.7 | 1.14 | 1.25 | 1.88 | 2.67/1.44/.82/3.19/1.14 |
Sleeve excess over the equal-weight universe, %/month (t): recent high +0.34 (1.04), early +0.88 (1.92), late -0.18 (-0.39); among winners +0.20 (0.54); net of distance -0.47 (-1.04); old high +0.05 (0.13); controls nearest-to-high +0.16 (0.60), plain 12-1m momentum -0.09 (-0.18). Monthly correlation with the champion 0.06-0.34.
Placebo for the early pick filter: 64% of random day samples reach its PF.
Reading: the paper's effect shows up weakly in 2021-23 and reverses in 2024-25. Once distance below the high is removed, recency is negative, so whatever it had was the 52-week-high proximity already tested (runs 1, 24). As a filter of the live setup both directions lose PF and return, and the buckets are not monotone (recent 3.54, middle 2.56, old 9.36 on only 51 trades). Rankers barely change anything. Adding a sleeve to the champion lowers PF, return and 2025.
Verdict: REJECTED. No challenger row; live files untouched. Idea CLOSED (do not retune windows or cuts). Test: tests/test_lab_recency.py. 481 tests pass.
Next run: own idea (B).

## 2026-12-10 (run 187) - AGE OF THE MARKET WASHOUT: first day of a selloff vs later days (own idea; no web source). Scripts: lab_washage.py, lab_washage2.py
Not tested before: run 32 looked at breadth deepening vs easing, run 152 at the age of the STOCK's own trigger. None asked how many sessions the market-wide washout has been running.
Rules (primary fixed before the first run): washout day = at least 10% of the cached universe has RSI2<10 (the live breadth filter). age = consecutive washout sessions ending on the signal day (1 = first). PRIMARY: size 1.25x if age>=2 else 0.75x, multiplied into the live tilt and clipped 0.5-1.5x. Also tried: 7 skip filters (age 1; age>=2 as the opposite control; age>=3; high/low count of washout days in the prior 10; short/long calm stretch before the episode) and the tilt on the early pick. 9 portfolio variants. Same simulator (10% x 12, 4/day). Chosen/judged on 2021-23 and 2024-25; 2026 sealed until the one-time check below. Data through 2026-12-02.
| Variant (2021-25) | Trades | Win % | PF | Ret % | DD % | 2025 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| champion (tilted) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| PRIMARY tilt (age>=2 up) | 189 | 76.7 | 4.74 | 50.7 | 1.9 | 2.62 | 8.88/.25/3.36/12.29/2.62 |
| skip age 1 | 158 | 80.4 | 6.52 | 45.0 | 1.7 | 4.55 | 15.9/.43/3.73/11.66/4.55 |
| skip age>=2 (opposite) | 50 | 68.0 | 1.33 | 2.1 | 4.1 | 0.44 | 2.47/0/80.2/10.29/.44 |
| skip age>=3 | 79 | 73.4 | 1.86 | 6.5 | 4.2 | 0.48 | 3.35/0/26.7/20.45/.48 |
| skip high 10-day washout count | 130 | 80.0 | 3.85 | 25.7 | 2.4 | 1.72 | 4.17/.20/6.94/12.75/1.72 |
| skip low 10-day washout count | 123 | 77.2 | 3.67 | 30.8 | 3.0 | 1.83 | 100/-/2.10/11.05/1.83 |
| skip short calm before | 93 | 80.6 | 3.98 | 20.8 | 2.4 | 1.13 | -/.20/9.41/13.41/1.13 |
| skip long calm before | 107 | 73.8 | 4.53 | 25.3 | 1.9 | 2.78 | 6.46/-/4.39/10.34/2.78 |
The 2021-23 PF pick ("skip short calm") FAILED confirmation (2024-25 PF 3.23 vs 3.95; its tilt 3.86 vs 4.22 over 2021-25), so the calm/count features are rejected. Only age survives, and it was the pre-set primary.

Primary by period: 2021-23 PF 4.57 vs 4.81, ret 15.6 vs 14.8 (a wash); 2024-25 PF 4.84 vs 3.95, ret 30.4 vs 26.6, DD 1.8 vs 2.5.

ONE-TIME 2026 CHECK (rule frozen, run after the above; not used to choose anything):
| 2026 | Trades | Win % | PF | Ret % | DD % |
|---|---|---|---|---|---|
| champion | 65 | 75.4 | 4.09 | 15.8 | 1.1 |
| primary tilt | 65 | 75.4 | 4.66 | 16.7 | 0.9 |
| skip age 1 | 50 | 84.0 | 7.70 | 13.7 | 0.5 |
2026 signals, flat size: age 1 n=30 (17 days) avg +0.77%, win 56.7; age 2+ n=64 (35 days) avg +2.48%, win 84.4.

challenger.py run on all data (2021 to date): champion 253 trades, PF 4.17, ret 68.0, DD 2.5, last-12m PF 4.52; tilt 253, PF 4.70, ret 75.4, DD 1.9, last-12m PF 5.21; years 8.88/.25/3.36/12.29/2.62/4.60 vs 7.63/.20/3.95/12.19/2.02/4.05 (only 2023 worse). (challengers.md itself left for the weekly job.)

Robustness (2021-25, diagnostics only):
- Day-shuffled flags, 1000 draws: tilt PF p=.001, return p=.03, Sharpe p=.03; skip-age-1 PF p=.007. In 2021-23 alone NOT significant (p .14-.44).
- Removing the 1-3 worst age-1 days from both lists shrinks the tilt's PF edge from +0.52 to +0.14..+0.35 (worst: 2025-07-29, one trade, -20.5%). The tilt stays ahead, but a good part of the headline is a few bad first days.
- Episode dated with a 5/8/12/15% threshold: tilt PF 4.23 / 4.27 / 4.73 / 4.70 vs 4.22. Never worse, but the loose thresholds add almost nothing.
- By year (flat avg, age 1 vs 2+): 2021 0.58/2.33, 2023 1.51/0.58 (wrong way), 2024 1.39/2.78, 2025 -1.25/1.34.
- Wider pool (no vol60, no zreg): age 1 PF 1.20 (2021-23) and 1.35 (2024-25). It is clearly the weak bucket only in 2024-25; in 2021-23 ages 2+ were no better on average (age 2 PF 0.66, age 4+ 1.01).
- The tilt raises average size by 10.7%, so the extra return is mostly extra exposure (75.4/1.107 = 68, equal to the champion). The gain that is not leverage is the better PF, Sharpe and drawdown.

PROMOTION CANDIDATE (size rule, moderate confidence): meets the bar (PF, return, last 12 months, 4 of 5 non-2022 years) on a pre-set rule and repeats on 2026. Caveats: the evidence before 2024 is weak, 2023 goes the other way, about 9 variants this run after 186 earlier runs, survivor-picked universe, about 34 age-1 entry days in 2021-25. Added to challenger.py as "lab run187".
Note for the daily round (no live change made here): to apply it live, compute yesterday's breadth the same way as today's (share of the universe with RSI2<10 on bars without today's bar). age>=2 means yesterday was also >=10%. Multiply the existing tilt by 1.25 or 0.75 and keep the 0.5-1.5 clip. Yesterday's bars are complete, so the partial-bar problem of run 93 barely touches this flag. A size-neutral form (about 1.13x / 0.68x) would avoid adding exposure (not backtested).
Next run: web.

## 2026-12-10 (run 188) - FIRM-LEVEL LEVERAGE EFFECT: correlation of a stock's returns with changes in its own volatility (web idea; new, not in the log before). Script: lab_leverage.py
Source (fetched, unverified): https://www.bauer.uh.edu/hdoshi/docs/DJS_LeverageEffect_2026.pdf (claim: 1996-2023, stocks with the most NEGATIVE correlation earn more next month; the variance-rise part rho_up carries it, about 48 bp/month value-weighted long-short).
Rules (primary fixed before the first run): daily variance proxy = ln(high/low)^2 (the paper uses 5-minute realized variance, so this is NOT a replication). rho_up = sum(r x)/sqrt(sum r^2 sum x^2), r = daily log return, x = max(0, change in the proxy), 21 days ending on the decision day. PRIMARY sleeve: month-end, lowest quintile of single stocks, next month-end exit, 4 ATR stop, SPY>200d, 10% x 10. On the live setup: skip high / skip low tercile (cuts from 2021-23; 21d and 63d), a tilt on the early pick, two same-day rankers. Same simulator (10% x 12, 4/day). 2026 sealed (dropped) throughout; data to 2026-12-02. Last 12m = calendar 2025. About 22 variants/controls this run: discount any winner.
| Variant (2021-25) | n | win % | PF | ret % | DD % | 2025 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| champion (tilted) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| r21 skip high | 158 | 77.8 | 3.89 | 39.3 | 3.2 | 1.82 | 10.03/.36/2.87/15.96/1.82 |
| r21 skip low | 103 | 74.8 | 4.06 | 18.6 | 1.9 | 1.66 | 9.29/.43/4.65/5.80/1.66 |
| r63 skip high | 142 | 76.1 | 4.43 | 37.0 | 3.1 | 2.15 | 8.64/.36/1.80/19.24/2.15 |
| r63 skip low = EARLY PICK | 112 | 75.9 | 2.74 | 16.4 | 2.7 | 0.84 | 8.67/.43/4.85/4.79/.84 |
| TILT on early pick | 189 | 76.7 | 3.63 | 39.3 | 3.0 | 1.68 | 6.84/.25/3.73/10.63/1.68 |
| rank low rho_up first | 189 | 76.7 | 3.54 | 41.6 | 4.4 | 1.57 | 7.63/.20/3.09/13.00/1.57 |
| rank high rho_up first | 191 | 75.9 | 4.28 | 46.7 | 2.5 | 2.02 | 7.63/.20/4.52/11.53/2.02 |
| sleeve low rho_up 21d (PRIMARY) | 410 | 48.8 | 0.93 | -10.3 | 27.4 | 1.23 | .61/.25/.99/1.21/1.23 |
| sleeve low rho_all 21d | 410 | 48.5 | 1.12 | 14.1 | 23.7 | 1.28 | 1.00/.21/1.22/1.37/1.28 |
| sleeve low rho_up 63d | 410 | 46.1 | 0.93 | -9.8 | 21.4 | 1.19 | .82/.44/.89/1.06/1.19 |
| champion + PRIMARY sleeve (shared slots) | 341 | 62.5 | 1.65 | 45.2 | 7.6 | 1.60 | 1.46/.47/1.33/2.89/1.60 |
| control: sleeve HIGH rho_up 21d (opposite of the paper) | 410 | 54.1 | 1.36 | 45.7 | 16.5 | 1.69 | 1.28/.43/1.26/1.77/1.69 |
| champion + HIGH rho_up sleeve | 311 | 68.2 | 2.59 | 81.5 | 3.6 | 2.89 | 2.51/2.04/1.76/3.51/2.89 |
| control: plain 1-month winners sleeve | 409 | 57.2 | 1.59 | 112.3 | 19.5 | 2.21 | 1.86/.34/1.40/1.88/2.21 |
Early/late PF: champion 4.81/3.95; early pick 5.67/1.43 (failed confirmation; placebo: 91% of random day samples reach its PF). Sleeve drawdowns count realized exits only.
Sleeve excess over the equal-weight universe, %/month (t, 2021-25): PRIMARY -0.23 (-0.75), negative in both halves; HIGH rho_up +0.86 (2.78). The HIGH side net of the stock's 21d return: +t 0.68 only, -0.1 without its best 3 months; net of vol60 (t 2.29) or 12-1m momentum (t 2.81) it stays. 53% of its picks are also top-quintile 1-month winners.
Findings: the paper's sign does not appear here; the primary sleeve lags the universe and the live-setup uses are flat to worse. The reversed sleeve looked good against random picks (PF beats 98% of 1000 draws) but it was a control chosen after seeing the data, and it is mostly a diluted form of 1-month momentum, which run 92 (C2) already tested and did not promote. Its monthly correlation with the champion is 0.26; adding it raises return but cuts PF from 4.22 to 2.59, so it fails the PF bar.
Data note: the cache has one bad print, ticker T 2021-06-11 with low = 0. No champion trade touches it, but any other T position held that day in a backtest would be stopped falsely, and T's ATR is inflated for some weeks after. lab_leverage skips windows containing it; the shared loader was not changed.
Verdict: REJECTED. No challenger row; live files untouched. Idea CLOSED (do not retune windows, estimators or the sign). 2026 was not looked at.
Next run: own idea (B).

## RESTORED ENTRIES (2) - recovered 2026-12-10 (run 189) from git history
These 76 entries were committed and later dropped from this file, most likely by `git pull --rebase -X theirs` conflicts (in a rebase, 'theirs' is the local commit being replayed, so a stale local copy wins). Text is verbatim, sorted by date; run numbers repeat across sessions. Read them before calling an idea untested.

## 2026-11-10 (run 21) - pullback depth in ATR units, distance under SMA10, relative strength vs SPY as conditioners of the LIVE vol60>=1.75% setup (web-inspired, no fetch)
Source: general Connors/Alvarez-style claim that deeper pullbacks revert harder, and residual-reversal / relative-strength literature (Quantpedia short-term reversal pages already cited in runs 14/19); unverified, search-level knowledge only. Rules: live trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day) filtered by signal-day features: 3-day drop in ATR units, close's distance under SMA10 in ATR, 20d/60d return relative to SPY. Script: lab_depth.py. 8 variants tried (multiple-comparison discount; thresholds picked a priori, not tuned, 2026 not used to select).

| Variant | Trades | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE (vol175) ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| 3d drop >= 1.5 ATR | 183 | 73.8 | 3.15 | 38.4 | 2.3 | 59 / 3.11 | 4.71/.26/1.49/6.8/2.08/3.12 |
| 3d drop >= 2.5 ATR | 38 | 68.4 | 2.46 | 5.5 | 1.9 | 12 / 3.10 | thin |
| 3d drop < 2.5 ATR | 286 | 74.5 | 2.61 | 50.0 | 4.7 | 93 / 3.41 | 2.17/.75/1.53/4.37/2.01/3.61 |
| close >= 2 ATR under SMA10 | 61 | 80.3 | 3.80 | 12.7 | 2.1 | 25 / 3.89 | 10.5/-/5.62/-/2.16/3.18 |
| close < 2 ATR under SMA10 | 275 | 73.1 | 2.62 | 46.5 | 4.4 | 87 / 3.11 | 2.12/.75/1.49/4.46/2.12/3.31 |
| RS 60d vs SPY > 0 | 263 | 74.1 | 2.78 | 52.3 | 4.2 | 85 / 3.46 | 2.4/.87/1.59/4.42/2.71/3.35 |
| RS 60d vs SPY <= 0 | 56 | 71.4 | 3.18 | 6.5 | 0.6 | 16 / 2.92 | thin |
| RS 20d vs SPY < -5% | 70 | 67.1 | 1.77 | 6.3 | 2.1 | 18 / 1.52 | 0.89/-/.99/4.0/9.85/1.59 |

Verdict: NOT a promotion candidate. Deeper pullbacks only slightly raise PF while shrinking return (38% vs 61% for >=1.5 ATR) and 2022 collapses (0.26); the >=2 ATR-under-SMA10 subset has the best PF (3.8, 80% win) but just 61 trades / 12.7% return, so it is a sample-shrinking filter whose gain over 308 trades is within noise after 8 comparisons. Relative strength vs SPY is irrelevant (PF 2.78 vs 2.83) and weak 20d RS is worse. Confirms earlier runs: the vol60 filter already captures most of the selectable edge; further conditioning mostly removes trades. No change to challenger.py. Next: true PEAD with earnings dates, exposure cap for the 15% x 8 sizing candidate, pairs within sector.

## 2026-11-11 (run 22) - scaling in (half at signal close, add next close only if lower) on the LIVE vol60>=1.75% setup (web hint, own rules)
Source: https://quantifiedstrategies.substack.com/p/market-timing-scaling-in-and-the (fetched; gives NO exact rules or numbers, only the claim that scaling in raises average profit per trade but lowers total return because less capital works; a general RSI2/pullback search also returned only marketing-grade pages, unverified). Rules: live trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day); leg 1 = 50% at signal close, leg 2 at next close, same exit price and stop as the live trade (emulated from the live trade's exit; trades exiting on day 1 get leg 1 only). PF/return are size-weighted. Script: lab_scalein.py. 4 variants tried (multiple-comparison discount; 2026 not used to select).

| Variant | Trades | Win % | PF | Ret % | MaxDD | Sharpe | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE (vol175) ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| 50% + 50% next close if lower close | 308 | 74.4 | 3.00 | 39.9 | 3.3 | 2.37 | 100 / 4.02 | 2.38/2.01/1.43/4.92/2.76/4.18 |
| 50% + 50% next close always (control) | 308 | 74.4 | 2.93 | 50.1 | 3.4 | 2.25 | 100 / 3.74 | 2.28/1.99/1.69/4.65/2.49/3.74 |
| 50% + 75% next close if lower | 308 | 74.4 | 3.02 | 46.9 | 3.8 | 2.33 | 100 / 4.13 | 2.36/4.14/1.37/4.91/2.78/4.36 |
| full size only on next close, only if lower | 137 | 55.5 | 2.88 | 22.0 | 2.4 | 1.97 | 52 / 4.55 | thin |

Verdict: NOT a promotion candidate. The source's claim reproduces qualitatively (lower return, because less capital is deployed; per-dollar efficiency slightly up), but the improvement in Sharpe is 2.28 -> 2.37, inside noise after 4 comparisons, and the 2022 PF jump (0.87 -> 2.0) comes from a handful of trades. The "always add" control gets most of the PF gain, so the "only if lower" condition adds little. Scaling in would also add a second order per trade (more execution complexity) for no clear edge; net return per unit of average capital is not better than the live 1x entry. No change to challenger.py. Next ideas: sector-concentration cap on simultaneous positions, VIX/term-structure proxy via ETFs, true PEAD with earnings dates.

## 2026-11-11 (run 23) - sector-concentration cap (max simultaneous positions per sector) on the LIVE vol60>=1.75% setup (own idea, from run 22 follow-up list)
Source: none (own idea). Rules: live trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day); only the simulator's per-sector open-position cap varies (sector = ETF bucket in market.SECTOR_OF). Script: lab_seccap.py. 5 variants (multiple-comparison discount; 2026 not used to select). Live rules.yaml already has sector_cap: 2.

| Cap | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| none | 336 | 73.5 | 2.72 | 65.8 | 5.8 | 2.26 | 106 / 3.65 | 2.58/.87/1.54/4.68/1.98/3.70 |
| 1 | 240 | 71.7 | 2.44 | 35.5 | 3.9 | 1.89 | 75 / 2.34 | 1.76/.12/1.38/7.06/2.62/1.95 |
| 2 (LIVE) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| 3 | 328 | 74.1 | 2.75 | 63.6 | 5.0 | 2.26 | 106 / 3.54 | 2.58/.87/1.61/4.83/1.97/3.55 |
| 4 | 333 | 73.3 | 2.68 | 64.2 | 5.8 | 2.21 | 106 / 3.65 | 2.58/.87/1.47/4.59/1.98/3.70 |

Sector mix of the filtered signals is heavily SMH (166) and XLK (132) of 566 candidate trades, as expected from a high-volatility filter.

Verdict: NOT a promotion candidate; live cap 2 is already the best on PF and Sharpe. Cap 1 clearly hurts (return 35%, 2022 PF 0.12); caps 3-4 and none add ~3-5 return points but raise drawdown (4.3 -> 5.0-5.8%) and lower PF in 2023/2025. Differences between 2, 3 and none are within noise. No change to challenger.py or live rules. Next ideas: VIX/term-structure proxy via ETFs, true PEAD with earnings dates, web research on pairs/relative value (next run should be a WEB run).

## 2026-11-11 (run 24) - stop distance and max-hold re-check on the LIVE vol60>=1.75% setup (own idea; lab_stopvol.py)
Rules: live trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, 10% x 12, 4/day); only stop (ATR) or hold varies. 6 variants (multiple-comparison discount; 2026 not used to select).

| Variant | n | Win % | PF | Ret % | MaxDD | Sharpe | L12 PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE stop4 hold7 | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| stop 3 | 308 | 74.4 | 2.66 | 57.9 | 4.3 | 2.17 | 3.16 | worse in 4 yrs |
| stop 5 / 6 | 308 | 74.4 | 2.81 / 2.79 | 60.3 / 60.0 | 4.3 | 2.27 / 2.25 | 3.37 | ~equal |
| hold 5 | 311 | 70.7 | 2.39 | 50.0 | 5.5 | 1.86 | 2.63 | worse |
| hold 10 | 306 | 75.8 | 2.91 | 62.0 | 5.0 | 2.27 | 3.86 | 2.75/.87/1.55/5.58/2.00/4.34 |
| hold 12 | 306 | 75.8 | 2.87 | 61.3 | 5.0 | 2.25 | 3.68 | similar |

Verdict: NOT a promotion candidate. Stops beyond 4 ATR almost never trigger on this set (plateau), 3 ATR is worse. Hold 10 gives PF 2.91 / return 62.0 but 2023 and 2025 PF are lower (1.55 vs 1.62, 2.00 vs 2.51), max DD rises 4.3 -> 5.0, and Sharpe is flat: fails the all-but-one-year bar and is within noise. Live parameters (stop 4, hold 7) sit on a plateau. Not added to challenger.py. Next: VIX/term-structure ETF proxy, true PEAD with earnings dates.

## 2026-11-11 (run 25) - trend strength (ADX14, Kaufman efficiency ratio) as conditioner of the LIVE vol60>=1.75% setup (web idea)
Sources: https://quantifiedstrategies.substack.com/p/rsi-and-adx-trading-strategies-backtest , https://algotr.substack.com/p/stop-trading-in-chop-start-using (search listing only, not fetched; the common web claim is that mean reversion works best in low-ADX "chop" and trend-following in high ADX; unverified). Rules: live trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day); keep only signals whose signal-day ADX(14, Wilder) or 10d efficiency ratio (|c-c10| / sum |dc|) falls in a bucket. ADX quartiles of live signals: 22 / 28 / 35. Script: lab_adx.py. 6 variants + 4 repeats without the vol filter (multiple-comparison discount; 2026 not used to select).

| Variant | n | Win % | PF | Ret % | MaxDD | Sharpe | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE (vol175) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| ADX<20 | 72 | 68.1 | 1.47 | 4.3 | 3.3 | 0.72 | 17 / 3.84 | .62/0/.49/5.36/2.52/2.08 |
| ADX 20-30 | 146 | 72.6 | 2.65 | 22.0 | 2.4 | 2.44 | 49 / 2.71 | 7.86/-/1.54/4.71/2.11/2.51 |
| ADX>=25 | 192 | 75.0 | 3.66 | 45.6 | 2.5 | 2.27 | 64 / 3.81 | 27.7/1.89/2.67/4.69/1.65/4.45 |
| ADX>=30 | 126 | 75.4 | 3.89 | 29.1 | 1.8 | 1.92 | 41 / 4.03 | 22.8/1.89/2.99/4.75/1.49/6.92 |
| ER10<0.5 | 259 | 75.3 | 3.22 | 56.6 | 3.6 | 2.27 | 83 / 4.94 | 1.61/.75/2.01/6.96/2.13/5.82 |
| ER10>=0.5 | 82 | 73.2 | 1.92 | 7.6 | 1.8 | 1.38 | 26 / 1.04 | -/-/1.54/1.58/2.19/.69 |
| (no vol filter) ADX>=25 | 384 | 71.4 | 2.25 | 46.0 | 3.5 | 2.00 | 83 / 3.38 | 3.28/.19/1.77/2.22/1.78/3.58 |

Finding: the web claim is the OPPOSITE of what the data show here. Pullbacks inside a well-established trend (high ADX) revert better than those in low-ADX chop: ADX<20 has PF 1.47 (and 0.62/0.49 in 2021/2023), ADX>=25 has PF 3.66 and beats the live PF in 2021, 2022, 2023, 2026 and L12, ties 2024 (4.69 vs 4.74) and loses 2025 (1.65 vs 2.51). The same direction holds without the vol filter (PF 1.88 -> 2.25), so it is not just volatility in disguise. The efficiency ratio (choppy last 10 days, ER<0.5) is also a mild improvement (PF 3.22, L12 4.94) but keeps 84% of trades and is not a clear gain in return (56.6 vs 60.6).
Verdict: NOT a promotion candidate as a hard filter: ADX>=25 raises PF 2.83 -> 3.66 but cuts return 60.6 -> 45.6 (fewer trades fill fewer slots) and loses 2025; PF-only gains from trade-removal filters are exactly what the log already treats as weak. The low-ADX bucket (ADX<20, 72 trades, 4% return) is consistently poor and is the useful hint. Not added to challenger.py. Next: test "skip ADX<20" (removes only the weak tail) and ADX>=25 as a 15% size tier vs 10% (two-tier sizing), then VIX/term-structure ETF proxy and true PEAD. Next run should be an own-idea run.

## 2026-11-11 (run 26) - ADX tail-skip, ADX-tiered sizing and ADX ranking on the LIVE vol60>=1.75% setup (own idea; follow-up to run 25; lab_adxtier.py)
Source: none (own follow-up). Rules: live trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day); signal-day ADX(14, Wilder) decides skip / size multiplier / rank. Tier sizing emulated by scaling each trade's pnl_pct (PF and return are size-weighted; exposure is higher than 10% x 12, so return is not free). 5 variants (multiple-comparison discount; 2026 not used to select).

| Variant | n | Win % | PF | Ret % | MaxDD | Sharpe | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE (vol175) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| skip ADX<20 | 249 | 75.5 | 3.24 | 53.8 | 3.2 | 2.39 | 84 / 3.33 | 12.4/1.89/1.94/4.79/1.78/3.79 |
| ADX>=25 at 1.5x, else 1x | 308 | 74.4 | 3.01 | 92.3 | 5.6 | 2.28 | 100 / 3.47 | 3.18/1.06/1.79/4.58/2.35/3.64 |
| ADX>=25 1.5x, 20-25 1x, <20 0.5x | 308 | 74.4 | 3.18 | 87.9 | 5.0 | 2.29 | 100 / 3.44 | 5.06/1.36/1.92/4.56/2.13/3.79 |
| skip <20 + ADX>=25 at 1.5x | 249 | 75.5 | 3.32 | 83.7 | 4.5 | 2.32 | 84 / 3.46 | 14.8/1.89/2.08/4.62/1.74/3.96 |
| rank by highest ADX first | 307 | 73.3 | 2.80 | 59.5 | 4.3 | 2.26 | 100 / 3.33 | 2.41/.87/1.45/5.43/2.22/3.37 |

Verdict: NOT a promotion candidate. Skipping ADX<20 lifts PF 2.83 -> 3.24 and trims drawdown 4.3 -> 3.2, but return falls (53.8 vs 60.6), L12 PF is flat (3.33 vs 3.37) and 2025 is worse (1.78 vs 2.51); the 2021 PF of 12 rests on very few losers. Tiered sizing raises return only by taking more exposure (max DD 4.3 -> 5.0-5.6) with Sharpe unchanged (2.28-2.32), i.e. leverage, not edge. Ranking by ADX does nothing. ADX conditioning is therefore a weak-tail trim worth about +0.1 Sharpe, inside noise after 5 + 10 comparisons across runs 25-26. Not added to challenger.py. Next run should be a WEB run: pairs/relative value or overnight-vs-intraday drift; own ideas still open: VIX/term-structure ETF proxy, true PEAD with earnings dates.

## 2026-11-11 (run 27) - SPY regime conditioners (drawdown from 252d high, 20d realized vol, SPY vs SMA50/SMA200) on the LIVE vol60>=1.75% setup (own idea; a web search for RSI2 exit/ETF-sleeve write-ups only returned marketing-grade listings such as https://backtest.substack.com/p/the-2-period-rsi-a-simple-system , not fetched; exit rules and pairs were already tested in earlier runs)
Rules: live trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day) filtered by SPY features on the signal day. Script: lab_spyreg.py. 8 variants (multiple-comparison discount; 2026 not used to select).

| Variant | n | Win % | PF | Ret % | MaxDD | Sharpe | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE (vol175) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| SPY within 3% of 252d high | 230 | 76.1 | 2.94 | 43.8 | 3.4 | 2.27 | 84 / 3.65 | 1.97/.87/1.13/5.71/3.92/3.09 |
| SPY >=3% below 252d high | 84 | 67.9 | 2.29 | 11.6 | 2.4 | 1.74 | 18 / 2.95 | thin |
| SPY 20d vol < 15% | 270 | 75.2 | 2.94 | 54.9 | 4.3 | 2.50 | 91 / 3.28 | 1.96/-/1.52/5.63/2.94/3.28 |
| SPY 20d vol >= 15% | 38 | 68.4 | 2.14 | 3.8 | 1.8 | 1.66 | 9 / 6.32 | thin |
| SPY > SMA50 | 236 | 76.3 | 3.20 | 48.3 | 2.9 | 2.15 | 72 / 4.06 | 1.93/0/2.24/5.71/3.29/3.84 |
| SPY < SMA50 (still >200d) | 86 | 65.1 | 1.85 | 8.9 | 2.7 | 1.49 | 33 / 2.54 | thin, 2023 0.29 |
| SPY within 5% of SMA200 | 45 | 71.1 | 2.04 | 4.3 | 1.2 | 1.08 | 10 / 1.37 | thin |

Verdict: NOT a promotion candidate. Every SPY-regime split removes trades and return (best: SPY>SMA50 PF 3.20 but return 48 vs 61 and 2022 PF 0.0; low-SPY-vol Sharpe 2.50 vs 2.28 but return 55 vs 61). Trades taken when SPY is weaker (below SMA50, in a 3%+ drawdown) are somewhat worse (PF 1.9-2.3) yet still profitable, so skipping them gives up about 10-12 return points for a small PF gain: the same trade-removal pattern as runs 21, 25, 26. The live breadth + SPY>200d gates already capture the regime information. No change to challenger.py. Next: true PEAD with earnings dates (earnings.py), or a high-vol-only sleeve on non-universe symbols (needs new data, so not testable here).

## 2026-11-11 (run 28) - robustness audit of the LIVE vol60>=1.75% filter: random symbol halves, drop-top-contributors, placebo (own idea; lab_robust.py)
Source: none (overfitting audit; no new strategy). Rules: live trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day). Checks: (1) 200 random half-splits of the 126-symbol universe, does the vol filter raise per-trade PF inside each half; (2) remove the top 3/5/10 contributing symbols and re-run the portfolio; (3) even/odd symbol halves; (4) placebo: random same-size subsets of the unfiltered raw trades. No parameter selection, so no multiple-comparison discount beyond the earlier runs that chose 1.75%.

| Check | Result |
|---|---|
| Random symbol halves (200) | vol filter raises per-trade PF in 200/200; median +1.01, 5th percentile +0.58 |
| Placebo (638 random of 1437 raw trades), per-trade PF | mean 1.84, 95th pct 2.10, max 2.42 vs live 2.86 |
| LIVE (all symbols) | n=308, PF 2.83, ret 60.6%, DD 4.3, L12 PF 3.37 |
| minus top 3 (NVDA, KLAC, CRWD) | n=286, PF 2.23, ret 39.2, DD 4.7, L12 PF 2.96 |
| minus top 5 | n=271, PF 2.16, ret 35.0, L12 PF 3.14 |
| minus top 10 | n=248, PF 1.74, ret 20.5, L12 PF 2.40, 2022 PF 0, 2023 PF 0.98 |
| even-index symbols / odd-index symbols | PF 2.35 / 3.10; ret 21.1 / 35.1; L12 PF 3.00 / 4.15 |

Findings: the vol60 effect is not a lucky-sample artifact: it holds in every random half of the universe and the live per-trade PF (2.86) is far above the placebo maximum (2.42). BUT the dollar return is concentrated: the top 5 symbols (NVDA, KLAC, CRWD, AVGO, AMD) supply about a third of total P&L, and without the top 10 the return falls from 60.6% to 20.5% (PF 1.74, 2023 PF 0.98). Those names are ex-post winners from a hand-picked, hindsight-biased universe (survivorship), so live expectancy is probably closer to the "minus top 5/10" rows than to the headline 60%. The filter still helps there (PF 1.74-2.16 vs ~1.4-1.9 unfiltered).
Verdict: confirms the vol60>=1.75% rule is real, but advises sizing expectations on the PF 1.7-2.2 / return 20-35% range, not 2.83 / 60%. This weighs against the 15% x 8 sizing candidate (it would amplify concentration in the same few names); a per-symbol exposure view would be worth adding to the daily review. Not added to challenger.py. Next: true PEAD with earnings dates (needs data), VIX/term-structure proxy, or a universe-extension test if more symbols can be cached.

## 2026-11-11 (run 29) - earnings-proximity proxy: does the live earnings blackout/exit cost edge? (own idea; follow-up to the "true PEAD needs earnings data" note; lab_earnproxy.py)
Source: none fetched. Earnings dates are not available in the sandbox, so earnings days are inferred from daily bars: volume >= 2.5x the prior 20d average AND (open gap >= 3% or day move >= 5%), clusters merged within 15 bars (avg 13.8 spikes per symbol over 6.3 years, i.e. roughly quarterly plus other news). "Predicted" flag: a spike 60-67 trading days before a day inside entry+1..entry+8 (usable live). "Real" flag: spike inside entry+1..entry+7 (look-ahead, upper bound on effect). Same trade list and simulator (gap-open stop fills), no parameters tuned: 4 splits x 2 trade sets viewed.

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE vol175 | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| skip predicted-earnings | 269 | 73.2 | 2.79 | 48.5 | 3.3 | 94 / 3.38 | 2.75/.87/1.82/3.94/2.52/3.21 |
| only predicted-earnings | 49 | 79.6 | 3.24 | 10.0 | 1.3 | 7 / 4.07 | .88/-/2.08/7.0/2.97/- |
| skip real-earnings (look-ahead) | 283 | 73.1 | 2.41 | 41.0 | 4.3 | 96 / 2.96 | 2.88/1.6/1.15/3.24/2.48/2.86 |
| only real-earnings (look-ahead) | 35 | 80.0 | 5.98 | 14.8 | 1.1 | 5 / n/a | 1.15/0/5.03/24.9/1.41/- |
| no-vol base (breadth+rank) | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| base, skip predicted-earnings | 543 | 68.1 | 1.73 | 43.2 | 5.0 | 128 / 2.59 | 1.83/.13/1.41/1.75/1.83/2.51 |
| base, only predicted-earnings | 87 | 77.0 | 2.87 | 13.0 | 2.1 | 11 / 6.44 | 1.3/-/1.54/4.2/4.1/- |
| base, skip real-earnings (look-ahead) | 572 | 68.0 | 1.68 | 40.9 | 5.6 | 131 / 2.37 | 1.92/.13/1.07/1.78/2.13/2.29 |

Findings: in this backtest, oversold-pullback trades whose hold window spans an earnings report do BETTER than the rest (PF 3.2-6.0, win 77-80%), in both trade sets and in 4 of 5 testable years; excluding them cuts return 60.6 -> 41-49 with no PF gain. The backtest has no earnings blackout, while the live bot does (bot.py earnings blackout + exit-before-report), so live likely forgoes roughly 10-20 return points of backtest edge (and the live PF/return will be lower than the backtest headline, in addition to the survivorship caveat from run 28). Caveats: the proxy is noisy (misses reports without a spike, includes non-earnings news spikes); the universe is hindsight-picked growth names whose post-report drift was strongly positive 2023-2025; positive skew from a few huge gap-ups (2024 PF 25 on ~10 trades); gap-down risk on a 10% position is real, and stops fill at the gap open here, so the loss tail is already counted.
Verdict: NOT a promotion candidate (nothing to add to challenger.py) and no live change from the lab. FLAG FOR THE DAILY IMPROVEMENT TASK: the earnings blackout/flatten rule appears to cost backtest return; a test with REAL dated earnings (earnings.py cache or a Nasdaq-calendar history, not reachable from here) would settle whether relaxing it for vol60>=1.75% names is worth the gap risk. Next: build a real earnings-date history from live runs' logs, or try an equal-weight sector ETF filter / VIXY-term proxy.

## 2026-11-11 (run 30) - signal-day candle structure (lower low, close below prior low, range expansion, red body) on the LIVE vol60>=1.75% setup (web-seeded; lab_candle.py)
Source: web search surfaced only generic reversal/"consecutive down days" pages (https://quantifiedstrategies.substack.com/p/turnaround-tuesday-strategy-backtest , https://quantpedia.com/strategies/short-term-reversal-in-stocks); Turnaround-Tuesday/weekday was already covered by run 18 (lab_dow.py), so the lower-low / close-below-prior-low variant of Connors-style pullbacks was tested instead. Unverified, rules are my own. Same trade list and simulator as the live setup (breadth>=10%, weakest-peer rank, vol60>=1.75, 10% x 12, 4/day). 10 split variants + ref (heavy multiple-comparison discount; splits are not tuned thresholds). Note: sim re-runs each subset, so subset n values do not sum to 308.

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| close < prior-day low | 282 | 75.9 | 3.27 | 62.1 | 2.4 | 95 / 3.35 | 2.48/.87/2.93/5.67/2.51/3.40 |
| close >= prior-day low | 56 | 66.1 | 1.50 | 3.1 | 3.3 | 11 / 6.32 | 1.47/-/.82/2.35/1.58/8.45 |
| close < min low of prior 3d | 274 | 75.9 | 3.25 | 60.5 | 2.4 | 94 / 3.39 | 2.48/.87/2.91/5.60/2.40/3.45 |
| not (close >= 3d min low) | 66 | 68.2 | 1.61 | 4.0 | 3.2 | 13 / 5.46 | 1.47/-/.84/2.41/2.81/5.98 |
| lower low today | 297 | 74.1 | 2.86 | 58.8 | 4.3 | 97 / 3.32 | no change vs ref |
| range >= 1.5x avg20 | 78 | 67.9 | 2.84 | 15.2 | 2.5 | 22 / 2.71 | 4.29/-/4.67/5.42/1.28/2.47 |
| red body >= 2% | 135 | 67.4 | 2.73 | 27.1 | 3.1 | 48 / 4.70 | 5.51/.50/.96/3.66/2.03/4.44 |
| red body < 2% | 213 | 76.1 | 2.39 | 26.7 | 3.4 | 62 / 2.25 | 1.70/1.63/1.61/5.39/1.68/2.63 |

Findings: almost every live signal already makes a lower low (96%) so that split is empty. The one informative cut is a close BELOW the prior day's low (92% of signals): excluding the 8-18% that close inside the prior range lifts PF 2.83 -> 3.27, return 60.6 -> 62.1 and cuts max drawdown 4.3 -> 2.4, with PF better in 2021/2023/2024, equal in 2022/2025/2026. But the excluded trades are few (56 / 66) and earn only ~3-4% return in 6 years, and the L12 PF is flat (3.35 vs 3.37), so it fails the "beats on last 12 months" test; it is a trimming of a weak tail, not a new edge. Range expansion and red-body size are not monotonic (body>=2% has 2023 PF 0.96, body<2% has 2022 PF 1.63), i.e. noise.
Verdict: NOT a promotion candidate; not added to challenger.py. Possible low-priority note for the daily task: "close < prior-day low" is a nearly free drawdown trimmer (DD 4.3 -> 2.4) but needs its own out-of-sample confirmation (not enough trades to trust). Next run: own idea (B) per alternation, e.g. real-earnings-date test if live logs now contain dated reports, or an equal-weight sector-ETF breadth filter.

## 2026-11-12 (run 31) - two-tier vol60 sizing: reduced-size trades for the lower-vol signals the live filter discards (own idea; lab_voltier.py)
Source: none (own idea, follows run 9/12 hint that vol is a conviction tier rather than a hard cut). Rules: live trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, hold 7, stop 4 ATR, 10% x 12, 4/day). vol60>=1.75 signals keep full size; signals with vol60 in [lo,1.75) are added at 0.5x or 0.33x size (pnl scaled; they still use a slot and rank after all full-size signals). 5 variants + 2 refs (small multiple-comparison discount; lo and k not tuned beyond this grid).

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE vol>=1.75 | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| no vol filter | 604 | 69.0 | 1.88 | 59.6 | 5.9 | 136 / 2.65 | 1.89/.13/1.42/2.19/1.92/2.68 |
| lo 1.25 at 0.5x | 485 | 69.5 | 2.27 | 57.0 | 5.0 | 130 / 3.07 | 2.19/.17/1.44/3.06/2.23/2.97 |
| lo 1.0 at 0.5x | 559 | 68.9 | 2.24 | 59.8 | 5.0 | 137 / 3.08 | 2.26/.19/1.44/2.78/2.31/2.98 |
| lo 0 at 0.5x | 608 | 69.2 | 2.23 | 61.1 | 5.0 | 138 / 3.07 | 2.19/.19/1.36/2.93/2.31/2.98 |
| lo 1.25 at 0.33x | 485 | 69.5 | 2.41 | 57.1 | 4.8 | 130 / 3.16 | 2.29/.24/1.46/3.39/2.30/3.10 |
| lo 0 at 0.33x | 608 | 69.2 | 2.39 | 60.2 | 4.8 | 138 / 3.16 | 2.35/.25/1.40/3.32/2.36/3.11 |

Findings: adding the discarded low-vol signals at reduced size never raises return (57-61% vs 60.6%) and always lowers PF (2.2-2.4 vs 2.83), Sharpe (2.0-2.1 vs 2.28) and last-12m PF, and raises drawdown (4.8-5.0 vs 4.3). 2022 reverts from 0.87 to 0.17-0.25, so the low-vol trades are what makes the bear-year loss in the unfiltered setup. The low-vol signals have so little positive expectancy that they displace nothing useful and only add risk. Hard cut at 1.75 remains better than any tier.
Verdict: NOT a promotion candidate; not added to challenger.py. Confirms runs 8/9/12/28: vol60>=1.75% is a hard filter, not a sizing tier. Next: web run (pairs/relative value, overnight-vs-intraday drift), or true earnings-date test if data appears.

## 2026-11-12 (run 32) - breadth trend (washout deepening vs easing), breadth depth split and SPY signal-day direction on the LIVE vol60>=1.75% setup (web-seeded breadth-thrust/capitulation idea, unverified, rules my own; lab_breadthtrend.py)
Source: no page fetched; general breadth-thrust/capitulation literature framing (e.g. https://quantpedia.com/ search results), treated as an unverified hypothesis. Same trade list and simulator as the live setup (breadth>=10%, weakest-peer rank, vol60>=1.75, 10% x 12, 4/day). 10 split variants + ref (heavy multiple-comparison discount; binary splits, no tuned thresholds). Subset sims are re-run, so subset n values do not sum to 308.

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| breadth rising vs yesterday | 249 | 73.9 | 3.06 | 50.0 | 3.7 | 79 / 3.56 | 3.8/.12/1.49/5.03/3.04/3.18 |
| breadth falling vs yesterday | 94 | 72.3 | 1.85 | 9.1 | 2.8 | 32 / 3.74 | .41/-/1.0/2.63/1.81/6.48 |
| breadth 3d change > 0 | 272 | 72.8 | 2.65 | 47.9 | 3.5 | 90 / 3.18 | 2.26/.12/1.62/4.06/2.18/3.43 |
| breadth >= 20% | 187 | 76.5 | 3.45 | 38.0 | 2.4 | 52 / 4.16 | 7.05/.26/1.93/4.35/2.95/4.64 |
| breadth 10-20% | 150 | 70.7 | 1.91 | 17.3 | 4.4 | 55 / 3.11 | 1.15/1.38/.96/4.48/.56/3.22 |
| SPY up on signal day | 92 | 67.4 | 1.69 | 7.6 | 3.0 | 31 / 4.04 | .55/0/.58/3.61/.57/4.83 |
| SPY down on signal day | 242 | 75.2 | 3.04 | 49.3 | 4.2 | 75 / 3.19 | 7.57/1.89/1.56/4.29/2.93/2.97 |
| SPY 3d < -1% | 155 | 77.4 | 3.84 | 39.1 | 2.5 | 49 / 4.17 | 103.8/-/1.39/8.43/2.33/5.27 |
| SPY 3d >= -1% | 175 | 71.4 | 2.05 | 18.8 | 2.5 | 57 / 2.89 | 1.54/.75/1.53/3.16/1.38/2.74 |

Findings: the pattern is a dose-response in market stress, consistent with runs 12, 19, 20: deeper washout (breadth >=20%) and a falling SPY (3d < -1%) give PF 3.4-3.8 with lower drawdown, while shallow-stress signals give PF 1.7-2.1. But every restrictive filter cuts return heavily (38-50% vs 60.6%) because cash sits idle, and 2022 gets worse (breadth rising: 0.12 vs 0.87). The new dimension tested, breadth trend (easing vs deepening), is not stable: "deepening" is poor in 2021/2023 but excellent in 2026 (PF 6.5), so it is noise on small n (94). No variant improves return or all non-2022 years vs the live setup.
Verdict: NOT a promotion candidate; not added to challenger.py. Confirms that stress depth is a risk-adjusted tilt, not a new edge; size tilts were already tested in runs 19/20 without a promotion. Next: web run on pairs/relative value or a real earnings-date test if dated report data becomes available.

## 2026-11-12 (run 33) - no-bounce time stop (exit at day-k close if still below entry) on the LIVE vol60>=1.75% setup (own idea; lab_nobounce.py)
Same trade list/simulator as live (breadth>=10%, weakest-peer rank, vol60>=1.75, 10% x 12, 4/day, stop 4 ATR, hold 7, exit close>prior high). 4 variants + ref.

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| day 2 close < entry -> exit | 331 | 59.2 | 1.83 | 33.4 | 4.9 | 106 / 1.99 | 2.78/.34/1.27/2.31/1.59/1.96 |
| day 3 close < entry -> exit | 326 | 65.6 | 2.07 | 42.8 | 4.7 | 102 / 2.17 | 2.21/.69/1.46/3.18/1.64/2.17 |
| day 4 close < entry -> exit | 314 | 67.8 | 2.31 | 47.6 | 4.5 | 101 / 2.19 | 3.35/.72/1.47/3.58/2.12/2.02 |
| day 3 close < entry-1% -> exit | 323 | 68.4 | 2.06 | 43.1 | 4.5 | 102 / 2.17 | 2.21/.69/1.54/2.91/1.66/2.18 |

Findings: every early-cut variant is worse on PF, return, drawdown and the last 12 months; the later the cut, the less damage. Positions still under water at day 2-4 recover often enough (the edge sits in the late bounce) that cutting them converts future winners into small losses. Consistent with run 24 (hold 5 worse) and run 28 (trailing/breakeven exits worse).
Verdict: NOT a promotion candidate; not added to challenger.py. Exit side of the live setup remains on a plateau. Next: pairs/relative value, or a real earnings-date test if dated data appears.

## 2026-11-12 (run 34) - weekly short-term reversal sleeve: buy last-week losers on the last session of the week (web-seeded, own rules; lab_weekly.py)
Source (unverified hypothesis, search results only, no page fetched): https://www.quantconnect.com/learning/articles/investment-strategy-library/short-term-reversal-strategy-in-stocks , https://quantpedia.com/strategies/momentum-and-reversal-combined-with-volatility-effect-in-stocks . Rules: last session of each ISO week, SPY>200d gate (live gate2), stock above SMA50>SMA200 (except one variant), 5-day return <= -5% (or -8%), vol60>=1.75% (except one variant), ATR/close<=8%; rank by most negative 5d return; enter at close, hold 5 (or 10) sessions, stop 4 ATR; live portfolio simulator (10% x 12, 4/day). 5 variants tried (multiple-comparison discount applies; all lost anyway). LIVE ref here = live trade list without the F-score ranking tweak (PF 2.88 vs logged 2.83, immaterial).

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| weekly r5<=-5%, vol60>=1.75, hold5 | 206 | 56.8 | 1.27 | 13.0 | 8.0 | 69 / 1.39 | 1.04/.77/.55/1.70/1.47/1.34 |
|   + live combined | 429 | 66.9 | 1.77 | 58.2 | 7.7 | 136 / 2.01 | 1.59/.78/1.01/2.23/2.00/1.93 |
| weekly r5<=-8% | 78 | 47.4 | 0.85 | -4.0 | 6.2 | 30 / 0.84 | .77/-/1.28/.55/1.22/.73 |
|   + live combined | 348 | 70.1 | 2.04 | 50.9 | 4.3 | 116 / 1.92 | 1.96/.87/1.63/2.80/2.39/1.69 |
| weekly r5<=-5%, no vol filter | 247 | 57.1 | 1.27 | 14.5 | 9.4 | 77 / 1.48 | 1.09/.54/.48/1.81/1.30/1.44 |
|   + live combined | 468 | 66.5 | 1.75 | 61.4 | 8.1 | 144 / 2.09 | 1.59/.56/.93/2.34/1.87/2.02 |
| weekly r5<=-5%, vol60>=1.75, no trend filter | 592 | 51.0 | 1.30 | 42.3 | 14.1 | 178 / 1.45 | 1.48/.08/2.14/.78/1.34/1.78 |
|   + live combined | 809 | 57.8 | 1.52 | 101.0 | 9.9 | 244 / 1.66 | 2.08/.12/1.98/1.18/1.35/2.01 |
| weekly r5<=-5%, vol60>=1.75, hold10 | 191 | 50.8 | 1.13 | 8.5 | 18.6 | 63 / 1.54 | .67/.07/.31/1.31/1.40/1.80 |
|   + live combined | 405 | 65.9 | 1.50 | 44.8 | 9.8 | 127 / 2.05 | 1.16/.07/.79/1.62/2.04/2.06 |

Findings: a fixed weekly calendar entry on last-week losers has almost no edge on daily bars of this universe (PF 0.85-1.30, win 47-57%, 2023 PF 0.31-0.55). Combining it with the live setup always lowers PF (1.5-2.0 vs 2.88), Sharpe and raises drawdown; the only combined line with higher return (no trend filter, 101%) pays for it with 2022 PF 0.12 and drawdown 9.9%. The live edge comes from the event trigger (washout/breadth + multi-day pullback + vol60), not from generic one-week reversal; waiting for a calendar day removes the timing that makes the live trades work.
Verdict: NOT a promotion candidate; not added to challenger.py. Next: true earnings-date PEAD test if dated data appears; otherwise sector-relative momentum rotation as a standalone with a lower-correlation filter, or cross-asset (TLT/GLD/UUP daily) risk filters if those symbols exist in the cache.

## 2026-11-12 (run 35) - defensive-sector leadership (mean XLP/XLU return minus SPY) as a cross-asset risk-off conditioner of the LIVE vol60>=1.75% setup (own idea from the cross-asset filter seed list; only XLP/XLU/VIXY exist in the cache, no TLT/GLD/UUP; lab_defens.py)
Source: none (own idea). Same trade list and simulator as live (breadth>=10%, weakest-peer rank, vol60>=1.75, 10% x 12, 4/day). Binary split on sign, no tuned thresholds; 4 variants (mild multiple-comparison discount). Subset sims are re-run, so n values do not sum to 308.

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| defensives lead SPY, 5d | 200 | 79.0 | 3.92 | 49.7 | 3.0 | 53 / 3.76 | 8.71/.87/2.30/13.25/2.61/4.18 |
| defensives lag SPY, 5d | 127 | 65.4 | 1.64 | 9.5 | 2.6 | 52 / 3.09 | 1.15/-/.71/2.08/.71/3.13 |
| defensives lead SPY, 20d | 98 | 76.5 | 3.51 | 19.9 | 1.8 | 30 / 2.68 | 5.24/.87/4.02/18.47/2.50/2.50 |
| defensives lag SPY, 20d | 222 | 73.0 | 2.61 | 36.2 | 3.9 | 73 / 3.66 | 1.93/-/1.18/3.98/2.44/4.33 |

Findings: the 5-day split is the interesting one: when defensives are outperforming SPY on the signal day (a risk-off tape), signals have PF 3.9 vs 1.6 when they are not, and the "lag" group has PF <1 in 2023 and 2025. But the filter keeps only 49.7% return vs 61.7% (idle cash), the last-12m PF is about equal (3.76 vs 3.39), 2022 is unchanged, and the 20d version is worse on return and L12. It restates the dose-response in market stress found in runs 12, 19, 20 and 32 (more fear means a better bounce) through a different proxy, so it is not a new independent edge. Skip-the-lag-group as a hard filter does not raise return; as a size tilt it would repeat runs 19/20.
Verdict: NOT a promotion candidate; not added to challenger.py. Next: web run (pairs/relative value, overnight vs intraday drift on the single-stock universe) or true earnings-date test if dated data appears.

## 2026-11-12 (run 36) - liquidity tier (20d dollar volume percentile) as conditioner of the LIVE vol60>=1.75% setup (web-seeded; lab_dvol.py)
Source: https://www.dimensional.com/us-en/insights/q-and-a-on-short-run-reversals-with-mamdouh-medhat-and-robert-novy-marx (Medhat & Novy-Marx: short-run reversal is a liquidity-provision premium, claimed stronger in smaller / less liquid / more volatile stocks; unverified hypothesis, other universe). Rules: 20d average dollar volume (close x volume), cross-sectional percentile among the cached universe on the signal day; split the LIVE trade list (breadth>=10%, weakest-peer rank, vol60>=1.75, 10% x 12, 4/day). 7 variants tried (4 splits + 3 follow-ups), so discount lucky winners.

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| low liquidity half | 108 | 72.2 | 1.40 | 4.6 | 2.5 | 36 / 1.15 | 2.43/-/.71/2.50/1.16/1.20 |
| high liquidity half | 218 | 73.4 | 3.45 | 53.2 | 2.7 | 66 / 5.83 | 2.40/.87/2.02/5.84/2.43/5.97 |
| bottom third | 64 | 64.1 | 1.17 | 1.2 | 1.7 | 18 / 0.88 | 1.59/-/.47/3.02/.29/.93 |
| top third | 170 | 73.5 | 3.81 | 41.1 | 2.8 | 52 / 8.06 | 83.7/1.60/1.83/5.95/1.81/9.52 |
| skip bottom third | 256 | 76.2 | 3.38 | 59.5 | 3.4 | 84 / 4.54 | 2.71/.87/2.22/5.44/2.40/5.14 |
| rank by liquidity pct (high first) | 307 | 73.3 | 2.70 | 57.9 | 4.3 | 100 / 3.53 | 2.41/.87/1.42/5.25/1.87/3.65 |
| size 1.5x top half / 0.5x low half (post-processor, PF size-weighted, exceeds 10% cap) | 308 | 74.4 | 3.41 | 97.7 | 4.8 | 100 / 4.60 | 2.40/.87/2.02/5.51/2.96/4.70 |

Findings: the paper's direction does NOT hold here. Inside this (large-cap, survivor-biased) universe the LEAST liquid third is the weak spot: PF 1.2 and L12 PF 0.9, with PF <1 in 2023 and weak in 2025/2026, while the top half has PF 3.5 and L12 PF 5.8. Dropping the bottom third raises PF 2.88 -> 3.38 and L12 3.39 -> 4.54, is better in 5/5 non-2022 years (2022 equal), cuts max drawdown 4.3 -> 3.4, but total return is slightly lower (59.5 vs 61.7, 52 fewer trades, idle cash). Ranking by liquidity does not help; the size tilt raises return but is a leverage-like post-processor (15% positions) like run 19, so I do not count it. Caveats: only 64 trades in the bottom third, so the evidence is thin; single-factor split chosen after seeing the half-split (mild snooping); today's survivors.
Verdict: WATCHLIST / conditional, not a clean PROMOTION CANDIDATE (misses the strict "return higher" bar by 2 points; improves risk-adjusted quality only). Added to challenger.py as "lab run36: ... skip bottom-third 20d dollar volume" (PF 3.29, ret 57.9, L12 PF 4.51 vs the old-champion row in that file) so the weekly job tracks it. Next: confirm on future out-of-sample months before any live change; web run next (industry-adjusted reversal signal, per the same source, or pairs/relative value).

## 2026-11-12 (run 37) - overnight vs intraday decomposition of the signal-day drop as conditioner of the LIVE vol60>=1.75% setup (web-seeded; lab_ovnintra.py)
Sources: https://quantpedia.com/short-term-return-reversals-and-intraday-transactions/ , https://personal.lse.ac.uk/polk/research/TugOfWar.pdf (Lou-Polk-Skouras: intraday and overnight returns behave differently; unverified, only search snippets read, rules are my own). Rules: on the signal day, overnight = open/prev close - 1, intraday = close/open - 1; split the LIVE trade list (breadth>=10%, weakest-peer rank, vol60>=1.75, 10% x 12, 4/day) by which part dominates the drop, by a gap-down cut at -0.5%, and by close vs open. 6 variants tried, no tuned thresholds (mild multiple-comparison discount). Subset sims re-run.

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| overnight part dominates | 132 | 72.0 | 2.23 | 16.4 | 3.7 | 36 / 1.92 | 5.66/1.63/.60/6.41/1.30/2.64 |
| intraday part dominates | 216 | 72.7 | 2.76 | 40.3 | 2.5 | 73 / 4.07 | 2.00/.50/2.33/3.38/2.49/3.58 |
| gap down < -0.5% | 178 | 73.6 | 2.68 | 29.5 | 4.1 | 53 / 2.55 | 6.46/1.63/1.43/6.17/1.08/3.45 |
| no gap | 168 | 72.0 | 2.47 | 26.2 | 3.2 | 52 / 4.91 | 1.57/.50/1.42/3.09/3.92/3.58 |
| closed below open | 277 | 73.6 | 2.80 | 55.0 | 4.2 | 92 / 3.36 | 2.14/.12/1.86/4.89/2.16/3.46 |
| closed above open | 54 | 74.1 | 2.30 | 5.2 | 1.5 | 15 / 2.46 | -/-/.61/2.55/4.57/1.86 |

Findings: no stable split. Year-by-year PF flips sign of the difference between the overnight and intraday groups (overnight better in 2021/2022/2024, worse in 2023/2025/2026), and the gap/no-gap split does the same, so there is no consistent conditioner; every subset has lower return than the live set (idle cash). The medians (overnight -0.6%, intraday -1.6%) say most of the drop is intraday in this universe, consistent with the dip being bought after weakness building during the session, but the live rules already capture that. Nothing beats the live row on PF, return, L12 and years together.
Verdict: NOT a promotion candidate; not added to challenger.py. Next: pairs/relative-value or a true earnings-date test if dated data appears; own-idea run next (e.g. cooldown after a stopped-out trade in the same symbol).

## 2026-11-12 (run 38) - same-symbol re-entry memory re-tested on the NEW live vol60>=1.75% setup (own idea; follow-up of run 23's old-baseline test; lab_reentry2.py)
Source: none (own idea). Rules: LIVE trade list (breadth>=10%, weakest-peer rank, vol60>=1.75, 10% x 12, 4/day); skip a signal if the same symbol's previous signal-trade exited within N days (any, or only if it lost). History = unfiltered live list (path-independent approximation). 3 variants (the "only after loss" variant is degenerate: it keeps 1 signal, since it drops all first entries; discarded).

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| skip if prev trade lost <=20d | 307 | 73.3 | 2.75 | 58.5 | 4.3 | 100 / 3.31 | 2.41/.87/1.47/4.63/2.50/3.35 |
| skip if prev trade lost <=60d | 301 | 73.4 | 2.82 | 58.3 | 3.8 | 99 / 3.27 | 2.71/.87/1.51/4.63/2.47/3.29 |
| skip any re-entry <=20d | 283 | 73.1 | 2.70 | 51.5 | 3.6 | 92 / 3.19 | 2.27/.87/1.67/4.37/2.57/3.05 |

Findings: a stock that bounced-or-lost recently is not a worse candidate; every skip variant lowers PF, return and L12 PF (return -3 to -10 points) for at most a 0.5-point drawdown gain. Consistent with run 23: no same-symbol memory effect. Live re-entries are fine as is.
Verdict: NOT a promotion candidate; not added to challenger.py. Next: web run (industry-adjusted reversal or pairs/relative value).

## 2026-11-12 (run 39) - beta-adjusted residual shock z-score (Asymmetric Idiosyncratic Reversal) as conditioner of the LIVE vol60>=1.75% setup (web-seeded; lab_resz.py)
Source: https://www.nber.org/papers/w35840 (Asymmetric Reversals: negative idiosyncratic shocks reverse more than positive ones; only the abstract was read, claim unverified, rules are my own). Rules: residual = stock daily return - beta x SPY return (beta from a 120d window ending ~60d before the signal); z3 = sum of the last 3 residuals / (residual stdev over the prior ~60d x sqrt 3). Split/rank the LIVE trade list (breadth>=10%, weakest-peer rank, vol60>=1.75, 10% x 12, 4/day). 6 variants tried, no tuned thresholds (median/tertiles). Subset sims re-run.

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| z3 below median (idiosyncratic drop) | 169 | 71.6 | 2.78 | 31.4 | 2.7 | 59 / 3.64 | 4.13/.12/1.21/4.81/1.79/3.54 |
| z3 above median (market-driven drop) | 173 | 74.6 | 2.70 | 26.5 | 2.8 | 48 / 3.08 | 1.28/-/2.23/3.82/2.32/3.55 |
| z3 bottom tertile (most idiosyncratic) | 109 | 65.1 | 2.05 | 13.6 | 2.9 | 40 / 2.35 | 2.35/.26/1.59/4.16/1.05/2.15 |
| z3 top tertile | 123 | 73.2 | 2.39 | 14.9 | 2.1 | 31 / 3.49 | 1.01/-/1.70/3.18/2.88/5.41 |
| skip top tertile | 217 | 73.7 | 3.01 | 44.3 | 2.9 | 77 / 3.39 | 3.46/.87/1.55/5.53/2.26/3.21 |
| rank by most negative z3 | 308 | 73.7 | 2.79 | 59.2 | 4.3 | 100 / 3.48 | 2.41/.87/1.38/5.46/2.21/3.58 |

Findings: the literature direction (bigger negative idiosyncratic shock = stronger reversal) does not hold: the most idiosyncratic tertile is the WORST (PF 2.05, win 65%), the two halves have near-equal PF, and the effect is non-monotone and flips by year. Ranking by z3 slightly lowers PF and return. Within vol60>=1.75% candidates the residual size adds no information (consistent with runs 14, 21, 35: stock-specific vs market-wide does not matter once the breadth/peer/vol filters are applied).
Verdict: NOT a promotion candidate; not added to challenger.py. Next: own-idea run (e.g. correlation of the candidate with the held book, or max positions per signal-day cluster) or a true earnings-date test if dated data appears.

## 2026-11-13 (run 40) - industry-adjusted reversal (stock 3d return minus same-sector peer mean 3d return) as conditioner of the LIVE vol60>=1.75% setup (web-seeded; lab_indadj.py)
Source: https://www.dimensional.com/us-en/insights/q-and-a-on-short-run-reversals-with-mamdouh-medhat-and-robert-novy-marx (industry-adjusted reversal claimed stronger; unverified, other universe, rules are my own; earlier "pairs" idea was already tested in run 17). Rules: idio = stock 3d % minus mean 3d % of its sector peers (lab_sector.feats); split/rank the LIVE trade list (breadth>=10%, weakest-peer rank, vol60>=1.75, 10% x 12, 4/day). 6 variants tried, no tuned thresholds (median/tertiles); mild multiple-comparison discount.

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| idio below median (lags sector) | 179 | 77.7 | 3.12 | 37.2 | 3.2 | 59 / 3.38 | 11.2/-/1.11/5.23/2.22/3.59 |
| idio above median | 158 | 70.3 | 2.48 | 21.0 | 2.3 | 50 / 3.74 | 1.25/.75/1.95/3.74/3.53/3.30 |
| idio bottom tertile | 125 | 74.4 | 3.21 | 27.7 | 2.4 | 47 / 3.24 | 160/-/1.42/5.95/1.62/3.35 |
| idio top tertile | 115 | 67.8 | 2.59 | 14.4 | 1.2 | 39 / 3.18 | 1.09/0/2.43/4.35/3.24/2.94 |
| skip idio bottom tertile | 209 | 71.3 | 2.05 | 22.5 | 3.4 | 62 / 2.87 | 1.10/.87/1.34/3.27/2.29/2.93 |
| rank by most negative idio | 308 | 73.7 | 2.70 | 58.5 | 4.3 | 100 / 3.37 | 2.41/.87/1.38/5.69/1.89/3.43 |

Findings: direction mildly matches the literature (stocks lagging their sector win 77.7% vs 70.3%, PF 3.1 vs 2.5), but the gain is small, L12 PF is unchanged (3.38 vs 3.37), 2023 and 2025 are worse than live, and the 2021 PF is tiny-sample noise (few losers). Return falls 60.6 -> 37.2 because half the trades are dropped. Ranking by idio instead of peer weakness lowers PF and return. The live peer-weakness rank already captures the sector component.
Verdict: NOT a promotion candidate; not added to challenger.py. Next: own-idea run (e.g. correlation of candidate with held book / per-day cluster cap) or earnings-date test if dated data appears.

## 2026-11-13 (run 41) - signal-day cluster size, per-day cap and position cap on the LIVE vol60>=1.75% setup (own idea; follow-up listed in runs 39-40; lab_cluster.py)
Source: none (own idea). Rules: LIVE trade list (A+E+F, SPY>200d, breadth>=10%, vol60>=1.75, hold 7, stop 4 ATR, 10% x 12, 4/day). Cluster = number of base signals on the signal date (84 days with 1, 68 with 2, 26 with 3, then a long tail up to 24). Variants: per_day 1/2/3/6, max_pos 8/16, subsets by cluster size and by 3-signal-day trailing heat (median split). 10 variants tried; discount accordingly.

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| per_day 1 | 208 | 70.7 | 2.22 | 25.4 | 3.3 | 66 / 2.63 | 2.79/.87/1.25/3.44/1.51/2.61 |
| per_day 2 | 281 | 73.3 | 2.67 | 49.8 | 4.2 | 91 / 3.27 | 2.25/.87/1.43/4.20/2.58/3.17 |
| per_day 3 | 300 | 73.7 | 2.76 | 56.8 | 4.3 | 98 / 3.20 | 2.29/.87/1.63/4.57/2.23/3.44 |
| per_day 6 | 311 | 74.0 | 2.84 | 61.8 | 4.3 | 100 / 3.39 | 2.41/.87/1.60/4.75/2.51/3.44 |
| max_pos 8 or 16 | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | identical to LIVE |
| cluster 1-2 signals only | 160 | 69.4 | 2.31 | 22.4 | 3.6 | 55 / 2.87 | 2.03/.75/.98/3.74/2.14/3.13 |
| cluster 3+ signals only | 177 | 75.7 | 2.82 | 31.3 | 3.1 | 55 / 3.79 | 2.67/-/2.39/3.97/2.06/3.62 |
| cluster 5+ signals only | 103 | 82.5 | 4.53 | 25.3 | 1.8 | 38 / 4.98 | 2.26/-/91/10.4/2.92/4.11 |
| 3-day heat <= median | 156 | 67.3 | 1.84 | 14.7 | 4.6 | 41 / 1.80 | 1.80/.87/.58/7.20/.97/1.94 |

Findings: (1) The position cap never binds on this filtered setup (8, 12 and 16 slots give identical results), so 12 slots is more than needed and nothing is gained by tuning it. (2) The 4/day cap barely matters (6/day adds 3 trades and nothing else; 1-3/day cuts return and PF), so live 4 is fine. (3) Isolated signals (1-2 per day) are clearly weaker (PF 2.3, win 69%) than clustered ones (3+: PF 2.8, win 76%; 5+: PF 4.5, win 82%), the same market-wide washout effect already captured by the breadth>=10% gate and the SPY-dip sizing tests (runs 19-20, 32). Skipping the sparse days would halve return (61.7 -> 31) for a small PF gain and 2023 is worse in the 3+ subset only by sample size, so it is not worth a rule. The 5+ subset PF is inflated by years with almost no losers (2023 PF 91).
Verdict: NOT a promotion candidate; not added to challenger.py; no live change suggested. Next: web-research run (e.g. VIX proxy via VIXY term structure, true PEAD if dated earnings data appears, or a short-hold overnight sleeve variant).

## 2026-11-13 (run 42) - exit rules (RSI2>70, close>SMA5/SMA10, prior-high OR RSI2>70, prior-high AND SMA5) re-tested on the LIVE vol60>=1.75% setup (own idea; run 25 was on the old setup; lab_exit2.py)
5 variants vs live (n=308, win 74.4, PF 2.83, ret 60.6, DD 4.3, L12 PF 3.37). rsi70: PF 2.04, ret 47.3; prior-high OR rsi70: PF 2.78, ret 58.1, L12 3.30 (2024 better, 2021/2023/2025 worse); ma5: PF 2.33, ret 51.2; ma10: PF 1.70, ret 39.1; prior-high AND ma5: PF 2.32, ret 54.2. Every variant is below live on PF, return and last 12 months.
Verdict: NOT a promotion candidate; not added to challenger.py. The live "close > prior high" exit stays.

## 2026-11-13 (run 43) - own-stock same-calendar-month seasonality (Heston-Sadka 12-month cycle) as conditioner of the LIVE vol60>=1.75% setup (web-seeded; lab_seas.py)
Sources: https://www.nber.org/papers/w20815.pdf , https://quantpedia.com/strategies/12-month-cycle-in-cross-section-of-stocks-returns , https://rhsmith.umd.edu/news/seasonality-stock-market-returns (search snippets only; claim unverified, rules are my own). Rules: seasonal = mean return of the stock in the same calendar month over the prior 2-5 completed years (needs >=2 years, so only 261 of 308 live trades, 2023+, qualify). Split/rank the LIVE trade list (breadth>=10%, weakest-peer rank, vol60>=1.75, 10% x 12, 4/day). 7 variants tried, no tuned thresholds (median/tertiles).

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref (all) | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 1.72/4.70/2.51/3.44 |
| LIVE ref (with feature) | 261 | 74.7 | 3.00 | 53.0 | 4.3 | 100 / 3.39 | 1.72/4.70/2.51/3.44 |
| seasonal >= median | 142 | 75.4 | 3.06 | 30.4 | 2.3 | 59 / 3.15 | 1.93/4.27/2.40/3.36 |
| seasonal < median | 138 | 72.5 | 2.59 | 18.6 | 2.9 | 44 / 4.01 | 1.80/5.11/1.30/3.65 |
| seasonal top tertile | 101 | 73.3 | 2.66 | 19.2 | 1.9 | 39 / 2.43 | 1.06/5.86/1.74/2.76 |
| seasonal bottom tertile | 92 | 72.8 | 2.50 | 11.5 | 2.0 | 24 / 3.28 | 1.76/6.20/1.45/2.94 |
| skip bottom tertile | 187 | 74.9 | 2.99 | 38.7 | 3.3 | 79 / 3.44 | 1.94/4.31/2.04/3.67 |
| rank by highest seasonal | 258 | 74.0 | 2.89 | 50.5 | 4.3 | 100 / 3.39 | 1.50/4.73/2.33/3.44 |

Findings: no seasonal effect inside the live setup. Win rate and PF are flat across halves/tertiles (73-75% win), the top tertile is not better than the bottom, L12 PF flips sign of the difference (top tertile 2.43 vs below-median 4.01), and ranking by seasonal leaves PF unchanged while lowering return. Only ~3.5 years of eligible trades, so power is low, but nothing points the right way.
Verdict: NOT a promotion candidate; not added to challenger.py. Next: own-idea run (e.g. gap between signal close and next open as entry-timing check, or true PEAD if dated earnings data appears).

## 2026-11-13 (run 44) - strategy self-timing: skip/favour new entries by the LIVE setup's own last K closed trades (own idea; untested meta-filter; lab_meta.py)
Source: none (own idea; "trade the equity curve" concept, rules are my own). Rules: LIVE trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75, hold 7, stop 4 ATR, 10% x 12, 4/day). History = trades of the LIVE ref portfolio closed strictly before the signal date (needs K closed trades, otherwise allowed). 6 variants tried, thresholds not tuned beyond the single round value each; mild multiple-comparison discount.

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| skip if last10 win%<50 | 291 | 75.3 | 3.18 | 63.6 | 2.4 | 100 / 3.39 | 2.41/.87/2.54/4.70/2.75/3.44 |
| skip if last10 mean pnl<0 | 274 | 74.8 | 3.12 | 58.8 | 2.4 | 95 / 3.36 | 1.93/.87/2.54/4.70/2.88/3.41 |
| skip if last20 mean pnl<0 | 275 | 73.5 | 2.88 | 56.9 | 4.9 | 100 / 3.39 | 2.41/.87/1.52/4.67/2.72/3.44 |
| only if last10 win%<=70 (after weak stretch) | 121 | 70.2 | 2.07 | 13.6 | 2.6 | 38 / 3.86 | 2.66/-/.58/2.58/2.16/3.01 |
| only if last10 mean pnl<=1% | 125 | 70.4 | 2.19 | 14.5 | 2.6 | 29 / 3.12 | 2.18/-/1.47/4.50/2.41/2.01 |
| skip if last5 has >=2 stops (pnl<-3%) | 280 | 75.7 | 3.18 | 62.2 | 3.4 | 96 / 3.35 | 2.18/.87/2.19/4.70/2.75->3.50/3.44 |

Findings: no "hot hand" (the "only after weak/cool stretch" variants are clearly worse), and the cold-streak skip is mildly protective: skipping after a last-10 win rate below 50% removes 17 trades, lifts PF 2.88 -> 3.18, nearly halves max drawdown (4.3 -> 2.4), no year is worse, but it only changes 2023 and 2025, L12 is identical (the gate never fired in the last 12 months) and the effect rests on ~17 trades in 2 years. The 20-trade window does nothing. Important implementation caveat: the gate was computed from the hypothetical LIVE-ref history; live, skipped periods produce no closed trades, so the gate would freeze unless shadow (paper-only) trades of skipped signals are tracked.
Verdict: NOT a promotion candidate (L12 not improved, tiny sample, needs shadow-trade bookkeeping); not added to challenger.py. Watch-list idea: revisit when more data accumulates. Next: web-research run (VIXY term structure / true PEAD if dated earnings data appears).

## 2026-11-13 (run 45) - stock-specific reversion tendency (trailing lag-1 autocorrelation; the stock's own earlier signal results) as conditioner of the LIVE vol60>=1.75% setup (web-seeded; lab_stockmem.py)
Sources: web search for RSI2/gap entry-timing write-ups returned mostly marketing-grade pages; the one fetched, https://www.quantrocket.com/blog/buy-or-sell-down-gaps/ (large down-gaps in stocks keep falling intraday, small gaps in uptrends recover; 2014-2020, 1-min data, no multi-day test), only confirmed that next-open/gap entry timing was already covered by runs 5/7/22, so I switched to a new idea with my own rules (Lo-MacKinlay style autocorrelation; unverified). Rules: (a) lag-1 autocorrelation of daily returns over the trailing 252 sessions on the signal day (negative = mean-reverting stock); (b) mean pnl of the same symbol's earlier closed rule signals (all-universe signal list, closed strictly before the signal date, needs >=3). Split/rank the LIVE trade list (breadth>=10%, weakest-peer rank, vol60>=1.75, 10% x 12, 4/day). 8 variants tried, median/tertile cuts only, no tuning.

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref (all) | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| LIVE ref (with autocorr) | 290 | 74.5 | 3.02 | 60.0 | 4.3 | 100 / 3.39 | 3.83/.87/1.72/4.70/2.51/3.44 |
| autocorr < median | 157 | 73.2 | 2.84 | 25.1 | 2.2 | 60 / 3.89 | 2.59/.12/1.64/6.59/2.17/3.76 |
| autocorr >= median | 154 | 74.0 | 2.75 | 28.5 | 3.2 | 42 / 3.02 | -/-/1.57/4.37/1.56/3.22 |
| autocorr bottom tertile | 108 | 73.1 | 2.49 | 13.1 | 1.7 | 48 / 2.99 | 2.56/.26/.77/5.92/1.82/2.87 |
| autocorr top tertile | 99 | 69.7 | 2.42 | 15.8 | 3.7 | 28 / 3.51 | -/-/.86/5.84/1.18/3.34 |
| rank by lowest autocorr | 291 | 74.2 | 2.96 | 59.0 | 4.3 | 100 / 3.39 | 3.83/.87/1.45/5.85/2.18/3.46 |
| LIVE ref (with own history) | 245 | 76.3 | 3.70 | 60.5 | 2.6 | 100 / 3.39 | tiny-n 2021 / 0 / 3.36/5.70/2.51/3.44 |
| own-history mean pnl > 0 | 179 | 74.3 | 3.76 | 42.4 | 2.3 | 68 / 3.55 | 2021 n tiny/0/2.75/7.04/2.43/3.68 |
| own-history mean pnl <= 0 | 78 | 76.9 | 2.90 | 12.3 | 1.2 | 37 / 2.95 | -/0/2.01/3.38/3.77/2.91 |
| rank by own-history pnl | 246 | 76.4 | 3.77 | 60.7 | 2.7 | 100 / 3.52 | 2021 n tiny/0/2.99/6.11/2.51/3.63 |

Findings: no stock-level reversion memory. Low-autocorrelation ("mean-reverting") stocks do not beat high-autocorrelation ones (PF 2.84 vs 2.75; tertiles go the wrong way: bottom 2.49 vs top 2.42, win rate 73 vs 70), ranking by autocorrelation leaves PF/return flat. Own-history sign gives PF 3.76 vs 2.90 but the comparison base (with-history subset, PF 3.70) already shows the gain is a sample-selection effect (early 2021 trades drop out because they have no history), so the positive group is no better than its parent; returns fall to 42%. Years with real counts do not agree (2025: 2.43 vs 3.77).
Verdict: NOT a promotion candidate; not added to challenger.py. Per-stock memory adds nothing beyond vol60>=1.75. Next: own-idea run (e.g. true PEAD if dated earnings data appears; VIXY-based term-structure proxy is limited by the cache).

## 2026-11-13 (run 46) - "4% momentum burst" continuation sleeve: buy big up-days on volume, short hold (web-seeded, own rules; lab_burst.py)
Sources: https://tikamalma.substack.com/p/4-momentum-burst-detailed-research , https://www.thepatternsite.com/Volume.html (search-result titles only, not fetched; claims unverified). Rules: stock close >= +X% vs prior close, volume > 1.5x 20d avg (variants), close in top 25% of day range, SMA50>200 trend, SPY>200d, ATR%<6%, 5-day cooldown per symbol; enter like other sleeves, stop 4 ATR, fixed hold 3/5/10 days; 10% x 12, 4/day. Compared alone and added to the LIVE vol60>=1.75% trade list. 6 variants tried, none tuned beyond the round values.

| Variant (alone) | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| burst 4%, vol1.5x, hold5 | 504 | 51.4 | 1.13 | 13.1 | 13.2 | 119 / 0.88 | 2.65/.63/1.35/.82/1.06/.90 |
| burst 4%, vol1.5x, hold3 | 527 | 51.4 | 1.09 | 7.3 | 14.8 | 123 / 0.99 | 2.69/.65/1.07/.74/1.13/1.01 |
| burst 4%, vol1.5x, hold10 | 449 | 50.1 | 1.20 | 28.0 | 16.3 | 108 / 1.14 | 2.92/.57/1.21/.86/1.18/1.11 |
| burst 6%, vol1.5x, hold5 | 288 | 50.3 | 1.09 | 5.1 | 9.9 | 69 / 0.87 | 2.02/.15/1.44/.92/1.15/.93 |
| burst 4%, no vol filter, hold5 | 856 | 51.2 | 1.26 | 60.3 | 22.5 | 223 / 1.58 | 1.70/.66/1.13/1.01/1.03/1.70 |
| burst 4%, vol2x, close top 10%, hold5 | 170 | 50.0 | 1.12 | 3.9 | 8.5 | 35 / 0.60 | 2.54/.12/1.70/1.18/.92/.68 |

Combined with LIVE (same simulator, 12 slots shared): every variant lowers PF (2.88 -> 1.45-1.80) and raises drawdown (4.3 -> 6-18%); the best combined return is 144% for the no-volume variant but with PF 1.44 and 17.7% drawdown, i.e. it is just more risk taken; 2022 gets much worse in all.
Findings: no continuation edge after big up-days on daily bars in this universe; win rate ~50%, PF ~1.1, and only 2021 looks good (bull-market beta). The sleeve is not diversifying: it is long-only, regime-gated by the same SPY>200d filter, and takes slots from the high-PF live trades.
Verdict: NOT a promotion candidate; not added to challenger.py. Next: own-idea run (e.g. sizing by per-stock realized downside, or true PEAD if dated earnings data appears).

## 2026-11-13 (run 47) - idle-cash overlay: park unused capital of the LIVE setup in SPY (own idea; portfolio-level; lab_cashspy.py)
Source: none (own idea; motivated by runs 9/32/35/36 repeatedly noting that restrictive filters leave cash idle). Rules: LIVE trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75, hold 7, stop 4 ATR, 10% x 12, 4/day). Each day the cash fraction = 1 - 10% x open positions; overlay earns cash fraction x SPY daily return, either only when the prior SPY close > SMA200 or always, at 100% or 50% of cash. Daily series with trade pnl booked on exit date (so MaxDD is realised-only, same basis for all rows). 4 variants tried; no tuning.

| Variant | Ret % | MaxDD | Monthly Sharpe | Last 12m ret % | Return by year 21/22/23/24/25/26 |
|---|---|---|---|---|---|
| LIVE alone | 61.6 | 4.3 | 1.96 | 21.2 | 5.7/-0.1/4.2/18.1/5.8/17.3 |
| cash->SPY if SPY>200d, 100% | 127.7 | 19.1 | 1.32 | 25.8 | 18.7/-15.1/13.9/38.3/14.4/25.3 |
| cash->SPY if SPY>200d, 50% | 93.1 | 9.5 | 1.65 | 23.6 | 12.1/-7.8/9.1/28.0/10.2/21.4 |
| cash->SPY always, 50% | 111.5 | 13.1 | 1.58 | 26.3 | 12.1/-9.6/16.1/28.0/13.1/24.0 |
| cash->SPY always, 100% | 167.7 | 25.3 | 1.24 | 31.3 | 18.7/-19.3/28.8/38.3/19.9/30.8 |
| SPY buy&hold (same window) | 83.1 | 25.4 | 0.83 | 12.0 | 13.0/-19.5/24.3/23.3/16.3/12.9 |

Findings: the overlay is just SPY beta added on top. Return rises, but Sharpe falls (1.96 -> 1.24-1.65), drawdown grows 2-6x, and 2022 turns from flat (-0.1%) to -8..-19% (the SPY>200d gate does not avoid the 2022 bear, it lags). The live setup's value is its near-zero market exposure (~uncorrelated, PF 2.9, DD 4.3%); diluting that with index beta contradicts the goal. A user who wants more return should use the already-logged size-up (15% x 8) or run the sleeve next to a separately held index position by choice, not inside the bot.
Verdict: NOT a promotion candidate; not added to challenger.py. Next: web-research run (e.g. sector-level washout / VIXY term-structure proxy, or true PEAD if dated earnings data appears).

## 2026-11-13 (run 48) - overbought-fade SHORT sleeve in bear regimes (Connors-style RSI2 short; web-seeded topic, own rules; lab_short.py)
Sources: search only (https://www.quantconnect.com/research/15367/short-term-reversal/, https://quantifiedstrategies.substack.com/p/turnaround-tuesday-strategy-backtest; result titles, not fetched; claims unverified). Rules: stock RSI2 > 95 (or 98) at close, stock < SMA200, SPY < SMA200 (or sweep "bear" regime, or no gate, or no stock trend), short at close, stop 4 ATR, fixed hold 5 (or 3) days, 5-day cooldown per symbol; 10% x 12, 4/day; compared alone and added to the LIVE vol60>=1.75% list. 6 variants, no tuning.

| Variant (alone) | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF by year |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| short r2>95, SPY<200d, stk<200d, hold5 | 288 | 42.7 | 0.92 | -5.9 | 21.5 | 9 / 0.30 | -/1.25/.28/-/.41/.30 |
| short r2>98, same | 135 | 46.7 | 0.99 | -0.6 | 8.1 | 3 / 0.0 | -/1.06/.38/-/.91/0 |
| short r2>95, "bear" regime gate | 161 | 37.9 | 0.71 | -11.4 | 19.2 | 9 / 0.30 | -/.95/.05/-/.52/.30 |
| short r2>95, no market gate | 1140 | 47.2 | 0.89 | -22.3 | 38.2 | 193 / 0.65 | .59/1.51/.74/.79/.88/.57 |
| short r2>95, SPY<200d, no stock trend | 468 | 44.2 | 0.95 | -4.8 | 26.2 | 29 / 0.47 | -/1.25/.33/-/.70/.47 |
| short r2>95, hold3 | 325 | 47.1 | 0.90 | -6.3 | 18.0 | 9 / 0.84 | -/1.19/.23/-/.46/.84 |

Combined with LIVE: every variant lowers PF (2.88 -> 1.09-1.89) and raises drawdown (4.3 -> 7.7-16.5%); the least-bad (r2>98) gives 60.7% return / PF 1.89, i.e. nothing gained.
Findings: shorting overbought stocks in bear regimes has no edge on this universe; win rate 38-47%, PF <=1, only 2022 (the one sustained bear) is above 1 and even that is thin; 2023 and 2025 bear-gate bounces destroy it. Confirms the standing skepticism on shorts (violent bear-market rallies in a survivor universe of large caps).
Verdict: NOT a promotion candidate; not added to challenger.py. Next: own-idea run (e.g. sizing by per-stock realized downside; true PEAD if dated earnings data appears).

## 2026-11-14 (run 49) - downside semi-deviation, up/down vol asymmetry and worst-day crash history as selectors on the LIVE setup (own idea; follow-up listed in run 48; lab_downvol.py)
Source: none (own idea). Rules: LIVE trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, hold 7, stop 4 ATR, 10% x 12, 4/day). Features over the last 60 daily returns: downside semi-deviation sqrt(mean(min(r,0)^2)), upside semi-deviation, worst single-day return. Variants: (a,b) drop the vol60 filter and require downside dev >=1.3 / >=1.5; (c,d) inside LIVE split by down/up ratio <1 vs >=1; (e,f) inside LIVE split by worst day > -8% vs <= -8%. 6 variants, thresholds not tuned (one pass), so a luck discount of roughly 1-in-6 applies to any "winner".

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF by year 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| breadth only (no vol filter) | 605 | 68.6 | 1.79 | 52.3 | 5.6 | 137 / 2.59 | 2.04/.13/1.35/1.93/1.71/2.66 |
| no vol filter, downside dev >=1.3 | 180 | 73.3 | 2.84 | 36.4 | 3.7 | 55 / 3.75 | 6.29/0.0/1.22/3.36/1.90/4.81 |
| no vol filter, downside dev >=1.5 | 131 | 74.8 | 3.32 | 31.4 | 2.7 | 43 / 5.21 | 3.58/-/1.51/3.59/2.80/5.98 |
| LIVE & down/up ratio <1 | 289 | 74.0 | 2.69 | 53.4 | 4.7 | 96 / 3.11 | 2.43/.87/1.55/4.76/2.32/3.06 |
| LIVE & down/up ratio >=1 | 26 | 76.9 | 5.07 | 5.1 | 0.5 | 5 / n.a. | 0/-/.87/6.08/5.04/- |
| LIVE & worst day > -8% | 269 | 72.9 | 2.62 | 42.6 | 3.8 | 88 / 2.86 | 3.18/.87/1.53/5.62/1.46/3.13 |
| LIVE & worst day <= -8% | 55 | 70.9 | 2.25 | 9.7 | 2.2 | 16 / 5.01 | .44/-/.55/2.48/3.83/4.20 |

Findings: downside semi-deviation is just another face of the vol60 filter (it selects the same high-vol names); it reaches PF 2.8-3.3 but at roughly half the trades and half the return (31-36% vs 61.7%), with 2023 weaker (1.2-1.5 vs 1.72) and 2021 wildly unstable. Splitting LIVE by down/up asymmetry or by crash history gives no usable improvement: the "bad" halves (ratio<1, worst day > -8%) hold most of the return, the other halves are tiny samples (26 and 55 trades, 5 and 16 in the last 12 months) with erratic yearly PF. No monotone, stable pattern, so no edge beyond vol60 itself.
Verdict: NOT a promotion candidate; not added to challenger.py. Live vol60>=1.75% remains the better selector (same PF band, double the return). Next: web-research run (e.g. sector-level washout / VIXY proxy, or true PEAD if dated earnings data appears).

## 2026-11-14 (run 50) - sector-level washout (share of same-sector peers with RSI2<10 on the signal day) as conditioner of the LIVE setup (web-seeded; lab_secwash.py)
Source: search only (https://sentimentrader.com/blog/massive-capitulation-in-the-utilities-sector; result titles only, not fetched; claims unverified). Rules: LIVE trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75, hold 7, stop 4 ATR, 10% x 12, 4/day); peer RSI2<10 share computed per signal over same-sector symbols (>=3 peers). Variants tried: 6 (thresholds 10/20/35/50% plus a rank variant); all post-hoc, so any winner is discounted for multiple comparisons.

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF by year 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| sector washout >=20% | 216 | 71.8 | 2.73 | 37.8 | 3.8 | 67 / 3.87 | 2.45/.12/1.09/4.85/2.16/4.79 |
| sector washout <20% | 112 | 75.9 | 2.29 | 15.3 | 2.4 | 39 / 2.56 | 2.49/-/2.07/4.52/1.63/2.14 |
| sector washout >=35% | 158 | 71.5 | 2.50 | 22.4 | 2.8 | 50 / 3.89 | 2.46/0/1.03/5.37/1.54/4.78 |
| sector washout <10% | 63 | 76.2 | 1.83 | 4.9 | 1.4 | 22 / 1.34 | .65/-/4.19/10.07/1.16/1.38 |
| sector washout >=50% | 115 | 72.2 | 2.70 | 18.4 | 2.0 | 33 / 4.07 | 3.56/0/1.57/5.38/1.49/5.10 |
| rank by highest sector washout | 308 | 74.0 | 2.82 | 60.6 | 4.3 | 100 / 3.39 | 2.41/.87/1.58/4.67/2.51/3.44 |

Findings: no useful separation. Every washout threshold has lower PF than the live reference over the full period and about half the return; the high-washout buckets look better only in the last 12 months (PF 3.9-4.1 on 33-67 trades) while 2022 and 2023 get worse (2022 PF 0-0.12). Ranking by sector washout changes nothing (already captured by peer-weakness rank and the market breadth gate). Sector washout is just a thinner copy of the market breadth filter.
Verdict: NOT a promotion candidate; not added to challenger.py. Next: own-idea run (e.g. VIXY/vol-term proxy, or true PEAD if dated earnings data appears).

## 2026-11-14 (run 51) - cross-sectional return dispersion (universe stdev of 1d returns, trailing-250d percentile) as conditioner of the LIVE setup (own idea; lab_disp.py)
Rules: LIVE trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75, hold 7, stop 4 ATR, 10% x 12, 4/day); dispersion percentile uses only prior 250 days. Variants tried: 4 (split at 0.5 and 0.8); post-hoc, discount for multiple comparisons.

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF by year 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| dispersion pct >= 0.5 | 167 | 74.3 | 3.79 | 40.2 | 2.1 | 67 / 4.76 | 4.97/.87/1.78/7.28/2.49/4.63 |
| dispersion pct < 0.5 | 168 | 74.4 | 2.13 | 19.2 | 3.9 | 42 / 2.12 | 2.31/-/1.10/3.54/2.54/2.08 |
| dispersion pct >= 0.8 | 82 | 73.2 | 3.78 | 21.0 | 2.1 | 39 / 4.04 | 115.9/0/.23/11.45/1.83/4.01 |
| dispersion pct < 0.8 | 239 | 74.5 | 2.47 | 35.5 | 3.6 | 65 / 3.05 | 1.87/-/1.95/3.27/2.17/3.23 |

Findings: the upper-half bucket has higher PF in every year (>= live in all 6) and lower drawdown, but halves the trade count so total return falls (40.2 vs 61.7%, capital sits idle); win rate is identical (74%), so the gain is in loss size, not hit rate. The top-quintile cut is unstable by year. The ">=0.5" effect is likely partly the same stress information as the breadth gate.
Verdict: NOT a promotion candidate (fails total-return bar); not added to challenger.py. Possible follow-up: use it as a size tilt (1.5x above median / 0.75x below) rather than a filter.

## 2026-11-14 (run 52) - dispersion SIZE TILT (follow-up of run 51) and prior-21d-return conditioning of the LIVE setup (web-inspired, unverified: https://alphaarchitect.com/how-volatility-and-turnover-affect-return-reversals/ and https://quantpedia.com/short-term-return-reversals-and-intraday-transactions/ , titles only, not fetched; rules my own; lab_dsz.py)
Rules: LIVE trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75, hold 7, stop 4 ATR, 10% x 12, 4/day). Size tilt scales pnl_pct (PF/return size-weighted) by hi when the universe 1d-return dispersion percentile (prior 250d, no look-ahead) >= 0.5, else lo. Same trades taken, only size changes. 6 variants this run (threshold 0.5 reused from run 51, not tuned, but run 51 looked at the same data, so the discount is real: ~4 dispersion looks in total).

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF by year 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| tilt 1.5x / 0.75x | 308 | 74.4 | 3.25 | 85.3 | 4.2 | 100 / 3.91 | 2.84/.87/1.93/5.49/2.57/3.87 |
| tilt 1.25x / 0.75x (avg size ~1.0) | 308 | 74.4 | 3.16 | 70.2 | 3.9 | 100 / 3.78 | 2.71/.87/1.87/5.28/2.55/3.77 |
| tilt 1.5x / 1.0x | 308 | 74.4 | 3.10 | 91.7 | 5.0 | 100 / 3.70 | 2.65/.87/1.84/5.16/2.54/3.70 |
| prior 21d ret < -10% | 15 | 60.0 | 1.61 | 1.6 | 1.7 | 3 / 9.62 | too few trades |
| prior 21d ret >= -10% | 296 | 75.0 | 3.01 | 59.2 | 3.6 | 97 / 3.21 | 3.26/.87/1.97/4.53/2.62/3.20 |
| prior 21d ret >= 0% | 195 | 76.4 | 3.41 | 41.1 | 3.7 | 65 / 5.94 | 3.99/.12/1.45/4.50/3.09/7.91 |

Findings: the tilt beats LIVE on PF, return, last-12-months PF and in every year (2022 ties; no trades differ, 2022 has little signal), with equal or lower drawdown for 1.25/0.75, whose average size is about 1x so the gain is not just extra leverage (+8.5 pts return, PF 2.88 -> 3.16, DD 4.3 -> 3.9). Mechanism is plausible (reversals pay more in high-dispersion stress, consistent with run 51's split) and it uses a size rule rather than a filter, so no trades are lost. Caveats: the dispersion feature was found on this same data in run 51, the size uplift per year (+6 to +17% PF) is modest, and execution slippage at larger size is not modelled. The prior-21d-return split is noise (15 trades below -10%; the >=0% bucket is unstable in 2022/2023 and halves return).
Verdict: PROMOTION CANDIDATE (size rule only, modest; recommend 1.25x / 0.75x). Added to challenger.py as "lab run52". Prior-21d-return: NOT a candidate. Next: web-research run on something other than conditioners (e.g. true PEAD if dated earnings data appears), or re-check the tilt on next month's data.

## 2026-11-14 (run 53) - correlated-stress regime (universe average correlation with the equal-weight index, 20d, trailing-250d percentile) as filter / size tilt on the LIVE setup (web-seeded: https://quantpedia.com/short-term-correlated-stress-reversal-trading/ , title only, not fetched, claims unverified; rules my own; lab_corr.py)
Rules: LIVE trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75, hold 7, stop 4 ATR, 10% x 12, 4/day). Corr = mean over universe stocks of the 20d correlation of daily returns with the equal-weight universe return; percentile uses prior 250 days only. Variants tried: 7 (splits at 0.5 / 0.8, two size tilts); discount any winner.

| Variant | n | Win % | PF | Ret % | MaxDD | L12 n / PF | PF by year 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| corr pct >= 0.5 | 77 | 70.1 | 2.58 | 9.9 | 1.8 | 19 / 6.81 | 4.94/0/1.06/1.93/2.76/2.84 |
| corr pct < 0.5 | 238 | 74.4 | 2.86 | 46.5 | 4.4 | 82 / 3.13 | 1.49/1.89/1.73/6.94/2.38/3.49 |
| corr pct >= 0.8 | 19 | 57.9 | 2.67 | 2.7 | 1.2 | 2 / 0.88 | too few |
| corr pct < 0.8 | 289 | 75.4 | 2.90 | 57.5 | 4.3 | 98 / 3.41 | 1.89/.87/1.72/5.75/2.63/3.48 |
| tilt 1.25x if corr>=.5 else 0.75x | 308 | 74.4 | 2.83 | 50.0 | 3.3 | 100 / 3.53 | 2.74/.64/1.71/3.88/2.56/3.41 |
| inverse tilt 1.25x if corr<.5 else 0.75x | 308 | 74.4 | 2.92 | 74.2 | 5.4 | 100 / 3.29 | 2.15/1.11/1.73/5.60/2.47/3.46 |

Findings: no edge. Only 25% of live signals occur in high-correlation regimes (breadth gate already selects stress days), the split gives no PF difference (2.58 vs 2.86), and tilting toward high correlation lowers PF and return (2.83 / 50%) while the inverse tilt only adds return via leverage (avg size ~1.0 but DD 5.4 vs 4.3) with PF flat. Unlike dispersion (run 51/52), correlation level carries no usable information beyond the breadth gate.
Verdict: NOT a promotion candidate; not added to challenger.py. Run 52 dispersion tilt remains the only open candidate. Next: own-idea robustness check of the run-52 tilt (threshold 0.4/0.6, early/late halves) or a different web family.

## 2026-11-14 (run 54) - inverse-volatility (equal-risk) trade sizing on the LIVE setup (own idea; web search for volatility-scaled reversal returned only title-level hits, e.g. https://quantpedia.com/testing-an-ai-assisted-research-workflow-for-multi-asset-pullback-strategy-discovery/, not fetched; lab_invvol.py)
Rules: LIVE trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75, hold 7, stop 4 ATR, 10% x 12, 4/day). Size multiplier = clip(target/vol60, lo, hi), emulated by scaling pnl (PF size-weighted). Controls: the opposite (direct) vol tilt. 5 variants tried (discount any winner).

| Variant | n | Win % | PF | Ret % | MaxDD | Sharpe | L12 PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| inv-vol 2.5, clip .5-1.5 | 308 | 74.4 | 2.70 | 54.7 | 3.8 | 2.27 | 3.15 | 2.02/.67/1.65/5.03/2.60/2.90 |
| inv-vol 2.5, clip .75-1.25 | 308 | 74.4 | 2.71 | 56.1 | 4.2 | 2.29 | 3.18 | 2.16/.68/1.58/4.87/2.57/3.02 |
| inv-vol 3.0, clip .5-1.5 | 308 | 74.4 | 2.72 | 67.3 | 4.6 | 2.29 | 3.18 | 2.15/.68/1.62/5.00/2.61/2.94 |
| DIRECT tilt v/2.5, clip .5-1.5 | 308 | 74.4 | 2.94 | 70.6 | 4.9 | 2.16 | 3.51 | 2.78/1.14/1.67/4.47/2.36/3.88 |
| DIRECT tilt v/2.5, clip .75-1.25 | 308 | 74.4 | 2.97 | 66.2 | 4.6 | 2.22 | 3.54 | 2.73/1.14/1.65/4.66/2.45/3.82 |

Findings: equal-risk sizing does not help: PF falls 2.83 -> 2.70, L12 PF falls, Sharpe flat (2.27-2.29 vs 2.28); the return rise in the 3.0 version is only added exposure. The direct tilt (bigger on more volatile names) lifts PF/return but Sharpe falls (2.16-2.22) and drawdown rises (4.6-4.9 vs 4.3) - it is mostly extra leverage, consistent with runs 9/31 (vol60 dose-response already captured by the live filter).
Verdict: NOT a promotion candidate; not added to challenger.py. Next: web-sourced idea on cross-asset/sector-ETF reversion sleeve, or robustness of the run-52 dispersion tilt (threshold/halves).

## 2026-11-14 (run 55) - robustness of the run-52 dispersion size tilt: threshold 0.3-0.7, smooth tilts, early/late halves (own idea; lab_dsz2.py)
Rules: LIVE trade list (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75, hold 7, stop 4 ATR, 10% x 12, 4/day). Size x1.25 if universe 1d-return dispersion percentile (prior 250d) >= thr else x0.75; two smooth linear tilts. 7 new variants (cumulative dispersion looks now ~11, so discount). No web source this run (own robustness check).

| Variant | n | Win % | PF | Ret % | MaxDD | Sharpe | L12 PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 2.32 | 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| thr 0.3 | 308 | 74.4 | 3.08 | 76.9 | 4.4 | 2.41 | 3.49 | 2.94/.87/1.89/5.23/2.27/3.75 |
| thr 0.4 | 308 | 74.4 | 3.08 | 72.9 | 3.9 | 2.37 | 3.61 | 2.74/.87/1.94/5.00/2.29/3.86 |
| thr 0.5 (run 52) | 308 | 74.4 | 3.16 | 70.2 | 3.9 | 2.35 | 3.78 | 2.71/.87/1.87/5.28/2.55/3.77 |
| thr 0.6 | 308 | 74.4 | 3.21 | 67.1 | 3.9 | 2.39 | 3.74 | 3.10/.57/1.66/5.25/2.80/3.71 |
| thr 0.7 | 308 | 74.4 | 3.05 | 59.6 | 3.9 | 2.40 | 3.35 | 3.02/.52/1.56/5.42/2.64/3.37 |
| smooth 0.75+0.5*pct | 308 | 74.4 | 3.05 | 67.8 | 4.1 | 2.38 | 3.53 | 2.74/.74/1.78/5.11/2.45/3.63 |
| smooth 0.5+1.0*pct | 308 | 74.4 | 3.22 | 74.0 | 3.9 | 2.40 | 3.66 | 3.16/.65/1.84/5.54/2.40/3.80 |
| Early half (to 2024-06-13): ref vs thr .5 tilt | 138 | 74.6 | 2.52 vs 2.83 | 19.4 vs 20.9 | 4.3 vs 3.9 | 1.77 vs 1.86 | - | |
| Late half: ref vs thr .5 tilt | 170 | 74.1 | 3.17 vs 3.39 | 35.5 vs 40.8 | 2.6 vs 2.6 | 2.77 vs 2.71 | 3.39 vs 3.78 | |

Findings: the tilt is not a threshold artifact: every threshold 0.3-0.7 and both smooth forms beat LIVE on PF (+0.17 to +0.34), return (except 0.7: 59.6 vs 61.7), and L12 PF, with equal or lower drawdown at 0.4+. It helps in both halves on PF. Weak points: 2022 PF falls at thr 0.6/0.7 (few trades), 2025 PF dips at thr 0.3/0.4, Sharpe gain is small (2.32 -> 2.35-2.41) and 2nd-half Sharpe is flat (2.77 vs 2.71), so the gain is modest sizing efficiency, not a new edge. Slippage at 1.25x size not modelled.
Verdict: run-52 PROMOTION CANDIDATE stands as modest and robust to threshold choice; keep 0.5 / 1.25-0.75 (middle of a flat plateau, no tuning). No new challenger variant added. Next: web-sourced new family (e.g. sector-ETF reversion sleeve) since conditioner ideas on the live setup are saturated.

## 2026-11-14 (run 56) - sector/index ETF short-term reversion sleeve, standalone and added to the LIVE setup (web-seeded; lab_etf.py)
Sources (search-result titles only, not fetched; claims unverified): https://quantifiedstrategies.substack.com/p/best-etf-for-mean-reversion-strategies , https://concretumgroup.substack.com/p/a-mean-reversion-model-for-us-sectors . Rules my own.
Rules: 15 ETFs (XLB/XLC/XLE/XLF/XLI/XLK/XLP/XLRE/XLU/XLV/XLY, QQQ, IWM, DIA, XBI); long when close>SMA200, SPY>200d gate, trigger in {RSI2<10, RSI2<5, down-3-days & RSI2<20, RSI2<5 & IBS<0.25}; exit prior-high close, hold 7, stop 4 ATR, 10% size. Standalone: max 6 pos, 2/day. Combined: added to the LIVE trade list in the shared 10% x 12, 4/day simulator. 9 variants tried (discount any winner).

| Variant | n | Win % | PF | Ret % | MaxDD | Sharpe | L12 PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| ETF alone RSI2<10 | 450 | 68.4 | 1.45 | 13.2 | 3.7 | 0.86 | 2.54 | .98/.06/1.77/1.39/2.27/2.23 |
| LIVE + ETF RSI2<10 | 790 | 68.7 | 1.81 | 60.1 | 6.5 | 1.56 | 2.57 | 1.37/.11/1.49/2.17/2.18/2.50 |
| ETF alone RSI2<5 | 240 | 64.6 | 1.20 | 3.5 | 3.8 | 0.35 | 3.11 | .92/.13/1.88/.99/1.90/2.39 |
| LIVE + ETF RSI2<5 | 545 | 68.4 | 1.94 | 53.2 | 5.7 | 1.60 | 2.98 | 1.52/.16/1.53/2.55/2.03/2.89 |
| ETF alone down3 & RSI2<20 | 422 | 65.9 | 1.26 | 7.5 | 4.4 | 0.56 | 2.06 | 1.01/.03/1.39/1.21/1.75/1.99 |
| LIVE + ETF down3 & RSI2<20 | 779 | 67.4 | 1.85 | 63.2 | 6.1 | 1.71 | 2.61 | 1.52/.09/1.58/2.17/2.00/2.66 |
| ETF alone RSI2<5 & IBS<.25 | 169 | 60.4 | 1.01 | 0.0 | 4.9 | 0.01 | 3.81 | .56/.19/1.55/.77/1.25/2.72 |
| LIVE + ETF RSI2<5 & IBS<.25 | 479 | 67.6 | 1.96 | 50.0 | 6.2 | 1.64 | 3.15 | 1.48/.21/1.46/2.50/1.87/3.08 |
| ETF alone RSI2<10, no SPY gate | 500 | 68.6 | 1.33 | 11.9 | 4.1 | 0.68 | 2.62 | .98/.56/1.33/1.39/1.91/2.31 |

Daily-pnl correlation LIVE vs ETF RSI2<10: 0.27 (moderate; they share the SPY>200d regime).
Findings: ETF reversion is a weak, low-return edge here (PF 1.0-1.45, return 0-13% at 10% size; flat or losing in 2021, strongly losing in 2022, only decent in 2023/2025/2026). Adding it to the LIVE list cuts PF (2.83 -> 1.8-1.96), Sharpe (2.28 -> 1.56-1.71) and raises drawdown (4.3 -> 5.7-6.5); returns are no better (50-63 vs 61). The sleeve competes for the 12 slots and 4/day with the far better vol60-filtered stock signals. Low-vol index ETFs fail the same vol60>=1.75 logic that makes the stock filter work (consistent with runs 8-9).
Verdict: NOT a promotion candidate; not added to challenger.py. Next: stock-selection ideas are saturated; remaining untested families are multi-day pairs/relative value inside sectors (pair spreads rather than single-stock drops) and intraday-data-dependent ideas that daily bars cannot test.

## 2026-11-16 (run 21) - exit overlays on the LIVE setup: early cut of non-working trades, profit lock, breakeven stop (web hint + own idea)
Source: https://quantpedia.com/testing-an-ai-assisted-research-workflow-for-multi-asset-pullback-strategy-discovery/ (ETF pullbacks; claims shorter holds raise Sharpe; unverified, other asset class). Also checked https://quantifiedstrategies.substack.com/p/a-simple-stochastic-pullback-strategy (not used). Script: lab_earlycut.py (re-simulates each live trade; base reproduces live exactly). Live trade list: A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, exit close>prior high, 10% x 12, 4/day. 10 variants tried (multiple-comparison discount; none won, so discount is moot).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE (vol175) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| cut at day 3 close if below entry | 326 | 65.6 | 2.07 | 42.8 | 4.7 | 1.72 | 2.17 | 2.21/.69/1.46/3.18/1.64/2.17 |
| cut at day 2 if below entry | 331 | 59.2 | 1.83 | 33.4 | 4.9 | 1.54 | 1.99 | 2.78/.34/1.27/2.31/1.59/1.96 |
| cut at day 4 if below entry-1% | 313 | 70.3 | 2.36 | 49.6 | 4.2 | 1.92 | 2.20 | 3.47/.72/1.60/3.58/2.17/2.03 |
| cut at day 5 if below entry | 311 | 70.7 | 2.40 | 50.8 | 5.3 | 1.90 | 2.63 | 2.71/.87/1.42/4.39/1.93/2.48 |
| profit lock +1.5 ATR close | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 3.37 | identical (never triggers before prior-high exit) |
| profit lock +1.0 ATR close | 308 | 74.4 | 2.76 | 57.7 | 4.3 | 2.22 | 3.32 | slightly worse |
| breakeven stop after +1 ATR close | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 3.37 | identical (never binds) |
| hold 5 (control) | 311 | 70.7 | 2.39 | 50.0 | 5.5 | 1.86 | 2.63 | worse |
| hold 10 (control) | 306 | 75.8 | 2.91 | 62.0 | 5.0 | 2.27 | 3.86 | better 2021/25... worse 2023/25; DD up, Sharpe flat |

Verdict: NOT a promotion candidate; strongly negative for the web hint. Cutting trades that are not working yet destroys edge: the losers at day 2-5 are the ones that mean-revert later (win% falls 74 -> 59-70, PF down in nearly every year). Profit locks and breakeven stops either never bind (the prior-high exit already fires first) or slightly hurt. Faster holds (5d) are worse; hold 10 is a wash (PF/return up marginally, DD 4.3 -> 5.0, Sharpe flat, mixed by year). Takeaway: the live exit (prior-high close, 4 ATR stop, 7-day time stop) is near a local optimum; do not add exit overlays. Not added to challenger.py. No live files touched.

## 2026-11-16 (run 22) - liquidity (20d dollar volume) and price-level conditioners on the LIVE setup (web hint + own idea)
Source: https://delphicalpha.substack.com/p/us-equity-cross-sectional-mean-reversion (only a liquidity/price universe screen is described; results paywalled, nothing verified). Other pages seen, not used: Quantified Strategies new-low / 3-down-day pullback posts (already covered by runs 4, 15). Script: lab_liq.py. Live trade list (A+E+F, SPY>200d, breadth>=10%, peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day) filtered by (a) the stock's 20-day median dollar volume as a percentile among the 126 universe stocks ON THE SAME DATE (time-neutral; a first version using raw dollar-volume terciles was rejected because dollar volume drifts up over time and the "top" bucket had no 2022 trades), (b) share price. 8 variants + base (multiple-comparison discount).

| Variant | Trades | Win % | PF | Ret % | Max DD % | Sharpe | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|---|
| LIVE (vol175) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 2.28 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| dollar-vol percentile top 2/3 | 257 | 75.9 | 3.32 | 58.5 | 3.4 | 2.46 | 4.63 | 2.71/.87/2.11/4.80/2.46/5.56 |
| dollar-vol bottom 2/3 | 164 | 72.0 | 1.72 | 13.3 | 2.4 | 1.27 | 1.50 | 1.24/-/.99/3.23/2.10/1.47 |
| dollar-vol top 1/3 | 169 | 74.0 | 3.89 | 40.9 | 3.0 | 2.40 | 9.10 | 76/.87/1.68/6.83/1.83/11.95 |
| dollar-vol bottom 1/3 | 62 | 66.1 | 1.31 | 2.1 | 1.5 | 0.60 | 0.82 | 1.59/-/.31/3.92/5.84/.82 |
| price >= $20 | 302 | 74.2 | 2.85 | 59.2 | 3.6 | 2.36 | 3.31 | ~same as live |
| price < $50 | 45 | 68.9 | 1.78 | 4.6 | 2.7 | 0.88 | 2.27 | weak |
| price top 2/3 | 227 | 73.1 | 2.87 | 40.8 | 2.9 | 2.26 | 3.81 | 2.04/.75/2.34/3.37/2.43/3.93 |
| price bottom 2/3 | 206 | 72.8 | 2.47 | 34.9 | 4.1 | 1.64 | 3.13 | 2.12/1.60/1.38/4.63/1.68/3.62 |

Verdict: NOT a promotion candidate, but a consistent gradient worth watching: reversion works better on the more liquid stocks and the least liquid third of the universe is poor (PF 1.31, 0.82 last 12m, only +2% return). Excluding the bottom third lifts PF 2.83 -> 3.32, Sharpe 2.28 -> 2.46, last-12m PF 3.37 -> 4.63, max DD 4.3 -> 3.4, and wins 4 of 5 non-2022 years (2025 is a hair lower, 2.46 vs 2.51), but total return is slightly LOWER (58.5 vs 60.6) because it drops 51 trades, so it fails the "beats on return" bar; with 9 variants tried the PF gain is within what selection could produce, and the 2026 sealed year is part of the last-12m number so it is not a clean holdout. Price level adds nothing beyond the dollar-volume effect (price>=$20 identical to live). Possible follow-up for the daily improvement task: a size tilt (e.g. 1.25x for top-2/3 dollar volume, 0.75x for bottom third) instead of a hard filter, and re-check when bars-cache has more history. Caveat: the universe is only 126 large stocks, so "least liquid" is still liquid in absolute terms.

## 2026-11-18 (run 41) - ticker / sector JACKKNIFE of the vol60>=1.75% LIVE setup (own idea; follow-up named in run 40; no web source this run, run 40 was web). Script: lab_jackknife.py
Question: is the live edge concentrated in a few tickers or one sector? LIVE trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day; data through 2026-10-29) are generated once, then names/sectors are removed and the portfolio simulator is re-run (freed slots go to next-ranked signals; breadth/peer features are NOT recomputed, an approximation). 24 variants tried (3 adversarial, 8 random, 13 sector).

| Variant | Trades | Win % | PF | Ret % | Max DD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| drop top-5 ex-post winners (NVDA, CRWD, KLAC, PLTR, MU) | 275 | 70.9 | 2.04 | 31.4 | 3.9 | 93 / 2.60 | 1.8/.87/1.48/2.89/1.45/2.8 |
| drop top-10 ex-post winners | 249 | 69.9 | 1.72 | 19.9 | 3.9 | 88 / 2.40 | 1.3/.12/.95/2.84/1.34/2.37 |
| drop top-20 ex-post winners | 191 | 69.6 | 1.40 | 8.4 | 2.7 | 70 / 1.61 | 1.33/0/.94/2.09/1.29/1.51 |
| random drop 20% of universe (8 seeds) | 234-270 | 72.3-76.8 | 2.34-3.01 | 34.6-54.3 | 2.4-4.6 | 67-86 / 2.7-5.1 | 2022 .0-1.63, 2023 .81-2.31 |
| leave out SMH (166 trades) | 233 | 71.7 | 2.16 | 29.4 | 3.1 | 79 / 2.55 | 1.56/0/1.42/3.52/1.68/2.64 |
| leave out XLK (132 trades) | 246 | 73.6 | 2.59 | 38.9 | 3.6 | 84 / 3.14 | 1.85/1.89/1.47/3.66/4.58/2.54 |
| leave out XLF / XLY / XBI / XLI | 273-294 | 74.4-75.7 | 2.97-3.15 | 57-61 | 3.1-4.3 | PF 3.3-4.2 | all years >=1.4 except 2022 .87 |
| other 8 sectors left out one at a time | 295-306 | ~74.5 | 2.77-2.90 | 55-61 | 4.1-4.6 | PF 3.1-3.7 | ~ LIVE |

Findings: (1) 89 symbols traded, but the top 10 (NVDA 12 trades, CRWD, KLAC, PLTR, MU, SNOW, TSLA, META, QCOM, AMD) carry ~60% of summed trade P&L. Removing the best ex-post names is a deliberately biased test (any strategy loses its best names), yet PF stays 1.4-2.0 with no loss in 2024-2026, so the edge is not a handful of lucky tickers. (2) Random 20% universe removal keeps PF 2.34-3.01 and return 35-54% in all 8 draws; 2022 is the unstable year (0.12-1.63, only a few trades), as already known. (3) Semis and tech are the engine: ~half of trades are SMH/XLK names and removing SMH cuts return 60.6 -> 29.4 (PF 2.16); removing XLK gives PF 2.59, return 38.9. The strategy therefore carries a large, correlated AI/semis-beta exposure inside the high-vol60 filter (the vol filter naturally selects these names). No sector removal makes it unprofitable. (4) Removing financials/consumer/biotech/industrials slightly RAISES PF, but with ~25-30 trades each that is within noise; no sector exclusion is suggested.
Verdict: NOT a promotion candidate; no challenger.py change. Risk note for the daily improvement round: live performance depends on semis/tech participation; a semis drawdown regime (as in 2022: XLK removal flips 2022 PF to 1.89 while SMH removal makes it 0) is the main concentration risk, so a per-sector position cap was already tested in lab_seccap.py (see earlier log) and is the right lever if the user wants to reduce it. Follow-ups untested: TLT/IEF/GLD/HYG (not in bars cache), true PEAD (no earnings data), scale-in second tranche.

## 2026-11-18 (run 42) - stock-level trend conditioner (close vs SMA50, SMA50 vs SMA200) on the vol60>=1.75% LIVE setup (own idea). Script: lab_sma50.py
Result: degenerate. Every live signal already has close > SMA50 and SMA50 > SMA200 (the A/E/F rules embed an uptrend), so "above50" and "50>200" keep all 308 trades (identical to LIVE: PF 2.83, ret 60.6%) and "below50" / "50<200" are empty (0 signals). The earlier "trend filter: only close > SMA200" challenger is a different, looser rule. Nothing to promote; not added to challenger.py. Implication: pullbacks in downtrending stocks are never traded, so a deeper-trend relaxation (stock below SMA50) would be a new sleeve, not a filter.

## 2026-11-18 (run 43) - stock-specific mean-reverting character (lag-1 autocorrelation, variance ratio) as conditioner of the vol60>=1.75% LIVE setup (web-seeded hypothesis; a search for stock-level autocorrelation / variance-ratio filters for RSI2 only returned blog and index pages, e.g. https://harbourfrontquant.substack.com/p/understanding-mean-reversion-to-enhance , https://business.columbia.edu/sites/default/files-efs/pubfiles/11568/str1.pdf , not fetched, unverified). Script: lab_autocorr.py
Hypothesis: reversion trades should work better on stocks whose own daily returns have been negatively autocorrelated (ac1<0) or with variance ratio VR5<1. Rules: the 308 LIVE trades (data through 2026-10-29), split by ac1 of daily returns over 60/120/250 days and VR5 over 120/250 days at the signal date. Same simulator (10% x 12, 4/day). 10 variants tried (5 complementary pairs; multiple-comparison discount applies).

| Variant | Trades | Win % | PF | Ret % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 3.39 | 2.41/.87/1.72/4.7/2.51/3.44 |
| ac1(60d) < 0 | 161 | 72.0 | 2.04 | 19.4 | 3.32 | 1.44/.22/.86/4.16/1.51/3.74 |
| ac1(60d) >= 0 | 169 | 74.6 | 3.23 | 34.7 | 3.38 | 7.7/1.63/1.89/5.9/2.14/3.12 |
| ac1(120d) < 0 | 169 | 72.2 | 2.01 | 17.3 | 1.96 | 1.37/.22/1.6/6.05/1.96/1.65 |
| ac1(120d) >= 0 | 159 | 74.2 | 3.53 | 38.3 | 7.44 | 25/1.63/1.37/4.41/1.96/7.04 |
| ac1(250d) < 0 / >= 0 | 158 / 153 | 73.4 / 73.9 | 2.87 / 2.70 | 25.5 / 27.8 | 3.89 / 3.02 | no difference |
| VR5(120d) < 1 / >= 1 | 141 / 189 | 73.8 / 72.0 | 2.37 / 2.77 | 15.9 / 38.5 | 2.11 / 4.34 | mixed |
| VR5(250d) < 1 / >= 1 | 130 / 183 | 73.1 / 73.8 | 2.60 / 3.07 | 18.0 / 37.4 | 2.86 / 4.13 | mixed |

Findings: the hypothesis is not supported. Stocks that recently mean-reverted (ac1<0, VR<1) are NOT better; the short windows even show the opposite (ac1>=0: PF 3.2-3.5), but the sign flips at 250d and the per-year pattern is erratic (2021 PF 7.7-49 on a handful of trades, 2023 not consistently better), so the "trending stocks revert better" direction is noise-level and not usable. Splitting also halves trades and return in every cell. No consistent monotone effect across windows. Verdict: NOT a promotion candidate; not added to challenger.py. Do not revisit stock-level autocorrelation / variance-ratio conditioners.

## 2026-11-18 (run 44) - 20d linear-regression residual z-score (distance below the fitted trend line) as conditioner of the vol60>=1.75% LIVE setup (web-seeded: https://algomatictrading.substack.com/p/strategy-4-a-mean-reversion-strategy , search hit only, not fetched, claims unverified). Scripts: lab_zscore.py, lab_zscore2.py
Rules: the 308 LIVE trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day); keep a signal only if the z-score of the signal-day close versus the least-squares line through the last N closes (residual / residual std) is below a threshold. Also tested Bollinger z20 (close vs 20d mean/std). 24 variants tried (8 in lab_zscore.py, 16 plateau grid in lab_zscore2.py; multiple-comparison discount applies).

| Variant | Trades | Win % | PF | Ret % | MDD % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| Bollinger z20 < -1.5 | 127 | 70.1 | 2.41 | 18.8 | 1.9 | 2.55 | worse than live, halves return |
| zreg20 < -1.5 | 238 | 78.6 | 4.41 | 63.6 | 2.5 | 5.03 | 4.11/.12/2.70/11.74/3.10/4.75 |
| zreg20 < -1.75 | 201 | 78.1 | 4.91 | 57.8 | 2.0 | 6.34 | 6.39/.12/2.47/14.19/3.33/5.59 |
| zreg20 < -1.25 | 271 | 76.4 | 3.38 | 62.0 | 3.6 | 3.29 | 4.66/.87/1.81/7.85/2.46/3.47 |
| zreg20 >= -1.5 (complement) | 98 | 64.3 | 1.07 | 0.9 | 3.0 | 1.40 | no edge |
| zreg30 < -1.5 | 240 | 77.9 | 4.24 | 61.0 | 1.8 | 3.43 | 11.96/-/3.08/7.77/2.62/3.38 |
| zreg10 < -1.0 | 239 | 77.8 | 3.96 | 58.6 | 2.8 | 4.83 | 3.63/.87/2.19/9.56/2.70/4.72 |
| zreg60 < -1.5 | 171 | 74.9 | 3.43 | 35.7 | 1.7 | 3.49 | 4.31/-/1.75/4.97/4.00/2.84 |

Findings: Bollinger z20 (distance from the mean) does nothing useful, but distance below the regression LINE does: the 98 trades whose close is NOT clearly below trend have PF 1.07 (no edge), and removing them lifts PF from 2.83 to ~4.4 with equal return (63.6% vs 60.6%) and drawdown 2.5% vs 4.3%. It is a plateau, not a spike: windows 20-30 with thresholds -1.25..-1.75 all give PF 3.4-4.9 and beat the live champion in every non-2022 year for the 20d/-1.5 setting (2021 4.11 vs 2.41, 2023 2.70 vs 1.62, 2024 11.7 vs 4.74, 2025 3.10 vs 2.51, 2026 4.75 vs 3.41). Early-vs-late check: the filter helps in 2021-23 and again in 2024-26 independently. Caveats: threshold/window were chosen on the full sample (2026 not sealed, in L12); 2022 PF is 0.12 vs 0.87 (few trades, but worse); 24 variants tried, so the headline PF 4.4-4.9 is optimistic, expect maybe 3.3-3.8 live; mechanism (buy dips that break below the recent trend line, not dips that are just a flat range) is plausible but unproven; this overlaps partly with earlier dip-depth tests (run 27/28) yet was not previously found.
Verdict: PROMOTION CANDIDATE (z20-regression residual < -1.5, vol60>=1.75% setup). Added to challenger.py as "lab run44". Needs the daily task's review; suggested next test: walk-forward re-selection of window/threshold (like lab_wfvol.py) before going live.

## 2026-11-18 (run 45) - walk-forward re-selection of the regression-residual z filter (window, threshold) on the vol60>=1.75% LIVE setup (own idea; the follow-up named in run 44; no web source this run, run 44 was web). Script: lab_wfz.py
Rules: the 308 LIVE trades; for each year Y, choose (window in 10/20/30/60, threshold in -1.0/-1.25/-1.5/-1.75) on trades from years before Y only (objective PF or return of the portfolio simulator, min 40 trades), apply to year Y; first year unfiltered. 16-cell grid per fold x 2 objectives; 2026 is not sealed (inside L12).

| Variant | Trades | Win % | PF | Ret % | MDD % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| fixed zreg20 < -1.5 (run 44) | 238 | 78.6 | 4.41 | 63.6 | 2.5 | 5.03 | 4.11/.12/2.70/11.74/3.10/4.75 |
| walk-forward, objective PF | 220 | 78.2 | 3.74 | 52.2 | 2.4 | 5.53 | 2.41/-/3.08/7.77/1.00/5.59 |
| walk-forward, objective return | 258 | 76.0 | 3.35 | 55.9 | 2.4 | 3.43 | 2.41/-/2.96/5.81/2.62/3.38 |

Chosen settings by year (PF objective): 2022-24 (30,-1.5), 2025 (10,-1.75), 2026 (20,-1.75); (return objective): (30,-1.5/-1.25) throughout. The selection is stable (window 20-30, threshold -1.25..-1.75), consistent with the run-44 plateau.
Findings: out of sample the filter keeps most of its edge: PF 3.35-3.74 vs live 2.83 (fixed in-sample 4.41, so about 15-25% of the headline PF was selection optimism), drawdown 2.4% vs 4.3%, return 52-56% vs 60.6% (slightly lower: fewer trades). Per year it is >= live in 2023, 2024, 2026 and about equal in 2021; the PF-objective walk-forward hurts 2025 (1.00 vs 2.51) because it switched to a tight (10,-1.75) setting after a thin year, which the return objective avoids. Return is the weaker spot: the filter trades less, and the benefit is mainly lower drawdown and higher PF, not higher return. 2022 stays untestable (7 live trades).
Verdict: supports run 44's PROMOTION CANDIDATE (already in challenger.py as "lab run44"; no change this run). Realistic live expectation PF about 3.3-3.7, not 4.4. Suggest the daily round prefers a plateau setting (window 20-30, threshold -1.25..-1.5) over the sharpest one. 32+ variants tried across runs 44-45.

## 2026-11-18 (run 46) - 60d return skewness and share-price level as conditioners of the vol60>=1.75% LIVE setup (web-seeded: lottery/idiosyncratic-skewness literature; search returned only paper index pages, e.g. https://www.quantconnect.com/research/15260/expected-idiosyncratic-skewness/p1 , https://cba.lmu.edu/media/lmucollegeofbusinessadministration/undergrad/Stocks as Lotteries.pdf , not fetched, unverified). Script: lab_skew.py
Rules: the 308 LIVE trades; skewness of the last 60 daily returns and the signal-day close price split at the sample median / fixed cuts (median splits full-sample, mild look-ahead). Same simulator (10% x 12, 4/day). 8 variants tried (multiple-comparison discount).

| Variant | Trades | Win % | PF | Ret % | MDD % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| skew60 < median (0.68) | 166 | 75.3 | 2.87 | 31.7 | 2.3 | 4.71 | 2.48/0/1.34/3.89/3.72/3.61 |
| skew60 >= median | 166 | 72.3 | 2.50 | 24.0 | 3.2 | 2.62 | 2.92/1.89/1.84/5.21/1.28/3.49 |
| skew60 < 0 | 67 | 77.6 | 4.09 | 15.4 | 1.2 | 39.2 (19 trades) | 41.5/-/1.29/3.09/3.2/64.1 |
| skew60 >= 0.5 | 186 | 72.6 | 2.60 | 29.0 | 3.2 | 2.37 | 4.32/1.89/1.94/4.70/1.55/2.64 |
| price < median ($135) | 157 | 74.5 | 2.69 | 26.1 | 3.1 | 3.31 | 2.63/.22/1.25/9.23/1.47/2.75 |
| price >= median | 173 | 73.4 | 2.63 | 27.9 | 2.1 | 3.48 | 2.05/1.63/1.97/2.38/2.32/3.65 |
| price >= $50 | 276 | 75.4 | 3.04 | 55.6 | 3.1 | 3.46 | 3.14/.87/1.74/4.62/2.64/3.39 |
| price < $50 | 45 | 68.9 | 1.78 | 4.6 | 2.7 | 2.27 | thin |

Findings: nothing usable. Low skew (no recent upside lottery spikes) is directionally better in the last 12 months but is inconsistent by year (2023, 2024 worse; 2022 has no trades) and the sharpest cut (skew<0) is 67 trades with year PFs of 41 and 64 on a handful of trades, i.e. noise. Both halves of the price split are about equal; excluding stocks under $50 gives PF 3.04 with return 55.6 vs 60.6 and L12 about equal, a small drawdown gain that is within selection noise after 8 variants. Return falls in every filter (fewer trades, idle slots), the same pattern as runs 42-45.
Verdict: NOT a promotion candidate; not added to challenger.py. The live setup shows no dependence on skewness or price level.

## 2026-11-18 (run 47) - exit-at-the-open variants on the vol60>=1.75% LIVE setup (own idea; no web source this run, run 46 was web). Script: lab_openexit.py
Rules: the 308 LIVE trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day) re-simulated with a changed exit only. Live exit = close > prior day's high, filled at that close. Variants: exit at the day's OPEN when the open already gaps above the prior high (any size / >=0.25 ATR / >=0.5 ATR); exit at the next day's open after a trigger close. Same 0.05% slippage per side; re-sim of the live exit reproduces live PnL exactly (max diff 0.0). 4 variants tried (multiple-comparison discount).

| Variant | Trades | Win % | PF | Ret % | MDD % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref (exit at trigger close) | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| open if gap above prior high | 319 | 74.0 | 3.05 | 55.4 | 3.5 | 3.31 | 2.66/.81/1.63/6.09/2.48/3.52 |
| open if gap >= 0.25 ATR | 308 | 74.4 | 2.88 | 58.5 | 4.4 | 3.31 | 2.21/.87/1.66/5.59/2.56/3.40 |
| open if gap >= 0.5 ATR | 308 | 73.7 | 2.84 | 59.8 | 4.3 | 3.43 | 2.46/.87/1.65/4.50/2.63/3.46 |
| next-day open after trigger close | 305 | 71.8 | 2.79 | 63.1 | 3.9 | 3.20 | 2.38/.61/1.54/4.16/3.79/2.86 |

Findings: no effect. Taking a gap-up exit at the open instead of waiting for the close lifts PF slightly (3.05) and trims drawdown (3.5%) but lowers return (55.4 vs 60.6) and L12 PF, and the PF gain comes mostly from 2024 (6.09 vs 4.74), one year; higher-threshold gap variants are indistinguishable from live. Holding one more day after the trigger (next open) is also a wash (return 63.1 but 2022 0.61, 2026 2.86). The live "act at the trigger close" exit is not leaving measurable money on the table.
Verdict: NOT a promotion candidate; not added to challenger.py. Exit timing is exhausted alongside runs 25, 28, 32.

## 2026-11-18 (run 48) - Kaufman efficiency ratio (straight vs choppy decline) as conditioner of the vol60>=1.75% LIVE setup (own idea after a web search on multi-day-down reversion pages, e.g. https://quantifiedstrategies.substack.com/p/3-days-down-overnight-trading-strategy-942 , https://articles.stockcharts.com/article/articles-arthurhill-2016-07-systemtrader---testing-a-basic-mean-reversion-system---catch-the-knife-or-wait-for-the-bounce-/ ; search snippets only, not fetched, unverified). Script: lab_er.py
Rules: the 308 LIVE trades; ER(n) = (close - close[n days ago]) / sum of |daily close changes| over n days, n=5 and 10; split by full-sample terciles (mild look-ahead) plus e5 < -0.6. Same simulator. 8 variants tried.

| Variant | Trades | Win % | PF | Ret % | MDD % | L12 PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| e5 most straight-down third | 120 | 77.5 | 2.79 | 17.7 | 2.9 | 4.49 | 2.99/.28/2.35/2.61/1.72/10.0 |
| e5 middle | 118 | 72.0 | 2.14 | 13.5 | 2.1 | 1.95 | 2.58/-/.77/8.42/1.35/1.64 |
| e5 top (choppy) | 133 | 69.9 | 2.92 | 25.6 | 2.2 | 4.23 | 2.75/0/1.44/4.15/2.19/3.88 |
| e10 most straight-down | 110 | 73.6 | 2.13 | 12.3 | 2.2 | 1.31 | 26.6/-/1.35/2.58/1.47/1.15 |
| e10 middle | 127 | 76.4 | 3.86 | 24.5 | 1.4 | 3.57 | 3.15/-/5.88/4.68/3.32/3.13 |
| e10 top (choppy) | 130 | 72.3 | 2.60 | 22.0 | 3.5 | 6.89 | 1.12/0/.77/6.94/1.66/11.7 |
| e5 < -0.6 | 260 | 75.8 | 3.05 | 48.3 | 3.6 | 3.90 | 2.58/.87/2.02/5.00/2.51/3.98 |
| e5 >= -0.6 | 74 | 63.5 | 2.01 | 9.0 | 1.9 | 1.56 | no edge |

Findings: non-monotonic (e10 middle best, both extremes weaker; e5 extremes both good, middle weak), so no coherent mechanism and it looks like noise. The only mild signal is that the 74 trades where the 5d path was choppy/up-ish (e5 >= -0.6) are weaker (PF 2.0), but dropping them gives PF 3.05 with return down to 48 vs 60.6, the usual filter-trades-less pattern, within selection noise after 8 variants.
Verdict: NOT a promotion candidate; not added to challenger.py. Path shape of the decline does not condition the live edge.

## 2026-11-19 (run 49) - money-flow (MFI), OBV and down-volume-share conditioners of the vol60>=1.75% LIVE setup (web-seeded by a search on RSI2 scaling-in / volume-ladder pages, snippets only, not fetched: https://quantifiedstrategies.substack.com/p/market-timing-scaling-in-and-the , https://www.luxalgo.com/blog/mean-reversion-playbook-fade-scale-exit/ ; scale-in itself was already tested in lab_scalein.py, so I tested the untested volume-flow family instead). Script: lab_mfi.py
Rules: the 308 LIVE trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day; data through 2026-10-29) split by MFI(3) at 20, MFI(5) at 30, 5d OBV net-flow share at -0.2, and share of 5d volume on down days at 0.7. Thresholds are round numbers chosen before looking. 8 variants tried (discount winners).

| Variant | Trades | Win % | PF | Ret % | MDD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.88 | 61.7 | 4.3 | 100 / 3.39 | 2.41/.87/1.72/4.70/2.51/3.44 |
| MFI3 < 20 | 244 | 73.4 | 2.70 | 42.9 | 4.4 | 74 / 3.42 | 2.77/.87/1.16/5.14/2.31/3.46 |
| MFI3 >= 20 | 87 | 75.9 | 3.42 | 16.6 | 1.3 | 31 / 3.75 | 2.3/-/3.88/3.53/4.67/3.54 |
| MFI5 < 30 | 244 | 73.0 | 2.38 | 35.8 | 4.9 | 76 / 3.56 | 1.58/.12/1.41/2.72/3.03/3.71 |
| MFI5 >= 30 | 97 | 70.1 | 2.90 | 18.1 | 2.4 | 34 / 2.80 | 7.41/-/.94/10.76/.79/2.70 |
| OBV5 flow < -0.2 | 288 | 74.3 | 2.80 | 54.1 | 4.6 | 94 / 3.74 | 2.10/.87/1.68/4.09/2.51/3.86 |
| OBV5 flow >= -0.2 | 33 | 69.7 | 3.77 | 6.2 | 0.7 | 13 / 1.41 | 5.0/-/7.1/9.7/1.86/1.39 |
| down-vol share > 0.7 | 264 | 73.9 | 2.80 | 48.7 | 4.5 | 82 / 4.22 | 2.30/.87/1.48/3.99/2.51/4.54 |
| down-vol share <= 0.7 | 80 | 67.5 | 1.97 | 8.6 | 1.4 | 28 / 1.66 | 3.81/-/1.17/4.91/.84/1.69 |

(Subsets overlap slightly in n because the simulator re-fills freed slots with other signals.)
Findings: no coherent monotonic signal. High-MFI3 trades have higher PF (3.42) but on only 87 trades with return 16.6%; low-MFI5 is worse than live, high-MFI5 is erratic by year (7.4 / 10.8 / 0.8 / 0.9). The down-volume-share filter keeps most of the edge (264 of 308 trades) and lifts L12 PF to 4.22, but return drops 61.7 -> 48.7 and 2021/2023/2024 all fall; its complement (light-volume declines) is clearly weaker (PF 1.97, 2025 0.84), consistent with run 6's volume-conditioned reversal and the capitulation theme. Same pattern as runs 29-33, 42-48: conditioners idle capital without improving risk-adjusted return.
Verdict: NOT a promotion candidate; not added to challenger.py. Volume-flow indicators add no information beyond the live trigger. The conditioner space (price shape, volume, vol regime, breadth, cross-asset, sector, calendar, own-history) now looks exhausted; remaining genuinely new directions need new data (earnings dates, TLT/HYG/GLD in the bars cache) or a new strategy family uncorrelated with the champion.

## 2026-11-19 (run 50) - cross-sectional volatility-normalised short-term reversal (daily bottom-k by return / rolling stdev) as a long-only sleeve (web idea). Script: lab_nrank.py
Source: https://quantpedia.com/liquidity-creation-in-short-term-reversal-strategies-and-volatility-risk/ (fetched; construction: daily deciles of vol-normalised return, long lowest / short highest, 5-day hold in large stocks, ~27 bps per 5 days, 2001-2016, reversal larger when VIX is high; no thresholds given; claims unverified, other era and long-short). Search also surfaced https://quantreturns.substack.com/p/overnight-mean-reversion and https://www.arxiv.org/pdf/2511.12490 (not fetched; overnight and pullback topics already covered by runs 18/30).
Rules: each day rank all cached stocks (SPY excluded) by z = N-day return / (60d daily stdev * sqrt(N)); long the bottom k that day, enter at close, stop 4 ATR, same simulator (10% x 12, 4/day, 0.05% slip), per-symbol 5-bar cooldown; gate SPY>200d; optional breadth>=10%, SMA50>SMA200 trend, vol60>=1.75%. Data through 2026-10-29. 6 variants tried.

| Variant | Trades | Win % | PF | Ret % | MDD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| z5 bottom3, hold 5 time exit, trend, vol, breadth | 683 | 52.1 | 1.19 | 26.7 | 17.9 | 183 / 1.24 | 1.27/.14/.98/2.04/1.11/1.25 |
| z5 bottom3, hold 7 prior-high exit | 701 | 65.0 | 1.26 | 28.9 | 15.7 | 192 / 1.97 | 1.26/.20/.76/1.82/1.23/2.19 |
| z1 bottom3, hold 3 | 947 | 51.7 | 1.19 | 30.2 | 14.0 | 280 / 1.49 | 1.41/.19/.95/1.38/1.25/1.41 |
| z5 bottom3, no trend filter | 719 | 52.2 | 1.21 | 30.0 | 20.6 | 194 / 1.90 | 1.67/.15/1.17/.76/1.28/2.11 |
| z5 bottom3, no breadth gate | 1175 | 51.7 | 1.17 | 42.7 | 24.2 | 263 / 1.20 | 1.36/.18/1.00/1.58/1.18/1.20 |
| z5 bottom6, vol60>=1.0 | 1126 | 50.4 | 1.02 | 1.6 | 20.2 | 287 / 1.17 | 1.21/.15/.97/1.15/.96/1.24 |
Combined with LIVE (shared slots): PF 1.13-1.35, return 26-68%, max DD 10.6-20%, every combination far below LIVE PF 2.83 / DD 4.3.

Findings: the plain "most oversold by vol-normalised return" rule has no real edge in this universe after costs (PF 1.0-1.3, ~52% win, drawdown 14-24%); the live RSI2 + IBS/extension triggers plus breadth, peer rank and vol60 do the selecting, and a pure cross-sectional rank adds nothing and dilutes the champion. The paper's VIX-dependence claim is already covered by the VIXY / SPY realized-vol / breadth tests (runs 19, 24, 38).
Verdict: NOT a promotion candidate; not added to challenger.py. The conditioner and trigger-variant space is exhausted; remaining untested directions need new data (historical earnings dates, TLT/HYG/GLD in the bars cache).

## 2026-11-19 (run 51) - Monte Carlo risk audit of the vol60>=1.75% LIVE setup: month-block bootstrap of portfolio trades + cost stress (own idea; no web source this run, run 50 was web). Script: lab_mc.py
Rules: the 308 LIVE portfolio trades (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, hold 7, stop 4 ATR, 10% x 12, 4/day; data through 2026-10-29). Each trade's contribution = pnl% x 10% of equity, grouped by exit month (65 months, 14 with no trades); 5000 resamples of 65 months with replacement; extra per-trade cost haircut on top of the backtest's 0.05%/side slippage. Also a trade-level iid bootstrap of PF. 1 configuration, 3 cost levels (no variant search, so no winner-discount; but the underlying live setup itself was chosen after many tests, so these intervals are optimistic).

| Scenario | Return 5th / median / 95th % | Max DD median / 95th / 99th % | P(total return < 0) | P(some 12-month block loses) |
|---|---|---|---|---|
| As backtested | 35.1 / 61.0 / 91.7 | 2.3 / 4.8 / 6.0 | 0.000 | 0.09 |
| +0.2% round-trip cost per trade | 27.8 / 51.0 / 80.6 | 2.5 / 5.5 / 7.0 | 0.000 | 0.17 |
| +0.5% round-trip cost per trade | 17.4 / 37.6 / 62.8 | 3.3 / 6.6 / 8.6 | 0.000 | 0.33 |

Trade-level bootstrap PF 5th / median / 95th = 2.17 / 2.84 / 3.80 (P(PF<1.5) = 0, P(PF<1) = 0). Realised equity contribution by year (pct of equity): 2021 5.6, 2022 -0.1, 2023 3.8, 2024 16.7, 2025 5.7, 2026 15.9 (2024 and 2026 carry 54% of the total).

Findings: the edge survives a heavy cost stress (even +0.5% extra round trip, about 10x the assumed slippage, still gives median +37.6% and 99th-percentile drawdown under 9%). Caveats: bootstrap assumes months are exchangeable (regime clustering such as a 2022-style bear is only represented by the one 2022 block, where the strategy was flat), only 308 trades come from a universe of cached survivors, and the live parameters were selected on this same history after dozens of tests, so the intervals understate true uncertainty; treat them as a floor on sampling noise, not a forecast. Return is concentrated: 2024 and 2026 produce over half of it.
Verdict: audit only, no strategy change; NOT a promotion candidate and not added to challenger.py. Useful for sizing: realistic drawdown is 5-9% at 10% x 12, so the 15% x 8 sizing variant (earlier run: ret 103%, DD 6.4%) would plausibly see 9-14% drawdowns in a bad draw.

## 2026-11-19 (run 52) - volatility-contraction Donchian-20 breakout continuation sleeve, alone and combined with LIVE (web idea). Script: lab_vcb.py
Sources: https://quantifiedstrategies.substack.com/p/donchian-breakout-strategy (search result only), https://anupshindedotcom.pages.dev/breakout-continuation-backtested/ (fetched: plain 20-bar Donchian breakout, futures NQ/GC, PF 1.08-1.56, DD 40%+; unverified, other market). Contraction idea is a Minervini-VCP / NR-type proxy of my own.
Rules (long only, enter at close of breakout day): close > highest high of prior 20 bars; close>SMA50>SMA200; SPY>200d gate; ATR/close<6%; 10-bar per-symbol cooldown; hold 10 (or 20), stop 4 ATR, 0.05% slip; contraction = avg(high-low) of prior 10 days <= 0.8 x prior-60-day avg; optional breakout-day volume > 1.5x 20d avg; optional 126d return >= 20%. Same simulator (10% x 12, 4/day). Data through 2026-10-29. 5 variants tried (discount winners).

| Variant | Trades | Win % | PF | Ret % | MDD % | L12 n / PF | PF 2021/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | 2.41/.87/1.62/4.74/2.51/3.41 |
| D20 plain, hold 10 | 1123 | 53.0 | 1.16 | 44.9 | 19.9 | 267 / 0.94 | 1.51/.37/1.29/1.38/1.48/.84 |
| D20 + contraction, hold 10 | 326 | 54.6 | 1.55 | 38.6 | 5.1 | 58 / 1.18 | 2.93/.90/2.53/1.42/1.63/1.15 |
| D20 + contraction + vol>1.5x, hold 10 | 133 | 58.6 | 1.94 | 25.7 | 3.3 | 27 / 1.46 | 1.90/1.30/3.66/1.81/2.03/1.54 |
| D20 + contraction + 6m RS>=20%, hold 10 | 185 | 58.4 | 1.71 | 29.2 | 3.7 | 36 / 1.38 | 5.04/2.08/1.53/1.43/3.00/1.41 |
| D20 + contraction, hold 20 | 259 | 54.8 | 1.87 | 73.8 | 7.7 | 46 / 1.34 | 4.42/.62/2.63/2.18/2.23/1.13 |
Combined with LIVE (shared slots):
| Combo | Trades | Win % | PF | Ret % | MDD % | L12 n / PF | PF per year 2021-2026 |
|---|---|---|---|---|---|---|---|
| LIVE + contraction | 602 | 63.6 | 1.89 | 110.5 | 7.5 | 154 / 1.76 | 2.58/.93/2.03/2.19/1.89/1.66 |
| LIVE + contraction + vol>1.5x | 429 | 69.0 | 2.32 | 92.9 | 4.4 | 125 / 2.36 | 2.33/1.25/2.08/2.80/2.31/2.29 |
| LIVE + contraction + RS>=20% | 478 | 68.0 | 2.11 | 97.7 | 6.9 | 134 / 2.16 | 2.92/1.83/1.42/2.25/2.67/2.06 |
| LIVE + contraction, hold 20 | 518 | 63.5 | 2.00 | 142.3 | 7.4 | 138 / 1.84 | 3.15/.65/1.95/2.53/2.25/1.64 |

Findings: plain breakout continuation again fails (PF 1.16, DD 20%, L12 0.94, matches run 1). Adding the volatility-contraction condition is what turns it positive: PF 1.5-1.9 with DD 3-5%, and the volume-confirmed version is above 1.3 in every year including 2022 (the champion's weak year), the first non-reversion sleeve so far to do that. It is a different mechanism (trend continuation after compression) so it fills slots when oversold signals are scarce: LIVE + sleeve lifts return 60.6 -> 92.9% at the same max DD (4.4%), L12 PF 2.36 and a flat-to-positive 2022 (1.25 vs 0.87). But combined PF falls (2.32 vs 2.83) and L12 PF is lower than LIVE's 3.37, so it does NOT meet the strict promotion rule. Caveats: standalone vol>1.5x variant is only 133 trades / 27 in L12 (thin), 5 variants were tried and the 0.8 / 1.5x thresholds are round numbers but the contraction idea itself was chosen after seeing plain-breakout fail (some selection), 2026 is not sealed in this table, and survivor universe flatters breakout strategies.
Verdict: COMPLEMENT CANDIDATE (not a PROMOTION CANDIDATE): worth tracking as a return/2022 diversifier. Added to challenger.py as "lab run52b" (live + contraction D20 sleeve, r10<=0.8*r60, vol>1.5x, hold 10). Next steps: out-of-sample check as new bars arrive; test the contraction filter with a longer 20d lookback and a 2-tier size; walk-forward the 0.8 threshold.

## 2026-11-19 (run 53) - robustness / sensitivity audit of the run-52b contraction-breakout sleeve (threshold, breakout length, volume multiple, hold) (own idea; follow-up named in run 52, run 52 was web). Script: lab_vcb2.py
Rules: sleeve = Donchian-N close breakout, SMA50>SMA200, SPY>200d, ATR/close<=6%, prior-10d avg range <= c x prior-60d avg range, volume > v x 20d avg, stop 4 ATR, hold H; combined with LIVE (vol60>=1.75% setup) in the same simulator (10% x 12, 4/day, 0.05% slip). Data through 2026-10-29. 9 variants tried around the base (one-at-a-time changes), so any winner is discounted.

| Variant (standalone) | Trades | Win % | PF | Ret % | MDD % | L12 n / PF | Combined w/ LIVE: PF / Ret % / MDD % / L12 PF |
|---|---|---|---|---|---|---|---|
| base c0.8 v1.5 n20 h10 | 133 | 58.6 | 1.94 | 25.7 | 3.3 | 27 / 1.46 | 2.32 / 92.9 / 4.4 / 2.36 |
| c0.6 | 9 | 66.7 | 1.70 | 1.1 | 1.0 | 3 / 1.55 | 2.75 / 61.6 / 4.3 / 3.16 (too few trades) |
| c0.7 | 42 | 54.8 | 1.58 | 4.9 | 3.1 | 11 / 0.80 | 2.47 / 65.3 / 4.3 / 2.42 |
| c0.9 | 305 | 53.1 | 1.43 | 30.8 | 7.4 | 57 / 1.38 | 1.71 / 86.0 / 7.0 / 1.97 |
| v1.25 | 186 | 53.8 | 1.71 | 29.9 | 5.0 | 35 / 1.36 | 2.07 / 95.5 / 5.6 / 2.13 |
| v2.0 | 63 | 55.6 | 2.13 | 14.7 | 2.0 | 13 / 2.09 | 2.55 / 79.6 / 4.2 / 2.99 |
| n55 | 88 | 59.1 | 1.89 | 15.0 | 3.0 | 18 / 1.94 | 2.37 / 76.7 / 3.8 / 2.78 |
| n10 | 156 | 57.1 | 1.92 | 28.7 | 3.8 | 31 / 1.80 | 2.27 / 97.0 / 4.4 / 2.53 |
| hold 5 | 138 | 60.1 | 1.85 | 16.1 | 2.0 | 29 / 1.62 | 2.38 / 82.0 / 4.5 / 2.65 |
| hold 15 | 131 | 62.6 | 2.29 | 38.8 | 3.2 | 26 / 1.47 | 2.45 / 109.8 / 4.7 / 2.36 |

PF per year, base standalone 2021-2026: 1.90/1.30/3.66/1.81/2.03/1.54 (positive every year). LIVE ref: 308 trades, PF 2.83, ret 60.6%, DD 4.3, L12 PF 3.37.

Findings: standalone PF stays 1.4-2.3 for every neighbouring setting (breakout length 10/20/55, volume 1.25-2.0x, hold 5/10/15) and every year of the base is above 1, including 2022, so the sleeve is not a single lucky parameter point. But the contraction threshold itself is lumpy: trade count goes 9 / 42 / 133 / 305 for c = 0.6 / 0.7 / 0.8 / 0.9 and c0.7 has a bad L12 (PF 0.80, 11 trades) and 2021/2022 about zero, which is small-sample noise, not a trend. Looser contraction (c0.9) dilutes: combined PF 1.71, DD 7.0. No variant lifts combined PF above LIVE's 2.83 (best 2.75 only because the sleeve almost never trades); every one raises return (65-110% vs 60.6%) at similar DD, which is the diversification value only. Sample sizes are thin (L12 11-57 trades), survivor universe flatters breakouts, and 2026 is not sealed here.
Verdict: sleeve is moderately robust as a return diversifier but NOT a PROMOTION CANDIDATE (combined PF and L12 PF stay below LIVE). Keep the existing "lab run52b" tracker unchanged; no new variant added to challenger.py (no variant is clearly better than base after discounting 9 comparisons; v2.0 / n55 look better on L12 but only 13-18 trades). Next: wait for new bars to out-of-sample the base; the remaining untested directions still need new data (historical earnings dates, TLT/HYG/GLD).

## 2026-11-19 (run 54) - slow-oscillator (RSI14) trend-pullback sleeve, alone and combined with LIVE (web idea). Script: lab_pb14.py
Sources: https://quantifiedstrategies.substack.com/p/rsi-pullback-strategy (fetched: SPY only, rules paywalled, claims PF 2.8 / 78% win / 8% exposure; unverified, index not stocks), search also surfaced https://stockcharts.com/articles/arthurhill/2016/07/systemtrader---testing-a-basic-mean-reversion-system---catch-the-knife-or-wait-for-the-bounce-.html (not fetched). Exact rules were not available, so the rules below are my own translation.
Rules (long only, enter at signal close): Wilder RSI14 < X; close>SMA50>SMA200 (sweep trend_ok s50_200); SPY>200d; ATR/close<=6%; optional close >= p% below prior 20d high; optional vol60>=1.75; 10-bar cooldown; stop 4 ATR, hold 10 (or 5), 0.05% slip; same simulator (10% x 12, 4/day). Data through 2026-10-29. 7 variants tried (discount any winner).

| Variant | Trades | Win % | PF | Ret % | MDD % | L12 n / PF | Combined w/ LIVE: PF / Ret % / MDD % / L12 PF |
|---|---|---|---|---|---|---|---|
| LIVE ref | 308 | 74.4 | 2.83 | 60.6 | 4.3 | 100 / 3.37 | - |
| RSI14<40, hold 10 | 37 | 37.8 | 0.63 | -3.6 | 4.8 | 9 / 1.19 | 2.21 / 50.6 / 4.8 / 3.17 |
| RSI14<35 (3 variants) | 0 | - | - | - | - | - | no signals (uptrend filter makes RSI14<35 almost impossible) |
| RSI14<40 + vol60>=1.75 | 16 | 50.0 | 0.97 | -0.1 | 2.0 | 8 / 1.78 | 2.59 / 56.6 / 4.6 / 3.35 |
| RSI14<45 + 8% off 20d high | 204 | 52.9 | 1.43 | 22.8 | 7.6 | 62 / 1.80 | 1.82 / 59.9 / 6.5 / 2.45 |
| RSI14<50 + 10% off 20d high | 240 | 49.2 | 1.01 | -0.2 | 19.0 | 79 / 1.55 | 1.22 / 19.6 / 12.2 / 1.61 |

PF per year of the best standalone (RSI14<45 + 8% off high) 2021-2026: 1.39/0.0/1.45/1.71/1.29/1.56 (2022 PF 0.0, i.e. losing).

Findings: a slower oscillator pullback inside an uptrend has no edge here. Strict versions barely fire (37 trades, PF 0.63); loosening to get volume of signals gives PF 1.0-1.4 with a 50% win rate and large drawdown, far below the RSI2 triggers. Combining with LIVE always lowers combined PF (1.2-2.6 vs 2.83) and does not raise return meaningfully (best 59.9% vs 60.6%). The RSI2 short-horizon extreme, not the generic "dip in an uptrend", carries the edge. Sources' SPY claims do not transfer to single stocks.
Verdict: REJECTED; not a promotion or complement candidate; not added to challenger.py. Rules for the source's exact version were paywalled, so a different parameterisation is not ruled out, but the family looks dead.

## 2026-11-24 (run 80) - day-of-month buckets (payday / mid-month) as conditioner of the live vol60+zreg setup (own idea; web searches this run only returned index pages and a Novy-Marx reversal/liquidity paper list, e.g. https://mysimon.rochester.edu/novy-marx/research/RRLP.pdf , https://alphaarchitect.com/how-volatility-and-turnover-affect-return-reversals/ ; volatility/turnover/industry-adjusted reversal already tested in earlier runs, nothing new testable). Script: lab_dom.py
Rules: live setup (238 trades, 10% x 12, 4/day); entries bucketed by calendar day of month of the signal (1-7, 8-14, 15-21, 22-31, payday 13-17). Bars end 2026-10-29. 11 variants tried, discount any winner.
| Variant | Trades | Win % | PF | Ret % | L12 n / PF | PF by year (21/22/23/24/25/26) |
|---|---|---|---|---|---|---|
| LIVE ref | 238 | 78.2 | 4.43 | 64.9 | 78 / 5.05 | 4.11/.12/2.84/11.29/3.08/4.8 |
| only d1-7 | 71 | 83.1 | 5.42 | 19.8 | 25 / 7.86 | -/.12/2.11/8.95/3.12/8.32 |
| only d8-14 | 46 | 63.0 | 1.76 | 4.3 | 19 / 2.71 | .69/-/1.08/1.42/2.84/2.86 |
| only d15-21 | 82 | 79.3 | 4.57 | 17.2 | 24 / 6.45 | -/-/.61/17.1/2.71/5.5 |
| only d22-31 | 47 | 83.0 | 7.42 | 12.0 | 12 / 4.14 | 18.5/-/-/23.4/1.46/2.8 |
| skip d8-14 | 194 | 81.4 | 5.80 | 57.3 | 59 / 6.49 | 76/.12/3.11/12.8/3.18/6.0 |
| skip d1-7 / d15-21 / d22-31 | 171/160/197 | 76.0/77.5/77.2 | 3.92/4.06/3.83 | 37.7/39.9/47.1 | 4.23/4.54/5.24 | all worse than ref |
| payday d13-17 only / skip | 45 / 198 | 75.6 / 78.8 | 4.46 / 4.54 | 8.1 / 54.7 | 2.3 / 6.4 | no payday effect |
Findings: the only deviation is the second week (d8-14: PF 1.76, 63% win, 46 trades) and it has no mechanism; neighbouring buckets (d1-7, d15-21, d22-31) are all strong, the "payday" bucket is flat, and skipping d8-14 gains PF 4.4 -> 5.8 while cutting return 64.9 -> 57.3. Picking the worst of four arbitrary buckets post hoc is exactly the multiple-comparison trap. Last-12-month d8-14 PF is 2.71 (still >1), so even there the edge is positive, just smaller.
Verdict: NOT a promotion candidate; nothing added to challenger.py. Live files untouched.
Next run: web, and only if a page with concrete testable rules is fetchable via WebFetch; the conditioner and calendar families are saturated. Consider adding TLT/HYG to the bars cache job (needs the live workflow, so a note for Ori) to enable a credit-risk filter.

## 2026-11-24 (run 81) - rank by z depth: deepest-first PF 4.13/ret 61.9, shallowest-first PF 4.23/ret 63.2 vs live PF 4.43/ret 64.9. No edge. Script: lab_zrank.py

## 2026-11-24 (run 82) - saturation audit, no new backtest (web search + log review)
Web search ("short-term reversal ... consecutive down days / lowest close ... exit rules") returned only pages already covered: TradingView 3-Down-3-Up (= rule G / run 15 streak), Quantified Strategies reversal-day and 3-days-down-overnight (runs 5, 48), Tuesday Reversal (run 35), Connors Double 7 (lab_double7), Algomatic 5-day mean reversion (run 56), gap-down reversal (runs 5/7/67), Quantpedia AI pullback workflow (run 42/64). Not fetched, unverified. URLs: https://www.tradingview.com/script/jsDwv2Mp-3-Down-3-Up-Strategy , https://strategyquant.com/blog/larry-connors-double-7-strategy-tested-on-spy-and-8-other-markets/ , https://setup4alpha.substack.com/p/the-simplest-gap-down-reversal-trading
Own-idea candidates reviewed against lab_*.py and rejected as duplicates: next-day-open gap filter (entry is at signal close, so unknowable; next-open entry is run 22), scale-in (lab_scalein), limit entry (lab_limit), targets/trailing (lab_target, lab_trail), earnings proxies (lab_earnproxy, run 74), correlation/cluster/sector caps (lab_corr, lab_cluster, lab_seccap), candle shape (lab_candle).
Verdict: nothing tested, nothing promoted. Live files untouched. Conditioner, calendar and exit families are saturated (80+ runs, every winner failed early/late splits).
Next run: only worthwhile directions are data-dependent: (1) TLT/HYG/VIX in the bars cache for a credit/vol filter (needs the cache workflow edit, a note for Ori); (2) real earnings dates for post-earnings-drift (earnings.py exists, check whether the history is cached); (3) a decay audit once 2026 Nov-Dec data exists (seal 2026 stays until the daily task decides).

## 2026-11-24 (run 83) - decay audit of the live vol60+zreg setup (own idea; no web this run, run 82 was web). Script: lab_decay.py
Rules: live setup exactly as in run 81 (A+E+F, SPY>200d, breadth>=10%, weakest-peer rank, vol60>=1.75%, zreg20<-1.5, hold 7, stop 4 ATR, 10% x 12, 4/day). Descriptive only: split the 238 portfolio trades by half-year and quarter to see whether edge is decaying. No tuning, 0 variants tried. Data through 2026-10-29.
Overall: n=238, win 78.2%, PF 4.43, ret 64.9%, max DD 2.5%, L12 n=78 PF 5.05. PF per year 2021/22/23/24/25/26 = 4.11/0.12/2.84/11.29/3.08/4.80.
Half-year PF (n): 21H1 0.33 (6), 21H2 12.8 (26), 22H1 0.12 (3), 23H1 54 (24), 23H2 0.82 (17), 24H1 15.1 (29), 24H2 9.6 (28), 25H1 0.79 (13), 25H2 7.5 (35), 26H1 6.8 (30), 26H2 3.6 (27; to Oct).
Quarter losers: 2021Q2, 2022Q1, 2023Q3 (PF 0.20, 11 trades, win 27%), 2025Q1 (PF 0.46, 7 trades). Every other quarter PF >= 2.3; the last 4 quarters are 7.8, 4.7, 8.5, 4.2, then 2.3 on 6 trades (2026Q4 so far).
Reading: no monotonic decay (2026 PF 4.8 vs 2024 11.3, 2025 3.1 are within noise at n~25-35 per half). Losing windows are few, small (3-17 trades) and coincide with regime breaks (2022 bear, Aug-Oct 2023 rate spike, Q1 2025 tariff selloff), i.e. clusters of correlated stops, not slow erosion. Win rate per half-year has fallen from ~85% (2024) to 74-80% (2026) and 2026H2 PF 3.6 is the lowest non-loss half since 2025H2's start of the run, so keep watching, but it is not statistically distinguishable from 2024-25 variation.
Verdict: no new idea promoted; nothing added to challenger.py. Live files untouched. Useful for the daily task: expect ~1 in 4 quarters to be a loser with PF<1 on <15 trades; a single bad quarter is not evidence of decay (a drop is only meaningful after ~30+ trades below PF 1.5).
Next run: web only if a fetchable page has concrete testable rules; otherwise the data-dependent items listed in run 82 (TLT/HYG/VIX in cache, real earnings dates) remain the only open directions.

## 2026-11-24 (run 84) - saturation audit, no new backtest (web search + log review)
Web search ("new stock mean reversion filter backtest 2026 pullback ... profit factor") returned only pages mapping to already-tested families: stochastic pullback (lab_stoch), RSI drop / RSI pullback (runs 5/25, RSI2 core), Tuesday Reversal (run 35), Double 7 (lab_double7), Algomatic 5-day MR (run 56), volume strategy (lab_volx/volratio/obv), deep-pullback-by-drawdown (runs 24/26/62, lab_ddstack). Not fetched, unverified; all marketed backtests are index-level, not stock-level. URLs: https://quantifiedstrategies.substack.com/p/deep-pullback-strategy-only-14-drawdown , https://quantifiedstrategies.substack.com/p/a-simple-stochastic-pullback-strategy , https://quantifiedstrategies.substack.com/p/rsi-drop-trading-strategy , https://quantifiedstrategies.substack.com/p/volume-trading-strategy , https://algotr.substack.com/p/the-mean-reversion-portfolio-that
Variants tried: 0. Verdict: nothing tested, nothing promoted; challenger.py and live files untouched.
Next run: own idea only if it is not in the lab_*.py list; otherwise the data-dependent directions from run 82 (TLT/HYG/VIX in bars cache - note for Ori, real earnings dates) remain the only open ones.

## 2026-11-24 (run 85) - exit-weekday alignment of the live vol60+zreg setup (own idea, suggested in run 79; no web this run). Script: lab_exitdow.py
Rules: live setup exactly as run 83 (238 trades, 10% x 12, 4/day). Descriptive split of the portfolio trades by entry weekday, exit weekday and held days; "late" = entries from 2024. 0 variants tried (descriptive), data through 2026-10-29.
| Bucket (Mon=0) | n | Win % | PF | late n / PF |
|---|---|---|---|---|
| exit Mon / Tue / Wed / Thu / Fri | 63/37/44/49/45 | 73.0/78.4/75.0/83.7/82.2 | 2.21/6.03/5.95/8.09/4.10 | PF 3.18/8.52/5.17/7.42/5.26 |
| entry Mon / Tue / Wed / Thu / Fri | 20/63/60/47/48 | 60.0/79.4/80.0/78.7/81.2 | 3.13/4.01/5.68/3.01/7.10 | PF 1.52/4.9/6.78/4.45/8.23 |
Held days: 1-2 day trades are almost all winners (quick snap-back); 4-5 day trades PF ~1.9; trades that run the full 7 days win 8% (PF 0.04) - i.e. the time exit mostly cuts losers, the edge is in the fast bounce. This matches earlier exit runs (lab_exit, lab_target, lab_trail); nothing new.
Findings: Monday exits (PF 2.2, n=63) are the weakest bucket but still profitable in every sub-period, and with a fixed 7-day hold exit weekday is just entry weekday shifted by two days (already covered by lab_dow). No mechanism, 5 arbitrary buckets, picking the worst post hoc is the multiple-comparison trap.
Verdict: NOT a promotion candidate; nothing added to challenger.py. Live files untouched.
Next run: web, only with a fetchable page with concrete rules; otherwise data-dependent items from run 82 (TLT/HYG/VIX in the bars cache - note for Ori; real earnings dates).

## 2026-12-04 (run 141) - one-time 2026 check of run 140's watch item: bigger size when stocks lag bonds (own follow-up). Script: lab_rebal26.py
Sources: none new (idea source in run 140). Run 140 used the web, so this is the own-idea turn.
Rule (pre-registered by run 140, one time): on 2026 champion trades compare "threshold < 0 at the signal close" on vs off, and the x1.25/0.75 tilt, same-day and previous-close; drop unless same-day "on" beats "off" in average % per trade. 10% x 12, 4/day; data through 12-02. 2021-25 numbers reproduce run 140.
| 2026 | Trades | Win % | PF | Avg % (flat) | Ret % | DD % |
|---|---|---|---|---|---|---|
| champion (live tilt) | 65 | 75.4 | 4.09 | | 15.8 | 1.1 |
| champion (flat) | 65 | 75.4 | 3.67 | | 14.4 | 0.7 |
| same-day on (stocks lag) | 16 (9 days) | 68.8 | 4.17 | +2.18 | | |
| same-day off | 49 (34 days) | 77.6 | 3.54 | +2.05 | | |
| previous-close on | 6 (5 days) | 66.7 | 2.98 | +1.62 | | |
| previous-close off | 59 | 76.3 | 3.75 | +2.12 | | |
| champion + same-day tilt (avg size x0.87) | 65 | | 4.17 | | 14.1 | 0.9 |
| champion + previous-close tilt (avg size x0.80) | 65 | | 4.05 | | 12.3 | 0.8 |
Day bootstrap of the same-day on-off gap (diagnostic, added after the verdict): 2021-25 +1.96% (5..95% +0.84..+3.06, share<=0 0.00); 2026 +0.13% (-2.23..+2.48, share<=0 0.46).
Verdict: by the letter of the pre-registered rule it SURVIVES (+2.18 vs +2.05), but this is NO CONFIRMATION: the gap shrank from about 2.0 points to 0.13, a coin flip on 9 signal days; win rate is lower when on; the previous-close form again points the wrong way; the tilted book returns less than the champion (14.1 vs 15.8), so it fails the promotion rule. NOT A PROMOTION CANDIDATE. I CLOSE the idea: 2026 is now used for it, and nothing implementable remains. Lesson for future follow-ups: pre-register a minimum margin and trade count, not only the sign.
Nothing added to challenger.py; no live change.
Variants: 1 pre-registered comparison (plus the 3 secondary forms it listed).
Next run: web idea.

## 2026-12-05 (run 142) - "momentum turning points" market states as gate / size rule (web idea: Goulding, Harvey & Mazzoleni). Script: lab_turnpoint.py
Sources: https://benny.aeaweb.org/conference/2021/preliminary/paper/492Ds6fk (working paper, fetched, first 100k characters) and https://econpapers.repec.org/RePEc:eee:jfinec:v:149:y:2023:i:3:p:378-406 (abstract, JFE 2023). Claims there (US market 1969-2018, monthly, annualised next-month excess return): Bull +9.5%, Correction +6.5%, Bear -7.7%, Rebound +9.6%. Not tested here before.
Rules (fixed before the first run): SPY price only. slow = sign of the average of the last 12 monthly returns, fast = sign of the last monthly return (zero counts as up). Bull(+,+), Correction(+,-), Bear(-,-), Rebound(-,+). MONTHLY (primary) uses month-end closes before the current month; DAILY (secondary) uses 252d / 21d returns at the signal close. Entries and exits 2021-2025 (monthly states start 2021-07, so earlier signals drop out of state-based rows), 2026 sealed, data through 12-02. 10% x 12, 4/day.
SPY next-day return by state, 2021-25 (ann., no T-bill): monthly Bull +8%, Correction +28%, Bear +32%, Rebound -27%; daily +12 / +9 / +15 / +11%. Nothing like the paper's ordering; 4.5 years holds very few separate episodes.
Mean-reversion signals with no SPY gate (all signals, flat size), avg % per trade: monthly Rebound & SPY<200d -2.20 (n=28, PF 0.19); Bear n=7 +1.75; daily Bear & SPY<200d -2.64 (n=16, PF 0.32).
| Variant (live size tilt) | Trades | Win % | PF | Ret % | DD % | PF 21-23 / 24-25 | L12 (2025) | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| champion | 186 | 76.9 | 4.20 | 44.4 | 2.5 | 4.81/3.92 | 1.94 | 7.63/.20/3.95/12.19/1.94 |
| M replace gate with "not Bear" | 215 | 73.5 | 2.68 | 37.4 | 6.5 | 1.80/3.92 | 1.94 | 25.4/.28/4.31/12.19/1.94 |
| M champion + skip Bear | 186 | 76.9 | 4.20 | 44.4 | 2.5 | 4.81/3.92 | 1.94 | identical |
| M champion + Rebound entries below 200d | 201 | 74.1 | 3.04 | 38.6 | 4.4 | 2.20/3.92 | 1.94 | 7.63/.11/3.95/12.19/1.94 |
| M champion, only Bull | 146 | 80.1 | 4.84 | 35.1 | 2.4 | 8.17/4.33 | 2.20 | 18.9/.20/5.50/11.69/2.20 |
| M champion, only Correction | 17 | 52.9 | 1.49 | 1.3 | 1.5 | 1.59/1.37 | 0.67 | - |
| M 4th size flag Bull/Rebound up | 186 | 76.9 | 4.27 | 50.0 | 3.0 | 5.17/3.90 | 1.94 | 8.52/.20/4.37/12.16/1.94 |
| M 4th flag reversed (Correction up) | 186 | 76.9 | 3.85 | 32.8 | 2.0 | 3.86/3.84 | 1.89 | 7.63/.20/2.69/12.04/1.89 |
| D replace gate with "not Bear" | 203 | 74.4 | 3.23 | 39.9 | 2.9 | 2.48/3.92 | 1.94 | 18.6/.46/4.78/12.19/1.94 |
| D champion + skip Bear | 185 | 77.3 | 4.26 | 44.6 | 2.5 | 5.06/3.92 | 1.94 | 7.63/.20/4.30/12.19/1.94 |
| D champion + Rebound entries below 200d | 198 | 75.8 | 3.97 | 44.0 | 2.5 | 4.06/3.92 | 1.94 | 7.63/.34/4.03/12.19/1.94 |
| D champion, only Bull | 111 | 77.5 | 2.60 | 14.4 | 2.4 | 1.47/3.22 | 1.43 | 8.26/.00/.85/11.99/1.43 |
| D champion, only Correction | 46 | 67.4 | 3.79 | 13.7 | 2.4 | 3.93/3.74 | 2.00 | - |
| D 4th size flag Bull/Rebound up | 186 | 76.9 | 3.98 | 43.4 | 3.0 | 4.68/3.68 | 1.78 | 7.32/.12/4.18/12.34/1.78 |
| D 4th flag reversed | 186 | 76.9 | 4.12 | 37.5 | 2.2 | 4.11/4.12 | 2.09 | 7.85/.33/2.89/11.86/2.09 |
Reading: the champion's SPY>200d gate already removes the Bear state, and loosening it with these states adds losing trades. The monthly 4th flag's extra return is mostly extra size (most trades are in Bull, so they are sized up), with a higher drawdown, no 2024 or 2025 gain. The monthly and daily forms disagree on Bull vs Correction ("only Bull" PF 4.84 vs 2.60), so the conditioner result is not stable.
Multiple comparisons: 14 portfolio variants after about 141 earlier runs.
Verdict: NOT A PROMOTION CANDIDATE. Idea CLOSED. Not added to challenger.py; no live change.
Next run: own idea (B).

## 2026-12-05 (run 143) - data audit: unadjusted spin-off price steps in the cache and in live data (own idea). Script: lab_spinoff.py
Sources (facts only): https://docs.alpaca.markets/us/reference/stockbars (adjustment = raw/split/dividend/spin-off/all, comma-separated, default raw) and https://docs.alpaca.markets/us/changelog/optionally-adjust-bars-after-spin-offs (spin-off option added 2025-10-28; coverage and method not documented). Search hits for event dates, not opened: https://www.geaerospace.com/news/press-releases/other-news-information/ge-completes-separation-ge-healthcare , https://investors.att.com/stock-information/historical-stock-information/historical-other-corporate-actions , https://investors.danaher.com/2023-08-25-Danaher-Declares-pro-Rata-Dividend-of-Veralto-Common-Stock-and-Announces-Expected-When-issued-Trading-of-Veralto-Common-Stock . The other event dates come from my own knowledge plus the price step in the cache.
Finding: broker.py requests adjustment="split" for the research cache AND for live trading, so a spin-off looks like an overnight crash in the parent. Steps found (overnight gap relative to SPY): PFE 2020-11-17 -1.7%, MRK 2021-06-03 -3.1%, IBM 2021-11-04 -3.4%, T 2022-04-11 -21.1%, GE 2023-01-04 -20.2%, DHR 2023-10-02 -11.8%, GE 2024-04-02 -19.2%, HON 2025-10-30 -4.7%, CMCSA 2026-01-05 -6.6%, HON 2026-06-29 -48.5%. (The list may be incomplete; the gap also contains that night's real news.)
Rules (fixed before the first run): back-adjust = multiply all earlier prices by (1+parent gap)/(1+SPY gap); volume untouched. Champion 10% x 12, 4/day, 2021-25. Synthetic stress (added after the first table): put a fake step of x% on EVERY stock-day of 2021-25 with SPY>200d and breadth>=10%, recompute the stock's features, apply the champion's triggers/filters, exit as live. Ex-date signals only; all signals, flat size, no slot limits.
| Champion 2021-25 | Signals | Trades | Win % | PF | Ret % | DD % | L12 (2025) | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| cache (split only), live tilt | 299 | 186 | 76.9 | 4.20 | 44.4 | 2.5 | 1.94 | 7.63/.20/3.95/12.19/1.94 |
| spin-off adjusted, live tilt | 299 | 186 | 76.9 | 4.20 | 44.3 | 2.5 | 1.94 | 7.63/.20/3.95/12.17/1.94 |
| either, flat size | 299 | 186 | 76.9 | 3.44 | 38.1 | 2.5 | 1.90 | 4.11/.12/2.27/12.06/1.90 |
Historical effect: NONE. No champion signal differs in any year (2026 results not printed), none within 200 sessions of a spin-off, no trade held across an ex-date. Past backtests of the champion stand.
| Fake step on the signal day | Stock-days | Qualify | Rate | Win % | PF | Avg % |
|---|---|---|---|---|---|---|
| none (real) | 43,499 | 273 | 0.63% | 76.9 | 2.89 | +1.46 |
| 3% | 43,499 | 850 | 1.95% | 69.8 | 1.62 | +0.66 |
| 5% | 43,499 | 1,098 | 2.52% | 67.2 | 1.43 | +0.47 |
| 8% | 43,499 | 1,063 | 2.44% | 65.1 | 1.41 | +0.45 |
| 12% | 43,499 | 589 | 1.35% | 67.9 | 1.45 | +0.54 |
| 20% | 43,499 | 105 | 0.24% | 63.8 | 1.31 | +0.57 |
(The qualifying columns for a fake step include stock-days that would have qualified anyway.)
Reading: a 3-12% spin-off step makes the champion 2 to 4 times more likely to buy that stock that day, and such buys are much weaker (avg +0.5% vs +1.5%). But it is rare: about 10 events in six years here, and a 1-3% chance per event even on a day when the market conditions are on. Not a large expected cost.
Second live risk (reasoning, not tested): a held parent that spins off gaps down; a step larger than the stop distance would fill the broker stop at an apparent loss, the book would not count the spun-off shares, and meta entry/stop/ATR stay unadjusted (same family as the split guard already open since run 109).
Verdict: DATA / LIVE-ROBUSTNESS finding, not a strategy. Nothing for challenger.py; no live file changed.
ACTION ITEM FOR THE DAILY ROUND (low priority): consider adjustment="split,spin-off" for daily bars in broker.py (it changes what the live signal sees, so it is that task's call). Check with real keys first that the IEX feed accepts it and actually adjusts, e.g. GE around 2024-04-02; it does not fix the held-position case, which needs a corporate-action or jump guard together with the split guard.
Side note: SPY, CMCSA, CSCO, DIS, MDLZ, PSX and SO carry one stray bar dated 2018-2019 before their history starts on 2020-07-27 (one old price inside the first 200-day averages; not measured, expected to be tiny).
Variants: 1 adjustment + 6 stress sizes; no parameters chosen, so no selection bias on performance.
Next run: web idea.

## 2026-12-05 (run 144) - "moving average distance" MAD = MA21/MA200: sleeve and conditioner (web idea: Avramov, Kaplanski & Subrahmanyam). Script: lab_mad.py
Sources: https://anderson-review.ucla.edu/wp-content/uploads/2021/03/Avramov-Kaplanski-Subra_2018_SSRN-id3111334.pdf (fetched, first 100k characters) and https://alphaarchitect.com/moving-average-distance/ (fetched). Claim there (US 1977-2018, long-short, gross): high-MAD stocks (at least one cross-sectional sigma above 1) beat low-MAD ones; long side stronger. Not tested here before.
Rules (fixed before the first run): month-end, 126 stocks; primary S = top MAD decile AND MAD >= 1+sigma, hold to next month-end, 4 ATR stop, SPY>200d, 10% x 10. Formations 2021-05 to 2025-11, exits through 2025; 2026 sealed. L12 = 2025. Cache through 12-02 or later.
Next-month return minus equal-weight universe, % per month (no gate): S 21-23 +0.99 (t 1.2), 24-25 +0.40 (t 0.4), years +0.02/+1.63/+0.99/+0.78/-0.01. Bottom decile + sigma (the paper's SHORT leg) +0.80 / +0.40, so no long-short spread. 12-1m momentum, same count: +0.64 / +1.06. 52w-high proximity: -0.50 / -0.77.
| Variant | Trades | Win % | PF | Ret % | DD % | L12 | PF 2021-23 / 24-25 | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| champion, same window | 186 | 76.9 | 4.20 | 44.4 | 2.5 | 1.94 | 4.81 / 3.92 | 7.63/.20/3.95/12.19/1.94 |
| S top decile + sigma | 364 | 49.7 | 1.12 | 18.0 | 31.5 | 1.02 | 0.97 / 1.30 | 1.00/.21/1.16/1.54/1.02 |
| V1 top decile, no sigma | 364 | 49.7 | 1.12 | 18.0 | 31.5 | 1.02 | same as S (sigma only binds with the gate off) | same |
| V2 top quintile + sigma | 429 | 50.6 | 1.12 | 20.9 | 30.2 | 1.10 | 0.95 / 1.33 | .98/.38/1.09/1.51/1.10 |
| V3 S without SPY gate | 432 | 51.6 | 1.23 | 49.5 | 23.8 | 1.05 | 1.19 / 1.29 | 1.00/1.06/1.45/1.54/1.05 |
| C bottom decile (control) | 415 | 49.2 | 1.06 | 7.5 | 36.6 | 1.86 | 0.93 / 1.23 | 1.39/.07/1.58/.93/1.86 |
| 12-1m momentum, same n | 360 | 51.7 | 1.19 | 31.1 | 33.8 | 0.77 | 0.85 / 1.73 | .76/.26/1.23/2.72/.77 |
| 52w-high proximity, same n | 409 | 50.9 | 1.18 | 20.1 | 19.1 | 0.86 | 1.18 / 1.18 | 2.41/.56/.78/1.51/.86 |
| champion + S (shared 12 slots) | 298 | 62.1 | 1.45 | 47.3 | 17.1 | 1.21 | 1.23 / 1.72 | 1.18/.22/1.68/2.19/1.21 |
Placebo (500 random books, same months and counts): S PF 1.12 beats 55% (median 1.10), return beats 61%.
Daily mark-to-market: champion ret 44.0, DD 2.8; S alone ret 11.4, DD 34.2; champion + S ret 44.6, DD 17.9. Monthly corr champion~S 0.18, S~SPY 0.53; SPY over the window +62.3%.
Conditioner (champion, flat size): every champion stock signal already has MAD >= 1.0 (the SMA50>SMA200 trend filter implies it in practice). MAD>=1.1: n=166 PF 3.19, ret 32.5 vs all 186 / 3.44 / 38.1. MAD<1.1: only 25 trades (PF 6.52, avg +1.69% vs +1.50%). Rank split: 288 of 299 signals are above the median, nothing to split.
Verdict: NOT A PROMOTION CANDIDATE, as sleeve or filter. The sleeve is indistinguishable from random picking here and much worse than the champion on PF, drawdown and 2025; adding it multiplies drawdown about 6-7x for almost no extra return. Limits: 126 large caps with survivorship, long-only, 4.5 years; this does not refute the published long-short result. Idea CLOSED. Not added to challenger.py; no live change.
Variants: 1 primary + 3 secondary + 3 controls + 1 combination + 4 conditioner splits, after about 143 earlier runs.
Next run: own idea (B).

## 2026-12-05 (run 145) - left-tail risk / "left-tail momentum": sleeve and conditioner (web idea: Atilgan, Bali, Demirtas & Gunaydin). Script: lab_lefttail.py
Sources: https://alphaarchitect.com/left-tail-risk-and-left-tail-momentum/ (fetched) and https://research.sabanciuniv.edu/id/eprint/41624/ (abstract only). The paper itself was not read. Claim there (unverified): stocks with high left-tail risk earn lower later returns (long-short alpha -0.94% a month), driven by the SHORT side, stronger after recent large losses. Not tested here before (run 76 tested kurtosis and worst-day/sigma on dips).
Rules (fixed before the first run; the VaR1 definition is the usual one from memory): VaR1 = minus the 1st percentile of the last 250 daily returns (min 120). TAILX = VaR1 / stdev of the same returns. RECENT = a daily loss worse than the VaR1 of 42 sessions ago within the last 21; PERSIST = in both the last 21 and the 21 before. Sleeve S (primary) = lowest VaR1 decile at month-end, hold to next month-end, 4 ATR stop, SPY>200d, 10% x 10. Conditioner: skip champion signals by rank among all 126 stocks. Formations 2021-01 to 2025-11, exits through 2025; 2026 sealed. L12 = 2025. Data through 12-02.
Next-month return minus equal-weight universe, % per month: high VaR1 decile +0.56 (t 0.4) in 2021-23, +2.12 (t 1.6) in 24-25; low VaR1 decile -0.67 / -0.78. The OPPOSITE sign to the claim (not significant; today's-survivor large caps flatter the risky names). TAILX and breach flags: signs flip or near zero, all |t| <= 1.5.
| Variant | Trades | Win % | PF | Ret % | DD % | L12 | PF 2021-23 / 24-25 | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| champion | 186 | 76.9 | 4.20 | 44.4 | 2.5 | 1.94 | 4.81 / 3.92 | 7.63/.20/3.95/12.19/1.94 |
| S low VaR1 decile | 442 | 50.0 | 1.14 | 12.2 | 15.0 | 1.03 | 1.07 / 1.24 | 1.55/.18/.93/1.40/1.03 |
| V1 low TAILX decile | 460 | 48.9 | 1.08 | 12.0 | 34.5 | 0.97 | 0.85 / 1.39 | 1.23/.15/.86/1.91/.97 |
| C high VaR1 decile (control) | 392 | 49.7 | 1.04 | 5.3 | 51.2 | 1.20 | 0.84 / 1.42 | .92/.11/1.31/1.64/1.20 |
| C high TAILX decile (control) | 465 | 49.0 | 1.09 | 11.5 | 28.0 | 1.20 | 1.08 / 1.11 | 2.13/.34/.82/1.04/1.20 |
| champion + S (shared 12 slots) | 362 | 65.5 | 2.10 | 57.7 | 4.9 | 1.90 | 1.68 / 2.60 | 2.04/.32/1.73/3.53/1.90 |
Placebo (300 random books, same months and counts): S PF beats 36% (median 1.18), return beats 20% (median 26.2). S is worse than random picking.
Champion + S returns more (57.7 vs 44.4) only because it adds exposure from a sleeve that is below random; PF halves and DD doubles.
Conditioner (flat size; all signals 186 trades PF 3.44, ret 38.1):
| Filter | Trades | PF | Ret % | DD % | 2025 PF | PF 21-23 / 24-25 | all-signal avg of the SKIPPED |
|---|---|---|---|---|---|---|---|
| skip VaR1 rank >= 0.8 | 105 | 3.02 | 14.5 | 1.8 | 2.95 | 1.48 / 4.80 | +1.61% (n=140) |
| skip TAILX rank >= 0.8 | 167 | 3.11 | 32.3 | 3.7 | 1.25 | 2.90 / 3.24 | +1.05% (n=26) |
| skip RECENT breach | 165 | 3.55 | 33.0 | 2.5 | 2.59 | 2.59 / 4.46 | +1.61% (n=34) |
| skip PERSIST breach | 186 | 3.44 | 38.1 | 2.5 | 1.90 | unchanged | only 2 signals |
Placebos (500 random thinnings of the same size): no filter is outside chance in the good direction in both windows; skipping high VaR1 beats only 3% of random thinnings in 2021-23.
Verdict: NOT A PROMOTION CANDIDATE, as sleeve or filter; the published effect does not appear in this universe (long-only, 126 survivor large caps, under 5 years, so this does not refute the paper). Idea CLOSED. Not added to challenger.py; no live change.
Variants: 1 primary sleeve + 1 secondary + 2 controls + 1 combination + 4 conditioners, after about 144 earlier runs; nothing selected.
Next run: own idea (B).

## 2026-12-05 (run 146) - what do the LIVE earnings rules do to the champion? (own idea; open item from run 114). Script: lab_earnrule.py
Sources: real report dates from https://alphaquery.com/stock/NVDA/earnings-history and https://www.alphaquery.com/stock/WFC/earnings-history (same path for AVGO, TSLA, DDOG, MU). Before-open/after-close timing is not on those pages (entered from memory). Background: https://quantpedia.com/strategies/reversal-during-earnings-announcements (summary of So & Wang, 1996-2011: short-term losers rebound around reports, 1.45% per 3 days long-short for all sizes vs 0.22% in random windows, no costs; the page says its own out-of-sample test is slightly negative; paper not read).
Rules modelled (as coded in bot._earnings_block / swing_pass, which apply to mr entries): no entry when the report is 0-2 sessions away; close a held position the day before. Champion, entries/exits 2021-2025; 2026 sealed. PROXY dates (for all stocks): one day per 3-month block with the largest SPY-relative opening gap x volume surge. It finds 53% of the 121 real reactions of the 6 stocks exactly (56% within a session; chance about 1.6%), is chosen with hindsight, and favours big gaps whether or not they are earnings.
Real dates, the 6 stocks' 51 champion signals: the rules refuse 2 entries (MU 2025-12-17, would have made +10.0%; NVDA 2024-02-21, +16.3%); no position was closed early. Average per signal +2.74% -> +2.32%.
| Champion portfolio (live tilt) | Trades | Win % | PF | Ret % | DD % | 2025 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| no earnings rule (what backtests assume) | 186 | 76.9 | 4.20 | 44.4 | 2.5 | 1.94 | 7.63/.20/3.95/12.19/1.94 |
| real dates, 6 stocks only | 184 | 76.6 | 4.00 | 41.1 | 2.5 | 1.76 | 7.63/.20/3.95/11.44/1.76 |
| proxy, all after-close, blackout only | 171 | 76.0 | 3.77 | 27.9 | 2.0 | 2.06 | 9.64/.20/2.47/7.31/2.06 |
| proxy, all after-close, both rules | 171 | 76.6 | 3.81 | 27.9 | 2.0 | 2.06 | 12.58/.16/2.47/7.17/2.06 |
| proxy, all before-open, blackout only | 171 | 77.2 | 3.61 | 31.6 | 2.4 | 1.63 | 9.64/.20/2.47/10.18/1.63 |
| proxy, all before-open, both rules | 171 | 77.2 | 4.21 | 30.4 | 2.0 | 2.85 | 9.14/.20/2.47/7.48/2.85 |
Flat size: champion PF 3.44, ret 38.1; proxy after-close both rules PF 3.06, ret 23.9.
Proxy detail: refused entries n=18-19, avg +7.3% / +5.7% (champion average about +1.5%); early closes only 3-4 trades (the day-before exit hardly matters because trades are short).
Placebo (flat, after-close, 300 draws of the same calendar shifted by a random 8-55 sessions per stock): refused avg median +1.56% (95th +2.65%) vs +7.26% with the proxy dates; return median 36.0 (5th 33.0) vs 23.9; PF median 3.34 vs 3.06.
Reading: the rules remove few trades, but in this history those were unusually good ones. Treat the size of the effect as NOT established: the real-date evidence is 2 trades, and the proxy is picked from the same big gaps that make a trade's result large, so the random-phase placebo does not remove that bias (the proxy's refused trades are likely too good). The direction agrees between both and with the cited reversal literature. Past champion backtests probably overstate what live can do if the refused trades really are the best ones (real-date 6-stock estimate: about 3 return points and 0.2 PF; proxy upper-end: about 14-16 return points). The rules also protect against a gap through the stop, which five years of survivor large caps may under-show.
Variants: 6 portfolio rows, 1 real-date subset, 1 placebo; no parameter searched or chosen.
Verdict: NOT A PROMOTION CANDIDATE and not added to challenger.py (it is about a live safety rule, not a new strategy). No live file changed. No live earnings block appears in data/journal.csv so far.
ACTION ITEM FOR THE DAILY ROUND (medium): do not drop the rule on this evidence. First get real dates for all stocks: the Nasdaq calendar URL in earnings.py takes a date, so a dispatch-only GitHub Actions job could cache 2021-2025 (about 1,300 weekday requests; historical coverage and timing field unverified). Then re-run lab_earnrule.py with them, comparing: both rules / no entry blackout for mr_* / blackout of 0 days. Pre-register that before looking.
Next run: web idea, or this re-run if real dates have been cached.

## 2026-12-05 (run 147) - intraday volatility breakout, Larry Williams style (web idea). Script: lab_lwbreak.py
Sources: https://www.snappchart.app/blog/strategy-playbooks/larry-williams-trading-strategy (buy stop = open + k x prior-day range, k 0.25-0.5, not official; stop/exit unspecified) and https://mistakesoninvesting.substack.com/p/intraday-volatility-breakouts-an (open +/- 0.4 x ATR5, exit at close, 6 ETFs, 1-minute IEX data; claims PF 1.24-1.42 a year 2021-25, 0.93 in 2026, unverified). Not tested here before.
Rules (fixed before the first run): long only; buy stop at today's open + k x (prior range, or prior ATR5); filled if the day's high reaches it; sell at the same close (V2: next open). Stock close > SMA200 and SPY > SMA200 on the prior close. No protective stop (daily bars cannot order stop vs entry). Slot order is unknowable from daily bars: random, median of 100 orderings. 126 stocks, entries 2021-05 to 2025, 2026 sealed. L12 = 2025. Data through 12-02.
All signals, flat, 0.05% slippage each side:
| Variant | Signals | Win % | PF | Avg % | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|
| P 0.5 x range, exit close | 33,168 | 46.3 | 0.86 | -0.063 | .83/.60/.94/.87/.86 |
| V1 0.4 x ATR5, exit close | 35,924 | 46.3 | 0.87 | -0.059 | .85/.64/.95/.86/.88 |
| V2 0.5 x range, exit next open | 33,155 | 48.7 | 0.99 | -0.006 | 1.01/.59/.95/1.07/1.01 |
| V3 P after an NR7 day | 6,828 | 48.2 | 0.96 | -0.018 | .99/.62/1.10/1.02/.80 |
| V5 P, vol60>=1.75% stocks | 13,704 | 47.8 | 0.93 | -0.042 | .95/.60/1.03/.90/.93 |
| control: open->close every day, no trigger | 76,006 | 47.6 | 0.85 | -0.087 | .87/.64/.93/.82/.85 |
Slippage per side (P / V1 PF): 0% 1.09 / 1.10; 0.02% 0.99 / 1.00; 0.05% 0.86 / 0.87; 0.10% 0.68 / 0.69; 0.20% 0.43 / 0.44. Averaged by day, the gross (0% slippage) result is already slightly negative (-0.045% / -0.043%, t -2.1).
| Portfolio 10% x 12, 4/day | Trades | Win % | PF | Ret % | DD % | L12 | PF 2021-23 / 24-25 | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| champion (live tilt) | 186 | 76.9 | 4.20 | 44.4 | 2.5 | 1.94 | 4.81/3.92 | 7.63/.20/3.95/12.19/1.94 |
| P | 3,534 | 43.3 | 0.70 | -41.4 | 41.5 | 0.73 | .67/.74 | .67/.55/.70/.74/.73 |
| V1 | 3,540 | 43.2 | 0.72 | -39.6 | 39.9 | 0.73 | .71/.72 | .69/.67/.73/.72/.73 |
| V2 | 3,530 | 46.5 | 0.85 | -27.9 | 30.1 | 0.88 | .79/.92 | .86/.56/.79/.95/.88 |
| V3 | 2,928 | 46.3 | 0.83 | -20.2 | 21.4 | 0.71 | .88/.80 | .92/.56/.92/.87/.71 |
| V5 | 3,494 | 43.4 | 0.71 | -49.4 | 49.9 | 0.73 | .71/.70 | .74/.51/.73/.68/.73 |
Combined with the champion (separate capital, daily realized returns): champion ret 44.3, DD 2.5; + P ret -14.5, DD 19.8; + V1 -11.9 / 15.7; + V2 3.3 / 11.6. Daily correlation 0.01-0.08: uncorrelated, but a losing stream.
Reading: the breakout trigger adds a few hundredths of a percent per trade at most over just holding open to close, far less than any realistic cost, and buy stops usually slip more than the 0.05% assumed. A 4-a-day cap turns it into about 3,500 trades, which compounds the loss. The ETF claim was not reproducible: the cache holds no index ETFs and has no intraday bars; the claim also uses shorts and a stop at the open. IEX daily opens/highs are an approximation of the consolidated tape.
Verdict: NOT A PROMOTION CANDIDATE. Idea CLOSED for single stocks on daily bars. Nothing added to challenger.py; no live change.
Variants: 5 rules + 1 control + 5 slippage levels, after about 146 earlier runs; nothing selected.
Next run: own idea (B).

## 2026-12-05 (run 148) - nearest-neighbour "analog" matching of recent price shapes (own idea). Script: lab_knn.py
Sources: none (own idea). Not tested here before (no analog / nearest-neighbour entry in the log).
Rules (fixed before the first run): shape = last 10 daily log returns / stdev of the last 60. Target = next 5-session return minus the equal-weight mean of all stocks that day. At the start of each month the library holds every (stock, day) whose target was already known (15,827 rows in 2021-05, 160,434 by 2025-12); prediction = mean target of the 200 closest shapes. Sleeve P (primary): prediction >= +0.5%, buy at that close, rank by prediction, hold 5, 4 ATR stop, SPY>200d, 10% x 12, 4/day. 126 stocks, entries/exits 2021-05..2025, 2026 sealed. L12 = 2025. Data through 12-02.
Forecast skill (daily rank correlation, prediction vs realized 5d excess): P -0.003 (2021-23) / -0.004 (2024-25); k=50 +0.002 / +0.004; 5-day shape +0.002 / +0.009. No yearly value above +0.013. There is essentially none.
| Variant | Trades | Win % | PF | Ret % | DD % | L12 | PF 2021-23 / 24-25 | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| champion (live tilt) | 186 | 76.9 | 4.20 | 44.4 | 2.5 | 1.94 | 4.81/3.92 | 7.63/.20/3.95/12.19/1.94 |
| P | 2,131 | 51.3 | 0.98 | -8.8 | 34.3 | 0.93 | 1.02/0.94 | 1.25/.26/1.26/.95/.93 |
| V1 prediction >= 1.0% | 288 | 53.1 | 1.13 | 5.6 | 7.5 | 1.23 | 1.17/1.07 | 2.01/.19/1.24/.94/1.23 |
| V2 k=50 | 2,179 | 50.7 | 1.05 | 13.6 | 40.6 | 1.13 | 0.91/1.19 | 1.28/.11/1.20/1.24/1.13 |
| V3 5-day shape | 2,158 | 51.2 | 1.05 | 14.6 | 32.1 | 1.28 | 0.97/1.17 | 1.17/.40/1.03/1.02/1.28 |
| V4 P + close>SMA50>SMA200 | 1,672 | 52.0 | 1.00 | -2.1 | 32.9 | 1.15 | 0.94/1.06 | 1.32/.41/.85/.99/1.15 |
| V5 P without SPY gate | 2,757 | 52.6 | 1.05 | 23.0 | 33.4 | 1.08 | 1.08/1.02 | 1.25/.87/1.30/.96/1.08 |
| control: plain 5d reversal, same count per day | 1,929 | 50.3 | 1.06 | 15.0 | 26.4 | 1.40 | 1.01/1.11 | 1.15/.29/1.16/.92/1.40 |
| champion + P (shared 12 slots) | 2,161 | 52.6 | 1.01 | 0.4 | 33.8 | 0.96 | 1.03/0.98 | 1.35/.26/1.23/1.01/.96 |
Placebo (300 random books, same days and counts): P PF 0.98 beats 6% (median 1.07), return -8.8 beats 6% (median 21.1). Daily mark-to-market: champion ret 44.0, DD 2.8; P ret -25.8, DD 36.4; champion + P ret 4.1, DD 32.5. Monthly correlation champion~P 0.16.
Conditioner on champion signals (flat size; all 186 trades PF 3.44, ret 38.1): keep prediction>0: 95 trades, PF 2.73, ret 15.4; keep rank>=0.5: 97 trades, PF 2.78, ret 15.5. The skipped halves did at least as well (PF 3.68 / 3.55); 500-draw thinning placebos put both filters inside chance.
Verdict: NOT A PROMOTION CANDIDATE, as sleeve or filter. Pooled price-shape matching finds nothing usable on these large caps. Idea CLOSED for this form (daily returns only; adding volume or market state would be a new, larger search with high overfit risk). Not added to challenger.py; no live change.
Variants: 1 primary + 5 secondary + 1 control + 1 combination + 2 conditioners, after about 147 earlier runs; nothing selected.
Next run: web idea (A).

## 2026-12-05 (run 149) - Williams VIX Fix, a synthetic per-stock "fear spike" (web idea). Script: lab_wvf.py (`followup()` = section C)
Sources: https://github.com/czarcrab/tv-indicators-strategies/blob/master/CM_Williams_Vix_Fix.tv (formula, defaults) and https://in.tradingview.com/script/wYbPyvTV-Williams-Vix-Fix-Bottoms-and-Tops/ (no backtest claims). Also read, not usable: a paywalled SPY volatility page and a crypto script with no results. Not tested here before.
Rules (sections A and B fixed before the first run): WVF = (highest close 22 - low) / highest close 22 x 100; spike = WVF >= SMA20 + 2 stdev(20) or >= 0.85 x highest WVF(50). P (primary): spike day, close > SMA200, SPY>200d, exit close > prior high, max 7, 4 ATR stop, rank WVF/upper band, 10% x 12, 4/day. 126 stocks, entries/exits through 2025, 2026 sealed. L12 = 2025. Data through 2026-12-02.
| Variant | Trades | Win % | PF | Ret % | DD % | L12 | PF 2021-23 / 24-25 | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| champion (live tilt) | 186 | 76.9 | 4.20 | 44.4 | 2.5 | 1.94 | 4.81/3.92 | 7.63/.20/3.95/12.19/1.94 |
| P spike day | 2,231 | 64.9 | 1.05 | 12.0 | 15.0 | 1.05 | 1.01/1.09 | 1.15/.31/1.10/1.11/1.05 |
| V1 first day after the spike | 1,898 | 68.8 | 1.21 | 46.2 | 12.6 | 1.44 | 1.15/1.26 | 1.43/.26/1.23/1.16/1.44 |
| V2 P, hold 20, time exit | 584 | 50.7 | 1.18 | 33.2 | 21.2 | 1.57 | 1.12/1.47 | 1.80/.34/1.12/1.07/1.57 |
| V3 P, close>SMA50>SMA200 | 1,540 | 64.0 | 1.00 | -1.4 | 17.3 | 0.81 | 0.98/1.02 | 1.13/.26/1.15/1.19/.81 |
| V4 P, vol60>=1.75% | 1,222 | 68.1 | 1.25 | 49.9 | 15.1 | 0.88 | 1.43/1.13 | 1.77/.31/1.58/1.41/.88 |
| V5 SPY spike: any stock >SMA200 | 448 | 70.1 | 1.42 | 22.3 | 10.8 | 0.85 | 1.33/1.50 | 3.62/.18/1.01/2.39/.85 |
| champion + P (shared slots) | 2,248 | 65.1 | 1.10 | 25.1 | 14.6 | 1.09 | 1.02/1.15 | 1.21/.30/1.09/1.21/1.09 |
| champion + V4 (shared slots) | 1,245 | 67.9 | 1.30 | 60.7 | 16.3 | 0.89 | 1.44/1.19 | 1.78/.28/1.61/1.55/.89 |
Placebo (300 random books, same days/counts, stocks > SMA200): P PF 1.05 beats 38% (median 1.07), return beats 38%. Mark-to-market: champion ret 44.0 / DD 2.8, P 6.0 / 13.8, both 18.0 / 13.8. Monthly corr champion~P 0.24, P~SPY 0.57. 215 of 299 champion signals are also P signals.
B. Champion signals split (flat size; all 186 trades PF 3.44, ret 38.1):
| Subset | Trades | PF | Ret % | PF 2021-23 / 24-25 | L12 | vs 500 random thinnings (PF / ret) |
|---|---|---|---|---|---|---|
| stock in spike | 140 | 4.36 | 34.2 | 7.22/3.57 | 1.47 | 97% / 96% |
| stock not in spike | 60 | 2.21 | 6.4 | 1.09/5.89 | 13.38 | 19% / 5% |
| SPY in spike | 82 | 5.62 | 22.5 | 4.61/6.22 | 2.89 | 99% / 97% |
| SPY not in spike | 118 | 2.37 | 15.3 | 2.17/2.53 | 1.07 | 2% / 1% |
C. SPY-spike SIZE flag on top of the live tilt (added AFTER seeing B, so not pre-registered):
| Variant | PF | Ret % | DD % | avg size | PF 2021-23 / 24-25 | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|
| champion | 4.20 | 44.4 | 2.5 | 0.96 | 4.81/3.92 | 7.63/.20/3.95/12.19/1.94 |
| 1.25/0.75, clip 0.5-1.5 | 4.46 | 41.7 | 1.8 | 0.89 | 4.56/4.41 | 8.28/.20/3.37/12.04/2.23 |
| 1.25/0.75, no clip | 4.81 | 46.6 | 1.9 | 0.92 | 5.28/4.60 | 10.12/.20/3.77/12.73/2.32 |
| 1.15/0.85, clipped | 4.35 | 42.8 | 2.0 | 0.92 | 4.67/4.19 | 7.99/.20/3.60/12.10/2.10 |
| control: SPY 20d drawdown<=-2% instead | 4.45 | 42.6 | 1.8 | 0.91 | 4.73/4.32 | 8.20/.33/3.59/11.52/2.37 |
8 indicator neighbours (clipped): PF 4.18-4.58, return 37.0-43.9, so none beats champion return. Placebo (1000 day shuffles of the flag): PF beats 92.5%, return 91.3%.
Reading: as a stock strategy the VIX Fix spike is just a weak "buy the dip" with no edge over random uptrending stocks. As a champion conditioner it points the same way as earlier findings: buy harder when the whole market is washed out (live already sizes on SPY IBS, dispersion, SPY volume; spike days already get 1.04 vs 0.88 size, 63% of them also have SPY 20d drawdown <= -2%). The size flag adds about what the plain drawdown flag of runs 62-63 adds, which was not promoted. The no-clip row passes the formal criteria (PF, return, L12, all non-2022 years except 2023), but it is post hoc, one of 12 tilt variants, gets there by allowing larger single positions (up to 1.875x) and its 2023 is worse. Do not count it as a clear win.
Verdict: NOT A PROMOTION CANDIDATE. Nothing added to challenger.py; no live change. Sleeve idea CLOSED. WATCH ITEM only: SPY-spike size flag; if checked on sealed 2026, check once, clipped 1.25/0.75 and the stock-count of flagged trades, decided in advance (expect very few trades).
Variants: 6 sleeves + 2 combinations + 4 conditioners + 11 tilt rows + 1 control, after about 148 earlier runs.
Next run: own idea (B).

## 2026-12-06 (run 150) - dead tickers in the live scan: SQ -> XYZ (own idea, data audit). Script: lab_stale.py
Sources: https://block.xyz/inside/block-announces-ticker-symbol-change-to-xyz (Block's ticker changed from SQ to XYZ, January 2025). Own idea; not tested before (run 114's parity replay drops symbols with no bar that day, so it could not see this).
Found: the live universe (market.SECTOR_OF, XLF) still lists SQ. Its bars stop 2025-01-17, and Engine._mr_scan used them as current: frozen 3-day return +5.48% inside the XLF "sector 3d" peer average (mean error +0.41 points, max 1.52) and a frozen RSI2 of 90 in the breadth count. SQ itself could not signal. It would have stayed inside the 900-day window until about mid-2027.
Test (guard off vs on, the real _mr_scan on every session 2025-01-21..2026-12-02; counts only, no returns used to choose anything):
| Setting | Sessions with a signal | Qualified signals | Days with different signals | Different order | Different top 4 |
|---|---|---|---|---|---|
| old (SQ counted) | 86 (46 with 2+) | 164 | - | - | - |
| stale symbols dropped | 86 | 164 | 0 | 0 | 0 |
FIX (bug exception, with tests): bot.stale_symbols drops any symbol whose last daily bar is more than 7 calendar days behind the newest one, before signals, breadth and peer ranking. No threshold or rule changed. Measured effect on past picks: none; the sector number shown for financial stocks was wrong, and the guard also covers future halted, acquired or renamed names.
Champion: unchanged (the backtest already ends SQ at its last bar). No strategy variants tried; nothing added to challenger.py.
NOTE FOR THE DAILY ROUND (not done here, it changes what the bot may trade): decide whether to replace SQ with XYZ in market.py. XYZ is not in the bars cache, so it is untested here; after a rename the fetch-bars job has to run, and check how far back Alpaca serves XYZ history.
Next run: web idea (A).

## 2026-12-06 (run 151) - the macro-announcement premium: CPI, jobs-report and FOMC days (web idea: Savor & Wilson). Script: lab_macroday.py (`followup()` = section D)
Sources: https://faculty.wharton.upenn.edu/wp-content/uploads/2012/04/Draft20111128p_edited.pdf (claim: 11.4 bp market excess return on announcement days vs 1.1 bp other days, 1958-2009) and https://www.bls.gov/bls/news-release/cpi.htm (CPI release dates). FOMC dates from lab_fomc.py (typed from memory); jobs-report dates also typed from memory. Not tested before (run 21b covered only the FOMC cycle on champion entries).
Rules (A-C fixed before the first run): A = union of CPI, jobs and FOMC sessions (155 of 1,245 sessions 2021-25). Sleeve P: buy at the close of the session BEFORE an A day the highest 120d-beta stocks, sell at the A day's close, 10% x 12, 4/day, 0.05% slippage per side. 126 stocks, 2026 sealed, L12 = 2025.
Daily returns, announcement / other sessions (bp, before costs): SPY +6.8 / +5.2 (t 0.14); equal-weight stocks +6.7 / +6.1; high-beta fifth +30.4 / +9.3 (t 0.93); low-beta fifth -8.5 / +4.0; high minus low +38.9 / +5.2 (t 1.58, higher on A days in all 5 years). FOMC high-beta fifth +77, CPI +47, jobs -14. The market-wide premium in the paper did NOT show up in 2021-25.
| Variant | Trades | Win % | PF | Ret % | DD % | L12 | PF 2021-23 / 24-25 | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| champion (live tilt) | 186 | 76.9 | 4.20 | 44.4 | 2.5 | 1.94 | 4.81/3.92 | 7.63/.20/3.95/12.19/1.94 |
| P high beta, A days | 616 | 51.3 | 1.09 | 8.8 | 12.9 | 1.37 | 1.11/1.06 | 1.07/.93/1.57/.81/1.37 |
| V1 SPY>200d only | 468 | 52.8 | 1.26 | 15.1 | 6.0 | 1.93 | 1.36/1.16 | 1.07/1.39/1.62/.81/1.93 |
| V2 low beta | 620 | 45.2 | 0.60 | -14.8 | 15.5 | 0.42 | 0.77/0.37 | .69/.88/.71/.31/.42 |
| V3 CPI only | 231 | 51.5 | 1.11 | 4.2 | 13.5 | 2.32 | 0.97/1.43 | .71/.76/2.22/.85/2.32 |
| V3 jobs only | 230 | 46.1 | 0.79 | -9.1 | 12.3 | 0.51 | 0.88/0.65 | 1.00/.55/1.57/.86/.51 |
| V3 FOMC only | 159 | 59.7 | 1.82 | 15.9 | 4.6 | 3.73 | 2.05/1.50 | 2.43/3.06/.97/.87/3.73 |
| V4 P, 12 new per day | 1,009 | 52.5 | 1.17 | 27.4 | 17.1 | 1.32 | 1.18/1.15 | 1.24/.92/1.75/.97/1.32 |
| P, zero slippage | 616 | 52.4 | 1.16 | 15.7 | 12.8 | 1.46 | 1.17/1.13 | 1.18/.96/1.67/.87/1.46 |
| V5 SPY at 100% size, A days | 157 | 55.4 | 1.11 | 7.0 | 11.3 | 0.71 | 1.31/0.85 | 1.66/.88/2.33/1.04/.71 |
| champion + P (shared 12 slots) | 780 | 57.1 | 1.38 | 49.1 | 12.9 | 1.63 | 1.31/1.50 | 1.68/.92/1.84/1.37/1.63 |
Placebos for P: 300 x same number of random non-A days: PF beats 67%, return 70% (inside chance). 300 x random stocks on A days: PF beats 89%, return 99% (high beta matters, the day choice barely does).
C. Champion signals (flat size; all 186 trades PF 3.44, ret 38.1): next session is A: 35 trades, PF 1.55; A within next 3 sessions: 83, PF 2.40, ret 13.2 (return beats only 5% of random thinnings); entry day is A: 27, PF 2.98; no A in next 3: 114, PF 4.54, ret 23.4 (PF beats 98%).
D. Follow-up on top of the live tilt (added AFTER seeing C, not pre-registered):
| Variant | PF | Ret % | DD % | avg size | PF 2021-23 / 24-25 | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|
| champion | 4.20 | 44.4 | 2.5 | 1.00 | 4.81/3.92 | 7.63/.20/3.95/12.19/1.94 |
| size 0.75 if A in next 3 else 1.25 (clip .5-1.5) | 4.31 | 42.9 | 1.8 | 0.96 | 4.79/4.06 | 8.05/.14/3.90/11.17/2.15 |
| skip if A in next 3 (114 trades) | 4.84 | 24.8 | 1.4 | 1.00 | 4.46/5.16 | 9.72/.00/3.63/8.76/3.71 |
Neighbours (next 1/2/4/5 sessions): PF 4.30-4.48, ret 42.3-48.9. One event type only: CPI 4.04/48.6, jobs 4.27/46.7, FOMC 4.40/50.4. Placebos: 20 shifted calendars: PF beats 20/20 but return only 3/20 (smaller average size); 1000 entry-day shuffles: PF 82.6%, return 38.7%. Flat average trade by year (A ahead / not): 2021 +1.89/+2.02, 2022 -.25/-2.14, 2023 -.60/+1.22, 2024 +2.52/+2.46, 2025 +.58/+.50: the whole split in C comes from 2023.
Verdict: NOT A PROMOTION CANDIDATE, as sleeve or conditioner. The sleeve is a costly, low-PF stream that does not beat random days; the champion split is a one-year effect and the size version loses return. Idea CLOSED. The high-minus-low-beta spread on FOMC/CPI days is noted but is not tradeable here after costs. Nothing added to challenger.py; no live change.
Limits: today's stock universe (survivorship), jobs/FOMC dates from memory, PPI not included, unscheduled FOMC moves excluded, 2025 shutdown dates are the actual (rescheduled) ones.
Variants: 10 sleeve rows + 4 conditioners + 9 size/skip rows, after about 150 earlier runs; nothing selected.
Next run: own idea (B).

## 2026-12-06 (run 152, daily round) - signal shape: trigger confluence and "fresh vs repeat" signals (own idea). Script: lab_confluence.py
Rules fixed before the first run (see the script docstring): k = how many of A/E/F fire; repeat = the stock fired one of them (raw trigger, other filters not applied) in the previous 2 sessions. Entries/exits 2021..2025, 2026 sealed, L12 = 2025. Cache through 12-02.
| Variant | Trades | PF | Ret % | DD % | L12 | PF 2021-23 / 24-25 | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| champion (live tilt) | 186 | 4.20 | 44.4 | 2.5 | 1.94 | 4.81/3.92 | 7.63/.20/3.95/12.19/1.94 |
| flat size, all | 186 | 3.44 | 38.1 | 2.5 | 1.90 | 2.70/4.02 | 4.11/.12/2.27/12.06/1.90 |
| flat, fresh only | 167 | 3.91 | 37.4 | 2.5 | 2.79 | 2.53/5.44 | 4.11/.12/1.99/11.63/2.79 |
| flat, repeat only | 62 | 1.72 | 5.1 | 3.7 | 0.51 | 2.04/1.54 | 5.67/-/1.41/12.90/0.51 |
| only k>=2 (tilt) | 118 | 4.86 | 26.6 | 2.3 | 1.87 | 7.66/3.55 | 8.81/-/6.91/10.39/1.87 |
| only fresh (tilt) | 167 | 4.99 | 43.5 | 2.0 | 3.09 | 4.15/5.62 | 7.63/.20/2.99/11.73/3.09 |
| only repeat (tilt) | 62 | 1.44 | 3.4 | 4.7 | 0.33 | 2.36/1.09 | 9.33/-/1.58/17.20/0.33 |
| size up if k>=2 | 186 | 4.39 | 43.1 | 2.0 | 2.08 | 4.99/4.09 | 8.01/.33/3.97/12.15/2.08 |
| size up if k=1 | 186 | 3.71 | 39.1 | 3.0 | 1.78 | 3.77/3.68 | 6.11/.12/3.05/12.06/1.78 |
| size up if fresh (avg size 1.06) | 186 | 4.33 | 50.2 | 2.1 | 2.20 | 4.38/4.31 | 7.09/.20/3.50/11.94/2.20 |
| size up if repeat (avg size 0.79) | 186 | 3.67 | 32.4 | 3.0 | 1.63 | 4.29/3.41 | 6.83/.20/3.49/12.34/1.63 |
Placebos: "only fresh" vs 1000 random thinnings (flat): PF beats 87%, return 100%; "only repeat": PF 1.5%, return 0.5%. "only k>=2": PF 81%, return 45%. Size up if fresh vs 1000 shuffled flags: PF 86%, return 100% (the shuffle keeps the count of up-sized trades, not which held positions block others). k>=2 size: PF 89%, return 75%. Lookback 1/3/5 gives the same result as 2: "repeat" is essentially "also fired yesterday".
Verdict: NOT A PROMOTION CANDIDATE. Confluence: higher PF with 3 rules (n=36) but no return gain; closed. Fresh: lower drawdown, better 2025, but on 2021-23 both the filter (4.15 vs 4.81) and the size rule (4.38 vs 4.81) are WORSE than the champion, so choosing on the early years would not have picked it; most of the edge comes from 2025 repeats. WATCH: both fresh rows added to challenger.py for weekly tracking (built on live_like). Verified through challenger.run() on data cut at 2025-12-31; the weekly job will include 2026.
Variants: 4 filters + 4 size rules + 6 lookback neighbours, after about 150 earlier runs.

## 2026-12-06 (run 153) - Ehlers Fisher Transform and Aroon(25) as conditioners / size tilts of the champion (web idea). Script: lab_fisher.py
Sources: https://c.mql5.com/forextsd/forum/68/ehlers._fisher_transform.pdf (formula only) and https://www.traders.com/Documentation/FEEDbk_docs/2022/02/TradersTips.html (indicator code; no usable backtest). Search also returned TradingView scripts with no verifiable results. Not tested before (Keltner/CCI/Williams %R were runs 46 and similar; no Fisher or Aroon).
Rules (fixed before the first run): Fisher(10) on median price, 0.33/0.67 smoothing, clipped +-0.999; Aroon-up/down(25). Splits of the 186 champion signals: Fisher below/above median (-0.27); Aroon-down==100 vs <100; Aroon-up >=50 vs <50. Used as filters (live tilt) and as 1.25x/0.75x size rules (clip 0.5-1.5). Entries/exits through 2025, 2026 sealed, L12 = 2025.
| Variant | Trades | Win % | PF | Ret % | DD % | L12 | PF 2021-23 / 24-25 | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| champion (live tilt) | 186 | 76.9 | 4.20 | 44.4 | 2.5 | 1.94 | 4.81/3.92 | 7.63/.20/3.95/12.19/1.94 |
| only Fisher low half | 113 | 83.2 | 4.22 | 27.3 | 2.4 | 1.91 | 6.80/3.14 | 62.4/-/3.67/9.28/1.91 |
| only Fisher high half | 102 | 71.6 | 3.20 | 17.4 | 2.4 | 1.36 | 1.83/4.38 | 2.63/.20/1.66/19.8/1.36 |
| only Aroon-down<100 | 174 | 76.4 | 4.26 | 42.1 | 2.5 | 1.95 | 5.27/3.82 | 10.6/.20/3.95/11.1/1.95 |
| only Aroon-down==100 | 19 | 73.7 | 2.43 | 2.0 | 1.0 | 0.78 | 1.24/2.80 | too few |
| only Aroon-up>=50 | 160 | 74.4 | 3.66 | 34.6 | 2.8 | 1.65 | 4.74/3.21 | 8.87/.20/3.79/9.76/1.65 |
| only Aroon-up<50 | 31 | 90.3 | 21.5 | 8.1 | 0.3 | none | 5.66/- | 4.53/-/10.8/-/- |
| size up Fisher low | 186 | 76.9 | 4.19 | 42.2 | 3.0 | 1.93 | 5.35/3.71 | 8.75/.20/4.16/11.1/1.93 |
| size up Aroon-up<50 | 186 | 76.9 | 4.34 | 36.3 | 1.8 | 2.10 | 4.40/4.31 | 6.79/.20/3.51/13.1/2.10 |
Thinning placebos (flat size): Fisher low half PF beats 93.5%, return 91.0% (return still 27 vs 44, because it drops 73 trades); Aroon-up<50 PF 97%, return 85%. Size-flag shuffle placebos: Fisher low 66%/72%, Aroon-up<50 98%/97% (but 2021-23 PF 4.40 < champion 4.81, return 36.3 < 44.4), Aroon-up>=50 1.7%/2.5%.
Reading: Fisher low half is close to the old "deeper oversold = better" finding and costs 40% of return. Aroon-up<50 (stock no longer near a 25d high, i.e. a deeper, older decline) looks great but is 31 trades, absent in 3 of 5 years, and lowers return; it restates earlier depth / age-of-decline results (runs 64, 70).
Verdict: NOT A PROMOTION CANDIDATE. Fisher and Aroon CLOSED. Nothing added to challenger.py; no live change.
Variants: 6 filters + 6 size rules, after about 152 earlier runs; none selected (best row fails 2021-23 and return).
Next run: own idea (B).

## 2026-12-06 (run 154) - web check, no new backtest (duplicate found)
Sources searched: https://github.com/QuantCodeAutomata/asymmetric-reversals-20261127-104213-527114 (fetched; README only, no numbers, the rules are residual-return reversal and "asymmetric" positive-vs-negative shocks), https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7636019 and https://paperswithbacktest.com/strategies/short-term-abnormal-returns-following-sharp-one-day-price-changes (search hits, not opened), https://arxiv.org/pdf/2611.09286 (end-of-day reversal; needs intraday bars, not testable on daily).
Result: the asymmetric idiosyncratic reversal idea was already covered (NBER w35840 entry in this log, plus residual-reversal runs 14 and 30, regression-z filter now live). One-day-shock reversal is covered by the dip-size / overreaction runs (lab_dipsize.py, lab_overreact.py). Grep of ~150 earlier entries found no untested angle among the hits; no variants tried, so no multiple-comparison cost this run.
Verdict: nothing added to challenger.py; no live change. Remaining honest gap: ideas needing intraday bars or earnings dates cannot be tested here.
Next run: own idea (B) - only if a genuinely new angle appears; otherwise another duplicate check is a valid outcome.

## 2026-12-06 (run 155) - web check, no new backtest (duplicate found)
Sources searched (search hits only, not opened): https://www.arxiv.org/pdf/2511.12490 (drift-regime cross-sectional factor; marketed Sharpe, unverified), https://arxiv.org/pdf/2205.11122 (Hurst exponent + Q-learning), https://doc.stocksharp.com/en/api-examples/0228_Hurst_Exponent_Reversion (Hurst reversion template), https://mysimon.rochester.edu/novy-marx/research/RRLP.pdf (residual reversal), https://alphaarchitect.com/daily-stock-returns/.
Result: Hurst / persistence-style per-stock mean-reversion selectors are covered by run 52 (half-life and variance ratio, lab_halflife.py) and the autocorrelation run (lab_autocorr.py); residual reversal by runs 14, 30 and the live regression-z filter; sign-entropy is a monotone cousin of those and would be a near-duplicate. No variants tried, so no multiple-comparison cost this run.
Verdict: nothing added to challenger.py; no live change.
Next run: own idea (B) only with a genuinely new angle (candidates not yet touched: lower-shadow/wick shape of the signal day, R-squared of the 60d trend); otherwise another duplicate check is valid.

## 2026-12-06 (run 141) - one-time 2026 check of run 140's pre-registered "rebalancing pressure" conditioner (own follow-up; run 140 was web). Script: lab_rebal26.py
Source: none (follow-up of run 140; SSRN 5122748 idea, see run 140). Variants tried this run: 1 (rule frozen in run 140, no tuning). Data through 2026-12-02.
Rule (frozen): "on" = 60/40 SPY/IEF threshold signal (bands 0..2.5%) < 0 at the signal day's close. Pass = same-day "on" beats "off" in average % per taken 2026 trade. 2026 champion (live-like, 10% x 12, 4/day): n 65, win 75.4%, PF 4.09, return 15.8%, DD 1.1%.
| 2026 | on n / avg % / PF | off n / avg % / PF |
|---|---|---|
| same-day, taken trades | 16 / 2.72 / 4.64 | 49 / 2.12 / 3.90 |
| same-day, ALL signals (flat size) | 22 / 1.49 / 2.44 | 72 / 2.08 / 4.11 |
| previous close, taken trades | 6 / 2.06 / 3.57 | 59 / 2.29 / 4.15 |
| previous close, ALL signals | 7 / 1.08 / 2.06 | 87 / 2.01 / 3.74 |
Tilt x1.25 on / x0.75 off: PF 4.17 same-day vs champion 4.09 (previous close 4.05). State was "on" on 19.9% of 2026 signal days.
Reading: the mechanical rule passes only on the 16 vs 49 taken trades (+0.6 pp per trade, noise-sized); on all signals it points the other way, the lagged (tradable) state is flat-to-negative, and the tilt changes PF by +0.08. Same pattern as 2021-25: the effect exists only in the signal day's own move, which the live bot cannot see 15 minutes before the close.
Verdict: NOT A PROMOTION CANDIDATE. Idea closed (formally "pass", practically no evidence). Not added to challenger.py; no live change.
Next run: web idea (A).

## 2026-12-06 (run 142) - jump vs continuous variation (bipower variation) as conditioner of the live setup (web idea, search-seeded). Script: lab_jump.py
Source (search hits only, not fetched, unverified): https://pmc.ncbi.nlm.nih.gov/articles/PMC5542663 , https://www.cambridge.org/core/services/aop-cambridge-core/content/view/S0022109013000513 . Idea: a drop driven by one jump day may revert differently than a gradual slide. Variants tried this run: 15 (3 features x 5 cuts) plus early/late splits; ~140 earlier runs, so discount any winner heavily. Data through 2026-12-02.
Features at the signal close (20d window): RJ = max(0,(RV-BV)/RV) with BV = pi/2 * sum|r_t||r_t-1|; max-day share = largest single squared return / RV; today share = today's squared return / RV. Cuts = terciles of the live-setup signals (vol60>=1.75, zreg20<-1.5, breadth>=10%, 10% x 12, 4/day).
| Variant | n | win % | PF | ret % | DD % | L12 n / PF | PF per year 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| LIVE reference | 243 | 78.2 | 4.29 | 63.3 | 2.5 | 73 / 4.95 | 4.11/.12/2.70/11.74/3.10/4.27 |
| RJ20 skip high third | 172 | 78.5 | 4.63 | 46.0 | 2.2 | 54 / 4.60 | 3.18/0/2.94/12.59/6.69/3.80 |
| RJ20 skip low third | 170 | 78.8 | 4.35 | 41.0 | 2.3 | 47 / 5.70 | 4.81/.26/2.82/13.16/3.06/4.91 |
| max-day share skip high third | 175 | 80.6 | 5.10 | 49.2 | 2.1 | 56 / 5.53 | 4.88/0/2.77/21.45/4.31/4.92 |
| max-day share skip low third | 165 | 77.0 | 3.28 | 31.6 | 2.2 | 48 / 3.93 | 3.78/.26/1.22/10.11/2.79/3.25 |
| max-day share HIGH third only | 86 | 69.8 | 2.24 | 9.9 | 2.2 | 18 / 3.41 | 4.09/.26/1.58/5.69/.92/2.60 |
| today share skip high third | 178 | 78.7 | 3.83 | 36.5 | 2.0 | 52 / 4.64 | 3.65/.12/2.59/7.30/3.77/3.65 |
| today share skip low third | 161 | 79.5 | 4.62 | 43.5 | 2.0 | 45 / 5.30 | 5.41/-/2.27/27.57/2.51/5.02 |
Early (2021-23) / late (2024-26): max-day share skip high PF 3.11 vs ref 2.99 early, 6.49 vs 5.01 late. RJ20 and today share are non-monotone (mid third best or flat): noise.
Reading: only the max-day share (a few extreme days dominating the 20d variance) shows a monotone gradient: low third PF 5.26, mid 3.65, high 2.24, with stocks whose weakness is one big spike reverting worst. But skipping the high third lowers return (49.2 vs 63.3) because it cuts 68 trades; PF gain is mostly in 2024 (21.45), early-period gain is only +0.12 PF, and 2022 stays at 0. After ~155 variants on this setup, one monotone feature at PF +0.8 is within multiple-comparison noise.
Verdict: NOT A PROMOTION CANDIDATE (fails on total return and on early years). Optional WATCH item: "skip signals whose largest day in the last 20 is the top-third share of 20d squared returns". Not added to challenger.py; no live change.
Next run: own idea (B).

## Lab round 2026-11-16: down-close streak size tilt on live vol60>=1.75% setup (lab_streaksize.py)
Tilts: streak>=3 x1.25/else x1.0; x1.25/x0.75; x1.5/x1.0 (3 variants). Ref n=308, PF 2.83, ret 60.6%, Sharpe 2.28. Tilts: PF 2.84-2.85, Sharpe 2.27-2.28, L12 PF 3.34-3.35 (ref 3.37), year PFs essentially unchanged; return rises 70-92% only through added exposure (maxDD 4.3 -> 5.2-6.3). Early 2021-23 vs late 2024-26 identical picture. Verdict: no edge beyond leverage; not promoted, not added to challenger.py.

## 2026-12-10 (run 189) - AGE OF THE SPY>200d GATE and hysteresis bands (own idea; no web source). Script: lab_gateage.py
Not tested before: run 16 swapped in other gates, run 78 looked at the stock's own trend age. Relevant now: SPY got back above its 200d on 2026-12-01 after 8 sessions below (cache ends 12-02, ratio 1.006).
Rules (primary fixed before the first run): age = consecutive sessions SPY has closed above its SMA200, 1 = first. PRIMARY: skip live signals with age <= 10. Also: skip age <= 3/5/20/40, control "only age <= 20", and 5 replacement gates (enter above +1% or +2%; bands +/-1%, +/-2%; enter above 0 and leave at -2%). 11 variants. Same simulator (10% x 12, 4/day), 2026 sealed until the one-time check. My gate flag matches the live gate on all 15839 raw signals.
| Variant (2021-25) | Trades | Win % | PF | Ret % | DD % | 2025 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| champion | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| skip age <= 3 or <= 5 (removes nothing) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | same |
| skip age <= 10 PRIMARY | 186 | 76.3 | 4.17 | 44.6 | 2.8 | 1.97 | 7.63/.20/3.85/12.19/1.97 |
| skip age <= 20 | 181 | 76.2 | 4.12 | 43.5 | 2.8 | 1.97 | 7.63/.20/3.56/12.19/1.97 |
| skip age <= 40 | 153 | 76.5 | 4.00 | 35.4 | 3.1 | 1.99 | 25.42/.20/.83/12.19/1.99 |
| control: only age <= 20 | 8 | 87.5 | 42.35 | 1.3 | 0.0 | - | too few to read |
| enter > +1% or > +2% (identical to champion) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | same |
| band +/-1% or +/-2% | 197 | 77.2 | 3.87 | 45.3 | 2.5 | 2.02 | 7.63/.35/4.31/12.19/2.02 |
| enter > 0, leave <= -2% | 202 | 76.2 | 3.71 | 44.6 | 2.5 | 2.02 | 7.63/.25/4.40/12.19/2.02 |
By period (champion vs primary): 2021-23 PF 4.81 vs 4.76; 2024-25 PF 3.95 vs 3.91. Placebo: the primary beats only 18% of random same-size day removals on PF.
ONE-TIME 2026 CHECK (frozen primary): champion 65 trades PF 4.09 ret 15.8; primary 63 trades PF 4.26 ret 16.0. The 5 fresh signals averaged -0.81%. Too few to act on.
Reading: the question hardly arises. The other live filters (uptrend, breadth, vol, zreg) leave only 3 signals within 10 sessions of a re-cross in five years, so there is no whipsaw problem to fix. Bands that let the gate stay on below the 200d add 9-16 trades in 2022-23 with a weak average and lower PF.
Verdict: REJECTED. No challenger row; live files untouched; nothing to change for the current re-cross. Idea CLOSED (do not retune ages or band widths).
LOG REPAIR (same run): 76 entries that had been committed were missing from this file (among them runs 142-155 and most of 11-11 to 11-19), most likely overwritten by `git pull --rebase -X theirs`. They are restored verbatim in the "RESTORED ENTRIES (2)" section above. Future runs: before pushing, `git diff origin/main -- data/lab_log.md` should show only added lines.
For the daily round: data/improvement_log.md has lost 7 entries the same way (11-11 to 11-15, from commit c13df49, including the AMZN partial take-profit fix and the leveraged/inverse ETF exclusion). The lab may not edit that file; `git show c13df49:data/improvement_log.md` has the text.
Next run: web.

## 2026-12-11 (run 190) - DAILY WINNERS AND LOSERS / attention rankings (web idea; new, not in the log before). Script: lab_attention.py
Source (summary page fetched, claims unverified; the library copy of the paper was behind a bot check): https://www.cxoadvisory.com/technical-trading/short-the-biggest-daily-movers/ (Kumar, Ruenzi & Ungeheuer: each day the 80 best and 80 worst US stocks; stocks on BOTH lists in the prior month earn about 1.6%/month less than stocks on NEITHER, 1963-2015, gross). Also seen: https://quantpedia.com/tag/reversal/
Rules (primary fixed before the first run): lists = top and bottom 5% (at least 3 each) of the cached single stocks by close-to-close return each day. Group over the 21 sessions ending the day BEFORE the signal: never / winner only / loser only / both. PRIMARY: skip live signals in "both". Also: skip high list-day count (cut from 2021-23), only never, skip winner-only, skip loser-only, skip if on the signal day's loser list, tilt on primary and on the early pick, two same-day rankers; two controls. Monthly sleeves per group. Whole filter set repeated with 2% lists. About 12 variants x 2 list sizes plus 4 sleeves: discount any winner. Same simulator (10% x 12, 4/day). 2026 sealed (dropped, never looked at); data to 2026-12-02. Last 12m = calendar 2025. This is a ~125-stock large-cap proxy, not a replication.
| Variant (2021-25, 5% lists) | n | win % | PF | ret % | DD % | 2025 PF | 21-23 PF | 24-25 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|
| champion (tilted) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 4.81 | 3.95 | 7.63/.20/3.95/12.19/2.02 |
| skip BOTH (PRIMARY) | 104 | 76.9 | 2.81 | 15.8 | 3.3 | 1.19 | 2.65 | 2.91 | 5.53/-/2.03/9.29/1.19 |
| skip high list-day count | 142 | 73.2 | 3.47 | 22.5 | 1.8 | 1.74 | 3.60 | 3.36 | 3.60/.20/4.05/9.28/1.74 |
| only NEVER = EARLY PICK | 31 | 83.9 | 4.35 | 5.3 | 0.9 | 0.92 | 66.85 | 2.07 | -/-/56.87/12.66/.92 |
| skip winner-only | 143 | 76.2 | 3.52 | 30.2 | 3.3 | 1.52 | 5.04 | 2.99 | 6.23/0/5.07/16.54/1.52 |
| skip loser-only | 178 | 77.5 | 4.30 | 44.6 | 3.1 | 1.92 | 5.38 | 3.87 | 15.11/.20/3.61/12.18/1.92 |
| skip today's loser list | 157 | 76.4 | 3.17 | 27.4 | 3.6 | 1.53 | 4.53 | 2.60 | 6.97/.20/3.96/7.09/1.53 |
| TILT on primary | 189 | 76.7 | 4.14 | 40.1 | 1.9 | 2.09 | 4.29 | 4.06 | 6.53/.33/3.56/11.59/2.09 |
| TILT on early pick | 189 | 76.7 | 4.09 | 35.1 | 2.0 | 1.97 | 4.65 | 3.82 | 7.11/.20/3.90/11.72/1.97 |
| rank fewest list days first | 191 | 75.4 | 4.12 | 45.9 | 3.1 | 1.87 | 4.97 | 3.76 | 7.63/.20/4.23/11.66/1.87 |
| rank most list days first | 187 | 74.9 | 3.48 | 40.8 | 4.4 | 1.56 | 4.35 | 3.12 | 7.63/.20/3.41/11.20/1.56 |
| champion + NEVER sleeve (shared slots) | 339 | 64.6 | 1.54 | 33.7 | 11.0 | 1.24 | 1.41 | 1.66 | 2.74/.01/2.01/2.16/1.24 |
| control: ONLY both | 106 | 74.5 | 3.45 | 23.3 | 3.3 | 1.54 | 4.52 | 3.05 | 11.39/0/2.68/16.52/1.54 |
Flat average per signal, never / winner / loser / both: 2021-23 +2.35 / +0.48 / -2.22 / +1.69 %; 2024-25 +1.55 / +1.94 / +1.60 / +1.73 %. "Both" is the largest bucket (164 of 302) and the high-volatility one (vol60 2.6-2.8).
Placebo (random whole days, share of draws beaten on PF): primary 17%, early pick 65%.
2% lists: primary skip PF 3.84, ret 32.8 (placebo 47%); primary tilt PF 4.31, ret 46.9, DD 1.9, 2025 PF 2.22 but 2021 and 2023 worse (6.52, 3.61) and 2021-23 PF 4.28 vs 4.81; early pick (skip loser-only) failed in 2024-25 (3.45 vs 3.95).
Monthly sleeves (PF, return, DD): never 1.04 / 3.7 / 23.4; both 0.97 / -7.1 / 34.3; winner 1.04 / 3.3 / 26.1; loser 1.04 / 4.0 / 21.3. Never minus equal-weight -0.02 %/month (t -0.05), both +0.07 (t 0.18); against the same volatility third +0.07 (t 0.44) and -0.12 (t -0.56). Sleeve picks are random within a group (seed 190). Champion monthly correlation with the never sleeve 0.31.
Reading: the paper's spread does not exist among these large caps (never and both are the same, and the sign flips between halves). On the live setup the "bad" group performs like the rest, so skipping it only throws away more than half the signals.
Verdict: REJECTED. No challenger row; live files untouched. Idea CLOSED (do not retune list share, window or groups). Test: tests/test_lab_attention.py.
Next run: own idea (B).

## 2026-12-11 (run 191) - UNREALIZED P&L OF THE OPEN BOOK: add new dips while open positions are red? (own idea; no web source). Script: lab_openbook.py
Not tested before: runs 21 and 44 used the strategy's CLOSED trades, run 181 the whole universe's pullbacks; none marked the champion's own open positions to market.
Rules (primary fixed before the first run): at the signal-day close, book = mean unrealized return of the champion positions entered earlier and still open after that day. PRIMARY: take no new entry while book <= -2% (empty book = trade). Also: skip at <= 0 / -1 / -4%, skip when every open position is red, two controls (only empty-or-red; only into an empty book), size 0.75x/1.25x on book <= -2% in both directions (clipped with the live tilt). 9 variants. Skip rules are walked day by day on their own book (path dependent); the walk with no rule reproduces lab.portfolio (189 trades, PF 4.22). Same simulator (10% x 12, 4/day). 2026 sealed and not looked at; data to 2026-12-02. Last 12m = calendar 2025.
| Variant (2021-25) | Trades | Win % | PF | Ret % | DD % | 2025 PF | 21-23 PF | 24-25 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|
| champion | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 4.81 | 3.95 | 7.63/.20/3.95/12.19/2.02 |
| skip book <= -2% PRIMARY | 159 | 76.1 | 3.92 | 34.6 | 3.4 | 1.87 | 5.20 | 3.34 | 7.28/.36/4.41/11.29/1.87 |
| skip book <= 0% | 122 | 73.8 | 3.42 | 25.3 | 3.6 | 1.83 | 4.48 | 3.00 | 4.62/.36/4.82/10.15/1.83 |
| skip book <= -1% | 141 | 75.2 | 3.68 | 29.6 | 3.4 | 1.88 | 4.57 | 3.30 | 4.64/.36/4.91/11.20/1.88 |
| skip book <= -4% | 178 | 75.8 | 3.99 | 40.5 | 3.5 | 1.83 | 4.98 | 3.58 | 7.14/.20/4.41/11.06/1.83 |
| skip when all open are red | 127 | 74.8 | 3.66 | 28.2 | 2.7 | 2.01 | 4.97 | 3.16 | 5.69/.36/4.91/10.15/2.01 |
| control: only empty or <= -2% | 142 | 75.4 | 3.52 | 30.5 | 3.1 | 1.58 | 3.81 | 3.40 | 6.38/.20/3.17/15.61/1.58 |
| control: only into empty book | 109 | 73.4 | 3.17 | 21.0 | 4.0 | 1.14 | 5.45 | 2.34 | 7.87/.36/4.51/9.25/1.14 |
| tilt smaller into red book | 189 | 76.7 | 4.25 | 45.6 | 2.6 | 2.02 | 4.92 | 3.92 | 7.53/.17/4.09/11.78/2.02 |
| tilt bigger into red book | 189 | 76.7 | 4.05 | 42.3 | 2.4 | 1.99 | 4.39 | 3.89 | 7.22/.22/3.55/12.87/1.99 |
Flat average per taken trade by book state at entry (empty / <=-4 / -4..-2 / -2..0 / >0): 2021-23 +1.23 / +1.29 / +0.38 / +1.80 / +0.22 %; 2024-25 +1.23 / +3.37 / +3.07 / +2.06 / +4.92 %. Small buckets (4-59 trades), no monotone pattern.
Placebo (random whole days removed, same size): the primary beats only 29% of draws on PF and 24% on return.
Reading: entries made while the book is losing are as good as the others, and in 2024-25 better. A "stop adding while losing" rule costs return and raises the drawdown of the realised curve; its only gain is 2022 (0.20 -> 0.36, a handful of trades). The size tilts move PF by 0.03-0.17, which is noise.
Verdict: REJECTED. No challenger row; live files untouched. Idea CLOSED (do not retune book thresholds). Test: tests/test_lab_openbook.py.
Next run: web.

## 2026-12-11 (run 192) - PROSPECT THEORY VALUE of a stock's past returns (web idea; new, not in the log before). Script: lab_prospect.py
Source (digest fetched, claims unverified): https://rpc.cfainstitute.org/en/research/cfa-digest/2017/05/prospect-theory-and-stock-returns-an-empirical-test-digest-summary (Barberis, Mukherjee & Wang, RFS 2016: stocks whose 5-year monthly return history looks attractive to a prospect-theory investor later earn less). Also seen, not opened: https://www.nber.org/papers/w27155.pdf . The digest gives no formula: value function and probability weights are Tversky-Kahneman 1992 from memory (0.88, 2.25, 0.61, 0.69).
Rules (primary fixed before the first run): value of 104 weekly (5-session) returns minus SPY, ranked across the ~125 cached stocks, known the day BEFORE the signal. PRIMARY: skip live signals in the top third. Also: skip low or middle third, 1.25x/0.75x tilts, two same-day rankers, one control; monthly low- and high-value sleeves. Neighbour windows 52w, 250d, 24m. About 9 variants x 4 windows plus 2 sleeves: discount any winner. Same simulator (10% x 12, 4/day). 2026 sealed and not looked at; data to 2026-12-02. Last 12m = calendar 2025.
LIMIT: the paper needs 60 months, the cache has about 6 years of history, so this is a short-window, large-cap proxy. The 104w values start 2023-02 (52w and 250d: 2021-08); signals without a value are kept unchanged, so 2021-22 mostly equal the champion.
| Variant (2021-25, 104w) | Trades | Win % | PF | Ret % | DD % | 2025 PF | 21-23 PF | 24-25 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|
| champion (tilted) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 4.81 | 3.95 | 7.63/.20/3.95/12.19/2.02 |
| skip HIGH third PRIMARY | 138 | 76.1 | 4.18 | 29.0 | 2.0 | 3.01 | 4.43 | 3.97 | 7.63/.20/3.33/6.31/3.01 |
| skip low third = EARLY PICK | 138 | 75.4 | 3.30 | 29.4 | 4.9 | 1.45 | 4.58 | 2.87 | 7.63/.20/2.95/10.48/1.45 |
| skip middle third | 162 | 77.8 | 3.52 | 33.7 | 3.5 | 1.08 | 3.47 | 3.56 | 7.63/.20/2.33/35.6/1.08 |
| control: ONLY high third | 68 | 75.0 | 2.31 | 10.5 | 3.5 | 0.82 | 0.84 | 2.92 | -/-/.84/41.13/.82 |
| TILT on primary | 189 | 76.7 | 4.28 | 44.9 | 2.1 | 2.23 | 4.72 | 4.06 | 7.63/.20/3.86/11.08/2.23 |
| TILT on early pick | 189 | 76.7 | 3.95 | 44.7 | 3.0 | 2.00 | 4.38 | 3.76 | 7.63/.20/3.34/11.36/2.00 |
| rank lowest value first | 190 | 76.8 | 4.27 | 47.1 | 2.4 | 2.05 | 4.65 | 4.09 | 7.63/.20/3.81/13.01/2.05 |
| rank highest value first | 188 | 75.0 | 3.50 | 40.1 | 4.5 | 1.57 | 4.41 | 3.14 | 7.63/.20/3.38/11.45/1.57 |
| champion + low-value sleeve | 301 | 67.4 | 2.00 | 58.7 | 6.9 | 1.83 | 1.56 | 2.32 | 7.63/.03/1.41/3.01/1.83 |
Primary skip / primary tilt on other windows (PF, return): 52w 3.07, 18.0 / 4.14, 40.5; 250d 3.39, 26.4 / 3.90, 43.6; 24m 3.98, 22.7 / 4.27, 41.7. The "only high third" control scores PF 6.52 with the 250d window and 2.31 with 104w: the sign depends on the window.
Placebo (random whole days, share beaten on PF): primary 104w 66%, 52w 23%, 250d 24%, 24m 59%.
Monthly sleeves (PF, return, DD): low value 1.14 / 14.8 / 14.6, high value 1.02 / 0.8 / 11.7. Against the same volatility third: low +0.09 %/month (t 0.50), high +0.06 (t 0.28). Low-value sleeve monthly correlation with the champion 0.06, but sharing slots halves the PF and nearly triples the drawdown.
Reading: no usable signal here. The monthly spread has the paper's sign before the volatility control and disappears with it. As a filter on the live setup it only removes trades; PF gains in the tilt rows are 0.06 or less.
Verdict: REJECTED. No challenger row; live files untouched. Idea CLOSED on this history (a real test needs 5+ years before the first signal). Test: tests/test_lab_prospect.py.
DATA NOTE: 7 of 145 cached symbols (SPY, CMCSA, CSCO, DIS, MDLZ, PSX, SO) hold one stray old bar before the real history (SPY: 2018-11-01, then nothing until 2020-07-27). Any lookback that reaches index 0 silently spans the gap. Champion windows are at most about 200 sessions from signals at index 205+, so they are not affected; long-lookback research should start at 2020-07 (lab_prospect.py does).
Next run: own idea (B).

## 2026-12-11 (run 193) - WASHOUT LEADERS: on market selloff days, buy the stocks that held up BEST (own idea; no web source). Script: lab_leaders.py
Not tested before: breadth washout was only used to time the champion's dip buys; momentum sleeves were calendar-based (runs 25, 71, 164). This is a different family: momentum entries triggered by a market washout.
Rules (primary fixed before the first run): signal day = >=10% of the universe at RSI2<10 and SPY above its 200d (the live breadth rule and gate). Among stocks with close > SMA50 > SMA200, take the 4 with the highest 5-day return minus SPY's; buy at the close, hold 20 sessions, stop 4 ATR, no other exit. Also: rankers 10-day relative return and closeness to the 252d high; holds 10 and 40 (9 variants). Controls: weakest instead of strongest, the same rule on non-washout bull days, 200 draws of random uptrend picks on the same days. Same simulator (10% x 12, 4/day). 2026 sealed and not looked at (primary failed); data to 2026-12-02; 352 washout days. Last 12m = calendar 2025. "Excess" = trade return minus SPY over the same holding window. MTM DD = daily marked-to-market drawdown (the usual DD column only marks at exits and flatters long holds).
| Variant (2021-25) | Trades | Win % | PF | Ret % | DD % | MTM DD % | 2025 PF | 21-23 PF | 24-25 PF | Excess %/trade | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| champion | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.2 | 2.02 | 4.81 | 3.95 | - | 7.63/.20/3.95/12.19/2.02 |
| 5d rel, hold 20 PRIMARY | 412 | 50.2 | 1.17 | 27.2 | 26.9 | 30.6 | 1.25 | 0.88 | 1.47 | -0.05 | 1.37/.42/.93/1.73/1.25 |
| 5d rel, hold 10 | 557 | 50.3 | 1.15 | 22.9 | 23.2 | 24.3 | 1.15 | 1.06 | 1.23 | +0.11 | 1.39/.47/1.15/1.32/1.15 |
| 5d rel, hold 40 | 285 | 47.7 | 1.19 | 28.5 | 32.1 | 39.7 | 1.22 | 0.94 | 1.71 | -0.04 | 1.21/.42/1.16/1.67/1.22 |
| 10d rel, hold 10 | 454 | 53.3 | 1.11 | 12.9 | 17.2 | 18.9 | 1.18 | 1.04 | 1.13 | +0.02 | 1.26/.55/1.08/1.12/1.18 |
| 10d rel, hold 20 | 360 | 52.8 | 1.08 | 9.8 | 24.5 | 28.2 | 1.14 | 0.91 | 1.21 | -0.15 | 1.36/.54/.87/1.31/1.14 |
| 10d rel, hold 40 | 265 | 46.8 | 1.20 | 30.4 | 30.1 | 40.1 | 1.08 | 0.90 | 1.45 | +0.09 | 1.09/.44/1.07/2.16/1.08 |
| near 252d high, hold 10 | 588 | 53.1 | 1.11 | 11.6 | 13.2 | 13.5 | 1.35 | 0.94 | 1.26 | -0.10 | 1.45/.59/.85/1.18/1.35 |
| near 252d high, hold 20 | 424 | 53.8 | 1.32 | 40.0 | 12.3 | 14.1 | 1.87 | 1.07 | 1.59 | +0.17 | 1.59/.53/1.00/1.30/1.87 |
| near 252d high, hold 40 | 294 | 47.3 | 1.13 | 13.5 | 17.1 | 20.1 | 1.16 | 1.09 | 1.28 | -0.67 | .58/.81/1.49/1.16/1.16 |
| control: WEAKEST 5d rel, hold 20 | 424 | 46.7 | 1.03 | 2.7 | 40.2 | 52.1 | 1.81 | 0.51 | 1.72 | -0.40 | .75/.11/.65/1.61/1.81 |
| control: primary on non-washout days | 462 | 48.7 | 1.08 | 11.6 | 39.2 | 46.8 | 1.16 | 0.83 | 1.37 | -0.17 | 1.16/.11/1.04/1.61/1.16 |
| champion + PRIMARY (shared slots, champion first) | 490 | 54.5 | 1.23 | 39.0 | 25.6 | - | 1.18 | 0.92 | 1.56 | - | 1.36/.45/.96/1.96/1.18 |
Placebo (200 draws of random uptrend picks, same days, hold 20): median PF 1.19, return 28.4, excess -0.10; the primary beats 38.5% / 45.5% / 59.0% of draws, i.e. the ranking adds nothing.
Monthly correlation with the champion: 0.19 (primary), -0.09 to 0.33 over the 9 variants.
Reading: buying relative strength in a washout earns what any uptrend stock earns over the same weeks, with no excess over SPY. Strength beats weakness mainly in 2021-23 and the order reverses in 2024-25. "Near the high, hold 20" looks best, but it is 1 of 9, has 2021-23 PF 1.07 (would not have been chosen) and its excess over SPY is only +0.17% a trade. Low correlation does not help when sharing slots: it cuts champion return (45.4 to 39.0) and raises drawdown tenfold.
Verdict: REJECTED. No challenger row; live trading files untouched. Idea CLOSED (do not retune rankers or holds). Test: tests/test_lab_leaders.py.
REPORT BUG FIXED (same run): data/review.md of 2026-12-06 says the reviewer's shell calls returned "fabricated" system-like text and that the sandbox "looked compromised". review.py runs the CLI with all tools disabled (`--tools ""`), and the files it feeds in (scorecard, backtest, last reports) show no injected text on a keyword search, so the most likely cause is that the model invented the tool calls and their output; the workflow itself was not inspected. The prompt now says there are no tools and includes rules.yaml, so the review can name real keys. Test added in tests/test_review.py. Next Sunday's review is the check.
Next run: web.

## 2026-12-11 (run 194) - HIDDEN MARKOV MODEL MARKET REGIMES (web idea; new, not in the log before). Script: lab_hmm.py
Sources (fetched, claims unverified): https://quantpedia.com/does-more-history-help-a-market-regime-hmm-and-the-trouble-with-out-of-sample-evaluation/ (4-state weekly Gaussian HMM; its own finding: cuts drawdown but does not time the market). Also read for duplicates, nothing new tested: https://quantpedia.com/testing-an-ai-assisted-research-workflow-for-multi-asset-pullback-strategy-discovery/ , https://alphaarchitect.com/daily-stock-returns/ , https://econpapers.repec.org/RePEc:nbr:nberwo:35840 .
Rules (primary fixed before the first run): daily features = log 21d SPY volatility, log 21d/63d volatility, SPY drawdown from its trailing (<=252d) high, defensive (XLP XLU XLV) minus cyclical (XLY XLI XLB XLF) 63d return. Diagonal-covariance Gaussian HMM written in numpy, refit each month on all EARLIER days (at least 250), filtered probabilities only. "Stress" = highest-volatility state with probability > 0.5. PRIMARY: 2 states, skip champion signals in stress. Also 3 and 4 states, two 1.25x/0.75x tilts, two gate swaps, one cheap twin (rv21 above its expanding median): 8 variants plus 3 controls, discount any winner. Same simulator (10% x 12, 4/day). 2026 sealed and not looked at (primary failed); data to 2026-12-02. Last 12m = calendar 2025.
DIFFERENCES from the source: daily not weekly, no credit spread (no HYG/LQD in the cache), about 6 years of data instead of decades. First scored day 2021-11-01; signals before it are kept unchanged. Share of days in stress (2 states): 2021 (43 days) 53%, 2022 100%, 2023 36%, 2024 5%, 2025 22%.
| Variant (2021-25) | Trades | Win % | PF | Ret % | DD % | 2025 PF | 21-23 PF | 24-25 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|
| champion (tilted) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 4.81 | 3.95 | 7.63/.20/3.95/12.19/2.02 |
| skip stress, 2 states PRIMARY | 168 | 77.4 | 4.34 | 40.3 | 2.4 | 2.36 | 4.05 | 4.46 | 4.79/-/3.62/12.19/2.36 |
| control: ONLY stress, 2 states | 21 | 71.4 | 3.39 | 3.6 | 0.9 | 0.00 | - | - | -/.20/6.28/-/0 |
| skip stress, 3 states | 179 | 76.5 | 3.99 | 40.4 | 2.8 | 1.97 | 4.23 | 3.89 | 4.79/-/3.95/12.12/1.97 |
| skip stress, 4 states | 183 | 77.0 | 4.20 | 43.8 | 2.8 | 1.97 | 4.91 | 3.91 | 6.78/-/3.95/12.19/1.97 |
| tilt bigger when calm | 189 | 76.7 | 4.04 | 48.6 | 3.0 | 2.05 | 4.22 | 3.97 | 7.02/.20/3.34/12.28/2.05 |
| tilt bigger in stress | 189 | 76.7 | 4.11 | 36.0 | 2.1 | 1.93 | 4.64 | 3.82 | 7.70/.20/3.70/11.87/1.93 |
| twin: skip high rv21 (no HMM) | 165 | 78.2 | 4.37 | 37.3 | 2.4 | 2.11 | 4.17 | 4.49 | 4.79/-/3.85/14.29/2.11 |
| gate: HMM calm instead of SPY>200d | 168 | 77.4 | 4.34 | 40.3 | 2.4 | 2.36 | 4.05 | 4.46 | same as PRIMARY |
| gate: SPY>200d OR HMM calm | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 4.81 | 3.95 | same as champion |
Placebo (random whole days removed, same size): the primary beats 75% of draws on PF and 44% on return; the null median PF is 4.08.
Overlap with the live gate: of 64 scored signals that SPY>200d blocks, the 2-state HMM calls 0 calm, so it cannot add trades; it only removes some the gate already allows.
SPY long only when calm vs a constant-exposure twin (Sharpe): 2021-11 to 2025: 0.82 vs 0.63 (drawdown 11.0 vs 15.3). But 2023-25 alone: 1.02 vs 1.38 (return 35.8 vs 59.4). The whole edge is sitting out 2022, which matches the source's "de-risks, does not time".
Reading: the primary removes 21 trades that were still profitable (PF 3.39), so return falls and 2023 is worse. Its small PF gain is no bigger than a plain volatility cut gives, and is within random thinning. The champion's existing filters already cover what the regime model sees.
Verdict: REJECTED. No challenger row; live files untouched. Idea CLOSED on this history (do not retune states or features; a fair test needs several bear markets). Test: tests/test_lab_hmm.py.
Next run: own idea (B).

## 2026-12-11 (run 195) - CONFIRMATION ENTRY: wait for the bounce to start before buying (own idea; no web source). Script: lab_confirm.py
Not tested before: run 22 tried next-open and limit-below entries, run 110 late fills, scale-in added only on a LOWER close. Nothing waited for strength.
Rules (primary fixed before the first run): same live signal; buy at the close of the first later session with an up close, within 3 sessions, else no trade. Live exits (close > prior high, 7 sessions, 4 ATR stop) counted from the real entry. Size multiplier stays the signal day's. Also: window 1 and 5, close above the signal close, green candle, up close still <= prior high, half now + half on confirmation; controls: next close with no condition, first DOWN close within 3. 7 variants + 2 controls. Same simulator (10% x 12, 4/day). 2026 sealed and not looked at (primary failed); data to 2026-12-02. Last 12m = calendar 2025. "Per signal" = summed trade pnl / all 302 champion signals. A first print let delayed entries from late-2025 signals fall in 2026 (a few 2026 yearly PFs were shown); fixed, tested and rerun; nothing was chosen from it.
| Variant (2021-25) | Trades | Win % | PF | Ret % | DD % | 2025 PF | 21-23 PF | 24-25 PF | Per signal % | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|---|
| champion (buy at signal close) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 4.81 | 3.95 | 1.54 | 7.63/.20/3.95/12.19/2.02 |
| first up close <= 3 PRIMARY | 187 | 74.3 | 2.22 | 21.8 | 7.0 | 0.75 | 3.32 | 1.87 | 0.49 | 9.14/.64/1.97/6.47/.75 |
| up close, next day only | 158 | 75.3 | 2.13 | 17.7 | 7.2 | 0.74 | 3.60 | 1.74 | 0.61 | 7.24/0/2.37/5.41/.74 |
| first up close <= 5 | 191 | 74.3 | 2.15 | 21.0 | 7.1 | 0.65 | 3.21 | 1.79 | 0.45 | 9.48/.64/1.91/6.55/.65 |
| first close above signal close <= 3 | 178 | 75.8 | 2.30 | 21.1 | 7.0 | 0.81 | 4.06 | 1.86 | 0.61 | 7.97/0/2.65/5.86/.81 |
| first green candle <= 3 | 190 | 74.2 | 1.88 | 15.6 | 6.9 | 0.65 | 2.83 | 1.60 | 0.50 | 4.99/.64/1.77/4.07/.65 |
| up close still <= prior high | 140 | 73.6 | 2.06 | 16.3 | 7.5 | 0.57 | 3.43 | 1.69 | 0.46 | 6.21/16.41/2.14/7.02/.57 |
| half now + half on confirmation | 185 | 74.1 | 2.99 | 29.2 | 4.7 | 1.26 | 4.57 | 2.50 | 1.01 | 8.53/.16/3.19/6.35/1.26 |
| control: next close, no condition | 208 | 76.9 | 3.00 | 29.6 | 5.0 | 1.04 | 5.30 | 2.27 | 1.06 | 9.89/37.72/3.36/5.88/1.04 |
| control: first DOWN close <= 3 | 170 | 77.1 | 2.86 | 25.3 | 2.4 | 1.48 | 2.52 | 2.86 | 0.82 | 4.90/-/1.54/6.50/1.48 |
Untilted: champion PF 3.46 / ret 38.9, primary 1.94 / 17.9. Placebo (500 draws, random signals entered a random 1-3 sessions late, same count): primary beats 73% on PF, 57% on return, so the up-close condition is not distinguishable from just being late.
Diagnostic (uses the future, not tradable): champion trades whose next session closed up averaged +2.63% (win 88%), the others -0.04% (win 62%). The first session after the signal carries much of the profit, and waiting to see it means paying that move away.
Reading: every confirmation rule is worse than the champion on PF, return, drawdown, 2025, both halves and 2023-25 each year. Only 2021 and 2022 (few trades) look better. Halving does not rescue it. The control agrees with run 110: one session late already costs about a third of the return.
Verdict: REJECTED. No challenger row; live files untouched. Idea CLOSED (do not retry other bounce triggers). Note for the daily round, nothing to change: keep buying at the signal-day close; do not add a confirmation step. Test: tests/test_lab_confirm.py.
Next run: web.

## 2026-12-11 (run 196) - web check, no new backtest (duplicate found)
Searched for new short-term reversal anomalies. Results were plain cross-sectional loser/winner reversal (https://delphicalpha.substack.com/p/us-equity-cross-sectional-mean-reversion: no filters, intraday-weighted, results paywalled), plus pages already read in earlier runs (https://alphaarchitect.com/daily-stock-returns/ , https://www.nber.org/papers/w35840 , https://quantpedia.com/strategies/short-term-reversal-in-stocks). All covered by runs 34, 39, 50, 190 and the champion's own rules. Nothing new to test; live files untouched.
Next run: own idea (B).

## 2026-12-11 (run 197) - web check, no new backtest (duplicates / paywalled)
Searched for new daily-bar pullback and reversal rules. Pages read: https://quantifiedstrategies.substack.com/p/new-low-trading-strategy (QQQ new-low rule; rules paywalled, claimed PF 2, unverified), https://algomatictrading.substack.com/p/strategy-9-the-5-day-mean-reversion (Nasdaq futures "5-day washout" = cascade of lower lows; rules paywalled; same family as lab_lowcascade.py), plus search hits on RSI-drop, stochastic pullback, 3-down-day pullback and "where to buy the deeper dip" (limit entries below the close; covered by run 22 and run 195's entry-timing tests). End-of-day reversal (Erasmus Quantpedia Award 2025) needs intraday bars, not testable on daily cache. Nothing new and testable; live files untouched. The idea space on daily bars looks saturated after 196 runs; the remaining value is in the 2026 forward results of the live champion.
Next run: own idea (B), prefer something structurally new (e.g. portfolio-level risk budgeting) over another conditioner.

## 2026-12-12 (run 198) - own-idea check, no new backtest (portfolio-level risk budgeting already covered)
Run 197 asked for something structurally new at portfolio level. Checked the log and scripts: equity-curve throttling (run 21, lab_eqcurve.py), exposure caps (run 60, lab_capsim.py, lab_portcap.py), inverse-vol sizing (run 54), vol/size tilts (lab_volsize.py, lab_dsz*.py), SPY drawdown filters (runs 62-63), sector caps (lab_seccap.py), cash parking (run 47), leverage (lab_leverage.py), Monte Carlo risk audit (run 51), open-book P&L (run 191). Nothing structurally new remains that daily bars of the cached universe can test, and a variant of any of these would only add multiple-comparison noise. No script written; live files untouched. Champion numbers unchanged (see data/challengers.md). The useful evidence now is the live 2026 forward record, not more backtests.
Next run: web (look for a genuinely new data source/idea, e.g. earnings-date based rules if dates become available).

## 2026-12-12 (run 199) - web check, no new backtest (duplicates only)
Two searches (new daily-bar reversal / calendar anomalies; Quantpedia 2026 pullback strategies). Every hit was already seen in runs 196-198 or earlier: https://alphaarchitect.com/daily-stock-returns/ , https://www.nber.org/papers/w35840 , https://delphicalpha.substack.com/p/us-equity-cross-sectional-mean-reversion , https://quantifiedstrategies.substack.com/p/new-low-trading-strategy , https://quantpedia.com/testing-an-ai-assisted-research-workflow-for-multi-asset-pullback-strategy-discovery/ . Not fetched again; nothing new and testable on daily bars of the cached universe. Writing another variant of a closed family would only add multiple-comparison noise. Champion numbers unchanged (data/challengers.md); live files untouched. No promotion candidate.
Next run: own idea (B) only if structurally new; otherwise log a short check. The live 2026 forward record is the useful evidence now.

## 2026-12-12 (run 200) - META-LABELING: a walk-forward model that predicts which champion dips will win (web idea; new, not in the log before). Script: lab_metalabel.py
Sources: https://www.mql5.com/en/articles/22274 (fetched: meta-labelling on RSI signals, EURUSD hourly; its own test lost money, accuracy 48%) ; https://en.wikipedia.org/wiki/Meta-Labeling (search hit). Idea is Lopez de Prado's; the test design is ours. Claims unverified.
Rules (primary fixed before the first run): training pool = every A/E/F signal in an uptrend with SPY>200d, no breadth/vol/z filter (1195 signals, win 66.9%), live exits. Ridge logistic regression (lambda 10, numpy) on 12 signal-close features (zreg20, vol60, RSI2, IBS, breadth, sector peers 3d and 20d, 3d drop / vol60, volume ratio, distance above SMA200, SPY 5d, gap). Refit each month on trades closed before that month, at least 300. PRIMARY: skip champion signals scored below the pool's lower third. Signals before the first fit (2023-04) are unchanged. Same simulator (10% x 12, 4/day). Data to 2026-12-02; 2026 sealed and not looked at. Last 12m = calendar 2025.
| Variant (2021-25) | Trades | Win % | PF | Ret % | DD % | 2025 PF | 21-23 PF | 24-25 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|
| champion (tilted) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 4.81 | 3.95 | 7.63/.20/3.95/12.19/2.02 |
| skip lower third PRIMARY | 184 | 76.6 | 4.00 | 40.7 | 2.4 | 1.84 | 4.76 | 3.64 | 7.63/.20/3.85/10.99/1.84 |
| skip below median | 162 | 75.9 | 3.82 | 35.9 | 2.4 | 1.50 | 4.74 | 3.38 | 7.63/.20/3.80/10.62/1.50 |
| size 1.25x/0.75x at median | 189 | 76.7 | 3.88 | 45.1 | 3.0 | 1.84 | 4.31 | 3.68 | 7.63/.20/3.32/11.64/1.84 |
| rank same day by score | 193 | 76.7 | 4.39 | 47.6 | 2.4 | 2.05 | 5.09 | 4.07 | 7.63/.20/4.41/12.79/2.05 |
| skip lower third, lambda 1 | 184 | 76.6 | 4.00 | 40.7 | 2.4 | 1.84 | 4.76 | 3.64 | 7.63/.20/3.85/10.99/1.84 |
| skip lower third, lambda 100 | 186 | 76.9 | 4.26 | 44.9 | 2.4 | 2.11 | 4.77 | 4.02 | 7.63/.20/3.87/11.78/2.11 |
| skip lower third, ridge on pnl % | 188 | 76.1 | 4.20 | 45.2 | 2.5 | 2.02 | 4.81 | 3.93 | 7.63/.20/3.95/11.97/2.02 |
| skip lower third, trained on breadth>=10% only | 181 | 76.2 | 3.73 | 36.8 | 2.4 | 1.44 | 4.81 | 3.23 | 7.63/.20/3.95/10.64/1.44 |
Does the model know anything? Out-of-sample AUC on the whole pool 0.558 (2023 0.57, 2024 0.58, 2025 0.49); on the champion's own signals 0.465, i.e. worse than a coin. Primary skipped only 9 signals and they were good (win 77.8%, avg +3.9%); random skipping beats it (it beats 15% of 1000 draws on PF, 6% on return).
The one better row (rank by score), post hoc: only 8 of 149 signal days have more than 4 candidates, so it moves few trades (28 symbol-days differ). It beats 95% of 1000 random same-day orders on PF (4.39 vs median 4.03, max 4.56). But a no-model rule does the same: "lowest RSI2 first" PF 4.37, return 47.8, DD 2.5, years 7.63/.20/4.35/12.94/2.02 (also post hoc, 1 of 5 simple rankings; vol60 first 3.89, deepest z 4.19, drop/vol 4.02, furthest above SMA200 3.64). Gain is about +0.15 PF and +2 return points after about 20 variants.
Verdict: REJECTED as a filter or size rule. Ranking: WATCH only, not a promotion candidate (margin small, few days, last-12m +0.03, multiple comparisons; the model adds nothing over sorting by RSI2). No challenger row; live files untouched. Idea CLOSED (do not retune features or model type on this history). About 25 variants run in total, counting the lambda, ridge, ranking and position-limit checks (`lab_metalabel.py followup`). Test: tests/test_lab_metalabel.py.
Next run: own idea (B).

## 2026-12-12 (run 201) - OUT-OF-PERIOD test of the champion's filters on 1991-2019, years no run had touched (own idea). Script: lab_oos.py
Why: 200 runs chose and re-checked rules on the same 2021-2026 bars. This is a test on data from before all of that, not a new variant.
Data source (PyPI, not committed): skfolio 1.16.0 wheel, `sp500_dataset.csv.gz` (20 large caps: AAPL AMD BAC BBY CVX GE HD JNJ JPM KO LLY MRK MSFT PEP PFE PG RRC UNH WMT XOM; adjusted CLOSES only, 1990-2022) and `sp500_index.csv.gz`. How to fetch is in the script docstring.
Proxy rules (fixed before the first run): ATR = 1.823 x Wilder mean |close change| (K calibrated on the cache); triggers E (RSI2<10 and close < SMA20 - 1.5 ATR) and F (RSI2<5, 3d > -12%) on close > SMA50 > SMA200 (IBS-based A left out); exit when close > the prior TWO closes (stand-in for "above the prior day's high"), stop 4 ATR checked at the close, max 7 days; 0.05% slippage a side; 10% x 12, 4/day, sector cap 2. 10 filter variants, 3 exit proxies.
Fidelity on the cache 2021-25 (proxy vs real OHLC champion): 298 of 302 signals shared, same exit day 69%, trade P&L correlation 0.89; PF 3.68 vs 3.46, win 78.4 vs 76.7. half_atr and sma5 proxies are a bit lower (2.85, 2.98).

| Filters (20 stocks, per-trade, taken by the portfolio) | 1991-2019 n | win % | PF | avg % | 91-99 PF | 00-09 PF | 10-19 PF | control: proxy, 126 names, 2021-25 PF |
|---|---|---|---|---|---|---|---|---|
| base: uptrend + SPY>200d | 922 | 70.4 | 1.91 | 0.59 | 2.54 | 1.41 | 1.70 | 1.34 |
| base + breadth>=10% | 852 | 70.2 | 1.94 | 0.60 | 2.56 | 1.61 | 1.58 | 1.53 |
| base + vol60>=1.75% | 269 | 72.5 | 2.32 | 1.18 | 2.70 | 1.79 | 2.17 | 2.10 |
| base + zreg20<-1.5 | 767 | 70.3 | 1.90 | 0.59 | 2.55 | 1.47 | 1.65 | 1.79 |
| FULL champion filters | 205 | 72.2 | 2.23 | 1.12 | 2.71 | 2.10 | 1.31 | 3.68 |
| full - breadth | 222 | 72.1 | 2.22 | 1.12 | 2.57 | 2.03 | 1.64 | 3.20 |
| full - vol60 | 712 | 69.9 | 1.91 | 0.59 | 2.54 | 1.63 | 1.55 | 2.08 |
| full - zreg | 249 | 73.5 | 2.41 | 1.22 | 2.87 | 2.00 | 1.85 | 2.33 |
| full - SPY gate | 244 | 72.1 | 2.17 | 1.09 | 2.27 | 2.51 | 1.37 | 2.51 |
| base - SPY gate | 1053 | 70.8 | 1.81 | 0.56 | 2.14 | 1.68 | 1.57 | 1.28 |

Portfolio, whole run 1991-2022 (20 names, so mostly idle): base +60.3% / max DD 7.4%; full +20.7% / 6.2%. Full beats base on average trade in 14 of 26 years with trades (1991-2019). Month-block bootstrap of the full average trade, 1991-2019: 5% 0.69, median 1.12, 95% 1.52 (all above zero).
Full champion filters by year (PF, n): 1991 3.92/13, 92 1.70/13, 93 1.62/10, 94 0.53/4, 95 0.96/7, 96 1.19/13, 97 11.35/16, 98 5.55/20, 99 6.00/23, 2000 4.76/13, 03 1.90/9, 04 0.42/6, 05 no loss/5, 06 0.31/4, 07 no loss/2, 09 1.83/17, 10 1.34/2, 11 0.88/3, 12 no loss/6, 13 6.04/3, 14 1.36/2, 15 4.77/5, 16 0.63/3, 17 0.25/2, 18 0.00/2, 19 4.28/2, 2020 0.28/10, 2021 0.63/10, 2022 0.00/1. (2001, 02, 08: no full-filter trades.)
Day placebo 1991-2019 (share of random signal-day subsets the filter beats on avg trade): vol60 100%, zreg 86%, breadth 82%, full 100%.
Exit-proxy robustness 1991-2019: full PF 2.23 / 2.56 / 2.38 (max2 / half_atr / sma5); base+vol60 2.32 / 2.60 / 2.52; base 1.91 / 1.84 / 1.87; full - zreg 2.41 / 2.65 / 2.46.
Reading:
1. The dip-buying edge itself is real out of period: base PF about 1.85-1.9 in each of three proxies, positive in all three decades.
2. vol60>=1.75% HOLDS: higher PF in every decade (max2) and every proxy, and about double the average trade over 1991-2019. It is the best-supported filter.
3. zreg<-1.5 is NOT CONFIRMED: adds nothing here and removing it is slightly better. But on these same 20 names in 2021-25 it also adds little (base 0.95 -> 1.05 PF; full 2.22 -> 2.27), so this universe cannot separate "period" from "these stocks". Not evidence enough to remove it.
4. breadth: no effect here, but a weak test (20-name breadth agrees with the live-universe flag only 79% of signal days).
5. SPY>200d: small help.
6. Plan on a lower PF than the headline 4.2. Full filters on unseen years: about 2.2-2.6 and about 1.1-1.3% a trade, on survivors (flattering). Recent years are weak on these 20 names (2020-22 PF below 1, only 21 trades).
Limits: 20 survivor mega caps; closes only; three-decimal prices make the early 1990s coarse; no news veto, earnings rules or size tilt.
Verdict: audit, not a new strategy. No challenger row; no promotion candidate; live files untouched. Test: tests/test_lab_oos.py.
NOTE FOR THE DAILY ROUND: no rule change suggested. Keep vol60. When judging live results, compare with PF around 2, not 4.
Next run: web. A broader pre-2018 daily dataset from a package registry would settle points 3 and 4.

## 2026-12-12 (run 202) - the live filters on a WIDE unseen universe: 452 S&P 500 stocks, 2003-2007 (follow-up to run 201). Script: lab_oos_wide.py
Why: run 201 could not judge zreg or breadth on 20 names. This is an audit, not a new strategy. Web use this run was only to find data; no web strategy idea was tested, so the next run owes one.
Data: `stockdata` from the R package huge (452 S&P 500 members as of late 2007, daily closes, GICS sectors), downloaded from conda-forge (CRAN is blocked here); dates and index from skfolio's sp500_index. Not committed; fetch steps in the script docstring.
Sources: https://conda.anaconda.org/conda-forge/linux-64/r-huge-2.0.1-r45h3697838_0.conda (data); https://search.r-project.org/CRAN/refmans/qrmdata/html/stock_indices_constituents.html (a longer 1962-2015 set, not reachable).
Rules: run 201's close-only proxy and 10 variants unchanged (E and F triggers, exit proxies max2 / half_atr / sma5, stop 4 ATR on close, 7 days, 10% x 12, 4/day, sector cap 2), plus the live weakest-peer rank. The closes are NOT split-adjusted: bands fixed before the first backtest removed 203 splits in 164 stocks; robustness run drops all 164. Equal-weight return vs index correlation 0.97, so dates line up. 11 variants x 3 proxies + 1 robustness pass. Signals from 2003-10-24.

| Filters (portfolio, exit proxy max2) | trades | win % | PF | avg % | return % | max DD % | PF 2003/04/05/06/07 | PF half_atr / sma5 |
|---|---|---|---|---|---|---|---|---|
| base: uptrend + SPY>200d | 1508 | 67.2 | 1.44 | 0.34 | 64.7 | 8.2 | 1.40/1.07/1.58/2.07/1.22 | 1.45 / 1.40 |
| base + breadth>=10% | 1008 | 67.1 | 1.48 | 0.37 | 44.6 | 6.9 | 2.02/1.19/1.56/1.98/1.17 | 1.38 / 1.31 |
| base + vol60>=1.75% | 637 | 68.6 | 1.62 | 0.62 | 47.9 | 7.8 | 2.16/0.79/2.86/2.35/1.17 | 1.82 / 1.73 |
| base + zreg20<-1.5 | 1287 | 68.0 | 1.44 | 0.34 | 53.1 | 7.7 | 1.59/1.11/1.73/2.17/1.02 | 1.48 / 1.36 |
| FULL champion filters | 406 | 67.0 | 1.57 | 0.59 | 26.5 | 5.0 | 2.66/1.07/2.96/1.78/0.92 | 1.57 / 1.66 |
| full - breadth | 509 | 68.2 | 1.59 | 0.61 | 36.1 | 5.0 | 1.66/0.97/2.87/2.36/1.01 | 1.62 / 1.63 |
| full - vol60 | 899 | 67.4 | 1.50 | 0.39 | 40.8 | 7.2 | 2.70/1.30/1.61/1.97/1.07 | 1.39 / 1.34 |
| full - zreg | 499 | 68.3 | 1.68 | 0.67 | 38.9 | 5.9 | 3.22/0.92/3.14/2.01/1.06 | 1.64 / 1.71 |
| full - SPY gate | 478 | 69.9 | 1.86 | 0.81 | 46.7 | 4.8 | 2.66/1.59/3.34/1.93/1.19 | 1.86 / 2.00 |
| base - SPY gate | 1701 | 68.1 | 1.58 | 0.43 | 105.4 | 7.2 | 1.40/1.36/1.62/2.05/1.46 | 1.55 / 1.54 |
| FULL + weakest-peer rank | 400 | 68.2 | 1.52 | 0.56 | 24.5 | 5.8 | 2.67/1.06/3.00/1.58/0.85 | 1.54 / 1.56 |

Raw signals (no portfolio limits). Placebo = share of random day subsets of "full minus the filter" that the full set beats on average trade:

| Filter | PF of the signals it REJECTS (max2 / half_atr / sma5) | PF of the FULL set | placebo % | no-split-stocks only: rejected PF, placebo |
|---|---|---|---|---|
| vol60 | 1.46 / 1.48 / 1.49 | 1.56 / 1.66 / 1.64 | 89 / 96 / 94 | 1.32, 44 |
| zreg | 2.14 / 2.32 / 2.14 | same | 33 / 25 / 40 | 2.28, 16 |
| breadth | 1.75 / 2.00 / 1.98 | same | 48 / 39 / 40 | 2.56, 10 |
| SPY>200d | 4.35 / 3.65 / 4.50 (132 signals) | same | 1 / 3 / 1 | 5.50, 1 |

Reading:
1. zreg20<-1.5 NOT CONFIRMED, second time: on 452 names the signals it rejects did BETTER than those it keeps, in all three proxies and in the no-split subset. It is a big gain only in the 2021-25 window where it was chosen (run 201 control, 126 names, same proxy: PF 3.68 with vs 2.08 without). That pattern is what overfitting looks like, though a regime difference cannot be ruled out.
2. breadth>=10%: no value in 2003-07 either.
3. vol60>=1.75%: still helps on the full 452 (higher average trade, about 0.6% vs 0.3%), but the edge vanishes in the no-split subset (which drops many of the period's strong stocks). Weaker support than run 201 gave; still the best-supported of the three.
4. SPY>200d hurt in this window. 2003-07 had no bear market, so it says nothing about the protection the gate is for. Not evidence against it.
5. Full filters unseen: PF about 1.6 (1.1-1.2 on the no-split subset), 2007 below 1. The plain dip edge (base) is positive but thin, PF 1.4-1.45.
6. Peer rank: no help here (slightly worse).
Limits: survivors (late-2007 members, so levels are flattered); closes only; splits inferred, not sourced; no volume, news veto, earnings rules or size tilt; 4 calm-market years.
Verdict: audit. No challenger row, no promotion candidate, live files untouched. Test: tests/test_lab_oos_wide.py.
NOTE FOR THE DAILY ROUND: zreg has now failed two out-of-period tests (1991-2019 20 names; 2003-07 452 names). Not enough to remove it outright on proxy data, but worth tracking forward: log the signals zreg rejects (all other filters passed) as shadow trades and compare after 30+ closes. Expect live PF nearer 1.5-2 than 4.
Next run: web strategy idea (A).

## 2026-12-12 (run 203) - a stock's OWN long-history reversal tendency as a selector of dips (web idea; runs 45/52/158 only tried 1-year versions). Script: lab_ownslope.py
Source (abstract only, claim unverified): https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7374320 (Bandyopadhyay: a stock's ten-year reversal slope predicts its next reversal). Also read, nothing new to test: https://quantpedia.com/quantpedia-in-november-2026/ ; https://backtest.substack.com/p/buying-weakness-on-the-nasdaq-100 (vol rank + RSI3 + limit entry; covered by runs 22 and 34).
Rules (fixed before the first run): per stock and month, only the prior 10 years (min 5), 5-session blocks, returns relative to the index. w = slope of next 5 sessions on past 5 (PRIMARY); m = same with 21 sessions (the paper's horizon); dip = mean 5-session return after the stock's own RSI2<10 closes. "Good" half = more reversal than the median stock that month. Data: run 201's 20 large caps (closes, 1990-2022), signals 1995-2019; price cache 2023-25 (126 names, min 2 years) for information. 2026 sealed. Controls added AFTER the first run to explain dip: drift (same return after all days), dipx (dip - drift), vol.

| Long history 1995-2019, base signals (uptrend + SPY>200d, per trade) | good half n / win % / PF / avg % | other half n / win % / PF / avg % | beats % of stock relabellings |
|---|---|---|---|
| w PRIMARY | 613 / 72.9 / 2.12 / 0.51 | 586 / 68.4 / 1.77 / 0.59 | 34 |
| m | 590 / 72.4 / 2.14 / 0.59 | 609 / 69.1 / 1.74 / 0.52 | 65 |
| dip | 592 / 74.2 / 2.48 / 0.75 | 607 / 67.4 / 1.51 / 0.36 | 99 |
| dipx (control) | 589 / 72.8 / 2.23 / 0.66 | 610 / 68.7 / 1.66 / 0.45 | 89 |
| drift (control) | 649 / 68.7 / 1.62 / 0.46 | 550 / 73.1 / 2.43 / 0.66 | 15 |
| vol (control) | 578 / 67.6 / 1.81 / 0.65 | 621 / 73.6 / 2.06 / 0.46 | 85 |

FULL champion filters, long history: dip good 125 / 78.4 / 4.05 / 1.62 vs 111 / 67.6 / 1.44 / 0.54 (beats 96%), but dropping AMD and AAPL turns the spread negative (-0.16). w and m: no edge (54%, 68%).
dip by decade, base (good PF | other PF): 1995-99 3.36 | 4.01; 2000-09 2.03 | 0.95; 2010-19 2.25 | 1.13.
Portfolio 10% x 12, base signals: all 792 trades PF 1.95, ret 58.7%, DD 3.0; dip-good half 419, PF 2.50, ret 39.1%, DD 1.9.

| Cache 2023-25 | good half n / PF / avg % | other half n / PF / avg % | beats % |
|---|---|---|---|
| base filters (close proxy), dip | 540 / 2.03 / 0.72 | 409 / 1.28 / 0.21 | 98 |
| base filters, drift (control) | 582 / 2.22 / 0.79 | 367 / 1.06 / 0.05 | 100 |
| real champion signals, dip | 177 / 2.56 / 1.47 | 76 / 4.20 / 1.51 | 46 |
| real champion signals, w | 124 / 3.18 / 1.64 | 129 / 2.56 / 1.33 | 67 |

Real champion signals, dip good | other PF by year: 2023 1.44 | 2.26; 2024 14.35 | 11.98; 2025 1.28 | 2.71. Portfolio on the same signals: champion 154 trades, PF 3.47, ret 31.7%, DD 2.5; dip-good half 111, PF 3.66, ret 26.3%, DD 2.2.
Reading:
1. The paper's idea as stated (own return slope) does not help dip trades here: w is unstable (year-to-year rank correlation 0.09) and w/m are noise.
2. dip (own past bounce after oversold days) looks real on 20 names 1995-2019, mostly 2000-19, but it is a secondary measure, rests on 20 stocks and partly on a few of them.
3. It adds nothing inside the live filters on 2023-25 (spread about zero, 2025 reversed, lower return). On the unfiltered cache signals the plain drift control does at least as well, so there it is not specific to dips.
4. About 20 comparisons in this run; one strong secondary cell is what luck can produce.
Verdict: REJECTED for the champion. No challenger row, no promotion candidate, live files untouched. Test: tests/test_lab_ownslope.py. Open only if a wide universe with 15+ years of history turns up (then test dip and dipx, nothing else).
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-12 (run 204) - OUT-OF-PERIOD test of the live SIZE TILT (dispersion / SPY IBS / SPY volume) on years before the cache (own idea; runs 201-202 tested only the entry filters). Script: lab_tiltoos.py
No web strategy source (own idea). Data, from package registries, not committed: run 201/202 stock closes; S&P 500 index OHLCV 1999-2018 from the `arch` wheel as the SPY stand-in.
Rules (fixed before the first run): flags and size exactly as mr.tilt_multiplier (dispersion percentile >= 0.5 against earlier days; IBS < 0.3; volume >= 1.1 x prior 20 days; 1.25x / 0.75x per flag, clipped 0.5-1.5). Trades: the close-only proxy of runs 201/202, portfolio-taken. Exit proxy max2 primary, half_atr and sma5 for robustness. Placebo: the same day values dealt to random entry days. 2026 sealed.

| Flag, average trade % when on minus off (max2 / half_atr / sma5) | wide 452, 2003-07, FULL filters (n 406) | wide, base (n 1508) | 20 names 1999-2018, FULL (n 107) | 20 names, base (n 581) | in-sample real champion 2021-25 (n 189, max2) |
|---|---|---|---|---|---|
| dispersion | -1.16 / -1.40 / -1.36 | -0.15 / -0.25 / -0.31 | +1.16 / +0.45 / +0.94 | +0.05 / -0.13 / -0.15 | +0.99 |
| SPY IBS | +0.57 / +0.27 / +0.31 | +0.17 / +0.13 / +0.08 | +0.80 / +0.51 / +0.69 | +0.34 / +0.25 / +0.34 | +0.95 |
| SPY volume | -0.11 / -0.24 / -0.23 | +0.15 / +0.05 / +0.10 | +0.43 / -0.08 / +0.40 | +0.05 / -0.22 / -0.13 | +1.50 |

| Portfolio, same trades (exit max2) | trades | win % | PF | return % | max DD % | PF by year |
|---|---|---|---|---|---|---|
| wide 2003-07 base, flat | 1508 | 67.2 | 1.44 | 64.7 | 8.2 | 03:1.40 04:1.07 05:1.58 06:2.07 07:1.22 |
| wide 2003-07 base, live tilt | 1508 | 67.2 | 1.45 | 52.0 | 9.6 | 03:1.25 04:1.03 05:1.81 06:2.06 07:1.22 |
| wide 2003-07 FULL, flat | 406 | 67.0 | 1.57 | 26.5 | 5.0 | 03:2.66 04:1.07 05:2.96 06:1.78 07:0.92 |
| wide 2003-07 FULL, live tilt | 406 | 67.0 | 1.47 | 20.4 | 7.2 | 03:1.94 04:1.04 05:2.66 06:1.81 07:1.01 |
| long 1999-2018 base, flat | 581 | 68.5 | 1.66 | 28.6 | 2.8 | see below |
| long 1999-2018 base, live tilt | 581 | 68.5 | 1.72 | 26.6 | 2.0 | tilt avg higher in 11 of 17 years |
| long 1999-2018 FULL, flat | 107 | 70.1 | 2.14 | 12.6 | 2.5 | |
| long 1999-2018 FULL, live tilt | 107 | 70.1 | 2.48 | 13.6 | 2.1 | tilt avg higher in 12 of 17 years |
| real champion 2021-25, flat (IN-SAMPLE) | 189 | 76.7 | 3.46 | 38.9 | 2.5 | 21:4.11 22:0.12 23:2.27 24:12.06 25:1.97 |
| real champion 2021-25, live tilt (IN-SAMPLE) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 21:7.63 22:0.20 23:3.95 24:12.19 25:2.02 |

Long 1999-2018 base PF by year, flat / tilt: 99 4.10/3.99, 00 5.15/8.60, 03 1.45/1.12, 04 1.13/1.82, 05 1.35/1.31, 06 0.85/0.67, 07 0.78/0.98, 09 1.67/1.39, 10 3.16/3.53, 11 1.30/1.10, 12 1.84/2.16, 13 1.78/2.19, 14 2.01/1.73, 15 4.77/5.36, 16 2.92/3.14, 17 0.78/0.97, 18 0.59/0.64.
Placebo (max2): the live tilt beats 19% (wide FULL), 71% (wide base), 94% (long FULL), 85% (long base), 99% (in-sample) of shuffles.
Follow-ups (post-hoc, max2): the dispersion reversal stays when only never-split stocks are used (-0.87). With the 20-name dispersion flag on the wide trades it shrinks to -0.19 (FULL) and -0.01 (base). An IBS-only tilt on the wide FULL trades: PF 1.57 -> 1.65, 4 of 5 years; 20 names FULL 2.14 -> 2.27.
Reading:
1. IBS flag HOLDS: positive in all 12 unseen cells. Not significant on its own (placebo 67-93%) and the pools overlap, but the sign never changes. Best-supported of the three.
2. Dispersion flag NOT CONFIRMED: strongly reversed on the wide 2003-07 champion trades, positive on 20 names 1991-2019. It depends on the period and on which stocks build it (20-name flag agrees with the live-universe one on only 71% of days, 2021-22).
3. Volume flag NOT CONFIRMED: about zero, mixed sign. Weakest test of the three: index volume is not SPY ETF volume and there are no shared days to check the stand-in.
4. The combined tilt is much weaker out of period than in-sample: +0.32% a trade in-sample; on unseen data -0.07 to +0.24, and on the widest set it lowered return and raised drawdown. The champion's headline PF 4.17 includes the in-sample tilt; plan on the flat-size figure or lower.
Limits: close-only proxy; survivors; the FULL pools include zreg, itself unconfirmed (runs 201-202); 2003-07 is a calm bull market; follow-ups chosen after seeing the first table.
Verdict: audit, not a new strategy. No challenger row (an IBS-only tilt would be a post-hoc pick), no promotion candidate, live files untouched. Test: tests/test_lab_tiltoos.py.
NOTE FOR THE DAILY ROUND: no rule change on proxy evidence alone. Worth tracking forward: for each live dip trade record the three flags and flat-size P&L, and compare tilt vs flat after 30+ closes (the weekly "live setup without the size tilt" row is in-sample only). Do not add more tilt flags.
Next run: web strategy idea (A).

## 2026-12-12 (run 205) - cross-sectional TAIL RISK (Kelly-Jiang) as a market-state flag for the champion (web idea; new, not in the log before). Script: lab_tailrisk.py
Sources: https://www.nber.org/system/files/working_papers/w19375/w19375.pdf (fetched, first 100k characters: Hill exponent of the lower 5% of pooled daily stock returns; higher tail risk predicts higher market returns at 1 month to 5 years; claim not trusted). Also read, nothing new to test: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7523679 and abstract_id=7636019 (asymmetric residual reversal = run 39; mid-cap 5-day reversal is weaker than what we run); https://conference.nber.org/conf_papers/f103855/f103855.pdf (reversal and VIX, covered).
Rules (fixed before the first run): lambda = mean(ln(r / u)) over the returns of the 126 cached stocks pooled over the last 21 sessions below their 5th percentile u. Flag "high" = lambda in the upper half of its own previous 250 days. Paper direction: dips should do better when high. Uses: split the champion's dips; add it as a 4th 1.25x/0.75x flag under the same 0.5-1.5 clip. Robustness, also fixed first: 63 sessions; 10% threshold; returns minus that day's median. Raw returns are primary, no factor regression. 2026 sealed and not opened.

| Champion dips, flat size (win % / PF / avg %) | 2021-23 high (n) | 2021-23 low (n) | 2024-25 high (n) | 2024-25 low (n) |
|---|---|---|---|---|
| PRIMARY w21 q5 | 78.8 / 3.90 / +1.62 (85) | 58.1 / 0.95 / -0.08 (31) | 84.4 / 3.50 / +1.77 (128) | 70.7 / 3.76 / +1.71 (58) |
| w63 q5 | 65.0 / 1.39 / +0.49 (80) | 91.7 / 94.4 / +2.67 (36) | 85.4 / 3.66 / +1.75 (123) | 69.8 / 3.44 / +1.76 (63) |
| w21 q10 | 81.6 / 4.77 / +1.86 (76) | 57.5 / 0.90 / -0.15 (40) | 84.2 / 3.01 / +1.57 (114) | 73.6 / 4.93 / +2.03 (72) |
| w21 q5, minus day median | 81.5 / 4.53 / +1.80 (54) | 66.1 / 1.51 / +0.62 (62) | 81.1 / 2.66 / +1.40 (106) | 78.8 / 5.78 / +2.21 (80) |

PRIMARY by year, high | low PF: 2021 4.13 | 7.78; 2022 0.15 (3) | inf (1); 2023 4.30 | 0.16; 2024 36.55 | 4.42; 2025 0.98 | 3.24.
Base signals (no zreg, no vol filter), PRIMARY: 2021-23 PF 1.12 vs 0.98; 2024-25 2.28 vs 1.47; 2025 1.03 vs 1.31.

| Portfolio 10% x 12 | trades | win % | PF | return % | max DD % | last 12m PF | PF 21/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| champion (live tilt) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| + tail flag, PRIMARY | 189 | 76.7 | 4.09 | 47.5 | 3.0 | 1.93 | 6.35/.12/4.34/13.46/1.93 |
| + tail flag, w63 | 189 | 76.7 | 3.81 | 44.0 | 3.0 | 1.69 | 6.26/.20/3.65/12.67/1.69 |
| + tail flag, q10 | 189 | 76.7 | 4.14 | 45.8 | 3.0 | 1.78 | 8.94/.20/4.28/12.90/1.78 |
| + tail flag, minus median | 189 | 76.7 | 3.96 | 44.3 | 3.0 | 1.80 | 7.32/.12/3.80/12.05/1.80 |
| only high (flat) | 126 | 82.5 | 4.32 | 27.8 | 2.0 | 1.43 | 3.35/0/6.65/41.1/1.43 |
| only low (flat) | 69 | 65.2 | 2.45 | 9.4 | 2.5 | 2.92 | 7.01/-/0.32/3.96/2.92 |

(Returns/PF here are the 2021-25 sample, so they differ from the challengers.md champion row.)
Market check (all days, forward SPY return, high vs low): 5 sessions +0.18 vs +0.24 (2020-23), +0.39 vs +0.42 (2024-25); 21 sessions +0.77 vs +0.94, +1.66 vs +1.61. No market timing value at these horizons.
Placebo (PRIMARY, high minus low avg trade +0.62%): beats 85.5% of day shuffles. Agreement with the live flags on entry days: dispersion 51%, IBS 59%, volume 45% (so it is different information, just not useful).
Reading:
1. The 2021-23 gap is one year (2023: 13 low-tail trades). 2021 and 2025 point the other way, and 2024-25 average trade is the same in both states.
2. Changing the window flips the 2021-23 result; no variant lifts both PF and the last 12 months. The 4th flag adds 2 points of return with more drawdown and a weaker recent year.
3. About 4 variants x 2 signal sets; the paper's horizon is months to years, which 8 years of cache cannot test.
Verdict: REJECTED. No challenger row, no promotion candidate, live files untouched. Test: tests/test_lab_tailrisk.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-13 (run 206) - OUT-OF-PERIOD test of the live EXIT LIMITS: max hold 7 days and stop 4 ATR (own idea; runs 201/202/204 held both fixed). Script: lab_oosexit.py
No web source (own idea; run 205 was web). Data and close-only proxy of runs 201/202 (20 large caps 1991-2019; 452 S&P 500 names 2003-07), not committed. Variants fixed before the first run: hold 3/5/10/15 (stop 4), stop 2/3/6/none (hold 7); three exit proxies; base and FULL champion entries. Proxy stops are checked on the close. 2026 sealed.

Unseen data = 2 universes x 2 entry sets x 3 exit proxies = 12 cells. Portfolio 10% x 12, 4/day.

| Variant vs live (7 days, 4 ATR) | cells with higher PF | PF range across cells (live in brackets for the same cells) | note |
|---|---|---|---|
| hold 3 | 0/12 | 1.29-1.74 | clearly worse |
| hold 5 | 0/12 | 1.31-1.98 | worse |
| hold 10 | 12/12 | 1.42-3.02 (1.40-2.56) | also higher return 12/12, gain small to moderate |
| hold 15 | 12/12 | 1.41-3.02 (1.40-2.56) | about the same as 10 |
| stop 2 ATR | 0/12 | 1.35-2.16 | worse PF; smaller worst 1% on the wide set |
| stop 3 ATR | 1/12 or fewer | up to 0.2 below live | no gain |
| stop 6 ATR / none | within 0.04 of live | - | no gain; larger worst trade (to -31% vs -21%) |

| Example cell (FULL filters, max2 proxy): trades / win % / PF / return % / max DD % | hold 5 | hold 7 (live) | hold 10 | stop 2 | stop 6 |
|---|---|---|---|---|---|
| 20 names 1991-2019 | 205/69.3/1.73/18.5/3.3 | 205/72.2/2.23/25.6/2.5 | 205/72.2/2.32/26.5/2.5 | 210/72.9/1.89/22.3/2.6 | 205/72.2/2.25/25.7/2.3 |
| 452 names 2003-07 | 409/66.0/1.42/20.9/7.0 | 406/67.0/1.57/26.5/5.0 | 404/66.8/1.59/27.2/5.0 | 415/67.2/1.43/22.9/5.1 | 404/66.8/1.54/25.2/6.3 |

REAL champion (OHLC, live exit "close > prior high", size tilt, price cache to 2026-12-02, trades 2021-2025; IN-SAMPLE):

| Variant | trades | win % | PF | return % | max DD % | PF 2021-23 | PF 2024-25 | 2025 PF | PF 21/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|
| live 7 / 4 ATR | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 4.81 | 3.95 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| hold 3 | 194 | 71.1 | 2.93 | 33.3 | 3.3 | 3.06 | 2.87 | 1.77 | 4.29/.16/2.71/5.82/1.77 |
| hold 5 | 189 | 76.2 | 4.26 | 44.8 | 3.1 | 5.52 | 3.80 | 1.84 | 11.33/.20/4.05/15.03/1.84 |
| hold 10 | 188 | 78.7 | 4.00 | 44.6 | 3.1 | 4.72 | 3.68 | 1.76 | 10.82/.20/3.33/16.71/1.76 |
| hold 15 | 188 | 78.7 | 3.88 | 44.0 | 3.8 | 4.90 | 3.48 | 1.80 | 10.82/.20/3.52/10.21/1.80 |
| stop 2 ATR | 193 | 75.6 | 3.35 | 41.3 | 3.8 | 4.21 | 3.01 | 1.67 | 8.54/.10/3.39/7.14/1.67 |
| stop 6 ATR | 189 | 76.7 | 4.40 | 46.1 | 2.0 | 4.81 | 4.20 | 2.18 | 7.63/.20/3.95/12.19/2.18 |

(Flat size gives broadly the same ordering.)
Reading:
1. The live 7 / 4 ATR holds up: cutting the hold to 3-5 days or the stop to 2 ATR lowers PF in every unseen cell.
2. Longer holds look slightly better on unseen proxy data, but NOT on the real champion (lower return, weaker 2025). The proxy exits fire sooner or later than the real one, so the hold cap binds differently. No case to change.
3. Stop 6 ATR is marginally better in-sample (only 2025 and part of the drawdown differ), flat out of period, with a larger worst trade. Not an edge.
4. 8 variants; nothing picked as a winner, so no multiple-comparison claim is made.
Limits: close-only proxy (no intraday stop or gap), survivor universes, 2003-07 is calm, rare stops mean few trades differ.
Verdict: audit, live exit limits CONFIRMED. No challenger row, no promotion candidate, live files untouched. Test: tests/test_lab_oosexit.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: web strategy idea (A).

## 2026-12-13 (run 207) - INDUSTRY TREND-FOLLOWING with Keltner/Donchian bands (Zarattini & Antonacci; web idea; new, not in the log before). Script: lab_indtrend.py
Sources: https://arxiv.org/html/2412.14361v1 (follow-up paper, rules and sizing), https://concretumgroup.com/backtest-a-profitable-trend-following-strategy/ (parameters: 20/40 days, Keltner x2 with 1.4 range adjustment, 2% target volatility), https://www.cxoadvisory.com/technical-trading/industry-trend-following-over-the-long-run/ (rules of the original, results paywalled). Claims not trusted.
Also read, nothing new to test: https://www.nber.org/papers/w35840 (asymmetric residual reversal = run 39), https://alphaarchitect.com/daily-stock-returns/ (order of daily returns = run 184), https://quantpedia.com/tag/reversal/ .
Rules (fixed before the first result): long at the close when close >= min(20d high, EMA20 + 2.8 x mean |close change| 20) of the prior day. Trailing stop = running max of max(40d low, EMA40 - 2.8 x mean |change| 40); exit on a close at or below it. Weight = 2%/N/14d volatility, max 20% per asset, total capped; rebalanced daily, 0.05% a side. Universe: 14 sector/industry ETFs (XL*, SMH, XBI, ITA); separately 126 cached stocks. Controls: same sizing with no timing. Trades 2020-10 to 2025 (cache starts 2020-07), 2026 sealed and not opened.

| Sleeve alone | trades | win % | PF | return % | max DD % | Sharpe | 2025 return % | yearly return % 20/21/22/23/24/25 | trade PF by entry year 20/21/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|---|
| PRIMARY ETFs 20/40, cap 100% | 270 | 40.0 | 1.57 | 32.6 | 14.6 | 0.54 | 3.3 | 4.1/16.9/-11.6/8.4/10.0/3.3 | 3.19/1.22/0.48/2.37/1.53/1.98 |
| ETFs cap 200% (needs margin) | 270 | 40.0 | 1.57 | 27.3 | 27.9 | 0.36 | 8.2 | 1.9/13.4/-17.4/9.9/12.0/8.2 | same trades |
| ETFs 20/20 | 336 | 46.1 | 1.57 | 37.4 | 11.7 | 0.63 | 4.0 | 3.4/15.2/-7.2/8.6/10.1/4.0 | 1.56/1.59/0.86/2.07/1.79/1.78 |
| ETFs 20/60 | 229 | 40.6 | 2.05 | 41.2 | 16.0 | 0.65 | 4.8 | 6.4/15.7/-11.8/10.0/12.9/4.8 | 21.8/0.77/0.40/3.45/3.19/2.65 |
| STOCKS 20/40 | 2445 | 37.1 | 1.55 | 36.5 | 16.0 | 0.63 | 7.6 | 5.0/13.5/-11.0/7.7/11.1/7.6 | 3.74/1.53/0.52/2.36/1.44/1.72 |
| control: always long ETFs, vol-sized | - | - | - | 82.2 | 20.3 | 0.84 | 13.6 | 13.5/23.4/-11.9/13.7/14.2/13.6 | - |
| control: always long stocks, vol-sized | - | - | - | 95.5 | 19.6 | 0.95 | 13.7 | 13.3/25.9/-10.0/16.9/14.6/13.7 | - |
| SPY buy and hold | - | - | - | 103.6 | 25.4 | 0.89 | 16.3 | 11.6/27.0/-19.5/24.3/23.3/16.3 | - |

Trades are multi-week trend trades (avg hold 31-55 days), so their PF is not comparable with the champion's 7-day dips.

| With the champion (marked to market daily; sleeve only uses idle cash) | return % | max DD % | Sharpe | 2025 return % |
|---|---|---|---|---|
| champion alone (189 trades, 4.4% invested on average) | 44.1 | 3.1 | 1.74 | 6.1 |
| + 30% ETF trend / + 30% ETF control | 57.7 / 74.4 | 5.1 / 6.6 | 1.53 / 1.65 | 7.2 / 10.4 |
| + 60% ETF trend / + 60% ETF control | 71.1 / 108.1 | 8.6 / 12.4 | 1.24 / 1.39 | 8.2 / 14.7 |
| + 30% stock trend / + 30% stock control | 59.0 / 78.0 | 4.7 / 6.6 | 1.60 / 1.73 | 8.5 / 10.4 |

Reading:
1. Timing adds nothing here: every variant earns far less than its always-long control and has a lower Sharpe. It did not protect in 2022 (-11.6 vs -11.9). Return / max drawdown: 2.2 vs 4.0 (ETF primary vs control).
2. Low monthly correlation with the champion (0.12-0.16) but 0.91-0.92 with its own control, so it is mostly market exposure. Every combination lowers the champion's Sharpe.
3. 5 variants; the paper's parameters were kept and nothing was picked afterwards.
Limits: about 5 years with one bear market that whipsawed; the paper uses 98 years and earns T-bill interest on cash (here 0); price only, no dividends; survivor stock list.
Verdict: REJECTED. No challenger row, no promotion candidate, live files untouched. Test: tests/test_lab_indtrend.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Note for later lab runs: the bars cache (fetched 2026-12-03) holds 2020-07 onwards plus one stray SPY bar from 2018-11; drop it in any new SPY day calendar.
Next run: own idea (B).

## 2026-12-13 (run 208) - the live filters on a WIDE and LONG unseen sample: 498 S&P 500 stocks, 1990-2015, with 2000-02 and 2008-09 (own idea; third test after runs 201/202). Script: lab_oos_sp500.py
No web strategy source (own idea; run 207 was web). Data, from a package registry, not committed: `SP500_const` (daily adjusted closes 1962-2015, GICS sectors) and `SP500` index from the R package qrmdata, https://conda.anaconda.org/r/noarch/r-qrmdata-2016_01_03_1-r36h6115d3f_0.tar.bz2 . The conda `r` channel has it; run 202 looked only for CRAN / other sources.
Rules (fixed before the first run): run 201/202 close-only proxy and variants unchanged (E and F triggers, exit proxies max2 / half_atr / sma5, stop 4 ATR on close, 7 days, 10% x 12, 4/day, sector cap 2, 0.05% a side), plus the live weakest-peer rank. Signals 1990-2015 (earlier 2-decimal adjusted prices are too coarse). "Unseen pooled" = 1995-2002 + 2008-2015. A filter counts as confirmed if it raises the average trade in all 3 proxies, beats a random same-size day subset (placebo >= 90%) in at least 2, and has higher portfolio PF in most of the 4 unseen periods on the primary proxy. 12 variants x 3 proxies + 1 price >= 5 robustness pass.

| Portfolio, proxy max2 (return and DD 1990-2015) | unseen n / win % / PF / avg % | return % | max DD % | PF 1990-94 / 95-99 / 00-02 / 03-07 / 08-09 / 10-15 |
|---|---|---|---|---|
| base: uptrend + SPY>200d | 4858 / 68.8 / 1.57 / 0.47 | 3817 | 10.8 | 1.54/1.69/1.62/1.36/1.52/1.38 |
| FULL champion filters | 1583 / 71.9 / 2.10 / 1.05 | 1165 | 7.7 | 1.85/2.21/2.05/1.55/1.20/2.20 |
| full - zreg | 1930 / 71.8 / 1.98 / 0.95 | 1594 | 10.6 | 1.67/1.91/2.18/1.68/1.21/2.34 |
| full - breadth | 2091 / 71.2 / 1.93 / 0.93 | 2007 | 7.9 | 2.02/2.07/1.74/1.44/1.53/1.87 |
| full - vol60 | 2770 / 69.5 / 1.74 / 0.61 | 1216 | 10.3 | 1.46/1.83/2.06/1.47/1.64/1.54 |
| full - SPY gate | 2203 / 72.4 / 2.07 / 1.04 | 2835 | 8.9 | 1.74/2.14/2.11/1.80/1.39/2.22 |
| FULL + weakest-peer rank | 1585 / 72.2 / 2.12 / 1.02 | 1006 | 7.9 | 1.81/2.17/1.86/1.40/1.74/2.24 |
| base + weakest-peer rank | 4842 / 68.2 / 1.49 / 0.41 | 2431 | 14.6 | 1.45/1.56/1.43/1.38/1.68/1.38 |

PF unseen pooled, other proxies (half_atr / sma5): base 1.56/1.59, FULL 2.07/2.16, full-zreg 1.86/1.94, full-breadth 1.86/1.98, full-vol60 1.72/1.83, full-gate 1.89/2.06, FULL+rank 2.05/2.09, base+rank 1.47/1.52.

| All signals, unseen years, no portfolio limits (max2 / half_atr / sma5) | PF of FULL | PF of the signals the filter REJECTS | placebo % | avg % FULL vs without the filter (max2) | unseen periods where FULL has higher portfolio PF |
|---|---|---|---|---|---|
| zreg20<-1.5 | 2.37/2.30/2.46 | 1.61/1.73/1.75 | 99/91/98 | 1.22 vs 1.08 | 1/4, 4/4, 3/4 |
| breadth>=10% | same | 1.75/1.54/1.72 | 98/99/99 | 1.22 vs 1.12 | 3/4, 3/4, 3/4 |
| vol60>=1.75% | same | 1.85/1.79/1.90 | 100/100/100 | 1.22 vs 0.76 | 2/4, 4/4, 3/4 |
| SPY>200d | same | 1.71/1.62/1.78 | 98/98/97 | 1.22 vs 1.11 | 1/4, 3/4, 3/4 |

Entry close >= 5 only (coarse-price check): FULL PF 2.31; without zreg 2.17, breadth 2.17, vol60 2.08, gate 2.12. Same ordering.
Reading:
1. The dip edge and the FULL filter set hold on unseen years: PF about 2.1 vs 1.57 for the base, average trade about twice as large, in all 3 proxies. Every one of the 4 filters raises PF and average trade per signal in all 3 proxies.
2. zreg: runs 201/202 did not confirm it (20 names; 2003-07). On 498 names it DOES help per signal outside 2003-07 (rejected PF 1.6-1.75 vs kept 2.3-2.5), and 2003-07 again shows little. That removes most of the overfitting worry. At portfolio level it mostly trades some return for a lower drawdown.
3. By the fixed rule on the primary proxy only breadth passes fully; zreg, vol60 and the gate miss the period majority on max2 (they pass on the other two proxies). Per-period portfolio PF with 95-150 trades is noisy.
4. 2008-09 is the weak spot: FULL PF 1.2 (max2; 1.68 / 1.81 other proxies). The filters do not protect a bear market much better than the base does.
5. Weakest-peer RANK not confirmed, second time (run 202): no gain with FULL filters, and worse than "E before F" ordering on the base set in all 3 proxies (PF 1.47-1.52 vs 1.56-1.59).
6. Plan on PF about 2, not the in-sample 4.
Limits: end-2015 members (heavy survivor bias, so levels are flattering and dips that never recovered are missing); closes only; no volume, IBS rule, news veto, earnings rules or size tilt; DD counts closed trades only.
Verdict: audit, live filters largely CONFIRMED. No new rule, no challenger row, no promotion candidate, live files untouched. Test: tests/test_lab_oos_sp500.py.
NOTE FOR THE DAILY ROUND: keep all four filters; run 202's doubt about zreg is mostly answered (no need for shadow tracking). The one open doubt is the weakest-peer rank order, which adds nothing out of period (with the full filters it changes little, so changing it is low value).
Next run: web strategy idea (A).

## 2026-12-13 (run 209) - LONG-TERM REVERSAL (De Bondt & Thaler): are dips in multi-year losers better than dips in multi-year winners? (web idea; new, not in the log before). Script: lab_ltrev.py
Sources: https://alphaarchitect.com/short-term-momentum-and-long-term-reversals-can-coexist/ , https://alphaarchitect.com/2023/04/combining-reversals/ (claims not trusted; the first says the effect sits mostly in the smallest stocks).
Also read, nothing to test on daily bars: https://arxiv.org/pdf/2611.09286 (end-of-day reversal, needs intraday data); https://quantpedia.com/testing-an-ai-assisted-research-workflow-for-multi-asset-pullback-strategy-discovery/ (ETF pullbacks = run 127); https://backtest.substack.com/p/buying-weakness-on-the-nasdaq-100 (runs 22, 34).
Data: run 208's (498 S&P 500 stocks, daily closes, signals 1990-2015, close-only proxy), not committed. The 2020-26 cache is too short for a 3-5 year look-back, so it was not used; 2026 untouched.
Rules (variants fixed in the script before the first run): p = percentile of the stock's return from t-48m (or t-60m) to t-12m among all stocks that day; loser p < 1/3, winner p >= 2/3. On FULL champion signals: V1 skip winners, V2 losers only, V3 size 1.25x loser / 0.75x winner, V4 same-day signals ranked losers first. 4 rules x 2 look-backs = 8 variants, x 3 exit proxies. 10% x 12, 4/day, sector cap 2, 0.05% a side.
BIAS: end-2015 members, so past losers in the list are ones that recovered. This flatters losers.

| Proxy max2, FULL filters, 1990-2015 | trades | win % | PF | return % | max DD % | last 12m (2015) n / PF |
|---|---|---|---|---|---|---|
| REF, 3y-history signals | 2358 | 71.5 | 1.97 | 811 | 7.9 | 44 / 1.94 |
| V1 skip winners (3y) | 1630 | 71.3 | 1.99 | 354 | 8.9 | 24 / 2.13 |
| V2 losers only (3y) | 1099 | 71.5 | 1.89 | 174 | 8.3 | 19 / 1.99 |
| V3 size tilt (3y) | 2358 | 71.5 | 1.95 | 780 | 8.3 | 44 / 1.93 |
| V4 rank losers first (3y) | 2363 | 71.6 | 2.01 | 860 | 7.1 | 44 / 1.99 |
| REF, 5y-history signals | 2235 | 71.3 | 1.94 | 668 | 7.9 | 43 / 1.85 |
| V1 (5y) | 1529 | 71.0 | 1.90 | 264 | 7.2 | 23 / 1.50 |
| V2 (5y) | 1034 | 70.2 | 1.78 | 124 | 7.0 | 17 / 1.44 |
| V3 (5y) | 2235 | 71.3 | 1.91 | 612 | 7.8 | 43 / 1.70 |
| V4 (5y) | 2242 | 71.3 | 2.00 | 719 | 6.9 | 44 / 1.97 |

PF by year (max2, 3y; 90..99, 00, 02-07, 09-15; 2001 and 2008 had no trades under the SPY gate):
REF .78 1.8 2.0 2.03 2.04 4.85 2.55 2.92 1.7 1.52 | 2.65 | 1.31 2.95 1.46 2.27 1.23 .88 | 1.19 2.27 1.24 2.42 2.53 4.67 1.94
V1  2.41 1.96 1.66 3.38 .94 5.19 2.43 3.67 1.63 1.36 | 3.6 | .71 2.74 1.61 1.96 1.07 .49 | 1.16 2.58 1.33 1.72 2.71 7.19 2.13
V4  .78 1.81 1.92 2.9 2.07 3.84 2.58 2.9 1.83 1.68 | 2.48 | 1.31 2.75 1.67 1.82 1.18 .83 | 1.28 3.03 1.24 2.49 2.72 4.39 1.99

Signals by tercile, unseen years 1995-2002 + 2008-15, no portfolio limits (PF / avg %), loser vs winner:
| look-back | signal set | max2 | half_atr | sma5 | periods / years where loser avg > winner avg (max2) |
|---|---|---|---|---|---|
| 3y | FULL | 2.41/1.25 vs 2.39/1.21 | 2.38/1.26 vs 2.10/1.05 | 2.52/1.46 vs 2.35/1.31 | 2/4, 12/24 |
| 3y | base | 1.64/.53 vs 1.88/.63 | 1.66/.56 vs 1.79/.62 | 1.76/.65 vs 1.89/.70 | 1/4, 8/24 |
| 5y | FULL | 2.08/1.00 vs 2.40/1.26 | 2.01/.99 vs 2.36/1.19 | 2.27/1.22 vs 2.49/1.42 | 2/4, 10/24 |
| 5y | base | 1.61/.49 vs 1.90/.66 | 1.59/.50 vs 1.85/.66 | 1.74/.61 vs 1.95/.75 | 1/4, 11/24 |

Reading:
1. No long-term reversal effect in the dips. Winners do as well or better in most cells, even though the survivor bias favours losers. Losers win steadily only in 1990-94 (coarse, most biased years) and 2008-09; with the FULL filters they also lead in 2010-15, but trail in 1995-99 and 2003-07.
2. Filters on it throw away trades for nothing: return falls by half or more with PF flat or lower.
3. V4 (losers first) has lower drawdown in all 6 cells and a bit more return in 5 of 6, but PF moves are -0.03 to +0.09, it is one of 8 variants, the bias favours it, and it was compared with E-before-F order, not the live weakest-peer rank. Noise-sized; not a candidate.
Verdict: REJECTED. No challenger row, no promotion candidate, live files untouched. Test: tests/test_lab_ltrev.py.
NOTE FOR THE DAILY ROUND: no change suggested (do not skip or downsize dips in past long-term winners).
Next run: own idea (B).

## 2026-12-13 (run 210) - POSITION SIZE stress test, drawdown marked to market daily (own idea). Script: lab_sizestress.py
No web source (own idea; run 209 was web). Why new: earlier size grids (run 34, challenger size rows) and run 208 counted drawdown on closed trades only and none used the 1990-2015 sample with the live 90% gross cap and 2% daily-loss halt.
Rules (fixed before the first run): base size 10 (live) / 15 / 20 / 25 / 33% of equity, 12 slots, 4/day, sector cap 2, gross cap 90%, no entries on a day marked equity is down 2%+; open positions valued at every close; cash earns 0.
A = the live champion with its size tilt (0.5-1.5x) on the price cache, entries to 2025-12-31 (2026 sealed). B = run 208's sample (498 S&P 500 stocks, 1990-2015, close-only, FULL filters, E before F, no tilt); data not committed.

| A: live champion 2021-25 | trades | win % | PF | return % | CAGR | MTM max DD % | CAGR/DD | worst day % | avg invested % | last 12m (2025) n / PF / return % | signals cut by cap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10% (live) | 186 | 76.9 | 4.02 | 44.0 | 8.3 | 3.1 | 2.67 | -1.8 | 4.8 | 49 / 1.95 / 5.9 | 0 |
| 15% | 183 | 76.5 | 3.89 | 69.8 | 12.3 | 5.1 | 2.41 | -2.6 | 7.1 | 47 / 1.80 / 7.5 | 4 |
| 20% | 176 | 77.3 | 3.84 | 92.6 | 15.5 | 6.9 | 2.26 | -3.5 | 8.9 | 47 / 1.74 / 9.4 | 19 |
| 25% | 171 | 76.6 | 3.37 | 99.3 | 16.4 | 9.0 | 1.82 | -4.4 | 10.2 | 45 / 1.54 / 8.4 | 40 |
| 33% | 160 | 75.6 | 2.74 | 99.9 | 16.4 | 12.6 | 1.31 | -5.8 | 12.0 | 43 / 1.18 / 3.7 | 60 |

| by year, return % / PF | 2021 (from Jun) | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|
| 10% | 7.8/7.78 | -0.2/0.20 | 6.6/3.82 | 18.4/11.83 | 6.1/1.95 |
| 20% | 15.5/7.74 | -0.4/0.20 | 9.1/3.04 | 40.3/23.3 | 9.4/1.74 |
| 33% | 23.9/7.18 | -0.7/0.19 | 8.2/2.11 | 44.9/16.39 | 3.7/1.18 |

| B: 1990-2015, proxy max2 (half_atr / sma5) | trades | PF | CAGR | MTM max DD % | CAGR/DD | worst day % | worst 21 days % |
|---|---|---|---|---|---|---|---|
| 10% | 2669 | 1.82 (1.83/1.93) | 9.7 (10.1/11.1) | 7.9 (9.6/9.5) | 1.22 (1.05/1.17) | -5.6 | -6.4 |
| 15% | 2437 | 1.74 (1.75/1.85) | 12.6 (13.1/14.2) | 12.4 (14.7/13.8) | 1.02 (0.89/1.03) | -6.8 | -8.5 |
| 20% | 2230 | 1.71 (1.77/1.81) | 14.5 (15.7/16.0) | 17.6 (16.4/16.6) | 0.82 (0.96/0.96) | -7.9 | -10.2 |
| 25% | 2010 | 1.70 (1.74/1.78) | 15.6 (16.9/17.4) | 20.0 (19.2/20.5) | 0.78 (0.88/0.85) | -8.1 | -11.3 |
| 33% | 1687 | 1.60 (1.67/1.69) | 15.5 (16.4/17.7) | 26.0 (22.4/25.5) | 0.60 (0.73/0.69) | -10.0 | -14.6 |

Blow-up stress on B (max2; the sample holds survivors only): a random share of signals turned into -40%, 100 draws, same damaged signals for every size.
| size | 0.5% bad: CAGR median (5th pct) | MTM DD median (95th pct) | 2% bad: CAGR median | DD median (95th pct) |
|---|---|---|---|---|
| 10% | 7.4 (6.1) | 12.0 (18.2) | 0.6 | 35.3 (54.2) |
| 15% | 9.4 (7.7) | 17.3 (24.6) | 0.5 | 51.1 (67.4) |
| 20% | 10.8 (8.6) | 21.8 (32.1) | -0.1 | 60.3 (77.5) |
| 33% | 10.9 (8.0) | 31.3 (47.2) | -2.4 | 78.3 (91.6) |

Live controls on A: daily halt never fires at 10%; at 20% removing it gives return 96.6 vs 92.6 and DD 5.9 vs 6.9 (2 halted days, noise-sized). Removing the sector cap at 20% raises DD to 11.1 and drops PF to 2.93 (keep it).

Reading:
1. Size adds no edge. PF never improves and return per drawdown is best at the live 10% in both samples.
2. Return stops growing at about 20-25% on the champion (33%: same return as 25%, twice the 20% drawdown): the 90% cap fills up and skips trades on the very selloff days that pay.
3. 15% is the most that could be argued for: about +60% more return for about +65% more drawdown on A, worse ratio on B. That is a risk-appetite choice, not an improvement.
4. 5 sizes + 3 control runs; nothing picked as a winner, so no multiple-comparison claim.
Limits: A has no big crash (2022 nearly empty under the SPY gate); B is closes only with stops at the close, no 1987; the -40% shock rates are assumptions, not measured; cash earns nothing.
Verdict: audit, live size 10% CONFIRMED. No challenger row, no promotion candidate, live files untouched. Test: tests/test_lab_sizestress.py.
NOTE FOR THE DAILY ROUND: keep 10% x 12, 90% gross cap, sector cap 2.
Next run: web strategy idea (A).

## 2026-12-13 (run 211) - MARKET-WIDE LIQUIDITY STATE: do the champion's dips pay more when the whole market is illiquid? (web idea; new, not in the log before). Script: lab_mktliq.py
Sources: https://www.nber.org/papers/w17653 (Nagel, "Evaporating Liquidity": reversal pays more when liquidity is scarce), https://econpapers.repec.org/RePEc:oup:rfinst:v:30:y:2017:i:12:p:4437-4480 (Abdi & Ranaldo spread from close/high/low). Claims not trusted. Earlier runs used liquidity per stock (36, 72, 161) and market volatility, not aggregate illiquidity.
Also read, nothing to test: https://arxiv.org/pdf/2611.23723 (chart-image retrieval, no simple rule), https://www.nber.org/papers/w35840 (asymmetric residual reversal = run 39), https://jfqa.org/wp-content/uploads/2026/02/25151_Swimming_Against_Current.pdf (needs brokerage data).
Rules (fixed before the first run): I = median Amihud |return|/dollar volume across the stock universe, S = mean 20d Abdi-Ranaldo spread; each divided by its own trailing 250d median; "thin" = ratio >= 1. States I5 (5d mean of I), I20, S20. For each: skip signals when not thin; or size 1.25x thin / 0.75x not (clipped to the live 0.5-1.5x). 6 variants. Champion signals, 10% x 12, 4/day, entries to 2025-12-31 (2026 unused). "L12" = 2025.

| | trades | win % | PF | return % | max DD % | 2025 n / PF | PF 2021 / 22 / 23 / 24 / 25 |
|---|---|---|---|---|---|---|---|
| CHAMPION | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 52 / 2.02 | 7.63 / .20 / 3.95 / 12.19 / 2.02 |
| I5 skip not-thin | 82 | 75.6 | 5.97 | 18.0 | 1.5 | 12 / 18.38 | 133.9 / .20 / 1.37 / 12.72 / 18.38 |
| I20 skip not-thin | 52 | 76.9 | 4.42 | 7.7 | 1.5 | 2 / 2.28 | - / .20 / 1.18 / 22.17 / 2.28 |
| S20 skip not-thin | 77 | 76.6 | 4.58 | 18.5 | 2.0 | 21 / 2.08 | 6.94 / - / 2.20 / 9.79 / 2.08 |
| I5 tilt | 189 | 76.7 | 4.24 | 40.6 | 1.9 | 52 / 2.36 | 8.14 / .20 / 2.83 / 12.18 / 2.36 |
| I20 tilt | 189 | 76.7 | 4.06 | 36.1 | 1.9 | 52 / 2.02 | 7.92 / .20 / 3.01 / 12.18 / 2.02 |
| S20 tilt | 189 | 76.7 | 4.13 | 40.9 | 2.3 | 52 / 2.14 | 6.24 / .20 / 3.28 / 11.41 / 2.14 |

| flat mean pnl % per trade, thin vs not (n) | thin, calm SPY vol | not, calm | thin, stormy | not, stormy |
|---|---|---|---|---|
| I5 | 1.25 (126) | 1.34 (115) | 2.09 (24) | 2.67 (37) |
| I20 | 1.20 (95) | 1.36 (146) | 2.04 (14) | 2.56 (47) |
| S20 | 1.08 (63) | 1.37 (178) | 3.29 (31) | 1.57 (30) |

Placebo (state series shifted in time, 1000 draws), thin minus not-thin mean pnl: I5 -0.29, I20 -0.34, S20 +0.41; shifted series did at least as well in 68%, 72%, 34% of draws.

Reading:
1. Not supported. With Amihud illiquidity, dips in thin markets paid slightly LESS, in calm and stormy markets alike. 2021-23 and 2024-25 disagree (thin PF 3.1 then 14.68 for I5).
2. The spread measure mostly copies SPY volatility (correlation 0.74); its only good cell (thin and stormy, n=31) is post hoc and the whole gap is inside placebo noise.
3. Skip rules cut return by 60-80%. The high PFs come from few trades and near-zero-loss years. Early pick (S20 skip) falls from 45.4% to 18.5% return.
Limits: one data feed's volume and high/low (noisy level, so only the ratio to its own past is used); 189 trades; no large liquidity crisis in the sample.
Data note: the price cache has one broken bar (T 2021-06-11, low = 0). The champion holds no T trade around it; lab scripts that use lows should skip it.
Verdict: REJECTED. No challenger row, no promotion candidate, live files untouched. Test: tests/test_lab_mktliq.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-13 (run 212) - WAITING before the exit: minimum hold, or one more day after the live exit signal (own idea). Script: lab_exitwait.py
No web source (own idea; run 211 was web). Why new: runs 25/28/42/124/129 changed the exit LEVEL or added targets and trails; none deferred the live signal.
Rules (fixed before the first run; stop 4 ATR and 7-day limit unchanged): W1/W2 ignore the exit signal before day 2 / 3; W3/W4 if the exit day closes strong (IBS>=0.8) / weak (IBS<0.5), sell at the NEXT close; W5 same when SPY closed down that day; W6 exit needs a close above the previous TWO days' highs; C1 control = always wait one day. Champion entries and size tilt, 10% x 12, 4/day, 2021-25 (2026 sealed), data through 12-02.

| 2021-25 | trades | win % | PF | return % | max DD % | 2025 n / PF | PF 2021 / 22 / 23 / 24 / 25 | return % 21-23 / 24-25 | days held |
|---|---|---|---|---|---|---|---|---|---|
| E0 live | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 52 / 2.02 | 7.63/.2/3.95/12.19/2.02 | 14.8 / 26.6 | 3.11 |
| W1 min hold 2 | 188 | 73.4 | 4.07 | 49.6 | 3.0 | 52 / 2.04 | 8.05/.2/4.29/9.33/2.04 | 16.2 / 28.7 | 3.69 |
| W2 min hold 3 | 184 | 70.1 | 4.29 | 61.3 | 3.9 | 52 / 2.84 | 7.31/.0/4.9/9.3/2.84 | 17.2 / 37.7 | 4.54 |
| W3 wait if IBS>=0.8 | 189 | 73.5 | 4.33 | 50.1 | 2.6 | 52 / 2.09 | 7.77/.1/4.38/12.27/2.09 | 16.5 / 28.9 | 3.61 |
| W4 wait if IBS<0.5 | 189 | 77.2 | 4.41 | 47.8 | 2.4 | 52 / 2.23 | 7.77/.2/4.22/11.88/2.23 | 15.7 / 27.8 | 3.24 |
| W5 wait if SPY down | 188 | 75.0 | 4.12 | 46.3 | 2.4 | 52 / 2.08 | 8.19/.14/4.48/8.94/2.08 | 16.8 / 25.2 | 3.23 |
| W6 two-day high | 186 | 72.6 | 3.06 | 42.7 | 3.8 | 51 / 1.48 | 6.66/.0/4.0/6.48/1.48 | 15.6 / 23.5 | 4.21 |
| C1 always wait 1 day | 188 | 71.3 | 3.81 | 51.5 | 3.5 | 52 / 1.71 | 8.23/.11/5.02/8.68/1.71 | 20.5 / 25.7 | 3.99 |

Paired difference per signal vs live, % per trade, 90% bootstrap over entry days (2021-23 ; 2024-25): W1 +0.29 [.18,.41] ; +0.22 [-.01,.46]. W2 +0.50 [.03,.94] ; +0.72 [.34,1.11]. W3 +0.23 [.00,.46] ; +0.18 [-.07,.41]. W4 +0.07 [-.06,.21] ; +0.11 [.03,.21] (36 trades changed). C1 +0.66 [.28,1.05] ; +0.22 [-.25,.59].

Second look (chosen after the table above). Drawdown marked to market daily, price cache: E0 10% 44.0% / DD 3.1 (CAGR/DD 2.67); W2 57.4 / 3.2 (3.23); C1 48.8 / 3.9 (2.32); E0 at 15% size 69.8 / 5.1 (2.41).
Run 208's sample (498 S&P 500 stocks, 1990-2015, close-only, FULL filters, weakest-peer rank; three exit proxies max2 / half_atr / sma5; IBS rules not testable):

| 1990-2015 | PF | CAGR % | MTM max DD % | CAGR/DD |
|---|---|---|---|---|
| E0 | 1.80 / 1.78 / 1.85 | 9.2 / 9.6 / 10.3 | 8.6 / 10.5 / 9.6 | 1.07 / .92 / 1.08 |
| W1 | 1.83 / 1.86 / 1.87 | 9.6 / 10.6 / 10.6 | 12.4 / 12.1 / 11.7 | .78 / .88 / .90 |
| W2 | 1.83 / 1.84 / 1.85 | 11.0 / 11.5 / 11.0 | 13.4 / 12.8 / 13.2 | .82 / .90 / .83 |
| W5 wait if index down | 1.86 / 1.81 / 1.89 | 9.5 / 10.3 / 10.6 | 8.6 / 8.9 / 10.1 | 1.11 / 1.16 / 1.05 |
| C1 | 1.76 / 1.72 / 1.76 | 10.7 / 11.0 / 11.1 | 9.8 / 10.0 / 10.9 | 1.09 / 1.10 / 1.02 |
| E0 at 15% size | 1.71 / 1.69 / 1.78 | 11.6 / 12.2 / 13.4 | 13.7 / 15.6 / 14.7 | .85 / .78 / .91 |

Reading:
1. Holding longer earns more per trade (both data sets, both halves), but it is mostly more time in the market: PF hardly moves (1.80-1.87 on 2,400+ long-sample trades), and control C1, which waits without any condition, also gains per trade.
2. W2 is the most tempting row (+16 points of return on 2021-25) but fails the bar: worse than live in 2021 and 2024, lower win rate, higher drawdown on closed trades. On 1990-2015 its return per drawdown is WORSE than live in all 3 proxies (drawdown 13 vs 9-10). The calm 2021-25 sample hides that.
3. W3/W4 have slightly higher PF than live (4.33 / 4.41 vs 4.22). That is noise-sized with 6 rules tried, and they cannot be checked on the long sample.
4. W5 is mildly positive on the long sample in all 3 proxies (PF +0.03 to +0.08, drawdown not worse) but changes few trades and does not beat live PF on 2021-25 (4.12 vs 4.22). Not a candidate.
6 rules + 1 control; second look on 4 of them. Limits: long sample is survivors and closes only.
Verdict: REJECTED, the live exit stays. No challenger row, no promotion candidate, live files untouched. Test: tests/test_lab_exitwait.py.
NOTE FOR THE DAILY ROUND: no change suggested. A minimum hold buys extra return with extra drawdown, like a bigger position size (run 210); it is not an edge.
Next run: web strategy idea (A).

## 2026-12-13 (run 213) - the VIX (implied volatility) as a state for the champion's dips (web idea; new: earlier runs used SPY realized volatility and the VIXY ETF, never the VIX). Script: lab_vix.py
Sources: https://www.nber.org/papers/w17653 (Nagel, "Evaporating Liquidity": reversal returns rise with the VIX), https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/cvr3-vix-market-timing (VIX 10% above its 10d average; no performance claims), https://hn.jakechampion.name/reader/https://www.quantitativo.com/p/long-and-short-mean-reversion-machine (size longs DOWN when VIX > 1.15 x SMA15; fetched in run 38, never tested). Claims not trusted. Also read, nothing to test: https://algotr.substack.com/p/this-simple-mean-reversion-strategy (VIX condition not disclosed).
Data: VIX daily closes 1990 to 2026-12-11, https://raw.githubusercontent.com/datasets/finance-vix/main/data/vix-daily.csv (reachable from the lab; not committed). Long sample = run 208's (498 S&P 500 stocks, close-only, FULL filters).
Rules (fixed before the first run, signal-day close): H VIX >= 250d median; L20 VIX >= 20; S VIX >= 1.10 x SMA10; Q VIX not above 1.15 x SMA15; P VIX minus 20d realized vol >= its 250d median. Each: skip when off, or size 1.25x on / 0.75x off (cache: clipped to the live 0.5-1.5x). 10 variants. Champion 10% x 12, 4/day, entries to 2025-12-31 (2026 sealed).

| champion 2021-25 | trades | win % | PF | return % | max DD % | 2025 n / PF | PF 2021 / 22 / 23 / 24 / 25 |
|---|---|---|---|---|---|---|---|
| CHAMPION | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 52 / 2.02 | 7.63 / .20 / 3.95 / 12.19 / 2.02 |
| H skip off | 86 | 80.2 | 6.69 | 31.6 | 2.0 | 33 / 3.07 | 68.5 / - / - / 13.63 / 3.07 |
| L20 skip off | 64 | 81.2 | 7.76 | 24.6 | 1.4 | 20 / 3.48 | 210 / - / 5.16 / 11.41 / 3.48 |
| S skip off | 79 | 82.3 | 5.20 | 25.4 | 3.0 | 25 / 2.06 | - / - / 1.23 / 14.15 / 2.06 |
| Q skip off | 142 | 75.4 | 3.04 | 20.3 | 2.6 | 38 / 1.27 | 3.89 / .20 / 4.22 / 14.38 / 1.27 |
| P skip off | 145 | 82.8 | 5.31 | 42.3 | 2.7 | 44 / 1.99 | 90.7 / - / 7.53 / 14.77 / 1.99 |
| H tilt | 189 | 76.7 | 4.49 | 45.8 | 2.1 | 52 / 2.32 | 8.54 / .33 / 3.43 / 12.29 / 2.32 |
| L20 tilt | 189 | 76.7 | 4.42 | 41.7 | 1.8 | 52 / 2.26 | 8.76 / .20 / 3.56 / 11.82 / 2.26 |
| S tilt | 189 | 76.7 | 4.36 | 42.4 | 1.8 | 52 / 2.24 | 8.46 / .20 / 3.11 / 12.45 / 2.24 |
| Q tilt | 189 | 76.7 | 3.73 | 42.6 | 3.1 | 52 / 1.78 | 6.10 / .20 / 3.58 / 12.32 / 1.78 |
| P tilt | 189 | 76.7 | 4.13 | 48.0 | 3.0 | 52 / 1.98 | 9.32 / .20 / 3.78 / 12.07 / 1.98 |

Early pick (2021-23): H skip, on only 17 early trades; it loses 14 points of return over the full period.

| 1991-2015 signals, three exit proxies max2 / half_atr / sma5 | mean % per trade, state on minus off | shifted series >= real (placebo) | tilt: PF | tilt: return % |
|---|---|---|---|---|
| champion filters | - | - | 1.96 / 1.99 / 2.10 | 1203 / 1317 / 1792 |
| H | +0.28 / +0.04 / +0.22 | .11 / .44 / .17 | 1.99 / 2.00 / 2.12 | 1157 / 1243 / 1719 |
| L20 | +0.36 / +0.31 / +0.45 | .08 / .11 / .02 | 1.97 / 2.00 / 2.12 | 1030 / 1141 / 1549 |
| S | +0.37 / +0.29 / +0.43 | .11 / .17 / .08 | 1.99 / 2.01 / 2.12 | 879 / 917 / 1250 |
| Q | -0.55 / -0.28 / -0.53 | .94 / .77 / .92 | 1.91 / 1.95 / 2.05 | 1737 / 1997 / 2755 |
| P | +0.13 / -0.01 / +0.14 | .30 / .51 / .30 | 1.95 / 1.98 / 2.09 | 1518 / 1660 / 2342 |

Reading:
1. Nagel's direction shows up: dips pay more when the VIX is at or above 20 or has just jumped, on both samples (long sample +0.3 to +0.45% per trade). It is not steady: on max2 VIX>=20 pays less in 1995-99, and "above its own median" reverses in 2003-07.
2. It adds no portfolio value. The H / L20 / S / Q skip rules lose 30-55% of the champion's return on the cache (P skip loses 7%). On the long sample the H / L20 / S tilts move PF by 0.04 at most and earn less than the champion in every proxy.
3. Quantitativo's "size down on a VIX spike" is backwards here: the spike-day dips are the better ones in both samples.
4. H tilt meets the letter of the promotion bar on the cache (PF 4.49 vs 4.22, return 45.8 vs 45.4, 2025 2.32 vs 2.02, only 2023 worse), but by 0.4 points of return, as the best of 10 variants, and with no gain on the unseen sample. Not added.
5. Alpaca has no VIX index data, so a VIX rule would also need a new live data source.
Limits: long sample is survivors and closes only; its tilt is not clipped with the live tilt; its return columns are compounded over 25 years; VIX closes 15 minutes after stocks, and the bot decides before the close.
Verdict: REJECTED. No challenger row, no promotion candidate, live files untouched. Test: tests/test_lab_vix.py.
NOTE FOR THE DAILY ROUND: no change suggested. Do not downsize dips on VIX spikes.
Next run: own idea (B).

## 2026-12-14 (run 214) - OUT-OF-PERIOD test of the two close-only size rules waiting in challenger.py: washout age (run 187, PROMOTE-CANDIDATE) and fresh signal (run 152, watch), on 498 S&P 500 stocks 1990-2015 (own idea). Script: lab_washoos.py
No web source (own idea; run 213 was web). Data and close-only proxy are run 208's (qrmdata, from the conda `r` registry, not committed).
Rules (frozen from runs 187 / 152): 1.25x size if the flag is on, else 0.75x. "age >= 2" = at least the 2nd session in a row with >= 10% of the universe at RSI2<10. "fresh" = no E/F trigger in the prior 2 sessions (rule A needs IBS, so it is not in the proxy). Pool: FULL champion filters (uptrend, SPY>200d, breadth, vol60, zreg), weakest-peer rank, 10% x 12, 4/day, sector cap 2, exit proxies max2 / half_atr / sma5. No live 3-flag tilt (needs OHLC and volume).
Bar, fixed before the first run: on the unseen years (1995-2002 + 2008-2015) (a) flagged beats unflagged average trade in all 3 proxies, (b) gap beats 90% of day-shuffled flags in >= 2, (c) tilted portfolio PF above flat in >= 3 of 4 unseen periods on max2.

| unseen years, all signals (max2 / half_atr / sma5) | flag on: n, avg % , PF | flag off: n, avg %, PF | gap % | shuffle p | episode bootstrap 90% (max2) |
|---|---|---|---|---|---|
| age >= 2 | 2719; 1.35/1.32/1.54; 2.58/2.49/2.69 | 709; 0.72/0.72/0.84; 1.68/1.67/1.76 | +0.63/+0.60/+0.70 | .007/.008/.003 | [+0.27, +1.04] |
| fresh | 2293; 1.13/1.12/1.29; 2.19/2.18/2.27 | 1135; 1.40/1.33/1.62; 2.78/2.55/2.92 | -0.27/-0.21/-0.33 | .83/.78/.88 | [-0.50, -0.01] |

| portfolio, max2 (return and closed-trade DD 1990-2015) | unseen PF | return % | max DD % | PF 1990-94 / 95-99 / 00-02 / 03-07 / 08-09 / 10-15 |
|---|---|---|---|---|
| FULL flat | 2.12 | 1006 | 7.9 | 1.81/2.17/1.86/1.40/1.74/2.24 |
| age tilt 1.25/0.75 (avg size 1.16x) | 2.19 | 1492 | 8.5 | 1.79/2.24/2.03/1.45/1.89/2.25 |
| age tilt, size-neutral | 2.19 | 1000 | 7.4 | same PF as above |
| skip age 1 | 2.49 | 915 | 5.8 | 1.92/2.59/2.04/1.58/3.79/2.31 |
| fresh tilt 1.25/0.75 (avg size 1.08x) | 2.08 | 1569 | 9.9 | 1.84/2.11/1.80/1.42/1.73/2.24 |

Other proxies, age tilt: PF 2.10 vs 2.05 and 2.15 vs 2.09; size-neutral DD 7.9 vs 8.7 and 9.8 vs 10.1, return -1% and -3%.
Average trade by washout age (max2, all years): 1st day +0.71, 2nd +1.03, 3rd +1.18, 4th-6th +1.21, 7th+ +1.58 (rising in all 3 proxies). Gap positive in all 6 periods (+0.09 1990-94 to +1.27 2000-02) and in 15-18 of 24 years.
Control: the same proxy on the price cache 2021-25 shows run 187's effect (avg 1.87 vs 0.65, PF 5.3 vs 1.7). It shows run 152's effect only weakly (avg 1.73 vs 1.38, PF 4.1 vs 3.7; no difference with half_atr).
Follow-up on the cache 2021-25, one new variant, the size-neutral age tilt run 187 had not backtested (about 1.09x / 0.66x): PF 4.84 vs champion 4.22 (1.25/0.75: 4.74), return 46.7 vs 45.4 (50.7), DD 1.7 vs 2.5 (1.9), PF by year 8.64/.24/3.61/11.88/2.68 vs 7.63/.20/3.95/12.19/2.02 (better 2021 and 2025, worse 2023 and 2024).

Reading:
1. WASHOUT AGE IS CONFIRMED out of period: all three pre-set conditions pass, including 2000-02 and 2008-09. This is the first evidence before 2021, which was run 187's weak spot.
2. What it buys is quality per trade, not return. At equal average size the tilt earns about what flat earns, with PF +0.05 to +0.07 and a somewhat lower drawdown. The extra return of 1.25/0.75 is mostly the bigger average size.
3. Skip-age-1 has the highest PF and lowest DD but earns less than flat in all 3 proxies: size, do not skip.
4. FRESH SIGNAL (run 152) is NOT supported: on unseen years repeat signals paid more than fresh ones in all 3 proxies. It should not be promoted even if its weekly row turns PROMOTE-CANDIDATE (E/F version only; A could not be tested).
Limits: end-2015 members only. Survivor bias probably flatters late washout days most (dips that ended in failure are missing), so the size of the gap is likely overstated. Closes only; compounded returns over 26 years; DD on closed trades. 2 frozen rules, plus 1 follow-up variant on the cache; no threshold was searched.
Verdict: run 187 stays a PROMOTION CANDIDATE, confidence raised. Run 152 fresh: downgraded to rejected. No challenger.py change, live files untouched. Test: tests/test_lab_washoos.py.
NOTE FOR THE DAILY ROUND: run 187 has passed an unseen-data test (weekly streak so far: 1 of 3, the 2026-12-13 run). If promoted once the streak rule is met, the size-neutral form (about 1.1x from the 2nd washout session, 0.65x on the 1st, same 0.5-1.5 clip) keeps exposure unchanged. Do not promote run 152's fresh tilt.
Next run: web strategy idea (A).

## 2026-12-14 (run 215) - ATR-EXTENSION continuation: buy the first close K ATRs above the 50-day average, hold for months (web idea; not in the log before). Script: lab_atrext.py
Sources: https://backtest.substack.com/p/does-atr-extension-predict-a-reversal (fetched; Nasdaq 100, 25 years: beats random entry only at holds of about 30-120 days, best at 7-7.5 ATR; unverified, 2,250 combinations searched).
Rules: close-only so both samples use the same rule: ATR = 1.821 x Wilder 14d mean |close change| (ratio = median true ATR14 / close-only mean on the cache). Signal = first close >= SMA50 + K x ATR (previous close below), buy that close, sell H sessions later, no stop, 0.05% slip per side. Portfolio 10% x 12, 4/day, sector cap 2, ranked by 126d momentum.
Samples: S&P 500 end-2015 members 1990-2015 (run 208 data), and the cache 2021-25 (126 stocks; 2026 sealed and NOT opened).
Fixed before the first run: 8 variants (K 3/4/5/6 x H 60/120), pick on 1990-2002 by mean EXCESS over all uptrend stocks bought the same day, confirm on 2003-15 and the cache.

Picked: K=6, H=120 (the edge of the grid).
| per signal | n | win % | PF | avg % | excess % [90% month bootstrap] | median excess % |
|---|---|---|---|---|---|---|
| 1990-2002 (selection) | 5132 | 64.5 | 2.84 | +9.65 | +1.11 [+0.26, +2.01] | -1.63 |
| 2003-2015 | 7459 | 67.1 | 3.26 | +8.26 | +0.56 [-0.02, +1.15] | -1.61 |
| cache 2021-23 | 416 | 49.3 | 1.30 | +2.23 | -1.23 [-3.14, +1.42] | -3.35 |
| cache 2024-25 | 333 | 60.4 | 2.74 | +8.28 | +2.19 [-0.88, +5.37] | -1.41 |

| portfolio | trades | win % | PF | return % | max DD % (daily marks) | PF 2021 / 22 / 23 / 24 / 25 (last 12m = 2025) |
|---|---|---|---|---|---|---|
| champion (size tilt) | 189 | 76.7 | 4.22 | 44.0 | 2.8 | 7.63 / 0.20 / 3.95 / 12.19 / 2.02 |
| sleeve alone | 95 | 58.9 | 2.21 | 72.2 | 24.9 | 1.58 / 0.65 / 2.91 / 2.14 / 5.70 |
| champion + sleeve, shared 12 slots (closed-trade) | 137 | 63.5 | 2.25 | 89.8 | 10.2 closed | 1.69 / 0.64 / 2.93 / 1.97 / 5.82 |
| champion + sleeve own slots, 2.5% each | - | - | - | 66.3 | 8.0 | - |
| champion + sleeve own slots, 5% each | - | - | - | 90.5 | 14.2 | - |
| SPY buy and hold, 2021-05 to 2025-12 | - | - | - | 64.6 | 25.4 | - |
Long sample sleeve 1990-2015: 613 trades, win 68.0, PF 3.64, max DD 52.7 (daily marks; compounded return is meaningless with survivors).

Controls (where the sleeve's return comes from):
| 10% x 12 | long PF / max DD | cache PF / mtm return / max DD |
|---|---|---|
| breakout + momentum rank (sleeve) | 3.64 / 52.7 | 2.21 / 72.2 / 24.9 |
| momentum rank only, same days, no breakout | 3.44 / 61.1 | 2.01 / 60.7 / 50.1 |
| breakout, random rank (median of 20) | 3.42 / 53.7 | 2.62 / 90.0 / 24.5 |
| random uptrend stock, same days (median of 20) | 2.90 / 48.5 | 1.70 / 40.9 / 31.4 |

Reading:
1. The long holds earn mostly market drift. The typical signal does WORSE than the average uptrend stock bought that day (median excess -1.4 to -3.4% in every period); the positive mean comes from a few big winners.
2. The mean excess of the pick is small (+1.1% per 6 months early, +0.6% later, not clear of zero), is the best of 8, sits at the grid edge, and was negative on the cache in 2021-23. K 3-4 shows no excess at all.
3. In the slot-limited portfolio it beats the random-stock control (long sample 20/20 draws; cache 15/20). That is more than the per-signal excess shows, and survivor bias (end-2015 members) flatters exactly this kind of long-held winner.
4. As a complement: correlation of monthly P&L with the champion 0.34, but adding it lowers return per unit of drawdown (champion 44.0/2.8, +2.5% sleeve 66.3/8.0, +5% 90.5/14.2) and on shared slots it halves PF. On the cache it is close to holding SPY (similar return and drawdown).
5. Side note, post-hoc and survivor-prone: signals with the index below its 200d average had excess +3.2% [+0.9, +5.4] (n=1047, 1990-2015). Not followed up as a rule.
Limits: survivors in both samples; closes only; long returns are not dividend-checked; overlapping 6-month holds make the cache evidence very thin (95 portfolio trades).
Verdict: REJECTED (PF 2.21 vs 4.22; better than the champion by year only in 2022 and 2025; no useful complement). No challenger row, no promotion candidate, live files untouched. Test: tests/test_lab_atrext.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-14 (run 216) - how much can the promotion bar be trusted for the washout-age size rule (run 187)? (own idea; diagnostic, no new variant). Script: lab_washbar.py
Frozen rule, same 253 taken trades as the champion (a size rule changes no selection), data through 2026-12-02. Full challenger.py bar (PF +3%, return, last 12 months, all but one non-2022 year).
- Placebo, 3000 shuffles of the flag over 167 entry days: a random flag passes the whole bar 1.0% of the time (PF 7%, return 68%, last-12m 28%, years 1.8%). Return alone is nearly meaningless here because 1.25/0.75 raises average size.
- Bootstrap, 3000 month resamples within year: PF passes 96%, return 100%, last-12m 95%, but the per-year condition only 45%, so the whole bar 44%.
Reading: the pass is unlikely to be luck of the flag, but a PROMOTE-CANDIDATE verdict can easily flip on the yearly condition (2023 goes against the rule, so one more weak year fails it). Weekly reruns share almost all their data, so a 3-week streak is a stability check more than new evidence. Limits: 1% is for one rule; about 200 earlier runs had many chances. Month resampling is approximate (portfolio path not re-simulated).
Verdict: no change. challenger.py and live files untouched. Test: tests/test_lab_washbar.py.

## 2026-12-14 (run 217) - "BUYING WEAKNESS" with resting limit orders on both ends (web idea; new, not in the log before). Scripts: lab_weakness.py, lab_weakness2.py (robustness), lab_weakness3.py (1990-2015 proxy)
Source: https://backtest.substack.com/p/buying-weakness-on-the-nasdaq-100 (fetched; Nasdaq 100 2016-2026, claims PF 1.69, 1,668 trades, no commissions or slippage; unverified). Run 22 tested limit entries on champion signals and run 129 a limit at the prior high; this entry + nightly target-limit exit was not tested.
Rules (frozen from the page): keep the top half of the universe by 63d ATR%; signal at the close if RSI(3) < 10; next session buy limit 1% below the signal day's low; from the day after the fill a sell limit at last close x 1.0175, moved every night. No stop, no time exit, no market gate. Cache 126 stocks, 2021-25 (2026 sealed, NOT opened), 0.05% slip per side, 10% x 12, sector cap 2.
Variants this run: 3 sleeve (A paper, B + SPY>200d, C + stop 4 ATR and 7 days) + 3 exit swaps; the rest are checks. A was both the source's rule and best.

| exit swap: champion entries, sell limit instead of "close > prior high" | n | win % | PF | ret % | 2025 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|
| champion | 189 | 76.7 | 4.22 | 45.4 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| +1% over close | 208 | 76.9 | 3.25 | 20.2 | 2.79 | 2.58/.19/3.74/5.89/2.79 |
| +1.75% | 195 | 71.8 | 2.91 | 23.1 | 3.31 | 2.58/.0/4.36/4.05/3.31 |
| +3% | 186 | 71.0 | 3.03 | 34.0 | 3.33 | 2.82/.0/1.97/6.48/3.33 |
Exit swap rejected (PF, return and years all worse).

METHOD TRAP found (applies to any limit-ENTRY test): lab.portfolio on filled trades picks the day's 4 names AFTER knowing which filled. That gave A: PF 2.07, return 112.8%, champion + sleeve 183% (all too good). A live bot must place orders before it knows. Corrected version = 4 resting orders a day, best ATR% first, no replacement:

| sleeve A, orders placed first (daily-marked) | n | win % | PF | avg % | mtm ret % | mtm DD % | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| 4 orders (37-39% fill) | 563 | 63.2 | 1.71 | +0.81 | 55.5 | 5.7 | 1.45/1.91/1.18/1.44/2.46 |
| champion | 189 | 76.7 | 4.22 | | 44.1 | 2.8 | 7.63/.20/3.95/12.19/2.02 |
| champion 10% + sleeve 2.5% own slots | | | | | 61.2 | 3.4 | |
| champion 10% + sleeve 5% own slots | | | 2.39 (trade-weighted) | | 80.1 | 4.5 | 3.02/1.87/1.97/3.43/2.20 |
| champion 10% + sleeve 10% own slots | | | 2.10 | | 123.7 | 7.1 | |
Monthly P&L correlation with champion -0.09. Last 12 months (2025): 114 trades, PF 2.46. Worst trade -32%, longest hold 18 sessions.

Checks:
- Placebo (same limit mechanics, random top-half names, 40 draws): median PF 1.50, avg +0.56%, ret 36%; real beats 37/40 (PF), 39/40 (avg, ret). Much of the "edge" is limit entry + bounce exit on a survivor universe; RSI3 adds about +0.25% per trade.
- Costs: slip 0.10% -> PF 1.60; 0.20% -> 1.41 (2023 below 1). Trade-through needed 0.1% -> 1.63; 0.5% -> 1.25.
- Neighbours: RSI3 5/15/20 PF 2.38/1.51/1.40; limit 0-2% under low 1.52-1.75; target 1%/3% 1.55/1.52; stop 4 or 6 ATR 1.67. No cliff.
- Symbol halves (40): PF 1.61-2.66. Without the 10 best names (PLTR, SQ, COIN, SHOP, NET..): PF 1.57, ret 36, 2021 0.98.
- SPY>200d gate HURTS here (B vs A), unlike the champion.
- Out of period, close-only proxy (S&P 500 end-2015 members, 1990-2015): PF 1.63, n=4147; beats random picks 20/20 in 1990-99, 12-17/20 after 2000; 2001 and 2011 below 1; max DD 33.8%, worst trade -70% (no stop). WEAK EVIDENCE: the same proxy on the cache does NOT reproduce the OHLC result (PF 1.29, loses to random picks 20/20), so it is not a faithful test of the limit rules.
Limits: survivors in both samples, which flatters buying dips with no stop; daily bars cannot show the intraday order of fills and exits; fills assume the whole order trades at the limit; 217th lab run, so discount accordingly (the rules were taken from the source unchanged, and the source's test period overlaps ours).
Verdict: NOT A PROMOTION CANDIDATE. PF 1.71 vs 4.22; as a complement it lifts return per unit of drawdown only from 15.8 to about 18 (2.5-5% size), inside the noise of survivor bias and costs, and it needs new live order handling (day limits and nightly sell limits). Not added to challenger.py; live files untouched. WATCH: an uncorrelated sleeve with PF >1 in every cache year including 2022; a survivor-free OHLC sample would settle it. Test: tests/test_lab_weakness.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-14 (run 218) - WHERE the market washout is: calm names vs volatile names (own idea; not in the log before). Scripts: lab_washwhere.py, lab_washwhere2.py
The live breadth filter counts RSI2<10 over all stocks. Does it matter whether the selloff also reaches the calm names (vol60<1.75% that day), or sits only in the volatile ones the bot can buy?
Rules (primary P1 fixed before the first run): champion (live-like, size tilt) plus "also >=10% of calm names have RSI2<10". V2 = breadth counted on volatile names only; V3 = on calm names only; V4 = opposite of P1; V5 = tilt 1.25x if P1 flag else 0.75x, clipped 0.5-1.5. 10% x 12, 4/day, sector cap 2, realized-only DD. Data through 12-02, 2026 sealed (dropped), so "last 12 months" = 2025. (min group size lowered from 20 to 10 after the first run so that 2 champion days are not silently dropped.)

| variant | trades | win % | PF | ret % | DD % | 2025 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| champion (breadth>=10%) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| P1 + calm breadth>=10% | 159 | 75.5 | 4.88 | 38.3 | 2.0 | 2.99 | 7.58/.20/3.58/10.05/2.99 |
| V2 volatile-name breadth | 199 | 77.4 | 3.89 | 46.6 | 3.7 | 1.74 | 8.63/.20/3.43/12.87/1.74 |
| V3 calm-name breadth | 163 | 75.5 | 4.89 | 38.7 | 2.0 | 2.92 | 7.58/.20/3.68/10.20/2.92 |
| V4 calm<10% only | 38 | 84.2 | 2.05 | 4.8 | 2.7 | 1.06 | -/-/0.84/45.68/1.06 |
| V5 tilt | 189 | 76.7 | 4.23 | 48.3 | 2.1 | 2.21 | 6.91/.20/3.37/11.57/2.21 |

Control: calm breadth is only a weaker stand-in for TOTAL breadth. Keeping about the same number of champion signals by highest total breadth beats the calm-name pick at all three levels (PF 5.92 vs 4.88, 6.28 vs 5.44, 6.81 vs 6.46; return 47.2 vs 38.3, 40.6 vs 35.8, 33.6 vs 35.1). P1-V5: REJECTED (none passes the bar; P1 placebo, whole days: PF 90th, return 42nd percentile).

Follow-up (POST HOC, raised by the control): the total-breadth threshold itself, rebuilt with the live tilt. Run 99 had tried 15% and 20% on older data without the tilt.

| breadth >= | trades | PF | ret % | DD % | 2025 PF | PF 2021/22/23/24/25 | full bar (2021-25) | month bootstrap: share passing the full bar |
|---|---|---|---|---|---|---|---|---|
| 11% | 187 | 4.16 | 44.9 | 2.6 | 1.98 | 7.63/.20/3.98/12.05/1.98 | no | - |
| 12% | 174 | 5.00 | 46.1 | 2.6 | 2.95 | 7.63/.20/3.69/11.68/2.95 | no | - |
| 13% | 170 | 5.56 | 46.8 | 1.8 | 3.56 | 7.63/.43/3.69/11.68/3.56 | no (years) | 0% |
| 14% | 167 | 5.52 | 44.9 | 1.8 | 3.56 | 8.42/.43/3.69/11.23/3.56 | no | 1% |
| 15% | 166 | 5.92 | 47.2 | 1.8 | 3.65 | 11.31/.43/4.15/11.97/3.65 | YES | 51% |
| 16% | 155 | 5.79 | 41.0 | 1.8 | 3.78 | 92.95/.43/4.06/8.43/3.78 | no (return) | 14% |
| 20% | 140 | 6.31 | 40.8 | 1.8 | 3.91 | 95.47/.43/5.29/8.05/3.91 | no (return) | 19% |

15% against the champion, whole-day random thinning: PF 99th, return 97th percentile; the 39 signals it drops have PF 0.70.
Variants this run: about 25 (5 planned + 5 neighbours of P1 + 3 matched controls + 3 post-hoc calm tilts + 9 thresholds), after 217 earlier runs.
Verdict: NOT A PROMOTION CANDIDATE; nothing added to challenger.py. WATCH ITEM: 12-20% all raise PF and 2025 PF (13-20% also cut drawdown), but the full-bar pass exists only at 15%, with 14% and 16% failing on either side, so it is a lucky step rather than a plateau. Early years alone would have picked 20% (highest 2021-23 PF and return), which loses 4.6 return points over 2021-25. Run 99 (older data including 2026, no tilt) had 15% giving up 5 return points. Live files untouched. Test: tests/test_lab_washwhere.py.
NOTE FOR THE DAILY ROUND: no change suggested. If Ori ever prefers lower drawdown and higher PF with about the same return, breadth_min 0.13-0.15 is the setting to discuss; it means about 10% fewer trades.
Next run: web idea (A).

## 2026-12-14 (run 219) - POCKET PIVOT (Morales & Kacher): sleeve and conditioner of the champion's dips (web idea; not in the log before). Scripts: lab_pocket.py, lab_pocket2.py (post hoc), lab_pocket3.py (null models, 2026 check)
Sources: https://www.luxalgo.com/library/concept/pocket-pivot.md (fetched: up close, volume above the biggest down-day volume of the prior 10 sessions, at the 10d/50d average, not extended, not below a falling 50d; no exit beyond the stop, no backtest). https://chartmill.com/documentation/technical-analysis/indicators/36-Pocket-Pivots (did not render).
Rules (context numbers are mine, fixed before the first run): close up; volume > max down-day volume in the prior 10; close > SMA200; close > SMA50 and SMA50 above its value 10 sessions ago; close > SMA10 and <= 1.05 x SMA10; low <= SMA10 or SMA50. Sleeve: SPY>200d, ranked by volume ratio, 10% x 12, 4/day; stop = pivot day's low, exit first close below SMA10 (S1) or SMA50 (S2), max 60; S3 = 20 sessions, stop 4 ATR. Conditioner: champion dip with a pivot in the prior N=20 sessions (filter C1/C2, tilt 1.25x/0.75x C3). Cache 2021-25, 2026 sealed.

| sleeve / book | trades | win % | PF | ret % | DD % (realized) | 2025 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| champion | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| S1 exit SMA10 | 814 | 32.1 | 1.12 | 13.3 | 18.1 | 1.07 | 1.26/.32/.89/1.39/1.07 |
| S2 exit SMA50 | 515 | 23.3 | 1.38 | 39.4 | 14.8 | 0.74 | 1.77/.42/1.64/2.04/.74 |
| S3 20 sessions | 479 | 53.4 | 1.21 | 30.2 | 17.7 | 0.89 | .98/.57/1.15/2.14/.89 |
| champion first + S2, shared slots | 612 | 33.3 | 1.63 | 80.8 | 12.9 | 1.07 | 1.97/.42/1.72/2.56/1.07 |

Sleeve: REJECTED. Per signal the volume test adds little over the same price pattern (PF 1.09 vs 1.08 for S1, 1.27 vs 1.17 S2, 1.28 vs 1.21 S3). Daily-marked return/drawdown: champion 45.0/2.8, + S2 at 2.5% own slots 57.3/4.5, at 5% 69.7/7.1: more return only with more drawdown.

Conditioner (pre-set N=20): with pivot PF 5.38 (47 trades) vs without 3.45 (153); tilt 1.25/0.75 PF 4.39, ret 38.8, 2025 PF 2.20 (return fails). POST HOC, after seeing N=40 (N tried: 5/10/15/20/30/40/50/60/80): N=30-80 form a plateau, with pivot PF 5.5-6.9 vs without 2.3-2.9. N=40 per signal (flat size): 2021-23 PF 5.08 vs 1.77, 2024-25 8.01 vs 2.33; higher in all 6 random symbol halves; "with" beats 98.8% of circular-shifted pivot dates and 99.8% of random price-pattern days (average trade, gap +1.48 points); random thinning of the book PF 94th, return 92nd percentile. The price pattern alone does not give the split.
ONE-TIME 2026 CHECK of the frozen N=40 flag: REVERSED. With pivot n=39 avg +1.61% PF 2.72; without n=55 avg +2.17% PF 4.48. Full window to 12-02-2026, N=40 (cut 2025-12-02 for last 12 months):

| variant | PF | ret % | DD % | last 12m PF | 2026 PF |
|---|---|---|---|---|---|
| champion | 4.17 | 68.0 | 2.5 | 4.52 | 4.05 |
| tilt 1.25/0.75 | 4.38 | 62.4 | 1.8 | 4.33 | 3.84 |
| tilt 1.25/0.86 (size-neutral) | 4.30 | 67.2 | 2.1 | 4.38 | 3.89 |

Variants this run: about 30 (3 sleeves, 3 volume-test controls, 9 lookbacks, 3 conditioner forms, 3 extra tilts, 3 control flags), after 218 earlier runs.
Verdict: NOT A PROMOTION CANDIDATE; nothing added to challenger.py; live files untouched. A strong-looking 2021-25 split that did not hold in the sealed year. WATCH only: re-read the N=40 gap after about 6 more months of signals; do not retune N or the pivot definition on 2026. Limits: survivor universe; no long OHLCV sample with volume was at hand for an out-of-period test. Test: tests/test_lab_pocket.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-14 (run 220) - DIRECTION OF THE STOCK'S LAST BIG NEWS DAY as a conditioner of the champion's dips (own idea; not in the log before). Scripts: lab_newsdir.py, lab_newsdir2.py (post hoc)
Question: after good news prices are said to drift up, so does a dip after good news bounce better than one after bad news? No news or earnings dates are cached, so "news day" = volume >= 1.8x prior 20d average AND |daily move| >= 1.5x prior 60d stdev (run 132's thresholds). Run 74 looked at bad news INSIDE the dip; this looks at the news before it.
Rules (fixed before the first run): most recent news day 6 to 63 sessions before the signal. P1 (primary) skip dips whose last news day was DOWN; V2 only UP; V3 only DOWN; V4 only none; V5 size 1.25x after UP, 0.75x after DOWN, clipped with the live tilt; V6 = P1 with 126 sessions. Champion live-like, 10% x 12, 4/day, cache 2021-25, 2026 sealed, so "last 12 months" = 2025.

| variant | trades | win % | PF | ret % | DD % | 2025 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| champion | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| P1 skip after DOWN | 155 | 76.8 | 3.73 | 33.0 | 3.1 | 1.60 | 7.55/.43/3.98/13.67/1.60 |
| V2 only UP | 142 | 76.8 | 3.55 | 30.6 | 3.1 | 1.50 | 7.39/.43/3.38/13.27/1.50 |
| V3 only DOWN | 42 | 73.8 | 7.35 | 11.0 | 0.4 | 5.70 | 7.87/.00/no loss/8.52/5.70 |
| V4 only none | 16 | 75.0 | 3.04 | 1.9 | 0.5 | 3.47 | -/-/0.62/-/3.47 |
| V5 tilt toward UP | 189 | 76.7 | 3.83 | 44.6 | 3.0 | 1.86 | 6.66/.25/3.45/11.98/1.86 |
| V6 P1, 126 sessions | 149 | 76.5 | 3.52 | 31.4 | 3.4 | 1.51 | 7.55/.43/3.36/13.45/1.51 |
| post hoc: tilt 1.25x DOWN / 0.75x UP | 189 | 76.7 | 4.34 | 39.3 | 1.8 | 2.22 | 7.38/.14/3.55/12.18/2.22 |
| post hoc: tilt 1.25x DOWN / 0.86x UP | 189 | 76.7 | 4.32 | 43.0 | 2.1 | 2.14 | 7.43/.16/3.79/12.37/2.14 |

The idea came out BACKWARDS. Average trade per signal: after UP +1.20% (2021-23) / +1.63% (2024-25); after DOWN +2.03% / +2.03%. P1 is worse than 70% (PF) and 80% (return) of random whole-day thinnings; all 8 threshold/window neighbours of P1 also lose return against the champion. The reverse (DOWN better) holds in 11 of 12 random symbol halves, but the gap beats only about 87% of randomly shifted news dates, rests on 13 DOWN trades in 2021-23, and the reverse tilt adds 0.1 PF while giving up return. Most champion signals (173 of 189) have some news day in the prior quarter, so "none" says nothing.
Variants this run: 16 (6 planned, 2 post-hoc tilts, 8 neighbours), after 219 earlier runs.
Verdict: REJECTED; nothing added to challenger.py, 2026 not opened, live files untouched. Practical point: do not add a "skip stocks with recent bad news" rule; on this sample it would have removed some of the better dips. Limits: news days are guessed from price and volume (no direction of the actual news), survivor universe, small DOWN sample. Test: tests/test_lab_newsdir.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: web idea (A).

## 2026-12-14 (run 221) - MULTI-ASSET DAILY PULLBACK with a 1-day hold, as a second sleeve (web idea; new, not in the log before). Script: lab_mapull.py
Source: https://quantpedia.com/testing-an-ai-assisted-research-workflow-for-multi-asset-pullback-strategy-discovery/ (fetched; SPY/EEM/IEF/FXE/GLD/DBC 2006-2025, claims Sharpe 0.95 for the 2-day version, recommends 3-day; unverified, no costs mentioned on the page as read).
Rules (fixed before the first run): close > SMA200 and 3 down closes in a row (P1, source's pick), 2 down closes (V2) or RSI2 < 20 (V3) -> buy at that close, sell at the next close; active assets share the sleeve equally. PROXY UNIVERSE: the cache has no EEM, FXE or DBC, so SPY, IWM, IEF, UUP, GLD, XLE (UUP is roughly the opposite of FXE). Price-only bars. 2021-05-20 to 2025-12-31, 2026 sealed and NOT opened.

| trades, 0.05% slip per side | n | win % | PF | avg % | 2025 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|
| P1 3 down days | 328 | 50.6 | 0.90 | -0.044 | 1.04 | 0.80/0.83/0.95/0.94/1.04 |
| V2 2 down days | 802 | 49.5 | 0.81 | -0.086 | 1.20 | 0.74/0.64/0.71/0.90/1.20 |
| V3 RSI2<20 | 739 | 48.3 | 0.78 | -0.098 | 1.33 | 0.75/0.58/0.74/0.76/1.33 |
| P1 with no costs at all | 328 | 55.8 | 1.14 | +0.056 | 1.39 | 0.96/0.99/1.24/1.30/1.39 |

| daily book (last 12 months = 2025) | return % | max DD % | Sharpe | 2025 return % |
|---|---|---|---|---|
| champion alone (marked to market, 189 trades) | 44.1 | 3.1 | 1.86 | 6.1 |
| sleeve P1 alone, 0.05% slip / 0.01% slip | 1.5 / 16.2 | 12.0 / 10.9 | 0.08 / 0.43 | 4.1 / 6.7 |
| champion + 25% P1 / 50% / 100% of idle cash, 0.05% | 45.0 / 45.2 / 41.9 | 3.9 / 6.2 / 11.9 | 1.61 / 1.29 / 0.86 | 7.2 / 8.2 / 8.8 |
| champion + 50% P1, 0.01% slip | 55.3 | 5.9 | 1.51 | 9.6 |
| champion + 50% V2 / V3, 0.05% slip | 34.5 / 27.0 | 10.2 / 14.8 | 0.87 / 0.70 | 13.2 / 11.6 |
Monthly correlation with the champion: 0.10-0.15.

Checks: the pattern itself does a little better than chance (P1 avg trade beats 73%, sleeve return 92% of 1000 same-count random days above SMA200), but the edge is a few hundredths of a percent per day and a 1-day hold pays the spread every time. 0.01% slip gives PF 1.09. Per asset, XLE (-0.16%) and IWM (-0.18%) lose, UUP and GLD gain about 0.1%. POST HOC (holding longer was not pre-set): hold 5 gives P1 PF 1.31, but 2023 0.66 and 2022 0.99; not pursued.
Variants this run: 3 pre-set plus 12 cost, filter and hold checks, after 220 earlier runs.
Verdict: REJECTED. No year before 2025 is above PF 1 after costs; combining it lowers Sharpe at every size. Not added to challenger.py, live files untouched. Limits: proxy assets and only 4.6 years, so this does not refute the source's 2006-2025 claim on its own universe. Test: tests/test_lab_mapull.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-14 (run 222) - EARNINGS SEASON: do the champion's dips pay differently while most companies are reporting? (own idea, calendar only; not in the log before). Script: lab_eseason.py
No web source (own idea; run 221 was web). Season fixed before the first run: Jan/Apr/Jul/Oct 11th to the 20th of the next month (about 44% of the year). Guess: in-season dips are more often news and keep falling. Chosen on the long sample first (498 S&P 500 stocks 1990-2015, run 208's close-only proxy, FULL champion filters, unseen years 1995-2002 + 2008-15), then the price cache 2021-25 (2026 sealed, not opened). Confirmation bar, pre-set: same sign in all 3 exit proxies, larger gap than 90% of 91 shifted calendars in at least 2, higher tilted-portfolio PF in 3 of 4 unseen periods.

| long sample, unseen signals (3428) | in season: n / win % / PF / avg % | off season: n / win % / PF / avg % | gap | beats shifted calendars |
|---|---|---|---|---|
| exit proxy max2 | 1424 / 70.7 / 1.94 / 1.06 | 2004 / 77.4 / 2.84 / 1.33 | -0.27 | 77% |
| half_atr | 1424 / 69.7 / 2.00 / 1.10 | 2004 / 73.8 / 2.59 / 1.25 | -0.15 | 49% |
| sma5 | 1424 / 70.2 / 2.02 / 1.22 | 2004 / 76.0 / 2.95 / 1.53 | -0.31 | 70% |

| long sample portfolio 1990-2015, max2 (10% x 12, 4/day) | trades | win % | PF | sum of 10% trades, % | PF 1995-99 / 2000-02 / 2008-09 / 2010-15 |
|---|---|---|---|---|---|
| flat | 2714 | 71.0 | 1.89 | 242.5 | 2.17 / 1.86 / 1.74 / 2.24 |
| P1 1.25x off, 0.75x in | 2714 | 71.0 | 1.97 | 261.7 | 2.26 / 1.76 / 1.80 / 2.46 |
| V2 skip in-season | 1571 | 73.3 | 2.23 | 163.0 | 2.54 / 1.52 / 1.93 / 3.44 |
| V3 only in-season | 1184 | 68.0 | 1.60 | 85.6 | 1.87 / 2.41 / 1.30 / 1.63 |

| price cache 2021-25, real champion, flat size (no live tilt) | trades | win % | PF | sum % | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|
| flat | 189 | 76.7 | 3.46 | 33.1 | 4.11/.12/2.27/12.06/1.97 |
| P1 1.25x off, 0.75x in | 189 | 76.7 | 3.47 | 34.6 | 3.93/.12/1.93/11.58/2.26 |
| V2 skip in-season | 124 | 76.6 | 3.22 | 19.1 | 3.58/.12/1.30/10.53/2.68 |
| V3 only in-season | 68 | 76.5 | 3.43 | 13.5 | 5.63/-/6.49/15.52/1.17 |

Cache signals: in season n=85 win 80.0 PF 3.57 avg +1.91 vs off season n=217 76.5 / 2.81 / +1.38: the OPPOSITE sign (+0.53, larger than only 36% of shifted calendars). Last 12 months here = 2025, where off-season was better (V2 2.68 vs 1.97).
Variants this run: 4 size/filter rules on each of 2 samples, plus 91 shifted calendars as the null, after 221 earlier runs.
Verdict: REJECTED. A small off-season advantage on 1990-2015 is no larger than many arbitrary calendar windows give, and it reverses on 2021-25. Not added to challenger.py, live files untouched. Limits: close-only proxy and survivor universe on the long sample; no real report dates, and the proxy does not apply the live rule that avoids holding into a report. Test: tests/test_lab_eseason.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: web idea (A).

## 2026-12-15 (run 223) - NEW 52-WEEK HIGHS vs NEW LOWS (High-Low Index) as a market state for champion dips (web idea; not in the log before). Script: lab_hilo.py
Source: https://chartschool.stockcharts.com/table-of-contents/market-indicators/high-low-index (indicator definition and reading rules; no backtest or performance claim on the page as read).
Rules (fixed before the first run): RHP = new highs / (highs + lows) among the tested stocks, a high/low = close beyond the previous 252 closes; HLI = 10-day average. P1 size 1.25x if HLI>=50 else 0.75x (the page: favour oversold signals above 50); V2 skip HLI<50; V3 skip HLI<30; V4 only HLI<50; V5 1.25x if HLI > its 20-day average. Confirmation bar: same sign of the gap in all 3 exit proxies, larger than 90% of circularly shifted state series in 2, higher tilted PF in 3 of 4 unseen periods.

| long sample 1990-2015, unseen-year signals (3428), max2 exit | on: n / win % / PF / avg % | off: n / win % / PF / avg % | gap | beats shifts (max2 / half_atr / sma5) |
|---|---|---|---|---|
| HLI>=50 | 3295 / 74.7 / 2.42 / 1.23 | 133 / 73.7 / 1.61 / 0.98 | +0.25 | 40 / 41 / 26% |
| HLI rising | 1351 / 73.1 / 2.12 / 0.99 | 2077 / 75.7 / 2.53 / 1.37 | -0.37 | 75 / 77 / 78% |
| HLI<30 (V3's cut) | 14 / 71.4 / 0.36 / -3.69 | 3414 / 74.7 / 2.42 / 1.24 | -4.93 | 100 / 100 / 100% |

| long-sample portfolio 1990-2015, max2 (10% x 12, 4/day) | trades | win % | PF | sum of 10% trades, % | PF 1990-94 / 95-99 / 2000-02 / 03-07 / 08-09 / 10-15 |
|---|---|---|---|---|---|
| flat champion | 2714 | 71.0 | 1.89 | 242.5 | 1.81/2.17/1.86/1.40/1.74/2.24 |
| P1 (size-weighted) | 2714 | 71.0 | 1.89 | 299.9 | 1.82/2.22/1.78/1.40/1.74/2.24 |
| V2 skip <50 | 2639 | 70.9 | 1.91 | 236.3 | 1.83/2.31/1.64/1.39/1.74/2.25 |
| V3 skip <30 | 2702 | 71.0 | 1.91 | 244.8 | 1.81/2.27/1.85/1.40/1.74/2.24 |
| V5 rising tilt | 2714 | 71.0 | 1.92 | 239.8 | 1.84/2.29/1.74/1.41/1.61/2.30 |

| price cache, real champion 2021-09 to 2025, live size tilt | trades | win % | PF | sum % | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|
| champion | 171 | 76.6 | 4.37 | 35.8 | 68.75/0.20/3.95/12.19/2.02 |
| P1 (size-weighted) | 171 | 76.6 | 4.41 | 44.5 | 68.75/0.20/4.14/12.20/2.02 |
| V2 skip <50 | 165 | 77.6 | 4.48 | 35.3 | 68.75/0.20/4.48/12.23/2.02 |
| V3 skip <30 | 171 | 76.6 | 4.37 | 35.8 | no signal ever fell below 30 |
| V5 rising tilt | 171 | 76.6 | 3.92 | 32.1 | 69.43/0.20/4.61/11.88/1.62 |

Reading: the champion's own filters (SPY above its 200-day, stock in an uptrend) already leave about 96% of signals on HLI>=50 days, so P1 is mostly just 1.2x more size (its higher sum is exposure; PF is unchanged). The 14 signals with HLI<30 lost heavily, but they are 0.4% of the sample, never happened on the cache, and skipping them moves portfolio PF by 0.02-0.03.
Variants this run: 5 pre-set rules on 2 samples (plus the mirror control), after 222 earlier runs.
Verdict: REJECTED. No flag clears the shift-null bar. Not added to challenger.py, live files untouched. Limits: close-only proxy and survivor universe on the long sample (new lows are undercounted); cache states start 2021-09 (26 earlier champion signals left out of every row), 2026 sealed and not opened. Data note: SPY has one stray cached bar dated 2018-11-01 before its history starts 2020-07-27. Test: tests/test_lab_hilo.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-15 (run 224) - SECTOR TRACK RECORD: do champion dips pay more in the sectors where dips have been paying lately? (own idea; not in the log before). Script: lab_sectorrec.py
No web source (own idea; run 223 was web). Run 45 looked at a stock's own earlier signals and run 181 at the whole universe; this is the sector level.
Rules (fixed before the first run): record = average closed trade of the plain uptrend dips (trigger + SPY>200d only) of the signal's sector over the prior 3 years, minus the same average over all sectors; at least 30 trades, else neutral. P1 size 1.25x if record>0 else 0.75x; V2 skip record<0; V3 only record<0; V4 skip if the sector's own average<0; V5 / V6 = P1 with 5 / 1 years. Long sample first (498 S&P 500 stocks 1990-2015, close-only proxy, GICS sectors), then the cache 2021-25 (live ETF buckets). Confirmation bar, pre-set: same sign in all 3 exit proxies, gap larger than 90% of sector-label permutations in at least 2, P1 raises portfolio PF in at least 3 of 4 unseen periods.

| long sample, unseen signals (3428) | rec>0: n / win % / PF / avg % | rec<=0: n / win % / PF / avg % | gap | beats permutations |
|---|---|---|---|---|
| exit proxy max2 | 1834 / 75.2 / 2.30 / 1.28 | 1590 / 74.0 / 2.46 / 1.15 | +0.14 | 72% |
| half_atr | 1824 / 72.4 / 2.25 / 1.24 | 1600 / 71.8 / 2.36 / 1.14 | +0.10 | 58% |
| sma5 | 1865 / 73.2 / 2.33 / 1.43 | 1559 / 74.1 / 2.68 / 1.37 | +0.06 | 66% |

Year-to-year correlation of a sector's relative dip result: +0.04 / 0.00 / +0.02 (182 sector-years). Nothing to carry forward.

| long-sample portfolio 1990-2015, max2 (10% x 12, 4/day) | trades | win % | PF | sum of 10% trades, % | PF 1990-94 / 95-99 / 2000-02 / 03-07 / 08-09 / 10-15 |
|---|---|---|---|---|---|
| flat | 2714 | 71.0 | 1.89 | 242.5 | 1.81/2.17/1.86/1.40/1.74/2.24 |
| P1 1.25x / 0.75x | 2714 | 71.0 | 1.85 | 250.5 | 1.79/2.10/1.87/1.38/1.61/2.24 |
| V2 skip rec<0 | 1707 | 70.8 | 1.74 | 139.6 | 1.72/1.94/2.06/1.35/1.33/1.98 |
| V3 only rec<0 | 1142 | 71.6 | 2.17 | 114.2 | 1.88/2.49/2.01/1.74/3.29/2.29 |
| V4 skip sector avg<0 | 2684 | 71.1 | 1.88 | 239.3 | 1.80/2.17/1.86/1.40/1.87/2.15 |
| V5 P1, 5 years | 2714 | 71.0 | 1.81 | 243.1 | 1.68/2.12/1.85/1.32/1.73/2.20 |
| V6 P1, 1 year | 2714 | 71.0 | 1.87 | 250.3 | 1.76/2.18/1.94/1.39/1.76/2.18 |

| price cache 2021-25, champion with live size tilt (last 12 months = 2025) | trades | win % | PF | ret % | DD % | 2025 PF | PF 2021/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| champion | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 7.63/.20/3.95/12.19/2.02 |
| P1, multipliers not re-clipped | 189 | 76.7 | 4.78 | 54.0 | 2.2 | 2.48 | 7.80/.17/4.02/13.81/2.48 |
| V2 skip rec<0 | 141 | 78.0 | 4.61 | 34.3 | 1.8 | 3.60 | 3.94/.12/2.63/22.36/3.60 |
| V3 only rec<0 | 50 | 72.0 | 1.68 | 3.6 | 2.3 | 0.87 | -/-/0.70/5.04/0.87 |
| V4 skip sector avg<0 | 164 | 77.4 | 4.03 | 37.4 | 2.3 | 2.97 | 3.94/.12/2.21/12.98/2.97 |
| V5 P1, 5 years | 189 | 76.7 | 4.80 | 54.1 | 2.2 | 2.47 | 7.80/.17/4.02/14.69/2.47 |
| V6 P1, 1 year | 189 | 76.7 | 4.47 | 49.8 | 2.2 | 2.16 | 7.80/.17/3.66/12.18/2.16 |
| P1 clipped to the live 0.5-1.5x (the form live could use) | 189 | 76.7 | 4.54 | 48.5 | 1.9 | 2.39 | 7.55/.17/3.71/12.78/2.39 |

ONE-TIME 2026 CHECK of the frozen P1 (clipped): champion PF 4.09 / ret 15.8 / DD 1.1 vs P1 4.18 / 17.1 / 1.2 (65 trades). Flat-size signals in 2026: rec>0 n=47 win 80.9 PF 5.20 avg +3.31, rec<=0 n=43 win 69.8 PF 1.77 avg +0.57. Full window to 12-11-2026: champion PF 4.17 / ret 68.0 / last 12m 4.57, P1 clipped 4.42 / 73.7 / 4.77, but better in only 3 of 5 non-2022 years (lower in 2021 and 2023).

Reading: on 2021-26 strong sectors did stay stronger for dips; on 26 years of 1990-2015 they did not (no persistence, P1 lowers PF, the reverse filter has the highest PF). That is what a few years of one dominant sector trend can look like. The unclipped P1 beats the champion on the cache on every criterion, but it can size beyond the live 1.5x cap and the clipped form misses the year rule.
Variants this run: 7 rules (6 pre-set plus the clipped P1) on 2 samples, 3 windows of permutations, after 223 earlier runs.
Verdict: REJECTED as a promotion candidate (pre-set long-sample bar failed; clipped form misses the year rule). Not added to challenger.py, live files untouched. WATCH only: `python3 lab_sectorrec.py 2026` re-reads the frozen rule; do not retune the window or threshold. Limits: close-only proxy and survivor universe on the long sample; sector definitions differ between the two samples; cache records start 2021 and are thin early (82 of 302 signals have no record). Test: tests/test_lab_sectorrec.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: web idea (A).

## 2026-12-15 (daily round, not a numbered run) - SECTOR GATE WHEN THE INDEX GATE IS OFF (own idea). Script: lab_secgate.py
Question: while SPY is at or below its 200d average the champion takes nothing (the case now). Do its other filters still work for stocks whose sector is above its own 200d average? Rules and pass bar fixed before the first run (see the script header). Long sample: 498 S&P 500 stocks 1990-2015, close-only proxy, equal-weight GICS sector indexes, unseen years. Cache: 2021-25 with the real sector ETFs, flat size, 2026 sealed and not opened.

| added gate-off signals, PF / n | long max2 | long half_atr | long sma5 | cache 2021-25 |
|---|---|---|---|---|
| all gate-off | 1.71 / 1268 | 1.62 / 1268 | 1.78 / 1268 | 0.57 / 64 |
| P1 sector>200d | 1.79 / 873 | 1.72 / 873 | 1.86 / 873 | 0.48 / 45 |
| V3 sector<=200d (control) | 1.55 / 395 | 1.43 / 395 | 1.63 / 395 | 1.02 / 19 |

| portfolio PF (trade sum %), unseen years | long max2 | long half_atr | long sma5 | cache 2021-25 |
|---|---|---|---|---|
| champion (index gate) | 2.12 (162) | 2.05 (159) | 2.09 (173) | 3.46 (33) |
| champion + P1 | 2.05 (198) | 1.89 (180) | 1.97 (204) | 2.56 (30) |

Reading: on 1990-2015, dips in uptrending sectors with the index gate off were profitable and a bit better than in weak sectors, but still worse per trade than gate-on dips: adding them raises the trade sum and lowers PF. On the price cache they lost, and the order of P1 and control reversed (mostly 2022). V2 (sector also stronger than the index) is about the same as P1.
Verdict: REJECTED (portfolio PF lower than the champion in all 3 exit proxies; P1 loses on the cache). The SPY>200d gate stays. Not added to challenger.py. 3 added-signal rules, on 2 samples. Limits: close-only proxy and survivor universe on the long sample; 64 gate-off signals on the cache is very few. Test: tests/test_lab_secgate.py.

## 2026-12-15 (run 225) - web check, no new backtest (duplicates / paywalled)
Searches: Quantpedia / Substack mean-reversion strategy write-ups 2026; short-term reversal conditioned on market volume or retail order imbalance. Pages read: https://delphicalpha.substack.com/p/us-equity-cross-sectional-mean-reversion (always-invested long-loser / short-winner daily rank; results paywalled; same family as run 50 and the no-filter bottom-k rank, and it is a market-neutral long/short, which has never been proven here), https://algotr.substack.com/p/the-mean-reversion-portfolio-that (RSI2 + Turnaround Tuesday + IBS + %B on index futures; rules and yearly results not shown; every part is covered by runs 4, 30, lab_dow and lab_pctb). Also seen: https://backtest.substack.com/p/buying-weakness-on-the-nasdaq-100 (run 217), https://strategyquant.com/blog/larry-connors-double-7-strategy-tested-on-spy-and-8-other-markets/ (lab_double7.py). Retail order imbalance papers (Boehmer et al. and follow-ups) need TAQ / off-exchange data, not testable on daily bars.
Verdict: nothing new to test; another variant would only add selection bias after 224 runs. No change to challenger.py or live files.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-15 (run 226) - US PRESIDENTIAL-CYCLE YEAR as a calendar conditioner of the champion's dips (own idea; not in the log before, grep for presidential/cycle found nothing). Script: lab_precycle.py
No web source (own idea; run 225 was a web check). Calendar only, so it is knowable in advance.
Rules (fixed before the first run): cycle year = ((year-1)%4)+1, 1993/1997/.../2021 = year 1 (inauguration), year 2 = midterm (literature: weakest). P1 size 0.75x in year 2 else 1.25x; V2 skip year 2; V3 only years 3-4; mirror tilt as control. Long sample first (498 S&P 500 stocks 1990-2015, close-only proxy, 3 exit proxies), then the cache 2021-25 (2026 sealed). Bar: same sign of the gap in all 3 proxies, year 2 the weakest of the 4 years in at least 2 proxies, P1 raises portfolio PF in at least 3 of 4 unseen periods.

| long sample, unseen signals (3428), PF (avg trade %) by cycle year | yr1 | yr2 (midterm) | yr3 | yr4 (election) |
|---|---|---|---|---|
| max2 | 2.35 (1.14) | 2.30 (1.21) | 2.06 (1.10) | 3.01 (1.51) |
| half_atr | 2.13 (1.08) | 2.18 (1.09) | 2.19 (1.16) | 2.88 (1.50) |
| sma5 | 2.48 (1.36) | 2.37 (1.34) | 2.05 (1.16) | 3.29 (1.83) |

Year 2 minus other years, avg trade: -0.01 / -0.13 / -0.08 points (max2 / half_atr / sma5): same sign but tiny. Year 2 is never the weakest year (year 3 is on max2 and sma5, year 1 on half_atr); the only standout is year 4 (election year).

| long-sample portfolio (10% x 12, 4/day), max2 | trades | PF | sum % | PF 1990-94 / 95-99 / 2000-02 / 03-07 / 08-09 / 10-15 |
|---|---|---|---|---|
| flat champion | 2714 | 1.89 | 242.5 | 1.81/2.17/1.86/1.40/1.74/2.24 |
| P1 (0.75x yr2) | 2714 | 1.90 | 281.9 | 1.87/2.20/1.87/1.41/1.74/2.14 |
| V2 skip yr2 | 2173 | 1.92 | 200.3 | 1.97/2.26/1.87/1.42/1.74/1.95 |
| V3 only yrs 3-4 | 1522 | 1.84 | 134.2 | 2.00/2.19/1.87/1.22/-/1.77 |

Price cache 2021-25 (real OHLC champion, 302 raw signals): year 2 = only 4 trades (2022), so no information; year 4 (2024) PF 13.6 is a single year already known to be strong (2024 PF 12.06 in the champion table). P1 PF 3.50 vs 3.46 flat on 189 portfolio trades, same ordering of years.
Reading: P1 improves unseen-period PF in 2 of 4 (95-99, 2000-02), ties 08-09 and loses 10-15, so it fails the 3-of-4 bar; its higher "sum" is just 1.2x more average size. Year 2 is not the weak year here. The election-year strength is a post hoc observation from 6 election years (1992-2012) and 1 on the cache; not a hypothesis fixed in advance, so not acted on and not tested further (would add selection bias).
Variants this run: 3 rules + 1 mirror control on 2 samples, after 225 earlier runs.
Verdict: REJECTED. Not added to challenger.py, live files untouched. Limits: survivor universe and close-only proxy on the long sample; only 6 full cycles; cache has one midterm year. Test: tests/test_lab_precycle.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: web idea (A).

## 2026-12-15 (run 227) - web check, no new backtest (duplicate found)
Search: short-term reversal strategy research 2026 on daily bars. New-looking hit: https://www.nber.org/papers/w35840 (Asymmetric Idiosyncratic Reversal: residual shocks reverse, negative ones faster than positive; abstract only). Already tested in run 39 (lab_resz.py) and the regression-z filter built from it is live; also runs 14 and 30. Other hits (Delphic Alpha cross-sectional mean reversion, Alpha Architect daily stock returns, PyQuant News monthly lab, theses on reversal) are the long/short rank family (runs 50, 225), not testable or untested-new on daily bars.
Verdict: nothing new to test; another variant after 226 runs would mostly add selection bias. No change to challenger.py or live files.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-15 (run 228) - BOLLINGER BANDWIDTH REGIME (squeeze vs wide bands) as a conditioner of the champion's dips (own idea; grep for bandwidth/squeeze found nothing). Script: lab_bbw.py
No web source. Feature at the signal bar (signal day excluded): bw = std20/mean20 of closes; bwp = percentile of the latest bw within the previous 120 values. Rules fixed before the first run: 4 skip rules (skip low third / high third / low half / high half of bwp) picked on 2021-23 PF, confirmed on 2024-25, then the early pick as a 1.25x/0.75x tilt clipped with the live tilt. 2026 not used for the choice. Same simulator as the champion (10% x 12, 4/day).

| book (396 raw, 253 taken) | trades | win % | PF | return % | max DD % | last 12m PF | PF per year |
|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 21 7.63 / 22 0.20 / 23 3.95 / 24 12.19 / 25 2.02 / 26 4.05 |
| bucket low third bwp | 105 | 78.1 | 3.56 | 23.5 | 2.4 | 1.52 | 10.6 / - / 12.0 / 28.9 / 0.85 / 1.21 |
| bucket mid | 99 | 78.8 | 4.57 | 24.2 | 2.3 | 9.31 | 12.9 / - / 0.72 / 6.88 / 4.75 / 9.27 |
| bucket high third | 85 | 69.4 | 2.77 | 13.9 | 1.3 | 4.56 | 4.7 / 0.20 / 1.03 / 7.19 / 0.69 / 4.36 |
| skip high half (early pick, PF 5.64 in 21-23) | 146 | 80.8 | 4.35 | 39.6 | 2.4 | 3.36 | 9.8 / - / 4.4 / 29.6 / 1.69 / 3.13 |
| tilt 1.25/0.75 on the pick | 253 | 76.3 | 4.04 | 64.4 | 3.0 | 3.89 | 7.7 / 0.20 / 4.41 / 13.6 / 1.89 / 3.48 |

Reading: no monotonic pattern (low third PF 3.56, middle 4.57, high 2.77; the high third is weakest by a little, the low third has a 2025-26 collapse). Every skip rule cuts return by 25-65% for a small, unstable PF change; the early pick keeps PF but 2025 and the last 12 months are worse than the champion. The tilt lowers PF (4.04 vs 4.17), last-12m PF (3.89 vs 4.52) and return (64 vs 68).
Variants this run: 4 skip rules + 1 tilt = 5, after 227 earlier runs; the best looking one is not discounted into a win.
Verdict: REJECTED. Not added to challenger.py, live files untouched. Limits: 253 portfolio trades; 2022 has 1 trade. Test: tests/test_lab_bbw.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: web idea (A).

## 2026-12-15 (run 229) - web check, no new backtest (duplicates found)
Searches: daily-bar short-term mean-reversion write-ups 2026; Quantpedia 2026 overnight / intraday / skewness hits. Pages read: https://arxiv.org/pdf/2511.12490 (drift-regime reversal factor: share of up days in 63 sessions > 60%; long/short market-neutral, survivor universe, paper's own claims untrusted) and https://algotr.substack.com/p/this-simple-2009-strategy-still-wins (Connors/Alvarez 2009 ETF mean reversion on ES/TY futures; no rules given on the page). Other hits: https://quantreturns.substack.com/p/overnight-mean-reversion (overnight family, runs lab_ovnrev / lab_ovnintra), https://quantifiedstrategies.substack.com/p/new-low-trading-strategy (N-day-low family), https://backtest.substack.com/p/buying-weakness-on-the-nasdaq-100 (run 217).
Already tested: the drift-regime up-day share is run 160 (and runs 68/70, 60d up-day share); the Connors-style pullback and N-day-low rules are the champion's own family.
Verdict: nothing new to test; another variant after 228 runs would mostly add selection bias. No change to challenger.py or live files.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-15 (run 230) - VORTEX INDICATOR direction (VI+ minus VI-, 14 bars) as a conditioner of the champion's dips (own idea; grep for vortex found nothing). Script: lab_vortex.py
No web source. Feature at the signal bar (signal day excluded): vd = (VI+ - VI-) over the 14 bars before the signal. Rules fixed before the first run: 4 skip rules (lowest/highest third, lowest/highest half of vd), pick on 2021-23 PF, confirm on 2024-25, then the early pick as a 1.25x/0.75x tilt clipped with the live tilt. 2026 not used for the choice. Same simulator as the champion (10% x 12, 4/day).

| book (396 raw, 253 taken) | trades | win % | PF | return % | max DD % | last 12m PF | PF per year |
|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 21 7.63 / 22 0.20 / 23 3.95 / 24 12.19 / 25 2.02 / 26 4.05 |
| bucket low third vd | 106 | 83.0 | 5.80 | 24.4 | 1.2 | 3.43 | 34.6 / - / 8.5 / 14.5 / 4.0 / 3.1 |
| bucket mid | 110 | 75.5 | 2.67 | 23.4 | 4.4 | 3.62 | 21.2 / - / 1.25 / 14.5 / 1.0 / 3.0 |
| bucket high third | 102 | 71.6 | 2.90 | 14.7 | 1.9 | 8.43 | 2.8 / 0.0 / 0.8 / 9.7 / 1.2 / 7.7 |
| skip high half (early pick, PF 6.52 in 21-23) | 149 | 78.5 | 3.78 | 33.1 | 1.9 | 2.66 | 20.5 / - / 4.2 / 7.3 / 2.7 / 2.2 |
| tilt 1.25/0.75 on the pick | 253 | 76.3 | 4.25 | 64.1 | 1.8 | 4.00 | 8.1 / 0.2 / 4.5 / 11.0 / 2.3 / 3.5 |

Reading: no monotonic pattern (low third PF 5.8, mid 2.67, high 2.9; the middle is weakest and the high third has the best last 12 months), so there is no stable direction. The early-picked skip rule loses 51% of the return and its last-12m PF falls to 2.66 vs 4.52; the tilt gives PF 4.25 vs 4.17 but return 64 vs 68 and last-12m PF 4.00 vs 4.52, so it fails the bar. Its small drawdown gain is within noise on 253 trades.
Variants this run: 4 skip rules + 1 tilt = 5, after 229 earlier runs.
Verdict: REJECTED. Not added to challenger.py, live files untouched. Limits: 253 portfolio trades; 2022 has 1 trade. Test: tests/test_lab_vortex.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: web idea (A).

## 2026-12-16 (run 231) - EARNINGS-CALENDAR (month-of-quarter) SEASONALITY: SPY timing sleeve and conditioner of champion dips (web idea; grep for newsy / month of the quarter found nothing). Script: lab_newsy.py
Sources: https://www.nber.org/papers/w35753 (repetitive months Feb/May/Aug/Nov negatively predict the next newsy month Jan/Apr/Jul/Oct; newsy months positively predict the next repetitive month; 1926-2024) and https://quantpedia.com/earnings-calendar-seasonality-in-spy-which-month-of-the-quarter-to-own/ (SPY composites, gross of costs, vendor-sponsored).
Rules fixed before the first run (completed months only, 0.05% per switch, cash 0%): paper = hold a newsy month if the previous repetitive month < 0, a repetitive month if this quarter's newsy month > 0; comp1 = newsy month if last quarter's newsy month > 0, repetitive as paper; comp4 = every newsy month, repetitive after positive newsy, December after positive November. 2026 not computed for the sleeve. Index 1991-2018 = S&P 500 closes from the skfolio wheel (no dividends); 2019-25 = cached SPY. Not out-of-sample for the paper, whose sample covers these years.

| SPY/index sleeve | invested | CAGR % | max DD % | Sharpe | held minus skipped months, %/month (shuffle p) |
|---|---|---|---|---|---|
| index 1991-2018 buy & hold | 100% | 7.51 | 52.6 | 0.59 | - |
| paper | 34% | 3.71 | 13.8 | 0.49 | +0.55 (0.13) |
| comp1 | 44% | 4.46 | 17.5 | 0.57 | +0.48 (0.23) |
| comp4 | 61% | 6.44 | 30.3 | 0.64 | +1.25 (0.13) |
| SPY 2019-2025 buy & hold | 100% | 18.21 | 24.8 | 1.05 | - |
| paper | 30% | 0.97 | 18.1 | 0.16 | -3.43 (0.97) |
| comp1 | 41% | 5.17 | 10.0 | 0.65 | -2.95 (0.94) |
| comp4 | 62% | 10.60 | 14.4 | 0.81 | -2.89 (0.97) |

The index gap is positive only from 2000-09 (paper +1.35, comp1 +1.36); it was negative in 1991-99 (-0.63 / -0.52).

| champion (396 raw signals, 253 taken) | trades | win % | PF | return % | max DD % | last 12m PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 7.63/0.20/3.95/12.19/2.02/4.05 |
| 1.25x favourable (paper) else 0.75x | 253 | 76.3 | 4.05 | 57.0 | 1.8 | 4.27 | 7.07/0.20/3.96/12.53/2.07/3.87 |
| 1.25x favourable (comp1) else 0.75x | 253 | 76.3 | 4.21 | 64.9 | 1.8 | 4.00 | 8.08/0.20/3.96/12.83/2.24/3.64 |

Reading: on 2019-2025 the sign is inverted (the months the rules skip were much better than the ones they hold), and the older gap is not significant. As a champion size rule both lose return and last-12-month PF; the lower drawdown is mostly from smaller average size.
Variants this run: 3 timing rules + 2 tilts = 5 (plus favourable/other bucket views), after 230 earlier runs.
Verdict: REJECTED. Not added to challenger.py, live files untouched. Test: tests/test_lab_newsy.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-16 (run 232) - COSKEWNESS with SPY as a conditioner of the champion's dips (own idea; grep for coskew found nothing). Script: lab_coskew.py
No web source. Feature at the signal bar (signal day excluded): standardised coskewness of the stock's market-model residual with squared demeaned SPY returns over the previous 126 days. Rules fixed before the first run: 4 skip rules (lowest/highest third, lowest/highest half), pick on 2021-23 PF, confirm on 2024-25, then the early pick as a 1.25x/0.75x tilt clipped with the live tilt. 2026 not used for the choice. Same simulator as the champion (10% x 12, 4/day). Cache ends 2026-12-02.

| book (396 raw, 253 taken) | trades | win % | PF | return % | max DD % | last 12m PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 7.63/0.20/3.95/12.19/2.02/4.05 |
| bucket low third | 89 | 71.9 | 3.60 | 19.5 | 2.2 | 4.76 | 6.4/-/2.55/7.1/2.5/4.1 |
| bucket mid | 90 | 72.2 | 2.36 | 11.6 | 2.4 | 1.87 | 9.0/0.0/1.07/21.7/0.73/1.69 |
| bucket high third | 102 | 83.3 | 6.42 | 30.5 | 1.8 | 7.15 | 40.4/-/3.13/13.6/5.6/6.4 |
| skip low half (early pick, PF 7.04 in 21-23; 24-25 4.09 vs 3.95 all) | 137 | 78.8 | 4.38 | 33.9 | 2.4 | 3.54 | 133.6/0.43/4.5/13.3/1.44/3.25 |
| tilt 1.25/0.75 on the pick | 253 | 76.3 | 3.99 | 62.2 | 3.0 | 4.41 | 8.2/0.25/3.5/12.2/1.78/3.97 |

Reading: the early pick does not hold up. It halves the return, lowers last-12m PF (3.54 vs 4.52), and the tilt is worse than the champion on PF, return and drawdown. The high-coskew third looks strong in every year, but that view was not one of the registered choices (the registered rule that removes it does hurt), the pattern is not monotonic (middle third is the weakest), and it was seen after the fact, so it is not evidence to act on.
Variants this run: 4 skip rules + 1 tilt = 5, after 231 earlier runs.
Verdict: REJECTED. Not added to challenger.py, live files untouched. Test: tests/test_lab_coskew.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: web idea (A).

## 2026-12-16 (run 233) - ARMS INDEX (TRIN) from the universe's single stocks: SPY sleeve and conditioner of champion dips (web idea; grep for TRIN / arms index found nothing). Script: lab_trin.py
Sources: https://quantifiedstrategies.substack.com/p/trin-arms-index-trading-strategy (buy SPY at the close when TRIN is high, exit on a close above the prior high; no figures shown) and https://quantifiedstrategies.substack.com/p/trin-arms-index-trading-strategy-a94 (definition; rules paywalled).
Rules fixed before the first run: TRIN = (adv/decl count) / (adv/decl share volume), single stocks only. Champion: signal-day TRIN and its 10-day mean, 4 skip rules each (8), pick on 2021-23 PF, confirm 2024-25, pick as a 1.25x/0.75x tilt. SPY sleeve: enter if TRIN > 1 / 1.5 / 2, exit first close > prior high, max 10 sessions, 0.05% per side, against entering on any day. 2026 not used for any choice. TRIN history starts 2020-07; cache ends 2026-12-02.

| SPY sleeve | 2020-23 trades / PF / avg % | 2024-25 trades / PF / avg % |
|---|---|---|
| any day (baseline) | 318 / 1.08 / +0.04 | 186 / 1.43 / +0.12 |
| TRIN > 1 | 206 / 0.98 / -0.01 | 116 / 1.19 / +0.06 |
| TRIN > 1.5 | 133 / 0.98 / -0.01 | 52 / 1.60 / +0.24 |
| TRIN > 2 | 71 / 1.32 / +0.17 | 15 / 1.48 / +0.19 |

| champion book (396 raw, 253 taken) | trades | win % | PF | return % | max DD % | last 12m PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 7.63/0.20/3.95/12.19/2.02/4.05 |
| skip lowest third of day TRIN (early pick, PF 6.03 vs 4.81; 24-25 3.97 vs 3.95) | 177 | 78.0 | 4.36 | 48.5 | 3.3 | 4.44 | 8.04/0.43/5.30/27.44/1.85/3.74 |
| tilt 1.25/0.75 on the pick | 253 | 76.3 | 3.91 | 66.9 | 3.1 | 4.16 | 6.69/0.25/3.63/14.32/1.90/3.62 |

Reading: TRIN > 2 beats buying on any day in 2020-23 but on only 15 trades in 2024-25, and the milder thresholds are no better than the baseline, so there is no usable SPY edge. On the champion's dips the three day-TRIN buckets have PF 4.31 / 3.63 / 3.78 (no pattern); the early pick's edge disappears in 2024-25, cuts return by 29%, and the tilt is worse than the champion on PF, return, drawdown and last 12 months.
Variants this run: 3 sleeve thresholds + 8 skip rules + 1 tilt = 12, after 232 earlier runs.
Verdict: REJECTED. Not added to challenger.py, live files untouched. Test: tests/test_lab_trin.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-16 (run 234) - ROOM TO THE FIRST EXIT TRIGGER as a conditioner and ranking key of the champion's dips (own idea; grep for reward / upside to / distance to prior high found nothing). Script: lab_room.py
No web source. room = (signal-day high - close) / ATR14: the live exit is the first close above the prior day's high, so this is the distance to the day-1 target. Rules fixed before the first run: 4 skip rules (lowest/highest third, lowest/highest half), pick on 2021-23 PF, confirm 2024-25, the pick as a 1.25x/0.75x tilt clipped with the live tilt, and 2 ranking rules (most room / least room first instead of weakest-peer rank). 2026 not used for any choice. Same simulator as the champion (10% x 12, 4/day). Cache ends 2026-12-02.

| book (396 raw, 253 taken) | trades | win % | PF | return % | max DD % | last 12m PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 7.63/0.20/3.95/12.19/2.02/4.05 |
| bucket low third (<=0.54 ATR) | 104 | 76.9 | 2.14 | 9.0 | 2.1 | 1.43 | 5.9/0.0/1.27/23.8/1.13/1.48 |
| bucket mid | 104 | 76.9 | 3.31 | 20.5 | 3.0 | 4.68 | 16.5/-/3.55/8.7/1.08/3.92 |
| bucket high third (>0.88 ATR) | 120 | 74.2 | 4.02 | 35.4 | 3.7 | 6.37 | 8.3/0.97/3.27/11.8/1.5/5.7 |
| skip low half (early pick, PF 4.88 vs 4.81; 24-25 3.86 vs 3.95) | 158 | 75.9 | 4.75 | 49.2 | 2.8 | 7.60 | 7.9/0.97/4.03/9.6/2.13/6.5 |
| tilt 1.25/0.75 on the pick | 253 | 76.3 | 4.49 | 70.5 | 2.2 | 5.33 | 7.58/0.24/4.08/11.58/2.23/4.67 |
| same tilt, cut taken from 2021-23 only (0.726) | 253 | 76.3 | 4.44 | 69.2 | 2.2 | - | 7.58/0.24/3.78/11.49/2.23/4.67 |
| rank: most room first | 253 | 75.1 | 3.67 | 64.3 | 4.4 | 4.11 | 7.63/0.20/3.79/12.14/1.56/3.65 |
| rank: least room first | 253 | 76.3 | 4.26 | 68.6 | 2.5 | 4.97 | 7.63/0.20/3.47/14.54/2.02/4.48 |

Per signal 2021-25 (flat size), by room third: avg +1.27 / +1.53 / +1.78% and bars held 2.61 / 3.11 / 3.47. So a signal with more room earns more per trade but holds longer: per bar held it is the same (0.49 / 0.49 / 0.51%).
Random-tilt control (2000 draws, same share sized up, after the fact): the tilt's PF beats 97% and its return 99% of random tilts (by day: 97% / 99%). That is one result out of 7 variants after 233 earlier runs, so it is not significant on its own.
Verdict: REJECTED as a promotion candidate. The tilt beats the champion on PF, return, drawdown and last 12 months, but not on the year rule: worse in 2021 and 2024 with the full-sample cut, and also in 2023 with the early-only cut (better only in 2025 and 2026). The gain is small (PF +7%, return +1 to +2.5 points). The skip rule loses 28% of the return. No untouched test sample: the older long histories in lab_oos*.py have no daily highs. Not added to challenger.py, live files untouched.
Variants this run: 4 skip rules + 1 tilt + 2 ranks = 7 (the early-only cut is a robustness re-read, not a new choice). Test: tests/test_lab_room.py.
WATCH: `python3 lab_room.py` re-reads the frozen rule on later data; do not retune the cut.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: web idea (A).

## 2026-12-16 (run 235) - WTI CRUDE FUTURES EXPIRY days: SPY / energy short sleeve and conditioner of champion dips (web idea; grep for crude / futures expiration found nothing). Script: lab_oilexp.py
Source: https://quantpedia.com/crude-oil-futures-expiration/ (short USO and SPY on expiry day D and D+1; gross of costs; SPY sample from 1998). USO is not in the cache, so only SPY, XLE and energy stocks were tested.
Rules fixed before the first run (2026 sealed for every choice): D = 3 sessions before the last session on or before the 25th. Sleeve: short close D-1 to close D+1, 0.05% per side; control = the same window at offsets -10..+10 (rank 1 = best short). Champion (entries at the close of D-1 or D): skip them; 0.75x them / 1.25x others clipped with the live tilt; skip energy-sector ones only.

| short D..D+1 sleeve | trades | win % | PF | avg % per trade | rank of 21 offsets |
|---|---|---|---|---|---|
| S&P index 1990-97 (unseen by the paper) | 96 | 49.0 | 1.01 | +0.005 | 3 |
| S&P index 1998-2009 | 144 | 53.5 | 1.30 | +0.179 | 3 |
| S&P index 2010-18 | 108 | 40.7 | 1.11 | +0.050 | 2 |
| SPY 2020-23 | 41 | 46.3 | 0.91 | -0.060 | 6 |
| SPY 2024-25 | 24 | 41.7 | 0.50 | -0.327 | 11 |
| XLE 2020-23 / 2024-25 | 41 / 24 | 51.2 / 41.7 | 0.89 / 1.01 | -0.124 / +0.004 | 5 / 5 |
| 8 energy stocks 2020-23 / 2024-25 | 41 / 24 | 51.2 / 45.8 | 0.79 / 1.08 | -0.283 / +0.055 | 8 / 6 |

| champion book (396 raw signals) | trades | win % | PF | return % | max DD % | last 12m PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 7.63/0.20/3.95/12.19/2.02/4.05 |
| entries on D-1/D only | 41 | 75.6 | 4.13 | 8.9 | 1.1 | 5.12 | -/-/1.58/5.76/2.28/5.12 |
| skip D-1/D entries | 222 | 76.6 | 4.01 | 55.9 | 3.1 | 4.50 | 6.33/0.20/4.89/15.3/1.70/3.95 |
| 0.75x D-1/D, 1.25x else | 253 | 76.3 | 3.98 | 73.9 | 3.0 | 4.28 | 6.56/0.20/3.57/12.82/2.02/3.76 |
| skip energy D-1/D entries (3 trades) | 250 | 76.4 | 4.16 | 67.7 | 2.5 | 4.51 | 7.63/0.20/3.92/12.19/2.02/4.04 |

Reading: the index shows a faint version in 1998-2018 (the paper's own years), nothing in the unseen 1990-97, and the wrong sign on SPY since 2020. No usable energy short either. Signals entered just before expiry earn less per trade (+1.02% vs +1.60%, n=37), but removing them lowers book PF, return and drawdown, and the tilt's higher return is only more average size (PF and last 12 months drop).
Variants this run: 3 sleeves + 3 champion rules = 6, after 234 earlier runs.
Verdict: REJECTED. Not added to challenger.py, live files untouched. Limits: USO itself untested; energy sleeve only from 2020. Test: tests/test_lab_oilexp.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-16 (run 236) - SCALE OUT: sell half of a champion dip at the live exit, hold the other half longer (own idea; grep for scale out / partial exit found nothing). Script: lab_scaleout.py
No web source. Half is sold at the live exit (first close above the prior day's high). Only when that trigger (not stop or time limit) fired, the other half stays, same 4 ATR stop, up to 10 sessions from entry, until: next = another close above the prior day's high; lo = first close below the prior day's low; ma5 = first close below the 5-day average; rsi90 = first RSI(2) > 90. Rules fixed before the first run: pick on 2021-23 PF, confirm 2024-25, 2026 not used for any choice. The blended trade keeps a full slot until the last half is sold. Same simulator and tilt as the champion (10% x 12, 4/day). Cache ends 2026-12-02.

| book | trades | win % | PF | return % | max DD % | last 12m PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 7.63/0.20/3.95/12.19/2.02/4.05 |
| half + half(next) (early pick, PF 4.48 vs 4.81; 24-25 3.08 vs 3.95) | 245 | 72.7 | 3.37 | 65.6 | 4.1 | 3.75 | 8.04/0.00/4.86/8.0/1.74/3.07 |
| half + half(lo) | 249 | 71.1 | 3.35 | 62.8 | 3.3 | 3.05 | 4.61/0.00/3.49/15.7/2.2/2.4 |
| half + half(ma5) | 251 | 74.1 | 3.59 | 65.8 | 2.9 | 3.51 | 4.62/0.14/3.50/16.46/2.22/2.85 |
| half + half(rsi90) | 236 | 68.6 | 2.86 | 55.3 | 4.4 | 3.92 | 2.72/0.00/3.87/5.98/1.80/3.20 |

Kept half against selling it at the trigger (all signals 2021-25, flat size, n=278): next +0.58% (t 2.6, 2.6 extra sessions), lo +1.17% (t 3.7, 4.4), ma5 +1.16% (t 3.8, 4.0), rsi90 +0.73% (t 2.3, 4.8). SPY alone returned +0.21 / +0.30 / +0.28 / +0.39% over the same windows, so part of it is market drift in a bull gate (these are high-volatility stocks). The t values treat overlapping trades as independent and are too high.
Reading: the stock does tend to keep rising after the first bounce, but with more variance, so every variant has lower PF, a deeper drawdown, a weaker last 12 months and slightly to clearly less return. For "next", the same 253 trades would sum to 551 vs 522 points of trade pnl, but longer holds block other entries (245 taken) and the book ends lower.
Variants this run: 4, after 235 earlier runs.
Verdict: REJECTED. Not added to challenger.py, live files untouched. Limits: half-size legs are approximated as one blended trade (the freed half of a slot is not reused). Test: tests/test_lab_scaleout.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: web idea (A).

## 2026-12-16 (run 237) - GAP MOMENTUM, Perry Kaufman / TASC 2024.01: stock sleeve, SPY timing, conditioner of champion dips (web idea; grep for gap momentum found nothing). Script: lab_gapmom.py
Sources: https://in.tradingview.com/script/52wKLj6P-TASC-2024-01-Gap-Momentum-System , https://toslc.thinkorswim.com/center/reference/Tech-Indicators/strategies/E-K/GapMomentumSystem (neither gives default lengths or a claimed result).
Rules fixed before the first run (2026 sealed for every choice): gap = open - prior close; ratio = 100 x sum of up gaps / sum of |down gaps| over 40 sessions; signal = 20-day average of the ratio (40/20 from my own recollection of the article, not tested against other lengths). Buy when the signal turns up, sell when it falls. The source describes adding the ratio into a cumulative series first; with positive ratios that can only rise, so the ratio itself is averaged. Sleeves add a 3 ATR stop and 60-session maximum, 0.05% per side, same simulator as the champion (10% x 12, 4/day). Cache ends 2026-12-02.

| book | trades | win % | PF | return % | max DD % | last 12m PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 7.63/0.20/3.95/12.19/2.02/4.05 |
| sleeve, plain | 1782 | 45.3 | 1.27 | 130.6 | 19.7 | 1.13 | 1.07/1.02/1.23/1.38/1.94/1.05 |
| sleeve, SPY>200d | 1410 | 44.0 | 1.14 | 40.2 | 27.7 | 0.99 | 1.07/0.20/1.48/1.35/1.49/0.89 |
| sleeve, SPY>200d + stock uptrend | 1190 | 45.0 | 1.17 | 38.4 | 17.5 | 1.05 | 1.20/0.23/1.54/1.35/1.40/0.95 |
| champion + plain sleeve (champion first) | 1893 | 47.1 | 1.26 | 126.6 | 21.0 | 1.11 | 1.26/1.00/1.41/1.38/1.58/1.06 |

SPY timing (hold only while the signal rises): 2020-23 +5.8% (DD 27.3) vs buy-and-hold +75.0% (25.4); 2024-25 +24.5% (10.0) vs +43.4% (19.0); 2026 +19.7% (4.3) vs +8.4% (11.3). Only the last window wins: not a rule.

| champion dips | trades | win % | PF | return % | max DD % | last 12m PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| skip SPY signal falling (early pick: 21-23 PF 6.97 vs 4.81; 24-25 2.97 vs 3.95, fails) | 125 | 78.4 | 3.83 | 27.9 | 2.4 | 3.60 | 8.79/-/5.65/6.40/1.70/2.44 |
| tilt 1.25/0.75 on the early pick | 253 | 76.3 | 3.96 | 63.1 | 3.0 | 4.33 | 7.12/0.20/3.85/10.90/1.94/3.71 |
| skip stock signal rising (post hoc) | 146 | 78.1 | 5.64 | 44.9 | 1.6 | 5.41 | 7.79/0.00/2.81/26.65/4.72/4.74 |
| skip low ratio half (post hoc) | 141 | 80.1 | 5.20 | 41.9 | 2.5 | 5.39 | 10.54/0.20/3.45/21.05/2.55/4.28 |
| tilt 1.25/0.75 on high ratio half (post hoc) | 253 | 76.3 | 4.11 | 67.0 | 3.0 | 4.56 | 7.62/0.20/3.34/13.55/2.06/3.93 |

Reading: as a strategy it is weak (PF 1.1-1.3 against 4.17, drawdown 18-28%); the plain sleeve's +131% is mostly long exposure and it drags the combined PF to 1.26 without diversifying (no correlation figure computed). As a conditioner the pre-registered pick fails in 2024-25. "Dips pay more in stocks with a high up/down gap ratio" was seen only after looking: its tilt is no better than the champion, and beats 65% of random tilts on PF (95% on return).
Variants this run: 3 sleeves + 1 SPY timing + 6 skip rules + 1 tilt = 11, plus 2 post-hoc tilts = 13, after 236 earlier runs.
Verdict: REJECTED. Not added to challenger.py, live files untouched. Test: tests/test_lab_gapmom.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-16 (run 238) - PEER / WASHOUT EXITS: should the champion's exit follow the reason for the entry? (own idea; grep found no peer- or breadth-based exit; run 22 used only SPY's state). Script: lab_peerexit.py
No web source. Rules fixed before the first run: live exit (close > prior high), 4 ATR stop and 7-session limit stay; also exit at the first close where X1 sector peers' mean 3d return > 0; X2 peers' mean close >= 2% above the entry day; X3 / X4 universe share of RSI2<10 < 5% / < 2%; W1 ignore the live exit signal while that share is >= 10%. Controls: time limit 3 and 4 sessions. Pick on 2021-23 PF, confirm 2024-25, 2026 not used for any choice. Same simulator and tilt as the champion (10% x 12, 4/day); E0 reproduces the champion's trade list exactly. Cache ends 2026-12-02.

| book (396 raw signals) | trades | win % | PF | return % | max DD % | last 12m PF | PF 21/22/23/24/25/26 | PF 21-23 / 24-25 |
|---|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 7.63/0.20/3.95/12.19/2.02/4.05 | 4.81 / 3.95 |
| X1 peers 3d > 0 (early pick) | 262 | 71.8 | 3.35 | 50.2 | 2.4 | 2.60 | 6.08/0.20/5.22/6.64/2.32/2.24 | 5.13 / 3.57 |
| X2 peers +2% since entry | 253 | 75.1 | 3.81 | 58.0 | 2.4 | 4.13 | 6.56/0.20/3.55/9.58/1.90/3.90 | 4.23 / 3.58 |
| X3 breadth < 5% | 253 | 75.1 | 3.94 | 61.9 | 2.4 | 4.00 | 6.47/0.20/4.56/10.00/2.04/3.73 | 4.89 / 3.70 |
| X4 breadth < 2% | 253 | 75.9 | 4.09 | 66.5 | 2.4 | 4.29 | 7.56/0.20/3.86/11.33/2.08/3.83 | 4.74 / 3.95 |
| W1 wait while breadth >= 10% | 247 | 70.4 | 3.11 | 60.0 | 2.4 | 2.77 | 5.24/0.15/4.25/6.05/2.22/2.28 | 4.28 / 3.36 |
| control: time limit 3 | 259 | 68.0 | 2.43 | 40.3 | 3.3 | 1.81 | 4.29/0.16/2.71/5.82/1.77/1.58 | 3.06 / 2.87 |
| control: time limit 4 | 253 | 70.4 | 3.12 | 51.9 | 3.3 | 1.99 | 12.33/0.16/4.44/9.61/2.06/1.75 | 5.75 / 3.72 |

On the signals each rule changed (2021-25, flat size; n; live avg -> variant avg): X1 80, -0.26 -> -0.58%; X2 31, +1.77 -> +0.29%; X3 30, -1.14 -> -1.18%; X4 6, +0.38 -> -0.44%; W1 83, +1.56 -> +2.50%.
Reading: the washout ending or the peers bouncing does not mean this stock's bounce is over: selling on it gives up gains (X2) or changes little (X3, X4). Waiting while the market is still washed out earns more on the average changed trade, but with enough extra losers that PF drops (4.17 to 3.11) and return is lower. The early pick (X1) fails 2024-25. The time-4 control tops 2021-23 (5.75) and then trails, a reminder of how noisy 78 trades are.
Variants this run: 5 (+2 controls), after 237 earlier runs.
Verdict: REJECTED. Keep the live exit. Not added to challenger.py, live files untouched. Test: tests/test_lab_peerexit.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: web idea (A).

## 2026-12-17 (run 239) - "DAILY RETURN INFORMATION", Cakici et al. 2026: elastic net on the last month's daily returns (web idea; grep for DRI / elastic net found nothing). Script: lab_dri.py
Sources (secondary only, paper not read; SSRN 6005614): https://alphaarchitect.com/daily-stock-returns/ , https://paperswithbacktest.com/strategies/a-unified-framework-for-anomalies-based-on-daily-returns , https://www.cxoadvisory.com/technical-trading/applying-machine-learning-to-recent-daily-returns/ . Claim (unverified): about 1.57%/month gross long-short, US stocks 1937-2024.
Rules fixed before the first run: features = last 21 daily returns minus that day's cross-stock mean, (a) in time order, (b) sorted by size; one elastic net each (alpha 0.001, l1 0.5), fitted on all finished months, refit each December; DRI = mean of the two forecasts' z scores. Sleeve: top fifth, held one month, 4 ATR stop, SPY>200d, 10% x 10. Conditioner: 4 skip rules on the champion's trades by DRI rank on the signal day, pick on 2021-23, confirm 2024-25, then a 1.25x/0.75x tilt. Penalties and weighting are ours (not on the pages read). Most stocks in the cache start mid-2020, so forecasts only start 2022-02. 126 stocks, quintiles, cache ends 2026-12-02.

Next-month return, high fifth minus low fifth, %/month: 2021-23 +0.21 (t 0.3), 2024-25 +0.65 (t 0.9), all +0.88 (t 1.3); rank IC +0.006 (t 0.3). Robustness: other penalties / ridge +0.84 to +1.61; month boundary shifted (3 offsets) +0.38 to +0.40, negative in 2021-23 in all three. Net of 60d volatility: -0.11.

| book | trades | win % | PF | return % | max DD % | last 12m PF | PF 22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| champion (tilted), same window from 2022-03 | 218 | 76.1 | 3.98 | 56.2 | 2.5 | 4.52 | -/3.95/12.19/2.02/4.05 |
| DRI top fifth | 439 | 51.9 | 1.50 | 141.7 | 17.7 | 1.90 | 0.04/1.20/1.60/2.05/1.84 |
| DRI bottom fifth | 440 | 50.0 | 1.05 | 5.4 | 23.6 | 1.00 | 0.06/1.13/1.43/1.11/1.05 |
| control: 1-month losers fifth | 439 | 49.0 | 1.04 | 3.6 | 20.8 | 1.06 | 0.03/1.56/1.06/1.14/1.09 |
| diagnostic: highest 60d volatility fifth | 429 | 50.3 | 1.27 | 83.4 | 30.5 | 1.69 | 0.01/1.50/1.62/1.17/1.64 |
| diagnostic: DRI net of volatility fifth | 440 | 49.8 | 1.39 | 90.0 | 18.9 | 1.66 | 0.04/0.94/1.54/2.53/1.57 |
| champion + DRI sleeve (shared 12 slots) | 345 | 62.9 | 1.86 | 127.9 | 12.3 | 2.15 | 0.00/1.42/3.59/1.47/2.16 |

Placebo (1000 random books, same months and counts): sleeve PF beats 99% (median 1.14), return beats 100% (median 20.4). Daily mark-to-market: champion +55.6% / DD 2.8; sleeve +151.0% / DD 20.1; combined +129.5% / DD 16.1. Monthly correlation with champion 0.16. SPY over the same window +63.5%.

| champion dips (ref 2021-23 PF 3.95, 2024-25 3.95) | trades | PF | return % | last 12m PF | PF 21-23 / 24-25 |
|---|---|---|---|---|---|
| keep rank>=0.20 (early pick) | 204 | 3.79 | 50.4 | 4.52 | 3.63 / 3.67 |
| keep rank>=0.50 | 176 | 4.62 | 48.4 | 5.63 | 2.33 / 5.17 |
| keep rank<0.50 | 73 | 1.84 | 6.9 | 1.61 | 2.00 / 1.79 |
| keep rank<0.80 | 140 | 2.29 | 17.5 | 2.84 | 3.10 / 1.93 |
| tilt 1.25/0.75 on early pick | 218 | 3.86 | 63.2 | 4.33 | 3.47 / 3.99 |

Reading: the long-only top fifth beat random picking in our sample, but the high-minus-low spread is weak (t 1.3), is flat once volatility is removed, and shrinks by more than half when the rebalance day moves. As a sleeve it has a PF of 1.5 against 3.98 and takes the combined book's PF to 1.86 and its drawdown to 12-16%, so it is not a useful complement at these sizes despite the low correlation. As a conditioner the pre-set pick fails both periods; "dips pay more in high-DRI stocks" (rank>=0.5) fails 2021-23 on 25 trades. That last one could be rechecked when more history exists.
Variants this run: 1 sleeve + 4 skip rules + 1 tilt = 6, plus 7 robustness and 2 volatility diagnostics, after 238 earlier runs.
Verdict: REJECTED. Not added to challenger.py, live files untouched. Needs numpy + scikit-learn (research only, not added to requirements.txt). Test: tests/test_lab_dri.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-17 (run 240) - the champion's dip idea on WEEKLY bars, as a second sleeve (own idea; grep for weekly bar / weekly trend / multi-timeframe found nothing). Script: lab_weeklybars.py
No web source. Rules fixed before the first run: weekly bars from daily (ISO week), decide and fill at the week's last close; trend = weekly close > SMA40w and SMA10w > SMA40w; exit at the first weekly close above the prior week's high, else 6 weeks; stop 2 weekly ATR14 checked on daily bars. Six entry variants: V1 RSI2w<10; V2 +SPY>200d; V3 V2 + >=10% of stocks with RSI2w<10; V4 V2 + daily vol60>=1.75%; V5 RSI2w<5 + SPY + breadth + vol; V6 V2 + weekly IBS<0.25. Pick on 2021-23 PF, confirm 2024-25. 10% x 12, 4/day. Weekly history starts 2021-04; cache ends 2026-12-02.

| book | trades | win % | PF | return % | max DD % | last 12m PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 7.63/0.20/3.95/12.19/2.02/4.05 |
| V1 (early pick) | 426 | 64.3 | 1.37 | 53.6 | 16.3 | 1.16 | 1.83/1.55/1.44/1.63/0.97/1.22 |
| V2 +SPY>200d | 355 | 61.7 | 1.18 | 20.3 | 14.2 | 0.93 | 1.83/0.23/0.90/1.63/0.97/0.99 |
| V3 +breadth | 232 | 63.8 | 1.17 | 12.1 | 11.7 | 0.92 | 2.39/0.56/0.86/2.29/0.71/0.99 |
| V4 +vol60 | 178 | 59.6 | 1.22 | 17.1 | 15.6 | 1.08 | 1.63/0.17/1.46/1.66/0.82/1.12 |
| V5 strict | 45 | 62.2 | 0.98 | -0.9 | 9.6 | 0.88 | 1.02/-/3.82/1.28/0.55/0.88 |
| V6 +IBS | 267 | 60.7 | 1.09 | 6.8 | 12.9 | 1.02 | 1.07/0.30/1.20/1.38/0.92/1.01 |
| champion + V1 (shared slots) | 633 | 69.2 | 1.53 | 101.1 | 16.3 | 1.36 | 1.80/1.53/1.99/1.81/1.24/1.29 |
| reference: any uptrend week, no dip | 996 | 65.1 | 1.27 | 99.8 | 29.6 | 1.27 | 1.29/1.03/1.39/1.56/1.16/1.28 |

V1 early 2021-23 PF 1.59, 2024-25 1.27 (2025 0.97). Placebo (500 books of random trend-passing stocks, same weeks and counts): V1 PF beats 60% (median 1.33), return beats 50%. Daily mark-to-market: champion +67.3% / DD 2.8; V1 +45.3% / DD 19.3; combined +84.6% / DD 19.6, PF 1.42. Monthly correlation with champion 0.22.
Reading: a weekly dip does no better than picking any uptrending stock in the same weeks, so there is no weekly reversal edge here to add. The combined book earns more only by holding more stock, at 7x the drawdown.
Variants this run: 6, after 239 earlier runs.
Verdict: REJECTED. Not added to challenger.py, live files untouched. Test: tests/test_lab_weeklybars.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: web idea (A).

## 2026-12-17 (run 241, daily round) - T-bill interest on the champion's IDLE CASH (own idea; grep for SGOV / BIL / T-bill / money market found no test). Script: lab_tbill.py
Rules fixed before the first run: champion dollar book, 10% x 12, 4/day, 90% gross cap, flat size, 2021-2025 (2026 not used), data through 12-02; cash above a buffer earns the year's average 3-month T-bill yield (FRED RIFLGFCM03NA: 0.04 / 2.09 / 5.28 / 5.18 / 4.21%) minus 0.09% fee; 0.5 bp half spread on every dollar traded. Not a signal; nothing chosen on returns.
The book is mostly cash: average invested 4.3% of equity, fully in cash on 78% of days, peak 80% (181 trades).

| book | total % | % per year | max DD % | 2021/22/23/24/25 % |
|---|---|---|---|---|
| cash at 0% (as every backtest so far) | 41.1 | 7.13 | 3.0 | 5.82/-0.35/5.40/18.02/7.54 |
| + T-bills, buffer 0% | 64.5 | 10.48 | 2.6 | 5.79/1.65/10.62/23.75/11.75 |
| + T-bills, buffer 10% (main) | 61.8 | 10.12 | 2.6 | 5.79/1.45/10.05/23.11/11.29 |
| + T-bills, buffer 25% | 57.9 | 9.58 | 2.7 | 5.79/1.14/9.20/22.17/10.61 |
| + T-bills, trading costs x5 | 60.7 | 9.96 | 2.6 | 5.65/1.43/9.87/22.83/11.08 |
| + T-bills, 2% yield in all years | 52.8 | 8.86 | 2.8 | 7.52/1.36/7.06/19.86/9.23 |

Reading: the gain is interest, not edge (trade win rate and PF are unchanged), and it depends on the level of short rates. The Alpaca paper account does not simulate dividends (https://docs.alpaca.markets/us/docs/paper-trading), so buying a T-bill ETF there would show only spread costs. It matters for a live account: there, check how the broker pays interest or dividends on idle cash before adding any code. Implementing it in the bot would mean keeping the ETF outside the slot count, sector cap and 90% gross cap.
Verdict: useful for going live, nothing to change on paper. Not added to challenger.py (trade selection is identical, so it can never beat the champion on PF). Test: tests/test_lab_tbill.py.

## 2026-12-17 (run 242) - RELATIVE SIGNED JUMP ("good minus bad volatility") as sleeve and conditioner (web idea; grep for semivariance / signed jump / signed variation found nothing; run 49 only split 60d down/up deviation at 1.0). Script: lab_rsj.py
Source: https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/good-volatility-bad-volatility-and-the-cross-section-of-stock-returns/B9203F87AB93D8DEAD51CB692587350E (Bollerslev, Li & Zhao; only the abstract was read, which gives no direction; "high RSJ, lower next-week return" is as I know the paper). Paper uses intraday data; this is a daily-bar proxy.
Rules fixed before the first run: RSJ = (sum r_up^2 - sum r_down^2) / sum r^2 over 5 or 20 daily returns. A: weekly fifths, next week's return, low minus high; controls = plain w-day return sort, and RSJ thirds inside return fifths. B: at the week's last close buy the lowest-RSJ fifth, SPY>200d, sell next week's last close, stop 4 ATR, 10% x 12, 4/day (S1 w=5 >SMA200, S2 w=5 any trend, S3 w=20 >SMA200). C: champion dips, keep low / high half of RSJ5 / RSJ20 (cut = 2021-23 median), pick on 2021-23, confirm 2024-25, tilt.

Next-week spread, % per week (t):
| sort | S&P 500 1990-99 | 2000-09 | 2010-15 | cache 2021-23 | 2024-25 | 2026 |
|---|---|---|---|---|---|---|
| RSJ5 low-high | +0.53 (9.7) | +0.35 (3.8) | +0.11 (2.1) | -0.08 (-0.4) | +0.15 (0.7) | -0.10 (-0.2) |
| 5d losers-winners | +0.75 (11.5) | +0.47 (3.6) | +0.22 (3.2) | +0.00 (0.0) | +0.17 (0.7) | -0.11 (-0.2) |
| RSJ5 inside return fifths | +0.01 (0.5) | +0.01 (0.2) | -0.01 (-0.3) | -0.03 (-0.2) | -0.05 (-0.4) | +0.23 (1.0) |
| RSJ20 low-high | +0.21 (3.2) | +0.18 (1.8) | +0.06 (1.0) | +0.12 (0.7) | +0.03 (0.2) | -0.40 (-0.8) |
| RSJ20 inside return fifths | -0.01 (-0.2) | -0.03 (-0.5) | -0.07 (-1.9) | -0.14 (-1.2) | -0.02 (-0.2) | -0.32 (-1.3) |

| book | trades | win % | PF | return % | max DD % | last 12m PF | PF 21/22/23/24/25/26 |
|---|---|---|---|---|---|---|---|
| champion (tilted) | 253 | 76.3 | 4.17 | 68.0 | 2.5 | 4.52 | 7.63/0.20/3.95/12.19/2.02/4.05 |
| S1 RSJ5, >SMA200 | 888 | 51.8 | 1.06 | 7.5 | 9.3 | 1.17 | 0.92/0.31/1.27/1.16/0.94/1.13 |
| champion + S1 | 1053 | 56.3 | 1.31 | 55.2 | 9.2 | 1.55 | 1.29/0.30/1.29/1.45/1.24/1.45 |
| S2 RSJ5, any trend | 892 | 50.9 | 1.04 | 4.9 | 15.3 | 1.02 | 1.15/0.10/1.19/0.86/1.44/0.99 |
| champion + S2 | 1064 | 55.6 | 1.32 | 61.0 | 11.3 | 1.47 | 1.58/0.11/1.31/1.18/1.65/1.37 |
| S3 RSJ20, >SMA200 | 879 | 51.5 | 1.06 | 6.9 | 9.3 | 0.84 | 1.37/0.59/0.93/1.10/1.29/0.87 |
| champion + S3 | 1063 | 56.6 | 1.33 | 57.4 | 9.7 | 1.26 | 1.58/0.62/1.07/1.49/1.58/1.21 |
| keep RSJ5 high half (early pick) | 172 | 76.2 | 4.36 | 44.1 | 2.7 | 3.35 | 10.59/0.43/2.96/11.04/2.54/3.11 |
| tilt 1.25/0.75 on early pick | 253 | 76.3 | 4.13 | 69.4 | 2.1 | 3.99 | 8.13/0.25/3.45/11.76/2.17/3.59 |

Placebo (500 books of random stocks, same weeks and counts): S1/S2/S3 PF beats 40/28/36% (median 1.08). Monthly correlation with champion 0.32 / 0.16 / 0.17.
Reading: the long sample shows the published spread, but it is nothing more than the plain weekly reversal (zero once return is held fixed), and both are gone in 2021-26 among these stocks. As a sleeve it is random picking. As a conditioner it is uninformative: champion signals almost all have RSJ5 near -1 (2021-23 median -0.99), so the split is close to arbitrary. The long sample is end-2015 index members (survivors), so its levels are flattered.
Variants this run: 3 sleeves + 4 skip rules + 1 tilt = 8 (plus the descriptive spread tables), after 241 earlier runs.
Verdict: REJECTED. Not added to challenger.py, live files untouched. Test: tests/test_lab_rsj.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-17 (run 243) - do dips that land on a SUPPORT LEVEL bounce better? (own idea; grep for pivot low / support level / resistance found only Donchian, pocket pivots and run 171's "broke the last swing low" skip). Script: lab_support.py
No web source. Rules fixed before the first run: pivot low/high = extreme of 5 bars each side, confirmed before the signal bar, at most 120 bars old; "support" = signal-day low within 0.5 ATR of a pivot low; "polarity" = within 0.5 ATR of an old pivot high that a later close had broken. 6 skip rules on the champion's trades (with/without support, polarity, either), pick on 2021-23 PF (at least 30 trades), confirm 2024-25, then a 1.25x/0.75x tilt. 3 sleeves: low within 0.25 ATR of the level, close above the level and the open, close>SMA200, SPY>200d, champion exit, 10% x 12, 4/day. Entries 2021-2025, 2026 not used; cache ends 2026-12-02. The last-12-months counts for the rows cut at 2025 cover only December 2025, so ignore them there.

| book (2021-25) | trades | win % | PF | return % | max DD % | PF 2021-23 / 2024-25 | PF 21/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| champion (tilted) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 4.81 / 3.95 | 7.63/0.20/3.95/12.19/2.02 |
| with support | 57 | 77.2 | 4.65 | 15.0 | 1.8 | 7.67 (n=19) / 4.04 | 13.4/-/5.00/16.43/1.29 |
| without support | 152 | 76.3 | 3.38 | 28.4 | 3.9 | 4.46 / 2.87 | 8.26/0.20/3.37/8.86/1.66 |
| with polarity | 86 | 72.1 | 2.91 | 12.3 | 2.4 | 2.63 / 3.09 | 3.33/-/2.31/11.25/1.58 |
| without polarity (early pick) | 128 | 75.8 | 3.50 | 28.9 | 5.3 | 6.50 / 2.75 | 15.4/0.20/5.11/9.81/1.25 |
| with either | 116 | 74.1 | 4.01 | 25.3 | 2.4 | 3.37 / 4.43 | 4.99/-/2.59/16.59/1.87 |
| with neither | 98 | 75.5 | 2.77 | 16.8 | 5.5 | 6.03 / 1.94 | 27.1/0.20/4.00/7.76/1.04 |
| tilt 1.25/0.75 on early pick | 189 | 76.7 | 3.95 | 45.7 | 3.4 | 4.53 / 3.69 | 8.13/0.20/3.55/12.10/1.84 |
| sleeve: pivot-low bounce | 2452 | 68.7 | 1.04 | 7.9 | 17.7 | 0.95 / 1.12 | 0.91/0.58/1.16/1.07/1.18 |
| sleeve: broken-high bounce | 2916 | 68.7 | 0.93 | -20.4 | 28.4 | 0.90 / 0.95 | 1.00/0.57/0.93/0.97/0.94 |
| sleeve: either, vol60>=1.75% | 2157 | 70.6 | 1.11 | 32.6 | 25.5 | 1.09 / 1.13 | 1.48/0.57/1.01/1.24/1.04 |

Champion + sleeve (shared slots): PF 1.14 / 0.98 / 1.17, max DD 14-26%. Placebo (300 books of random up-day uptrend stocks, same days and counts): the sleeves' PF beats 21 / 1 / 31% of them (medians 1.08 / 1.04 / 1.13).
Reading: a bounce off a swing level is no better than buying any up-day uptrending stock, and buying a retest of a broken high is worse. As a conditioner the early pick fails 2024-25 (2.75 against 3.95) and its tilt lowers PF. "With support" is higher in both periods, but the early side has 19 trades, the gap in 2024-25 is tiny, 2025 is worse than the champion, and its flat per-signal PF 4.02 (63 signals) beats only 74% of random subsets of the same size (post hoc check).
Variants this run: 6 skip rules + 1 tilt + 3 sleeves = 10, after 242 earlier runs.
Verdict: REJECTED. Not added to challenger.py, live files untouched. Test: tests/test_lab_support.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: web idea (A).

## 2026-12-17 (run 244) - LEAD-LAG between stocks: followers move after leaders (web idea; grep for lead-lag / network / customer found nothing). Scripts: lab_leadlag.py, lab_leadlag2.py
Sources: https://ora.ox.ac.uk/objects/uuid:173a88b2-f00c-4346-8868-aabbd97ec8d7/files/dt722h970m (Bennett, Cucuringu & Reinert; only the first third was read; it reports about 25% a year, Sharpe 2.4, NYSE/Amex/Nasdaq top quarter by size) and https://alphaarchitect.com/2013/09/follow-the-leader-in-the-stock-market-it-works/ (monthly/weekly long-short version; the page says the alpha disappears at larger size). Both unverified claims.
Rules fixed before the first run: 60-day lead-lag matrix (Levy area; lag-1 cross-correlation difference), top 20% = leaders, bottom 20% = followers. A: followers next day in the direction of the leaders' mean return, hedged (SPY on the cache, universe mean on S&P 500 1990-2015), 2 bp per unit traded. B (long, SPY>200d, leaders up on the day): S1 buy followers, weakest day first, sell next close; S2 hold 5, stop 4 ATR; S3 leaders up over 5d but follower down over 5d, close>SMA200, hold 5. C: champion dips, skip by the leaders' 1d/5d sign or by the stock's own leader/follower half, pick on 2021-23, confirm 2024-25, tilt. Entries 2021-2025 only, 2026 not used (so "L12" = 2025); cache ends 2026-12-02.

A. hedged follower book, bp per day, gross (t) / net:
| score | S&P 1990-99 | 2000-09 | 2010-15 | cache 2021-23 | 2024-25 |
|---|---|---|---|---|---|
| Levy area | +1.90 (2.9) / -0.10 | +4.39 (4.3) / +2.12 | +0.92 (1.6) / -1.42 | -2.26 (-0.8) / -4.44 | +0.62 (0.2) / -1.65 |
| lag-1 corr | +3.63 (5.9) / +1.29 | +4.71 (4.5) / +2.27 | +1.26 (2.1) / -1.18 | +3.07 (1.1) / +0.79 | +1.40 (0.4) / -0.92 |
Control "same followers, sign of the whole universe's return" is as good or better in every long-sample row (+3.36 / +6.05 / +1.37 and +4.41 / +7.13 / +1.67).

| book (2021-25) | trades | win % | PF | return % | max DD % | 2025 PF | PF 21/22/23/24/25 |
|---|---|---|---|---|---|---|---|
| champion (tilted) | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 2.02 | 7.63/0.20/3.95/12.19/2.02 |
| S1 follower, 1 day | 1928 | 49.3 | 0.98 | -2.9 | 11.6 | 1.27 | 0.77/0.46/1.05/0.94/1.27 |
| champion + S1 | 2075 | 51.7 | 1.23 | 37.4 | 7.5 | 1.33 | 1.07/0.47/1.26/1.34/1.33 |
| S2 follower, 5 days | 1545 | 50.3 | 1.06 | 13.5 | 20.2 | 1.35 | 0.86/0.26/1.25/0.98/1.35 |
| champion + S2 | 1676 | 52.4 | 1.15 | 39.9 | 13.4 | 1.31 | 1.02/0.27/1.25/1.19/1.31 |
| S3 lagging follower | 1002 | 50.5 | 0.95 | -8.2 | 19.2 | 1.19 | 0.80/0.40/0.87/0.99/1.19 |
| champion + S3 | 1148 | 53.7 | 1.09 | 13.3 | 13.6 | 1.25 | 0.96/0.34/1.15/1.09/1.25 |
| early pick: leaders down over 5d (tilt 1.25/0.75) | 184 | 77.2 | 4.28 | 46.1 | 2.0 | 2.56 | 6.22/0.36/3.40/10.90/2.56 |
| champion, same trade set | 184 | 77.2 | 4.16 | 43.5 | 2.5 | 2.02 | 6.62/0.36/3.95/12.19/2.02 |
| post hoc: stock in leader half | 102 | 85.3 | 7.76 | 26.1 | 1.1 | 7.88 | 6.43/-/2.79/51.26/7.88 |
| post hoc: stock in follower half | 99 | 68.7 | 2.41 | 15.1 | 3.8 | 1.19 | 11.24/0.00/1.73/6.71/1.19 |

Sleeve placebo (300 books of random stocks, same days and counts): S1/S2/S3 PF beats 34/17/0%.
Early pick: lowers PF on 2021-23 (4.10 against 4.63) and raises it on 2024-25 (4.39 against 3.95); full-period gain is tiny. Not a candidate.
"Leader half" (post hoc; flat per signal on the cache PF 5.45 against 1.97, beating 100% of random subsets) was then checked on S&P 500 1990-2015 with the close-only champion proxy: per signal PF 2.18 leader half / 2.25 follower half (2591 / 2963 signals), portfolio 1.95 / 1.97. No difference out of sample, so the cache gap is not evidence of an edge.
Reading: the long sample shows a next-day follow-through, but it is no better than following the whole market's last day and costs take most or all of it; in 2021-25 among these 126 stocks there is nothing significant.
Variants this run: 2 books + 3 sleeves + 6 skip rules + 1 tilt = 12, plus 1 post hoc check, after 243 earlier runs.
Verdict: REJECTED. Not added to challenger.py, live files untouched. Test: tests/test_lab_leadlag.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-17 (run 245) - UNIVERSE SIZE: do more stocks help the champion? (own idea; run 244 was web). Script: lab_unisize.py
No web strategy source. Data: run 208's (498 S&P 500 stocks, daily adjusted closes, signals 1990-2015, R package qrmdata from the conda `r` registry, not committed).
Question: the champion is only about 4% invested, and run 208 ran 498 names but never compared that with a universe the size of the live one (~125).
Rules fixed before the first run: run 208 close-only champion proxy with all 4 filters and weakest-peer rank (breadth and peers recomputed inside each universe); 3 exit proxies (max2 primary); portfolio 10% x 12, 4/day, sector cap 2, 90% gross, 2% daily halt, 0.05% a side, drawdown marked to market daily (lab_sizestress). Universes: 60 / 125 / 250 random sector-matched names (40 draws each) and all 498. Capacity variants on 498: 8 a day; 20 slots x 6% + 8 a day.

Medians over draws, 1990-2015:
| exit proxy | universe | trades/yr | win % | PF | CAGR % | mtm max DD % | CAGR/DD | invested % | worst day % | 2015 ret % / PF |
|---|---|---|---|---|---|---|---|---|---|---|
| max2 | 60 | 18.5 | 71.8 | 2.05 | 1.98 | 4.7 | 0.43 | 2.2 | -2.3 | 0.5 / 4.48 |
| max2 | 125 | 36.2 | 71.9 | 1.93 | 3.56 | 6.3 | 0.60 | 4.3 | -3.3 | 0.7 / 2.24 |
| max2 | 250 | 63.0 | 71.4 | 1.84 | 6.00 | 7.2 | 0.82 | 7.6 | -3.7 | 1.6 / 2.23 |
| max2 | 498 | 102.3 | 71.0 | 1.80 | 9.19 | 8.6 | 1.07 | 12.3 | -4.3 | 3.6 / 2.79 |
| half_atr | 125 | 36.4 | 70.6 | 1.92 | 3.64 | 6.6 | 0.57 | 4.3 | -3.6 | 0.6 / 1.62 |
| half_atr | 498 | 102.9 | 69.2 | 1.78 | 9.64 | 10.5 | 0.92 | 12.5 | -6.2 | 2.1 / 1.61 |
| sma5 | 125 | 36.1 | 71.8 | 2.08 | 4.19 | 6.5 | 0.64 | 4.8 | -3.4 | 1.1 / 2.13 |
| sma5 | 498 | 99.3 | 69.9 | 1.85 | 10.33 | 9.6 | 1.08 | 13.3 | -6.2 | 3.7 / 2.25 |
| max2 | 498, 8/day | 105.6 | 70.9 | 1.77 | 9.28 | 7.9 | 1.17 | 12.7 | -4.3 | 2.5 / 1.88 |
| max2 | 498, 20 x 6%, 8/day | 109.6 | 71.2 | 1.84 | 5.93 | 4.9 | 1.21 | 7.9 | -2.9 | 1.5 / 1.89 |

By period, max2 (1990-94 / 95-99 / 00-02 / 03-07 / 08-09 / 10-15):
| universe | PF | return % |
|---|---|---|
| 125 (median) | 2.19 / 2.17 / 2.13 / 1.52 / 1.54 / 2.36 | 23 / 40 / 7 / 11 / 3 / 20 |
| 498 | 1.82 / 1.97 / 1.88 / 1.35 / 1.81 / 2.12 | 75 / 149 / 18 / 23 / 5 / 49 |

PF per year, max2 (1990..2015):
- 498: 0.51 2.43 1.64 1.92 1.86 3.38 2.42 2.40 1.82 1.57 1.89 0.0 1.70 1.38 1.23 2.28 1.41 0.85 0.0 1.81 2.85 1.18 2.13 2.28 2.51 2.79
- 125 median: 0.54 2.69 1.83 2.50 2.92 3.70 2.38 2.46 1.78 1.65 2.31 0.0 0.96 2.67 1.35 2.05 0.98 1.21 0.0 1.54 3.87 1.05 3.36 2.77 2.79 2.24
(0.0 = no winning trades or no trades; the SPY gate is mostly shut in 2001 and 2008.)

Reading:
1. Trades and return grow almost in line with the number of names (125 -> 498: about 2.8x trades, 2.5x CAGR). The higher CAGR beat all 40 draws of 125 names.
2. Quality per trade falls a little: PF about 1.93 -> 1.80 (max2), 1.92 -> 1.78, 2.08 -> 1.85. 32 of 40 draws of 125 had a higher PF than all 498.
3. Drawdown rises much less than return, so CAGR/DD goes from about 0.6 to 0.9-1.1. Raising position size instead (run 210) raises return and drawdown together. The exception is single bad days: worst day -6% vs -3.5% on two of the three proxies.
4. The slot limits hardly bind even at 498 names (8 a day adds 3 trades a year).
Limits: end-2015 members only (survivor bias flatters every level, and random draws of survivors are not the hand-picked live list); closes only, no IBS rule, size tilt, news veto or earnings rules; S&P 500 names only, so nothing here says small or illiquid stocks are safe; nothing on 2021-26, because the price cache holds only the live universe.
Variants this run: 4 universe sizes x 3 proxies + 2 capacity = 14, after 244 earlier runs. It is not a search for the best rule: no filter or threshold was changed.
Verdict: USEFUL COMPLEMENT, not proven on recent data. NOT a promotion candidate by the fixed bar (PF is lower) and not added to challenger.py, because its data has none of the extra symbols. Live files untouched. Test: tests/test_lab_unisize.py.
NOTE FOR THE DAILY ROUND / ORI: scanning more liquid large caps (towards the S&P 500) looks like the best way found so far to get more trades and return without larger positions. Before any live change: (1) fetch 2021-2025 bars for the extra names into a SEPARATE research cache (adding them to bars_cache would silently change the champion's universe in challenger.py) and repeat this comparison there; (2) check the scan run time, the Alpaca data limits, and news/earnings lookups for ~500 names.
Next run: web idea (A).

## 2026-12-17 (run 246) - buy a new ALL-TIME HIGH, very wide ATR trailing stop, no time limit (web idea; grep for "all-time high" found nothing; run 75 used 3 ATR, N-day-low exits and max 60 days). Script: lab_ath.py
Sources: https://quantpedia.com/strategies/trend-following-effect-in-stocks (Wilcox & Crittenden rules: all-time-high close, 10 ATR trailing stop; claims 19.3% a year, max DD -34%, 1983-2004), https://www.cxoadvisory.com/?p=46400 and https://concretumgroup.com/does-trend-following-still-work-on-stocks/ (Zarattini, Pagani & Wilcox 2025 update, 1991-2024, claims 15.2% a year gross; the pages do not show the full rules; the paper was not read). All unverified claims.
Rules fixed before the first run: buy the close of a new all-time high (history of the series >= 252 days, price >= 5), sell at the first close below (highest close since entry - M x ATR42), stop never lowered, no time limit; 10% x 12, 4/day, sector cap 2, 90% gross, 2% daily halt, 0.05% a side, momentum (126d) priority, drawdown marked to market. ATR is a close-only stand-in. V1 M=10 (primary), V2 M=5, V3 M=10 + SPY>200d entry. Placebo: same days and counts, random stocks, random priority, same exit. A) 497 S&P 500 stocks (end-2015 members, survivors), early 1990-2004 / confirm 2005-2015. B) price cache 2021-25 (history from 2018-11, so only a multi-year high there). 2026 not used.

| sample / variant | trades | win % | PF | CAGR % | mtm max DD % | ATH beats random stocks (PF / CAGR / CAGR:DD) |
|---|---|---|---|---|---|---|
| 1990-2004 V1 | 177 | 46.9 | 4.13 | 15.1 | 31.2 | 93 / 91 / 83% |
| 1990-2004 V2 | 620 | 40.3 | 1.23 | 4.9 | 47.1 | 0 / 0 / 0% |
| 1990-2004 V3 | 150 | 54.7 | 4.62 | 13.7 | 24.9 | 96 / 96 / 96% |
| 2005-2015 V1 | 135 | 50.4 | 2.72 | 8.8 | 37.9 | 13 / 8 / 16% |
| 2005-2015 V2 | 419 | 43.2 | 1.50 | 6.8 | 42.6 | 0 / 0 / 0% |
| 2005-2015 V3 | 96 | 59.4 | 4.19 | 11.1 | 23.5 | 64 / 36 / 36% |
| cache 2021-25 V1 | 74 | 39.2 | 1.33 | 2.4 | 24.7 | 9 / 9 / 9% |
| cache 2021-25 V2 | 188 | 37.8 | 0.85 | -2.2 | 29.3 | 0 / 0 / 0% |
| cache 2021-25 V3 | 66 | 36.4 | 1.49 | 3.5 | 26.3 | 36 / 33 / 36% |
| cache 2021-25 champion (tilted) | 186 | 76.9 | 4.02 | 7.6 | 3.1 | |

Trade PF by entry year, cache (21/22/23/24/25): V1 0.24/0.63/4.83/4.41/2.94; V2 0.66/0.26/2.27/1.04/1.05; V3 0.24/0.90/6.92/6.36/2.62; champion 7.78/0.20/3.82/11.83/1.95.

| one account, 2021-25 (separate capital, daily returns added) | CAGR % | max DD % | CAGR/DD | 2025 % | years 21/22/23/24/25 % | monthly corr with champion |
|---|---|---|---|---|---|---|
| champion alone | 7.6 | 3.1 | 2.44 | 5.9 | 7.8/-0.2/6.6/18.4/6.1 | |
| + 0.5 SPY (control) | 14.8 | 13.3 | 1.11 | 14.3 | 22.5/-9.8/19.1/31.6/14.7 | 0.16 |
| + 0.5 V1 | 9.0 | 12.9 | 0.70 | 10.9 | 7.6/-7.2/7.3/28.9/11.4 | 0.21 |
| + 0.5 V2 | 6.6 | 13.7 | 0.48 | 6.2 | 8.6/-9.8/6.7/23.2/6.7 | 0.12 |
| + 0.5 V3 | 9.7 | 12.7 | 0.76 | 8.2 | 7.6/-8.9/8.0/37.5/8.8 | 0.14 |

Reading: in 1990-2004 (the period the first paper studied) the 10 ATR version does beat random picks. In 2005-2015 and 2021-25 it does not, and most of its long-sample return is what random surviving stocks earn when held for months with the same stop. Adding it to the champion does worse than adding plain SPY. The 5 ATR stop is worse than random everywhere. Limits: survivors flatter every level; closes only; no size-by-volatility or leverage as in the 2025 paper, and no small caps, where such papers usually find much of their effect.
Variants this run: 3 (x 3 samples), after 245 earlier runs.
Verdict: REJECTED. Not added to challenger.py, live files untouched. Test: tests/test_lab_ath.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-17 (run 247) - RANGE-BASED VOLATILITY (Yang-Zhang, Garman-Klass) and the OVERNIGHT SHARE of variance as conditioners of the champion's dips (own idea; grep for yang-zhang / garman found nothing). Script: lab_yz.py
No web source (own idea; run 246 was web). Rules fixed before the first run, measured at the signal bar with bars up to it only: gapshare = share of 20d close-to-close variance that came overnight; yzratio = Yang-Zhang vol20 / close vol20; gkrel = Garman-Klass vol10 / vol60. Flag = value above the EXPANDING median of earlier champion signals (first 20 signals unflagged, so no look-ahead). 6 skip rules (with / without flag per measure), pick on 2021-23 PF, confirm 2024-25, then the usual 1.25x/0.75x tilt clipped with the live tilt. Champion = challenger.live_like, 10% x 12, 4/day, 302 signals / 189 trades 2021-25 (2026 sealed).

| rule (per signal, flat) | signals | avg % | PF | early 21-23 PF (portfolio) | late 24-25 PF |
|---|---|---|---|---|---|
| champion tilted | 302 | | | 4.81 (n 78) | 3.95 (n 111) |
| gapshare high | 122 | +2.03 | 6.46 | 5.52 | 8.38 |
| gapshare low | 180 | +1.18 | 2.16 | 2.24 | 3.09 |
| yzratio high | 133 | +1.57 | 2.96 | 3.76 | 2.42 |
| yzratio low | 169 | +1.49 | 3.07 | 2.94 | 4.36 |
| gkrel high | 142 | +1.10 | 1.97 | 2.24 | 3.36 |
| gkrel low | 160 | +1.90 | 5.61 | 5.51 | 7.48 |

Early pick: gapshare high (5.52). Tilt 1.25x/0.75x on it: n 189, PF 4.57 (champion 4.22), return 42.9% (champion 45.4%), max DD 1.8% (2.5%), L12 PF 17.7 on n=12. PF per year (21/22/23/24/25): tilt 8.19/0.33/3.94/11.6/2.37 vs champion 7.63/0.20/3.95/12.19/2.02. Skipping unflagged gives PF 6.8 on only 91 trades, 20.8% return (a third of the champion's return, so a filter would starve the book). Random-subset null (flat): the pick beats 100% of same-size random subsets, but this is a post-selection null (best of 6) and the flag overlaps the news-gap ideas of runs 8/190/220 (a dip that arrived by a gap is a news dip).
Variants this run: 6 skip rules + 1 tilt = 7, after 246 earlier runs; best-of-6 selection bias applies. Direction is consistent early and late (high gap share > low, PF 5.5 vs 2.2 early, 8.4 vs 3.1 late), which is the only reason this is not simply dropped; the other two measures are noisy and inconsistent.
Verdict: WATCH, NOT a promotion candidate: tilt PF is higher but total return is lower, 2024 is lower, and the 12-month sample is 12 trades. Not added to challenger.py, live files untouched. Test: tests/test_lab_yz.py.
NOTE FOR THE DAILY ROUND: no change suggested. If a later run wants to revisit, test gapshare on the 1990-2015 S&P 500 sample (lab_oos_sp500.py style) before anything else; opens are in that data.
Next run: web idea (A).

## 2026-12-18 (run 248) - LUNAR CYCLE as a calendar conditioner of the champion's dips (web idea; grep for lunar / moon found nothing). Script: lab_lunar.py
Source: Yuan, Zheng & Zhu (2006), "Are investors moonstruck? Lunar phases and stock returns" (J. Empirical Finance; claim: returns higher around new moon than full moon, in 48 countries); searched via web, only the claim used, treated as an unverified hypothesis. Also searched Kalman-filter mean reversion (arxiv 2407.06745, alphasquawk.com article): judged redundant with the live 20d regression-z filter, not tested.
Rules (fixed before the run, date-only so no look-ahead): moon age = days since new moon at the NY close, synodic month 29.5306 d from the 2000-01-06 new moon. 4 skip rules on the champion's signals (live_like, 10% x 12, 4/day, 302 signals / 189 trades 2021-25, 2026 sealed): keep only near-new-moon half-cycle (age within 7.4d of new), near-full half, waxing, waning. Pick on 2021-23 portfolio PF, confirm 2024-25, then a 1.25x/0.75x tilt clipped with the live tilt.

| rule | trades 21-25 | win % | PF | return % | max DD % | early 21-23 PF | late 24-25 PF | PF per year 21/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| champion tilted | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 4.81 | 3.95 | 7.63/0.20/3.95/12.19/2.02 |
| near new moon | 118 | 74.6 | 3.31 | 23.8 | 3.2 | 3.72 | 3.10 | 4.17/0.20/3.98/15.31/1.32 |
| near full moon | 81 | 81.5 | 7.40 | 18.8 | 0.7 | 8.01 | 7.15 | 87.3/-/2.73/10.19/5.22 |
| waxing | 95 | 73.7 | 3.41 | 18.5 | 2.4 | 5.76 | 2.49 | 7.64/0.20/6.13/9.49/1.13 |
| waning | 96 | 79.2 | 5.30 | 22.6 | 1.4 | 3.35 | 6.50 | 5.83/-/1.80/15.61/3.71 |

Flat per-signal PF by quarter of the cycle (age 0-7.4 / 7.4-14.8 / 14.8-22.1 / 22.1-29.5 d): 2.12 / 9.70 / 5.15 / 2.22 (n 86/43/86/87). Early pick = waxing (5.76) FAILS the late years (2.49). Its 1.25x/0.75x tilt: PF 3.92, return 41.3%, max DD 3.0%, last 12m PF 11.7 (n=12): worse than the champion on PF, return and drawdown. Random-subset null for the pick: beats only 56% of same-size subsets (i.e. nothing).
Variants this run: 4 skip rules + 1 tilt + 4 cycle quarters (descriptive) = 5 tested, after 247 earlier runs.
Verdict: NO EDGE, NOT a promotion candidate. The pre-registered pick does not survive confirmation. "Near full moon" looks strong in both periods (PF 8.0 early, 7.2 late) but it is chosen after seeing the data, it points the OPPOSITE way to the published claim (new moon > full moon), the cycle-quarter pattern (best in the 2nd quarter, worst in the 1st and 4th) has no economic story, and it keeps only 81 trades and 18.8% return (about 40% of the champion's), so it would starve the book. Treat as noise from slicing 189 trades four ways. Not added to challenger.py, live files untouched. Test: tests/test_lab_lunar.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B).

## 2026-12-18 (run 249) - HALLOWEEN SEMESTER (Nov-Apr vs May-Oct) and SANTA WINDOW (Dec 15-Jan 10) as conditioners of the champion's dips (web-known calendar effect; grep for halloween / sell in may found nothing). Script: lab_halloween.py
Source: Bouman & Jacobsen (2002), "The Halloween indicator, Sell in May and go away" (American Economic Review; claim: Nov-Apr returns beat May-Oct across many markets); only the claim used, unverified hypothesis. No new web fetch this run.
Rules (date-only, no look-ahead): 4 skip rules on the champion's signals (live_like, 10% x 12, 4/day, 302 signals / 189 trades 2021-25, 2026 sealed): winter Nov-Apr, summer May-Oct, Santa window, not-Santa. Pick on 2021-23 portfolio PF, confirm 2024-25, then 1.25x/0.75x tilt clipped with the live tilt.

| rule | trades | win % | PF | return % | max DD % | early 21-23 PF | late 24-25 PF | PF per year 21/22/23/24/25 |
|---|---|---|---|---|---|---|---|---|
| champion tilted | 189 | 76.7 | 4.22 | 45.4 | 2.5 | 4.81 | 3.95 | 7.63/0.20/3.95/12.19/2.02 |
| winter Nov-Apr | 101 | 75.2 | 5.37 | 24.8 | 2.0 | 18.74 | 3.53 | 88.2/0.20/24.7/8.74/2.02 |
| summer May-Oct | 88 | 78.4 | 3.33 | 16.5 | 2.4 | 1.97 | 4.47 | 4.0/-/0.83/18.8/2.02 |
| Santa Dec15-Jan10 | 27 | 77.8 | 5.57 | 5.1 | 0.4 | 0.20 (n 3) | 7.38 | -/0.20/-/5.04/11.2 |
| not Santa | 162 | 76.5 | 4.08 | 38.3 | 2.4 | 5.20 | 3.56 | 7.63/-/3.95/15.75/1.56 |

Early pick winter (18.7, driven by 2021 and 2023 with few trades) reverses in the late years (winter 3.5 < summer 4.5), so the effect does not confirm. Tilt on winter: PF 4.42 (champion 4.22), return 45.0% (45.4%), max DD 2.5% (2.5%), 12m PF 13.9 (n 12): no gain. Random-subset null: pick beats 92% of same-size subsets (post-selection, best of 4). Santa window: 27 trades, 3 of them early, so unusable evidence.
Variants this run: 4 skip rules + 1 tilt = 5, after 248 earlier runs.
Verdict: NO EDGE, NOT a promotion candidate. Not added to challenger.py, live files untouched. Test: tests/test_lab_halloween.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: web idea (A).

## 2026-12-18 (run 250) - DAYLIGHT-SAVING CLOCK-CHANGE WEEKS and DECEMBER TAX-LOSS WINDOW as conditioners of the champion's dips (web idea; grep for daylight / clock change / tax-loss found nothing new). Script: lab_dst.py
Source: Kamstra, Kramer & Levi (2000), "Losing sleep at the market: the daylight saving anomaly" (AER, https://ideas.repec.org/a/aea/aecrev/v90y2000i4p1005-1011.html; claim: weak returns on the Monday after clock changes; contested by the later comment/rebuttal at https://www.pubmed.gov/21323146/). Only the claim used, unverified hypothesis.
Rules (date-only, no look-ahead; champion = live_like, 10% x 12, 4/day, 302 signals / 189 trades 2021-25, 2026 sealed): signal within 6 days after a US clock change (2nd Sun Mar / 1st Sun Nov), spring only, fall only, and Dec 1-14 (tax-loss selling before the Santa window). Pick on 2021-23 portfolio PF, confirm 2024-25, then 1.25x/0.75x tilt.

| rule | signals | flat avg % | flat PF | portfolio trades | portfolio PF |
|---|---|---|---|---|---|
| clock-change week (any) | 6 | +4.18 | 19.0 | 6 | 8.86 |
| spring week | 2 | +3.22 | n/a | - | - |
| fall week | 4 | +4.66 | 14.4 | - | - |
| Dec 1-14 | 25 | +2.03 | 6.15 | 15 | 10.0 |

Result: the champion rarely signals in clock-change weeks (6 of 302 signals in five years, none in the early period), so the effect cannot be tested at all; the published direction (weak after the change) is not visible in the 6 dips (all average +4%), but 6 is noise. Early pick is empty (0 early trades), the tilt on it gives PF 4.11 / return 33.6% vs champion 4.22 / 45.4%, i.e. worse. Dec 1-14: 25 signals, 15 trades, PF by year 2023 69 / 2024 0.8 / 2025 2.5, no consistent pattern. Random-subset null: pick beats 70% of 6-signal subsets (nothing).
Variants this run: 4 skip rules + 1 tilt = 5, after 249 earlier runs.
Verdict: NO EDGE / UNTESTABLE (sample too small). NOT a promotion candidate. Not added to challenger.py, live files untouched. Test: tests/test_lab_dst.py.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B); calendar effects are now exhausted (lunar, Halloween, Santa, DST, tax-loss, presidential cycle, opex, FOMC, TOM, DOW), so move to a non-calendar family.

## 2026-12-18 (run 251) - web check, no new backtest (duplicates found)
Sources: https://delphicalpha.substack.com/p/us-equity-cross-sectional-mean-reversion (daily bottom-K losers long / top-K winners short, no filters, results paywalled), https://www.nber.org/papers/w35840 (asymmetric idiosyncratic reversal), https://alphaarchitect.com/daily-stock-returns/ (daily-return predictors, covered by run 239). Page contents treated as unverified hypotheses.
Result: every hit is already covered (cross-sectional bottom-K reversal run 50, asymmetric/idiosyncratic reversal runs 14/30/39, regression-z filter now live, elastic net on daily returns run 239). The unfiltered long-short version is a weaker form of the champion. No variants tried, so no multiple-comparison cost. Calendar effects are exhausted (runs 248-250), and no untested non-calendar family was found this run. Live files untouched.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B) from a family not yet in the log (grep first; candidates: ex-dividend timing if dividend data exists, corporate-action calendar).

## 2026-12-18 (run 252) - ex-dividend / corporate-action timing: UNTESTABLE, no backtest
The cached bars (bars_cache/bars.json.gz, 145 symbols, rows = date/open/high/low/close/volume) carry no dividend or corporate-action fields, and the sandbox cannot reach the data host, so ex-dividend timing cannot be tested. Earlier logs already note price-only data and the Alpaca paper account not simulating dividends. No variants tried, so no multiple-comparison cost. Live files untouched.
Action item for the daily round (data only, not a rule change): if wanted, add a dividend/corporate-action fetch (Alpaca corporate actions endpoint) to the bars-cache job so this family can be tested later.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: web idea (A) from a family not in the log (grep first); the calendar and cross-sectional reversal families are exhausted.

## 2026-12-18 (run 253) - web check, no new backtest (duplicates found)
Sources (fetched, unverified marketed backtests): https://backtest.substack.com/p/buying-weakness-on-the-nasdaq-100 (Nasdaq-100, RSI(3)<10 on top-half ATR% stocks, buy limit 1% below signal-day low next session, sell limit 1.75% above prior close, no stop; claimed PF 1.69, 1,668 trades), https://algotr.substack.com/p/the-mean-reversion-portfolio-that (IBS/RSI2/Turnaround Tuesday on index futures; paywalled, no rules given). Also seen: https://quantpedia.com/testing-an-ai-assisted-research-workflow-for-multi-asset-pullback-strategy-discovery/?a=6080 (not fetched).
Mapping: limit-below-signal entries = lab_limit.py (run 22) and lab_nextopen.py; fixed-% profit target / limit exit = lab_target.py and lab_limitexit.py (run 129); RSI(2)/IBS triggers and ATR%/vol60 ranking are in the live family (vol60>=1.75% filter); Turnaround Tuesday = lab_dow.py. The article's own PF 1.69 is below the champion and it uses no stop or market filter. No variants tried, so no multiple-comparison cost. Live files untouched.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B); web topics are close to exhausted, try a structural question (for example position-count stress under correlated drawdowns) after grepping first.

## 2026-12-18 (run 254) - web check, no new backtest (duplicates found)
Sources: https://concretumgroup.com/where-to-buy-the-deeper-dip/ (paywalled teaser: S&P 500 2010-2026, 70,000+ pullback trades, only the entry policy varies - buy at once, next session, or after a deeper selloff; says no policy is universally best; rules not public), plus the search hits already logged in run 251/253. Page contents treated as unverified hypotheses.
Mapping: entry-timing policies = lab_limit.py (run 22), lab_nextopen.py, lab_depth.py / lab_dipsize.py. Grep for entropy, hurst, kalman, bollinger, keltner, range expansion, turnover found prior coverage; garch, wavelet, up-volume, failed breakout have no script but are variants of volatility-ratio / volume features already tested (lab_vratio, lab_yz, lab_ewma, lab_volx) and would only add multiple-comparison noise. No variants tried, so no multiple-comparison cost. Live files untouched.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B) only if a family absent from the log is found; otherwise log a short duplicate check again.

## 2026-12-18 (run 255) - web check, no new backtest (duplicates found)
Sources: https://pyquantnews.substack.com/p/your-monthly-alpha-lab-deep-dive-d3d, https://quantpedia.com/testing-an-ai-assisted-research-workflow-for-multi-asset-pullback-strategy-discovery/, https://anderson-review.ucla.edu/why-rising-stocks-sometimes-reverse-then-rally/, https://setup4alpha.substack.com/p/the-simplest-gap-down-reversal-trading (only search snippets read; unverified hypotheses).
Mapping: multi-asset pullback = lab_mapull.py (run 221); asymmetric reversal = runs 14/30/39; gap-down reversal = lab_gap.py / lab_gap2.py / lab_gapday.py. No variants tried, so no multiple-comparison cost. Live files untouched.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: own idea (B) only if a family absent from the log is found; the web search space looks exhausted.

## 2026-12-19 (run 256) - duplicate check, no new backtest
Run 253's suggested "position-count stress under correlated drawdowns" is already covered: lab_slots.py (run 105, slot crowding), lab_opencorr.py (run 42, open-position correlation), lab_fragility.py (run 115, absorption ratio / average correlation), lab_stress.py (run 40), lab_sizestress.py (run 11 slippage/gap stress). No web search done this run; earlier runs 251-255 found the web space exhausted. No variants tried, so no multiple-comparison cost. Live files untouched.
NOTE FOR THE DAILY ROUND: no change suggested.
Next run: web idea (A) with a fresh query set (new academic papers from 2026), or log a short duplicate check if nothing new.
