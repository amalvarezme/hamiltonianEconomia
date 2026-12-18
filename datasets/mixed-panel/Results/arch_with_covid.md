# Architecture factorial (with 2020-2021 folds)

Mean absolute error (percentage points), errors averaged over seeds per cell.

| arm | h1 | h2 | h3 | h4 |
|---|---|---|---|---|
| attention + ridge | 0.476 | 0.682 | 0.787 | 0.880 |
| LSTNet core + ridge | 0.483 | 0.669 | 0.784 | 0.875 |
| attention + highway | 0.487 | 0.696 | 0.795 | 0.831 |
| LSTNet core + highway | 0.482 | 0.665 | 0.752 | 0.793 |
| LSTNet (pooled) | 0.517 | 0.676 | 0.751 | 0.784 |

Paired difference, arm minus `attention + ridge` (negative: the arm is better).

| arm | h | n | difference | 95% quarter bootstrap | 95% country bootstrap | economies where arm is better |
|---|---|---|---|---|---|---|
| LSTNet core + ridge | 1 | 1188 | +0.007 | [-0.009, +0.023] | [-0.004, +0.019] | 13/28 |
| LSTNet core + ridge | 2 | 1179 | -0.013 | [-0.063, +0.024] | [-0.029, +0.005] | 18/28 |
| LSTNet core + ridge | 3 | 1150 | -0.003 | [-0.038, +0.032] | [-0.025, +0.018] | 16/28 |
| LSTNet core + ridge | 4 | 1142 | -0.005 | [-0.040, +0.030] | [-0.030, +0.020] | 13/28 |
| attention + highway | 1 | 1188 | +0.011 | [-0.012, +0.034] | [-0.006, +0.031] | 11/28 |
| attention + highway | 2 | 1179 | +0.014 | [-0.028, +0.050] | [-0.018, +0.049] | 11/28 |
| attention + highway | 3 | 1150 | +0.008 | [-0.033, +0.051] | [-0.029, +0.041] | 13/28 |
| attention + highway | 4 | 1142 | -0.049 | [-0.101, +0.003] | [-0.105, +0.002] | 15/28 |
| LSTNet core + highway | 1 | 1188 | +0.006 | [-0.015, +0.026] | [-0.009, +0.025] | 15/28 |
| LSTNet core + highway | 2 | 1179 | -0.017 | [-0.063, +0.022] | [-0.040, +0.009] | 17/28 |
| LSTNet core + highway | 3 | 1150 | -0.035 | [-0.082, +0.010] | [-0.069, +0.000] | 19/28 |
| LSTNet core + highway | 4 | 1142 | -0.087 | [-0.138, -0.031] | [-0.153, -0.030] | 21/28 |
| LSTNet (pooled) | 1 | 1188 | +0.041 | [+0.016, +0.064] | [+0.017, +0.066] | 8/28 |
| LSTNet (pooled) | 2 | 1179 | -0.006 | [-0.043, +0.029] | [-0.032, +0.019] | 14/28 |
| LSTNet (pooled) | 3 | 1150 | -0.036 | [-0.089, +0.015] | [-0.082, +0.006] | 17/28 |
| LSTNet (pooled) | 4 | 1142 | -0.096 | [-0.150, -0.042] | [-0.164, -0.038] | 20/28 |

By group: mean absolute error at one and four quarters.

| arm | Europe h1 | Europe h4 | Balkans h1 | Balkans h4 | Pacific Alliance h1 | Pacific Alliance h4 | Other Latin America h1 | Other Latin America h4 |
|---|---|---|---|---|---|---|---|---|
| attention + ridge | 0.406 | 0.759 | 0.880 | 1.736 | 0.478 | 0.840 | 0.604 | 0.912 |
| LSTNet core + ridge | 0.411 | 0.756 | 0.914 | 1.750 | 0.479 | 0.833 | 0.609 | 0.851 |
| attention + highway | 0.415 | 0.727 | 0.932 | 1.494 | 0.495 | 0.896 | 0.551 | 0.737 |
| LSTNet core + highway | 0.404 | 0.695 | 0.958 | 1.456 | 0.483 | 0.843 | 0.587 | 0.665 |
| LSTNet (pooled) | 0.442 | 0.673 | 0.950 | 1.449 | 0.527 | 0.857 | 0.624 | 0.764 |
