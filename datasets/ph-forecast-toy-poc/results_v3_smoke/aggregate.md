# v3 aggregate

Units per scenario: {'base': 1, 'extrap': 1, 'highnoise': 1, 'longh': 1, 'lownoise': 1, 'misspec': 1, 'neg': 1, 'obs2': 1, 'short': 1}. Band = scored horizon band; MASE = macro over countries, ensemble mean.

## Dose table (mean MASE over seeds; D = pH minus comparator, negative favours pH)

| scenario | band | n | pH | a | b | AR6 | naive | D vs AR6 (wins, p, p_holm) | D vs a (wins, p, p_holm) |
|---|---|---|---|---|---|---|---|---|---|
| base | h6-12 | 1 | 2.623 | 2.569 | 2.614 | 2.577 | 2.301 | 0.046 (0/1, 1.000, 1.000) | 0.054 (0/1, 1.000, 1.000) |
| short | h6-12 | 1 | 3.596 | 3.163 | 3.534 | 3.350 | 3.365 | 0.246 (0/1, 1.000, 1.000) | 0.433 (0/1, 1.000, 1.000) |
| lownoise | h6-12 | 1 | 5.241 | 5.163 | 5.099 | 5.012 | 4.434 | 0.229 (0/1, 1.000, 1.000) | 0.078 (0/1, 1.000, 1.000) |
| highnoise | h6-12 | 1 | 1.673 | 1.645 | 1.653 | 1.682 | 1.608 | -0.009 (1/1, 1.000, 1.000) | 0.028 (0/1, 1.000, 1.000) |
| longh | h13-24 | 1 | 3.290 | 3.296 | 3.197 | 3.277 | 3.123 | 0.013 (0/1, 1.000, 1.000) | -0.006 (1/1, 1.000, 1.000) |
| extrap | h6-12 | 1 | 1.762 | 1.711 | 1.715 | 1.962 | 1.054 | -0.199 (1/1, 1.000, 1.000) | 0.051 (0/1, 1.000, 1.000) |
| obs2 | h6-12 | 1 | 2.629 | 2.615 | 2.598 | 2.577 | 2.301 | 0.052 (0/1, 1.000, 1.000) | 0.015 (0/1, 1.000, 1.000) |
| misspec | h6-12 | 1 | 4.756 | 4.975 | 5.080 | 5.214 | 5.726 | -0.458 (1/1, 1.000, 1.000) | -0.219 (1/1, 1.000, 1.000) |
| neg | h6-12 | 1 | 2.831 | 2.810 | 2.706 | 2.819 | 3.411 | 0.013 (0/1, 1.000, 1.000) | 0.021 (0/1, 1.000, 1.000) |

## Pre-registered Holm families

Family A: predicted pH-favourable (confirmatory)

| scenario | comparator | n | mean D | p (Wilcoxon) | p Holm | pH-favourable claim |
|---|---|---|---|---|---|---|
| short | ar6 | 1 | 0.246 | 1.0000 | 1.0000 | False |
| short | a | 1 | 0.433 | 1.0000 | 1.0000 | False |
| highnoise | ar6 | 1 | -0.009 | 1.0000 | 1.0000 | False |
| highnoise | a | 1 | 0.028 | 1.0000 | 1.0000 | False |
| longh | ar6 | 1 | 0.013 | 1.0000 | 1.0000 | False |
| longh | a | 1 | -0.006 | 1.0000 | 1.0000 | False |
| extrap | ar6 | 1 | -0.199 | 1.0000 | 1.0000 | False |
| extrap | a | 1 | 0.051 | 1.0000 | 1.0000 | False |
| obs2 | ar6 | 1 | 0.052 | 1.0000 | 1.0000 | False |
| obs2 | a | 1 | 0.015 | 1.0000 | 1.0000 | False |

Family B: predicted neutral / unfavourable (descriptive)

