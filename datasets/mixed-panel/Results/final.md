## R1. Pandemic rule for the declared hybrid (folds 2021 and 2022)

| contrast | h | n | difference | 95% quarter bootstrap | 95% country bootstrap |
|---|---|---|---|---|---|
| fold 2021: downweight - full weight | 1 | 107 | -0.018 | [-0.023, -0.009] | [-0.035, -0.002] |
| fold 2021: downweight - exclude 2020-21 | 1 | 107 | +0.004 | [-0.010, +0.017] | [-0.016, +0.026] |
| fold 2021: downweight - full weight | 4 | 91 | +0.009 | [-0.081, +0.141] | [-0.048, +0.063] |
| fold 2021: downweight - exclude 2020-21 | 4 | 91 | -0.068 | [-0.251, +0.061] | [-0.190, +0.037] |
| fold 2022: downweight - full weight | 1 | 109 | +0.001 | [-0.032, +0.034] | [-0.026, +0.027] |
| fold 2022: downweight - exclude 2020-21 | 1 | 109 | +0.011 | [-0.070, +0.062] | [-0.019, +0.041] |
| fold 2022: downweight - full weight | 4 | 100 | +0.072 | [-0.046, +0.190] | [-0.024, +0.176] |
| fold 2022: downweight - exclude 2020-21 | 4 | 100 | -0.255 | [-0.912, +0.301] | [-0.474, -0.054] |

## R1. Mean absolute error of the declared hybrid (without 2020-21 folds)

| h1 | h2 | h3 | h4 |
|---|---|---|---|
| 0.428 | 0.585 | 0.659 | 0.687 |

## R3. Seasonal start: data start - zero start (without 2020-21 folds)

| contrast | h | n | difference | 95% quarter bootstrap | 95% country bootstrap |
|---|---|---|---|---|---|
| data start - zero start | 1 | 978 | -0.001 | [-0.012, +0.011] | [-0.011, +0.010] |
| data start - zero start | 2 | 978 | +0.020 | [-0.001, +0.044] | [+0.004, +0.035] |
| data start - zero start | 3 | 958 | +0.017 | [-0.013, +0.050] | [-0.006, +0.043] |
| data start - zero start | 4 | 958 | +0.015 | [-0.026, +0.056] | [-0.014, +0.047] |

One quarter, by economy (sorted by seasonal amplitude, fold 2022):

| economy | amplitude (pp) | data - zero start |
|---|---|---|
| FIN | 1.89 | +0.004 |
| COL | 1.83 | -0.056 |
| TUR | 1.63 | -0.057 |
| PER | 1.47 | -0.033 |
| SRB | 1.16 | -0.058 |
| CYP | 1.08 | +0.063 |
| ITA | 1.04 | +0.034 |
| SWE | 1.01 | -0.014 |
| GRC | 1.00 | -0.025 |
| MNE | 0.98 | +0.046 |
| ROU | 0.97 | +0.023 |
| LTU | 0.97 | -0.030 |
| POL | 0.82 | +0.006 |
| SVN | 0.62 | -0.005 |
| CHE | 0.56 | +0.005 |
| NLD | 0.53 | +0.009 |
| MKD | 0.52 | +0.026 |
| AUT | 0.52 | -0.010 |
| PRT | 0.52 | +0.011 |
| CHL | 0.51 | +0.020 |
| URY | 0.49 | -0.014 |
| DEU | 0.48 | -0.012 |
| BEL | 0.47 | +0.014 |
| NOR | 0.47 | +0.009 |
| HUN | 0.45 | +0.026 |
| MEX | 0.44 | +0.003 |
| CZE | 0.35 | -0.016 |
| DOM | 0.21 | -0.013 |

Spearman(amplitude, gain) = -0.22 over 28 economies (negative: larger amplitude, larger gain).

## R4. Stability of the learned seasonal profiles

- across seeds (fold 2022): mean correlation 0.998 (pairs 0.998, 0.998, 0.997)
- trained through 2019 (fold 2020) vs through 2022: correlation 0.995

## R8. Group-out: declared hybrid without the group's training targets - persistence

| contrast | h | n | difference | 95% quarter bootstrap | 95% country bootstrap |
|---|---|---|---|---|---|
| Balkans out - persistence | 1 | 99 | +0.041 | [-0.139, +0.207] | [-0.086, +0.111] |
| Balkans out - trained with it | 1 | 99 | +0.151 | [+0.003, +0.279] | [-0.018, +0.265] |
| Balkans out - persistence | 4 | 100 | +0.525 | [+0.158, +0.889] | [-0.381, +1.810] |
| Balkans out - trained with it | 4 | 100 | +0.925 | [+0.675, +1.164] | [+0.206, +1.639] |
| Europe out - persistence | 1 | 682 | +0.171 | [+0.120, +0.225] | [+0.141, +0.205] |
| Europe out - trained with it | 1 | 682 | +0.344 | [+0.271, +0.421] | [+0.264, +0.432] |
| Europe out - persistence | 4 | 676 | +0.347 | [+0.129, +0.573] | [+0.188, +0.505] |
| Europe out - trained with it | 4 | 676 | +0.615 | [+0.401, +0.867] | [+0.479, +0.751] |
| Other Latin America out - persistence | 1 | 56 | +0.040 | [-0.003, +0.082] | [+0.030, +0.055] |
| Other Latin America out - trained with it | 1 | 56 | +0.014 | [-0.067, +0.097] | [+0.009, +0.021] |
| Other Latin America out - persistence | 4 | 50 | +0.015 | [-0.113, +0.139] | [-0.045, +0.070] |
| Other Latin America out - trained with it | 4 | 50 | +0.170 | [+0.068, +0.285] | [+0.028, +0.302] |
| Pacific Alliance out - persistence | 1 | 141 | +0.125 | [+0.061, +0.183] | [+0.092, +0.156] |
| Pacific Alliance out - trained with it | 1 | 141 | +0.495 | [+0.397, +0.593] | [+0.107, +0.888] |
| Pacific Alliance out - persistence | 4 | 132 | +0.871 | [+0.788, +0.946] | [+0.372, +1.320] |
| Pacific Alliance out - trained with it | 4 | 132 | +0.842 | [+0.743, +0.927] | [+0.266, +1.347] |
