## R1. Pandemic rule for the declared hybrid (folds 2021 and 2022)

| contrast | h | n | difference | 95% quarter bootstrap | 95% country bootstrap |
|---|---|---|---|---|---|
| fold 2021: downweight - full weight | 1 | 107 | -0.002 | [-0.007, +0.003] | [-0.004, +0.001] |
| fold 2021: downweight - exclude 2020-21 | 1 | 107 | +0.076 | [+0.003, +0.156] | [-0.010, +0.165] |
| fold 2021: downweight - full weight | 4 | 91 | -0.002 | [-0.030, +0.027] | [-0.006, +0.003] |
| fold 2021: downweight - exclude 2020-21 | 4 | 91 | -0.076 | [-0.134, -0.004] | [-0.234, +0.084] |
| fold 2022: downweight - full weight | 1 | 109 | -0.017 | [-0.080, +0.050] | [-0.065, +0.025] |
| fold 2022: downweight - exclude 2020-21 | 1 | 109 | -0.028 | [-0.076, +0.025] | [-0.076, +0.025] |
| fold 2022: downweight - full weight | 4 | 100 | +0.089 | [-0.162, +0.339] | [-0.039, +0.210] |
| fold 2022: downweight - exclude 2020-21 | 4 | 100 | -0.359 | [-0.582, -0.152] | [-0.538, -0.184] |

## R1. Mean absolute error of the declared hybrid (without 2020-21 folds)

| h1 | h2 | h3 | h4 |
|---|---|---|---|
| 0.429 | 0.565 | 0.642 | 0.672 |

## R3. Seasonal start: zero start (declared) - data start (without 2020-21 folds)

| contrast | h | n | difference | 95% quarter bootstrap | 95% country bootstrap |
|---|---|---|---|---|---|
| zero start - data start | 1 | 978 | +0.001 | [-0.011, +0.012] | [-0.010, +0.011] |
| zero start - data start | 2 | 978 | -0.020 | [-0.043, +0.001] | [-0.037, -0.004] |
| zero start - data start | 3 | 958 | -0.017 | [-0.049, +0.015] | [-0.043, +0.007] |
| zero start - data start | 4 | 958 | -0.015 | [-0.054, +0.027] | [-0.048, +0.014] |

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

The 5 largest amplitudes (COL, PER, SRB, FIN, MNE), zero start - data start:

| contrast | h | n | difference | 95% quarter bootstrap | 95% country bootstrap |
|---|---|---|---|---|---|
| 5 most seasonal | 1 | 169 | +0.017 | [-0.018, +0.057] | [-0.018, +0.052] |
| 5 most seasonal | 2 | 170 | +0.002 | [-0.046, +0.050] | [-0.060, +0.058] |
| 5 most seasonal | 3 | 163 | +0.015 | [-0.032, +0.059] | [-0.045, +0.085] |
| 5 most seasonal | 4 | 164 | +0.002 | [-0.065, +0.067] | [-0.049, +0.060] |

The 8 largest amplitudes (COL, PER, SRB, FIN, MNE, TUR, ROU, CYP), zero start - data start:

| contrast | h | n | difference | 95% quarter bootstrap | 95% country bootstrap |
|---|---|---|---|---|---|
| 8 most seasonal | 1 | 276 | +0.007 | [-0.017, +0.030] | [-0.026, +0.038] |
| 8 most seasonal | 2 | 276 | -0.016 | [-0.055, +0.023] | [-0.060, +0.027] |
| 8 most seasonal | 3 | 268 | -0.010 | [-0.048, +0.027] | [-0.074, +0.046] |
| 8 most seasonal | 4 | 268 | -0.017 | [-0.073, +0.037] | [-0.070, +0.033] |

## R4. Stability of the learned seasonal profiles

- zero start: lowest seed-pair correlation per fold 2012-2022: 0.935, 0.952, 0.974, 0.992, 0.987, 0.994, 0.994, 0.994, 0.993, 0.986, 0.899 (minimum 0.899)
- data start: lowest seed-pair correlation per fold 2012-2022: 0.984, 0.997, 0.991, 0.996, 0.993, 0.993, 0.998, 0.996, 0.961, 0.989, 0.997 (minimum 0.961)
- across seeds (fold 2022): mean correlation 0.934 (pairs 0.999, 0.905, 0.899)
- trained through 2019 (fold 2020) vs through 2022: correlation 0.991

## R2. H8 contrasts with both bootstraps (without 2020-21 folds)

