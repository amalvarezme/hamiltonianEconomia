# v3 aggregate

Units per scenario: {'base': 10, 'extrap': 10, 'highnoise': 10, 'longh': 10, 'lownoise': 10, 'misspec': 10, 'neg': 10, 'obs2': 10, 'short': 10}. Band = scored horizon band; MASE = macro over countries, ensemble mean.

## Dose table (mean MASE over seeds; D = pH minus comparator, negative favours pH)

| scenario | band | n | pH | a | b | AR6 | naive | D vs AR6 (wins, p, p_holm) | D vs a (wins, p, p_holm) |
|---|---|---|---|---|---|---|---|---|---|
| base | h6-12 | 10 | 2.196 | 2.335 | 2.286 | 2.067 | 2.016 | 0.129 (2/10, 0.105, 0.336) | -0.139 (8/10, 0.084, 0.336) |
| short | h6-12 | 10 | 2.649 | 2.816 | 2.917 | 2.459 | 2.304 | 0.190 (4/10, 0.492, 1.000) | -0.167 (7/10, 0.084, 0.504) |
| lownoise | h6-12 | 10 | 2.959 | 3.232 | 3.288 | 2.819 | 2.631 | 0.141 (3/10, 0.275, 0.551) | -0.273 (8/10, 0.010, 0.068) |
| highnoise | h6-12 | 10 | 1.641 | 1.867 | 1.752 | 1.565 | 1.685 | 0.076 (3/10, 0.322, 1.000) | -0.226 (9/10, 0.010, 0.088) |
| longh | h13-24 | 10 | 2.247 | 2.389 | 2.328 | 2.279 | 2.260 | -0.032 (4/10, 0.770, 1.000) | -0.142 (8/10, 0.020, 0.156) |
| extrap | h6-12 | 10 | 1.525 | 1.668 | 1.779 | 2.016 | 0.935 | -0.491 (10/10, 0.002, 0.020) | -0.143 (5/10, 0.432, 1.000) |
| obs2 | h6-12 | 10 | 2.176 | 2.357 | 2.358 | 2.067 | 2.016 | 0.109 (3/10, 0.160, 0.801) | -0.181 (7/10, 0.037, 0.260) |
| misspec | h6-12 | 10 | 4.989 | 5.526 | 5.143 | 4.376 | 4.961 | 0.613 (1/10, 0.027, 0.164) | -0.537 (8/10, 0.049, 0.244) |
| neg | h6-12 | 10 | 3.568 | 3.685 | 3.564 | 3.535 | 3.728 | 0.032 (4/10, 0.922, 0.922) | -0.117 (9/10, 0.004, 0.031) |

## Pre-registered Holm families

Family A: predicted pH-favourable (confirmatory)

| scenario | comparator | n | mean D | p (Wilcoxon) | p Holm | pH-favourable claim |
|---|---|---|---|---|---|---|
| short | ar6 | 10 | 0.190 | 0.4922 | 1.0000 | False |
| short | a | 10 | -0.167 | 0.0840 | 0.5039 | False |
| highnoise | ar6 | 10 | 0.076 | 0.3223 | 1.0000 | False |
| highnoise | a | 10 | -0.226 | 0.0098 | 0.0879 | False |
| longh | ar6 | 10 | -0.032 | 0.7695 | 1.0000 | False |
| longh | a | 10 | -0.142 | 0.0195 | 0.1562 | False |
| extrap | ar6 | 10 | -0.491 | 0.0020 | 0.0195 | True |
| extrap | a | 10 | -0.143 | 0.4316 | 1.0000 | False |
| obs2 | ar6 | 10 | 0.109 | 0.1602 | 0.8008 | False |
| obs2 | a | 10 | -0.181 | 0.0371 | 0.2598 | False |

Family B: predicted neutral / unfavourable (descriptive)

