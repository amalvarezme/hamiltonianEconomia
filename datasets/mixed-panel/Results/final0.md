## R1. Pandemic rule for the declared hybrid (folds 2021 and 2022)

| contrast | h | n | difference | 95% quarter bootstrap | 95% country bootstrap |
|---|---|---|---|---|---|
| fold 2021: downweight - full weight | 1 | 107 | -0.002 | [-0.007, +0.003] | [-0.004, +0.001] |
| fold 2021: downweight - exclude 2020-21 | 1 | 107 | +0.076 | [+0.003, +0.156] | [-0.012, +0.170] |
| fold 2021: downweight - full weight | 4 | 91 | -0.002 | [-0.030, +0.027] | [-0.006, +0.003] |
| fold 2021: downweight - exclude 2020-21 | 4 | 91 | -0.076 | [-0.137, -0.004] | [-0.243, +0.081] |
| fold 2022: downweight - full weight | 1 | 109 | -0.017 | [-0.080, +0.050] | [-0.060, +0.026] |
| fold 2022: downweight - exclude 2020-21 | 1 | 109 | -0.028 | [-0.076, +0.025] | [-0.081, +0.024] |
| fold 2022: downweight - full weight | 4 | 100 | +0.089 | [-0.162, +0.339] | [-0.050, +0.206] |
| fold 2022: downweight - exclude 2020-21 | 4 | 100 | -0.359 | [-0.640, -0.152] | [-0.543, -0.185] |

## R1. Mean absolute error of the declared hybrid (without 2020-21 folds)

| h1 | h2 | h3 | h4 |
|---|---|---|---|
| 0.429 | 0.565 | 0.642 | 0.672 |

## R3. Seasonal start: zero start (declared) - data start (without 2020-21 folds)

| contrast | h | n | difference | 95% quarter bootstrap | 95% country bootstrap |
|---|---|---|---|---|---|
| zero start - data start | 1 | 978 | +0.001 | [-0.011, +0.012] | [-0.010, +0.011] |
| zero start - data start | 2 | 978 | -0.020 | [-0.044, +0.001] | [-0.035, -0.004] |
| zero start - data start | 3 | 958 | -0.017 | [-0.050, +0.013] | [-0.043, +0.006] |
| zero start - data start | 4 | 958 | -0.015 | [-0.056, +0.026] | [-0.047, +0.014] |

One quarter, by economy (sorted by seasonal amplitude, fold 2022):

| economy | amplitude (pp) | zero start - data start |
|---|---|---|
| COL | 1.00 | +0.056 |
| PER | 0.91 | +0.033 |
| SRB | 0.82 | +0.058 |
| FIN | 0.80 | -0.004 |
| MNE | 0.78 | -0.046 |
| TUR | 0.77 | +0.057 |
| ROU | 0.73 | -0.023 |
| CYP | 0.72 | -0.063 |
| ITA | 0.72 | -0.034 |
| GRC | 0.71 | +0.025 |
| LTU | 0.70 | +0.030 |
| POL | 0.66 | -0.006 |
| SWE | 0.65 | +0.014 |
| SVN | 0.58 | +0.005 |
| CHE | 0.57 | -0.005 |
| AUT | 0.56 | +0.010 |
| MKD | 0.55 | -0.026 |
| NLD | 0.55 | -0.009 |
| DEU | 0.52 | +0.012 |
| CHL | 0.51 | -0.020 |
| HUN | 0.51 | -0.026 |
| PRT | 0.49 | -0.011 |
| URY | 0.48 | +0.014 |
| MEX | 0.47 | -0.003 |
| NOR | 0.46 | -0.009 |
| CZE | 0.36 | +0.016 |
| BEL | 0.32 | -0.014 |
| DOM | 0.21 | +0.013 |

Spearman(amplitude, zero start - data start) = +0.20 over 28 economies.

## R4. Stability of the learned seasonal profiles

- across seeds (fold 2022): mean correlation 0.934 (pairs 0.999, 0.905, 0.899)
- trained through 2019 (fold 2020) vs through 2022: correlation 0.991

## R8. Group-out: declared hybrid without the group's training targets - persistence

| contrast | h | n | difference | 95% quarter bootstrap | 95% country bootstrap |
|---|---|---|---|---|---|
| Balkans out - persistence | 1 | 99 | -0.010 | [-0.196, +0.156] | [-0.138, +0.065] |
| Balkans out - trained with it | 1 | 99 | +0.111 | [-0.016, +0.230] | [-0.054, +0.243] |
| Balkans out - persistence | 4 | 100 | +0.441 | [+0.057, +0.820] | [-0.315, +1.710] |
| Balkans out - trained with it | 4 | 100 | +0.814 | [+0.580, +1.041] | [+0.153, +1.615] |
| Europe out - persistence | 1 | 682 | +0.250 | [+0.197, +0.302] | [+0.211, +0.293] |
| Europe out - trained with it | 1 | 682 | +0.424 | [+0.357, +0.488] | [+0.359, +0.497] |
| Europe out - persistence | 4 | 676 | +0.747 | [+0.551, +0.932] | [+0.593, +0.904] |
| Europe out - trained with it | 4 | 676 | +1.038 | [+0.827, +1.260] | [+0.901, +1.180] |
| Other Latin America out - persistence | 1 | 56 | +0.096 | [+0.047, +0.144] | [+0.071, +0.112] |
| Other Latin America out - trained with it | 1 | 56 | +0.055 | [-0.034, +0.152] | [+0.024, +0.077] |
| Other Latin America out - persistence | 4 | 50 | +0.151 | [-0.003, +0.316] | [+0.047, +0.248] |
| Other Latin America out - trained with it | 4 | 50 | +0.250 | [+0.129, +0.395] | [+0.139, +0.352] |
| Pacific Alliance out - persistence | 1 | 141 | +0.085 | [+0.030, +0.136] | [+0.051, +0.126] |
| Pacific Alliance out - trained with it | 1 | 141 | +0.438 | [+0.354, +0.525] | [+0.099, +0.782] |
| Pacific Alliance out - persistence | 4 | 132 | +0.812 | [+0.723, +0.893] | [+0.396, +1.165] |
| Pacific Alliance out - trained with it | 4 | 132 | +0.809 | [+0.728, +0.884] | [+0.357, +1.212] |