| scenario | comparator | n | mean D | p (Wilcoxon) | p Holm | pH-favourable claim |
|---|---|---|---|---|---|---|
| base | ar6 | 1 | 0.046 | 1.0000 | 1.0000 | False |
| base | a | 1 | 0.054 | 1.0000 | 1.0000 | False |
| lownoise | ar6 | 1 | 0.229 | 1.0000 | 1.0000 | False |
| lownoise | a | 1 | 0.078 | 1.0000 | 1.0000 | False |
| misspec | ar6 | 1 | -0.458 | 1.0000 | 1.0000 | False |
| misspec | a | 1 | -0.219 | 1.0000 | 1.0000 | False |
| neg | ar6 | 1 | 0.013 | 1.0000 | 1.0000 | False |
| neg | a | 1 | 0.021 | 1.0000 | 1.0000 | False |

## Descriptive contrasts vs control b and naive (unadjusted p, no claim)

| scenario | D vs b (wins, p) | D vs naive (wins, p) |
|---|---|---|
| base | 0.010 (0/1, 1.000) | 0.322 (0/1, 1.000) |
| short | 0.062 (0/1, 1.000) | 0.231 (0/1, 1.000) |
| lownoise | 0.142 (0/1, 1.000) | 0.807 (0/1, 1.000) |
| highnoise | 0.019 (0/1, 1.000) | 0.065 (0/1, 1.000) |
| longh | 0.093 (0/1, 1.000) | 0.167 (0/1, 1.000) |
| extrap | 0.047 (0/1, 1.000) | 0.708 (0/1, 1.000) |
| obs2 | 0.032 (0/1, 1.000) | 0.328 (0/1, 1.000) |
| misspec | -0.324 (1/1, 1.000) | -0.971 (1/1, 1.000) |
| neg | 0.125 (0/1, 1.000) | -0.580 (1/1, 1.000) |

## H3 (true-pH scenarios)

| scenario | n | H3a top-driver share (pass >= 0.7) | H3b share Pi_k > placebo, k=1..4 (pass k=1-3 >= 0.8; k=4 miscalibrated if >=0.8 or <=0.2) | H3c Spearman(Pi, Shapley) (pass >= 0.8) | Spearman Pi / Shapley vs realized power (drivers 1-4) |
|---|---|---|---|---|---|
| base | 1 | 1.00 (True) | [1.0, 1.0, 1.0, 1.0] (1-3 pass True; 4 miscal. True) | 0.90 (True) | 0.80 / 1.00 |
| short | 1 | 0.00 (False) | [0.0, 0.0, 0.0, 0.0] (1-3 pass False; 4 miscal. True) | 0.10 (False) | -0.80 / -0.80 |
| lownoise | 1 | 1.00 (True) | [1.0, 0.0, 0.0, 1.0] (1-3 pass False; 4 miscal. True) | 0.90 (True) | 0.40 / 0.40 |
| highnoise | 1 | 0.00 (False) | [1.0, 1.0, 1.0, 1.0] (1-3 pass True; 4 miscal. True) | 0.50 (False) | 0.20 / 1.00 |
| longh | 1 | 0.00 (False) | [1.0, 0.0, 1.0, 1.0] (1-3 pass False; 4 miscal. True) | -0.40 (False) | -0.40 / 1.00 |
| extrap | 1 | 1.00 (True) | [1.0, 0.0, 1.0, 1.0] (1-3 pass False; 4 miscal. True) | 1.00 (True) | 0.20 / 0.20 |
| obs2 | 1 | 0.00 (False) | [1.0, 1.0, 1.0, 1.0] (1-3 pass True; 4 miscal. True) | 0.30 (False) | -0.40 / 1.00 |

## Solver (pH arm, test origins)

| scenario | mean S | max S | share of months at cap | gate pass share |
|---|---|---|---|---|
| base | 2.00 | 2 | 0.000 | 1.00 |
| short | 2.00 | 2 | 0.000 | 1.00 |
| lownoise | 2.00 | 2 | 0.000 | 1.00 |
| highnoise | 2.00 | 2 | 0.000 | 1.00 |
| longh | 2.00 | 2 | 0.000 | 1.00 |
| extrap | 2.00 | 2 | 0.000 | 1.00 |
| obs2 | 2.00 | 2 | 0.000 | 1.00 |
| misspec | 2.00 | 2 | 0.000 | 1.00 |
| neg | 2.00 | 2 | 0.000 | 1.00 |

Mean wall per unit in these files: 10.0s over 9 units.