| scenario | comparator | n | mean D | p (Wilcoxon) | p Holm | pH-favourable claim |
|---|---|---|---|---|---|---|
| base | ar6 | 10 | 0.129 | 0.1055 | 0.3359 | False |
| base | a | 10 | -0.139 | 0.0840 | 0.3359 | False |
| lownoise | ar6 | 10 | 0.141 | 0.2754 | 0.5508 | False |
| lownoise | a | 10 | -0.273 | 0.0098 | 0.0684 | False |
| misspec | ar6 | 10 | 0.613 | 0.0273 | 0.1641 | False |
| misspec | a | 10 | -0.537 | 0.0488 | 0.2441 | False |
| neg | ar6 | 10 | 0.032 | 0.9219 | 0.9219 | False |
| neg | a | 10 | -0.117 | 0.0039 | 0.0312 | True |

## Descriptive contrasts vs control b and naive (unadjusted p, no claim)

| scenario | D vs b (wins, p) | D vs naive (wins, p) |
|---|---|---|
| base | -0.091 (6/10, 0.131) | 0.180 (0/10, 0.002) |
| short | -0.268 (6/10, 0.084) | 0.345 (2/10, 0.084) |
| lownoise | -0.329 (7/10, 0.027) | 0.328 (1/10, 0.014) |
| highnoise | -0.111 (8/10, 0.064) | -0.044 (7/10, 0.375) |
| longh | -0.081 (6/10, 0.084) | -0.013 (2/10, 0.432) |
| extrap | -0.254 (8/10, 0.049) | 0.590 (0/10, 0.002) |
| obs2 | -0.182 (8/10, 0.010) | 0.160 (1/10, 0.004) |
| misspec | -0.154 (6/10, 0.322) | 0.028 (3/10, 0.557) |
| neg | 0.003 (6/10, 1.000) | -0.160 (8/10, 0.105) |

## H3 (true-pH scenarios)

| scenario | n | H3a top-driver share (pass >= 0.7) | H3b share Pi_k > placebo, k=1..4 (pass k=1-3 >= 0.8; k=4 miscalibrated if >=0.8 or <=0.2) | H3c Spearman(Pi, Shapley) (pass >= 0.8) | Spearman Pi / Shapley vs realized power (drivers 1-4) |
|---|---|---|---|---|---|
| base | 10 | 0.80 (True) | [1.0, 1.0, 1.0, 1.0] (1-3 pass True; 4 miscal. True) | 0.69 (False) | 0.56 / 0.76 |
| short | 10 | 0.40 (False) | [0.9, 0.7, 0.3, 0.5] (1-3 pass False; 4 miscal. False) | 0.58 (False) | 0.32 / 0.44 |
| lownoise | 10 | 0.80 (True) | [1.0, 0.8, 0.9, 0.8] (1-3 pass True; 4 miscal. True) | 0.62 (False) | 0.56 / 0.80 |
| highnoise | 10 | 0.60 (False) | [0.9, 1.0, 0.9, 0.9] (1-3 pass True; 4 miscal. True) | 0.59 (False) | 0.22 / 0.62 |
| longh | 10 | 0.60 (False) | [1.0, 0.8, 1.0, 1.0] (1-3 pass True; 4 miscal. True) | 0.62 (False) | 0.22 / 0.66 |
| extrap | 10 | 0.60 (False) | [1.0, 0.9, 0.9, 1.0] (1-3 pass True; 4 miscal. True) | 0.54 (False) | 0.34 / 0.24 |
| obs2 | 10 | 0.50 (False) | [1.0, 1.0, 0.9, 1.0] (1-3 pass True; 4 miscal. True) | 0.69 (False) | 0.12 / 0.70 |

## Solver (pH arm, test origins)

| scenario | mean S | max S | share of months at cap | gate pass share |
|---|---|---|---|---|
| base | 6.18 | 16 | 0.053 | 0.90 |
| short | 3.92 | 8 | 0.000 | 1.00 |
| lownoise | 5.71 | 16 | 0.017 | 0.90 |
| highnoise | 6.19 | 16 | 0.036 | 0.80 |
| longh | 6.21 | 16 | 0.097 | 0.30 |
| extrap | 7.12 | 16 | 0.061 | 0.80 |
| obs2 | 5.71 | 16 | 0.028 | 1.00 |
| misspec | 3.61 | 8 | 0.000 | 1.00 |
| neg | 4.18 | 8 | 0.000 | 1.00 |

Mean wall per unit in these files: 5279.3s over 90 units.