| contrast | h | n | difference | 95% quarter bootstrap | 95% country bootstrap |
|---|---|---|---|---|---|
| local linear, per country | 1 | 948 | -0.001 | [-0.022, +0.018] | [-0.031, +0.024] |
| local linear, per country | 2 | 952 | -0.061 | [-0.100, -0.025] | [-0.121, -0.019] |
| local linear, per country | 3 | 932 | -0.122 | [-0.168, -0.076] | [-0.212, -0.051] |
| local linear, per country | 4 | 938 | -0.273 | [-0.329, -0.218] | [-0.425, -0.151] |
| SARIMA regression, per country (h=1) | 1 | 902 | -0.010 | [-0.046, +0.023] | [-0.044, +0.021] |
| pooled ridge | 1 | 978 | -0.036 | [-0.058, -0.015] | [-0.084, +0.002] |
| pooled ridge | 2 | 978 | -0.044 | [-0.084, -0.005] | [-0.083, -0.010] |
| pooled ridge | 3 | 958 | -0.115 | [-0.157, -0.070] | [-0.166, -0.065] |
| pooled ridge | 4 | 958 | -0.185 | [-0.247, -0.121] | [-0.259, -0.111] |
| pooled ridge + country seasonal effects | 1 | 978 | -0.034 | [-0.055, -0.012] | [-0.080, +0.005] |
| pooled ridge + country seasonal effects | 2 | 978 | -0.042 | [-0.081, -0.004] | [-0.081, -0.008] |
| pooled ridge + country seasonal effects | 3 | 958 | -0.113 | [-0.155, -0.069] | [-0.164, -0.063] |
| pooled ridge + country seasonal effects | 4 | 958 | -0.185 | [-0.247, -0.121] | [-0.259, -0.111] |
| LSTNet (pooled) | 1 | 978 | -0.024 | [-0.041, -0.007] | [-0.044, -0.007] |
| LSTNet (pooled) | 2 | 978 | -0.010 | [-0.030, +0.009] | [-0.029, +0.006] |
| LSTNet (pooled) | 3 | 958 | +0.015 | [-0.004, +0.034] | [-0.008, +0.036] |
| LSTNet (pooled) | 4 | 958 | +0.011 | [-0.008, +0.029] | [-0.011, +0.033] |
| init | 1 | 978 | +0.020 | [+0.000, +0.037] | [+0.001, +0.041] |
| init | 2 | 978 | +0.004 | [-0.029, +0.035] | [-0.020, +0.030] |
| init | 3 | 958 | -0.044 | [-0.087, -0.001] | [-0.086, -0.000] |
| init | 4 | 958 | -0.119 | [-0.176, -0.064] | [-0.197, -0.049] |

## R8. Group-out: declared hybrid without the group's training targets - persistence

| contrast | h | n | difference | 95% quarter bootstrap | 95% country bootstrap |
|---|---|---|---|---|---|
| Balkans out - persistence | 1 | 99 | -0.010 | [-0.183, +0.165] | [-0.138, +0.117] |
| Balkans out - trained with it | 1 | 99 | +0.111 | [-0.010, +0.230] | [-0.054, +0.243] |
| Balkans out - persistence | 4 | 100 | +0.441 | [+0.066, +0.837] | [-0.315, +1.710] |
| Balkans out - trained with it | 4 | 100 | +0.814 | [+0.580, +1.071] | [+0.153, +1.615] |
| Europe out - persistence | 1 | 682 | +0.250 | [+0.200, +0.299] | [+0.211, +0.291] |
| Europe out - trained with it | 1 | 682 | +0.424 | [+0.363, +0.489] | [+0.360, +0.497] |
| Europe out - persistence | 4 | 676 | +0.747 | [+0.560, +0.934] | [+0.593, +0.904] |
| Europe out - trained with it | 4 | 676 | +1.038 | [+0.826, +1.261] | [+0.901, +1.179] |
| Other Latin America out - persistence | 1 | 56 | +0.096 | [+0.047, +0.142] | [+0.071, +0.112] |
| Other Latin America out - trained with it | 1 | 56 | +0.055 | [-0.030, +0.142] | [+0.024, +0.077] |
| Other Latin America out - persistence | 4 | 50 | +0.151 | [-0.004, +0.310] | [+0.047, +0.248] |
| Other Latin America out - trained with it | 4 | 50 | +0.250 | [+0.120, +0.395] | [+0.139, +0.352] |
| Pacific Alliance out - persistence | 1 | 141 | +0.085 | [+0.030, +0.139] | [+0.051, +0.126] |
| Pacific Alliance out - trained with it | 1 | 141 | +0.438 | [+0.352, +0.520] | [+0.099, +0.782] |
| Pacific Alliance out - persistence | 4 | 132 | +0.812 | [+0.722, +0.897] | [+0.396, +1.165] |
| Pacific Alliance out - trained with it | 4 | 132 | +0.809 | [+0.729, +0.886] | [+0.357, +1.212] |
