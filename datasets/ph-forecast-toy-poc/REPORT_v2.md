# Port-Hamiltonian toy v2: dose-response over nonlinearity and non-stationarity

**Status of the evidence.** Debugging evidence only, not evidence for H1-H3. One seed for the panel, two
ensemble members per arm, one training run, no significance test beyond the paired country-level standard
errors reported below (9 countries, not independent of the shared generating structure). Everything is copied
from `results_v2/results_v2.json` (per-scenario files `results_v2/<scenario>.json`, logs `results_v2/run_log_v2.txt`).
Ground truth and every generating parameter: `generated_v2/TOY_v2.md`. v1 files (`REPORT.md`, `results/`,
`generated/`) are unchanged.

## Design and run

- Scenarios: `mild_off` (= v1 `ph`, same panel), `mild_on`, `strong_off`, `strong_on`, and `neg_on` (v1 negative
  control with the non-stationary drivers). Strong = double-well quartic energy, state-dependent R(x) and G(x),
  convex readout; on = mean break at 58%, GARCH volatility with a break at 72%, recession shocks, port-2 drift.
  All remain strictly dissipative port-Hamiltonian systems (eps = 0.04 > 0) with driver 4 exactly irrelevant
  (tests in `test_generate_v2.py`). The training mean is the first 50% only, so the breaks are out of sample.
- Arms (parameter counts 1214 / 1233 / 1204 / 1203, all within 5%): pH (`ph_class`, S = 4), unstructured (`a_class`),
  stable ODE with learned kappa > 1 (`b_learned`) and with fixed kappa = 1.5 (`b_fixed`), plus AR(6) and naive.
- Applied equally to every arm: S = 4 substeps with convergence gates, mandatory AR(6) and naive, the declared
  infinite-interval rule (see below), horizon-dependent spread rescaling estimated on calibration origins only,
  per-driver H3 tables, Kendall W.
- Run: 5 scenario processes in parallel (8 training workers each, 24 cores), 250 epochs, E = 2 members, S = 4.
  **Total wall-clock 687 s (11.5 min)**; training wall 590-659 s per scenario. Shrunk from v1: 250 instead of 300
  epochs, 2 members, and `ph_single` was dropped (the class-aware vs single-variance ablation is not part of v2).
  The pH energy uses `nu = 0.5` (v1: 0.05) so that `psi` can represent the double well; `mild_off` therefore
  differs from the v1 run in training, not in data.
- Declared infinite-interval rule: ACI is unclipped, per country and horizon; the quantile index is
  `ceil((n+1)(1-alpha))` and an interval is infinite when it exceeds the memory n (n >= 4 for 80%, n >= 19 for
  95% are required). `coverage_incl_infinite` counts infinite intervals as covered, `coverage_finite_only` drops
  them, and interval scores are computed on the **common finite set** (finite for every arm), whose size is given.

## 1. Accuracy: MASE at horizons 6-12 (ensemble mean; macro over countries)

| scenario | ph_class | a_class | b_learned | b_fixed | ar6 | naive |
|---|---|---|---|---|---|---|
| mild_off | 2.232 | 2.216 | 2.590 | 2.593 | 2.150 | 3.362 |
| mild_on | 3.372 | 3.481 | 3.442 | 3.521 | 3.246 | 4.293 |
| strong_off | 2.468 | 2.376 | 2.491 | 2.690 | 2.296 | 2.329 |
| strong_on | 2.295 | 2.544 | 2.382 | 2.585 | 2.527 | 2.591 |
| neg_on | 4.203 | 4.246 | 4.178 | 4.245 | 4.280 | 4.063 |

Single-member spread for the pH arm (two members) and paired difference over countries, pH minus comparator, h = 6-12 (negative = pH better; `k/9` = countries where pH is better):

| scenario | pH members | pH-AR6 | pH-naive | pH-a | pH-b_learned | pH-b_fixed |
|---|---|---|---|---|---|---|
| mild_off | 2.311, 2.404 | +0.082 +- 0.212 (3/9) | -1.130 +- 0.208 (9/9) | +0.016 +- 0.079 (4/9) | -0.358 +- 0.123 (7/9) | -0.361 +- 0.105 (8/9) |
| mild_on | 3.422, 3.555 | +0.126 +- 0.360 (4/9) | -0.921 +- 0.257 (8/9) | -0.109 +- 0.204 (6/9) | -0.071 +- 0.149 (4/9) | -0.149 +- 0.108 (7/9) |
| strong_off | 2.763, 2.574 | +0.172 +- 0.128 (1/9) | +0.139 +- 0.249 (6/9) | +0.092 +- 0.085 (4/9) | -0.023 +- 0.131 (3/9) | -0.222 +- 0.195 (6/9) |
| strong_on | 2.464, 2.549 | -0.232 +- 0.214 (6/9) | -0.296 +- 0.265 (6/9) | -0.249 +- 0.113 (6/9) | -0.087 +- 0.085 (6/9) | -0.291 +- 0.161 (6/9) |
| neg_on | 4.485, 4.317 | -0.077 +- 0.707 (3/9) | +0.140 +- 0.445 (5/9) | -0.044 +- 0.299 (3/9) | +0.025 +- 0.235 (4/9) | -0.042 +- 0.266 (7/9) |

## 2. Calibration and density

CRPS is Gaussian `N(yhat, sigma_hat^2)` on native and first-release test months; `hs` uses the horizon-rescaled spread. Raw cov = uncalibrated Gaussian coverage at 95% (plain / hs). ACI 95% columns: coverage counting infinite as covered / finite only / frequency of infinite intervals / interval score on the common finite set (n common).

| scenario | arm | CRPS | CRPS hs | raw cov95 plain / hs | ACI95 cov incl / finite / inf freq | IS95 common (n) | ACI80 cov incl / inf freq | IS80 common (n) |
|---|---|---|---|---|---|---|---|---|
| mild_off | ph_class | 0.654 | 0.617 | 0.55 / 0.96 | 0.960 / 0.947 / 0.244 | 6.47 (1144) | 0.839 / 0.029 | 4.72 (1967) |
| mild_off | a_class | 0.654 | 0.589 | 0.55 / 0.94 | 0.957 / 0.940 / 0.284 | 5.81 (1144) | 0.838 / 0.043 | 4.31 (1967) |
| mild_off | b_learned | 0.758 | 0.716 | 0.65 / 0.92 | 0.956 / 0.937 / 0.301 | 7.44 (1144) | 0.820 / 0.027 | 5.15 (1967) |
| mild_off | b_fixed | 0.758 | 0.718 | 0.68 / 0.95 | 0.959 / 0.943 / 0.273 | 6.79 (1144) | 0.824 / 0.037 | 5.14 (1967) |
| mild_on | ph_class | 0.998 | 0.897 | 0.49 / 0.88 | 0.931 / 0.894 / 0.346 | 10.14 (868) | 0.767 / 0.029 | 6.84 (1997) |
| mild_on | a_class | 1.007 | 0.886 | 0.49 / 0.86 | 0.931 / 0.889 / 0.383 | 8.69 (868) | 0.768 / 0.036 | 6.56 (1997) |
| mild_on | b_learned | 0.979 | 0.880 | 0.55 / 0.91 | 0.943 / 0.914 / 0.339 | 8.81 (868) | 0.776 / 0.026 | 6.33 (1997) |
| mild_on | b_fixed | 1.030 | 0.948 | 0.63 / 0.90 | 0.938 / 0.899 / 0.385 | 9.99 (868) | 0.770 / 0.028 | 6.86 (1997) |
| strong_off | ph_class | 0.708 | 0.678 | 0.68 / 0.92 | 0.948 / 0.921 / 0.340 | 7.88 (1175) | 0.778 / 0.031 | 4.73 (1922) |
| strong_off | a_class | 0.698 | 0.649 | 0.65 / 0.91 | 0.954 / 0.929 / 0.352 | 7.04 (1175) | 0.781 / 0.057 | 4.45 (1922) |
| strong_off | b_learned | 0.737 | 0.692 | 0.70 / 0.92 | 0.938 / 0.912 / 0.288 | 7.77 (1175) | 0.772 / 0.035 | 4.72 (1922) |
| strong_off | b_fixed | 0.817 | 0.767 | 0.66 / 0.90 | 0.933 / 0.902 / 0.317 | 9.04 (1175) | 0.769 / 0.046 | 5.34 (1922) |
| strong_on | ph_class | 0.670 | 0.654 | 0.80 / 0.91 | 0.943 / 0.913 / 0.352 | 6.85 (1048) | 0.776 / 0.043 | 4.69 (1883) |
| strong_on | a_class | 0.731 | 0.721 | 0.80 / 0.90 | 0.949 / 0.921 / 0.353 | 8.44 (1048) | 0.789 / 0.062 | 5.33 (1883) |
| strong_on | b_learned | 0.679 | 0.670 | 0.82 / 0.89 | 0.943 / 0.910 / 0.374 | 7.62 (1048) | 0.786 / 0.032 | 4.71 (1883) |
| strong_on | b_fixed | 0.695 | 0.686 | 0.82 / 0.89 | 0.949 / 0.923 / 0.338 | 7.01 (1048) | 0.757 / 0.047 | 5.06 (1883) |
| neg_on | ph_class | 1.105 | 1.036 | 0.51 / 0.92 | 0.948 / 0.925 / 0.312 | 12.64 (986) | 0.807 / 0.048 | 8.16 (1973) |
| neg_on | a_class | 1.072 | 0.982 | 0.56 / 0.93 | 0.940 / 0.920 / 0.260 | 10.22 (986) | 0.787 / 0.031 | 7.46 (1973) |
| neg_on | b_learned | 1.029 | 1.011 | 0.67 / 0.92 | 0.948 / 0.920 / 0.351 | 10.60 (986) | 0.801 / 0.031 | 7.84 (1973) |
| neg_on | b_fixed | 1.042 | 1.042 | 0.70 / 0.93 | 0.948 / 0.926 / 0.304 | 11.21 (986) | 0.793 / 0.028 | 8.07 (1973) |

Pooling the score memory across countries (secondary) at 95%, frequency of infinite intervals for pH / a / b_learned / b_fixed: mild_off: 0.31 / 0.48 / 0.47 / 0.53; mild_on: 0.46 / 0.52 / 0.32 / 0.48; strong_off: 0.51 / 0.54 / 0.43 / 0.43; strong_on: 0.42 / 0.48 / 0.38 / 0.41; neg_on: 0.24 / 0.40 / 0.33 / 0.34.

Learned noise standard deviations (native, pp) and final training NLL, pH vs b arms, and learned kappa:

| scenario | pH sigma_native | a sigma_native | b_learned sigma_native | b_fixed sigma_native | pH final NLL | b_learned final NLL | b_fixed final NLL | learned kappa (2 members) |
|---|---|---|---|---|---|---|---|---|
| mild_off | 0.251 | 0.278 | 0.412 | 0.489 | -1.11, -1.12 | -0.60, -0.65 | -0.39, -0.44 | 1.12, 1.14 |
| mild_on | 0.280 | 0.291 | 0.373 | 0.473 | -1.12, -0.96 | -0.71, -0.79 | -0.48, -0.48 | 1.10, 1.08 |
| strong_off | 0.381 | 0.384 | 0.496 | 0.499 | -0.55, -0.66 | -0.35, -0.28 | -0.28, -0.32 | 1.21, 1.25 |
| strong_on | 0.517 | 0.497 | 0.578 | 0.623 | -0.21, -0.22 | -0.15, -0.08 | 0.05, -0.13 | 1.21, 1.30 |
| neg_on | 0.365 | 0.396 | 0.489 | 0.547 | -0.84, -1.06 | -0.82, -0.48 | -0.45, -0.63 | 1.17, 1.19 |

## 3. H3: port power, deletion and Shapley (pH ensemble, test origins, horizon 12)

Per-driver table. `Pi` = pooled mean accumulated absolute port power; `Pi/null` divides by driver 4, whose true port is exactly zero (null reference); `faith` = delta^faith in pp; `dMASE` = delta^MASE at h = 6-12 (negative = deleting the driver lowers MASE); `Shap` = pooled mean absolute exact Shapley value; `true power` = realized ground-truth mean |power| over the test months.

**mild_off**

| driver | Pi | Pi/null | faith | dMASE 6-12 | Shap | true power (test) |
|---|---|---|---|---|---|---|
| 1 | 1.086 | 3.24 | 0.263 | 0.036 | 0.108 | 0.153 |
| 2 | 0.657 | 1.96 | 0.507 | -0.079 | 0.444 | 0.079 |
| 3 | 0.331 | 0.99 | 0.213 | -0.046 | 0.164 | 0.049 |
| 4 | 0.335 | 1.00 | 0.113 | 0.002 | 0.058 | 0.000 |

Kendall W across members: pooled 0.90, mean per origin 0.86. Per-member pooled Pi: [[1.39, 0.67, 0.4, 0.4], [0.78, 0.64, 0.26, 0.27]]. Selection effects (faith pp / dMASE 6-12): top Pi 0.495 / 0.107, top Shapley 0.603 / -0.083, random expectation 0.274 / -0.022. Realized test ranking [1, 2, 3, 4]; Spearman with it: Pi 0.80, Shapley 0.40; top driver recovered: Pi True, Shapley False.

**mild_on**

| driver | Pi | Pi/null | faith | dMASE 6-12 | Shap | true power (test) |
|---|---|---|---|---|---|---|
| 1 | 2.954 | 1.26 | 0.524 | -0.030 | 0.131 | 1.085 |
| 2 | 2.685 | 1.14 | 0.717 | -0.035 | 0.601 | 0.471 |
| 3 | 2.354 | 1.00 | 0.274 | -0.025 | 0.151 | 0.232 |
| 4 | 2.351 | 1.00 | 0.286 | 0.015 | 0.106 | 0.000 |

Kendall W across members: pooled 0.10, mean per origin 0.80. Per-member pooled Pi: [[2.13, 2.19, 2.67, 1.29], [3.78, 3.18, 2.04, 3.42]]. Selection effects (faith pp / dMASE 6-12): top Pi 0.791 / 0.109, top Shapley 0.871 / -0.084, random expectation 0.450 / -0.019. Realized test ranking [1, 2, 3, 4]; Spearman with it: Pi 1.00, Shapley 0.40; top driver recovered: Pi True, Shapley False.

**strong_off**

| driver | Pi | Pi/null | faith | dMASE 6-12 | Shap | true power (test) |
|---|---|---|---|---|---|---|
| 1 | 5.265 | 1.80 | 0.406 | -0.230 | 0.359 | 0.263 |
| 2 | 2.214 | 0.76 | 0.364 | 0.027 | 0.312 | 0.067 |
| 3 | 4.053 | 1.39 | 0.260 | 0.096 | 0.145 | 0.073 |
| 4 | 2.922 | 1.00 | 0.234 | -0.043 | 0.120 | 0.000 |

Kendall W across members: pooled 0.50, mean per origin 0.78. Per-member pooled Pi: [[3.9, 2.45, 4.21, 3.91], [6.63, 1.97, 3.89, 1.93]]. Selection effects (faith pp / dMASE 6-12): top Pi 0.530 / -0.156, top Shapley 0.593 / -0.276, random expectation 0.316 / -0.038. Realized test ranking [1, 3, 2, 4]; Spearman with it: Pi 0.80, Shapley 0.80; top driver recovered: Pi True, Shapley True.

**strong_on**

| driver | Pi | Pi/null | faith | dMASE 6-12 | Shap | true power (test) |
|---|---|---|---|---|---|---|
| 1 | 8.944 | 1.28 | 0.519 | 0.297 | 0.366 | 1.135 |
| 2 | 12.655 | 1.81 | 0.480 | 0.018 | 0.330 | 0.325 |
| 3 | 8.348 | 1.19 | 0.339 | -0.062 | 0.275 | 0.173 |
| 4 | 6.998 | 1.00 | 0.363 | -0.244 | 0.239 | 0.000 |

Kendall W across members: pooled 1.00, mean per origin 0.77. Per-member pooled Pi: [[4.5, 9.49, 3.92, 2.37], [13.38, 15.83, 12.78, 11.63]]. Selection effects (faith pp / dMASE 6-12): top Pi 0.546 / -0.037, top Shapley 0.751 / 0.247, random expectation 0.425 / 0.002. Realized test ranking [1, 2, 3, 4]; Spearman with it: Pi 0.80, Shapley 1.00; top driver recovered: Pi False, Shapley True.

**neg_on**

| driver | Pi | Pi/null | faith | dMASE 6-12 | Shap | true power (test) |
|---|---|---|---|---|---|---|
| 1 | 8.067 | 1.09 | 0.557 | -0.255 | 0.390 | n/a |
| 2 | 9.040 | 1.22 | 0.439 | 0.226 | 0.342 | n/a |
| 3 | 3.993 | 0.54 | 0.313 | 0.141 | 0.206 | n/a |
| 4 | 7.411 | 1.00 | 0.353 | -0.051 | 0.152 | n/a |

Kendall W across members: pooled 0.40, mean per origin 0.79. Per-member pooled Pi: [[6.34, 6.74, 3.54, 3.04], [9.8, 11.34, 4.44, 11.78]]. Selection effects (faith pp / dMASE 6-12): top Pi 0.740 / 0.183, top Shapley 0.820 / 0.075, random expectation 0.415 / 0.015. No ground-truth port ranking exists (non-Hamiltonian truth).

## 4. Solver diagnostics (pH, test origins)

Trained S = 4 with tolerance 1e-10; gate = every step converged, residual < 1e-8, maximum contraction ratio < 0.5.

| scenario | gate | max ratio | max iters | converged frac | fallback freq | max residual | max balance err |
|---|---|---|---|---|---|---|---|
| mild_off | pass | 0.142 | 11 | 1.000 | 0.0000 | 2.1e-13 | 9.1e-14 |
| mild_on | pass | 0.326 | 17 | 1.000 | 0.0000 | 3.0e-12 | 3.8e-12 |
| strong_off | pass | 0.389 | 22 | 1.000 | 0.0000 | 9.3e-12 | 1.0e-11 |
| strong_on | FAIL | 0.724 | 35 | 1.000 | 0.0011 | 6.3e-11 | 2.2e-11 |
| neg_on | FAIL | 0.700 | 29 | 1.000 | 0.0000 | 9.9e-11 | 4.5e-11 |

Substep sweep on the trained pH member 1, maximum contraction ratio / minimum converged fraction (60 iterations, tolerance 1e-10), nominal drivers then drivers x4:

| scenario | S=1 | S=2 | S=4 | S=8 | S=1 x4 | S=2 x4 | S=4 x4 | S=8 x4 |
|---|---|---|---|---|---|---|---|---|
| mild_off | 0.56 / 1.00 | 0.28 / 1.00 | 0.14 / 1.00 | 0.08 / 1.00 | 1.73 / 0.90 | 0.88 / 1.00 | 0.42 / 1.00 | 0.17 / 1.00 |
| mild_on | 1.01 / 1.00 | 0.58 / 1.00 | 0.29 / 1.00 | 0.14 / 1.00 | 1.00 / 0.84 | 1.04 / 0.98 | 0.69 / 1.00 | 0.35 / 1.00 |
| strong_off | 1.24 / 0.92 | 0.72 / 0.99 | 0.36 / 1.00 | 0.21 / 1.00 | 1.12 / 0.41 | 1.54 / 0.88 | 1.06 / 0.99 | 0.79 / 1.00 |
| strong_on | 1.09 / 0.54 | 1.47 / 0.97 | 0.51 / 1.00 | 0.34 / 1.00 | 1.08 / 0.13 | 1.70 / 0.57 | 2.25 / 0.89 | 1.65 / 0.99 |
| neg_on | 0.92 / 0.95 | 0.47 / 1.00 | 0.26 / 1.00 | 0.18 / 1.00 | 1.01 / 0.38 | 1.05 / 0.83 | 0.88 / 0.99 | 0.69 / 1.00 |

A1 bound check (W = 3, pH member 1): ball radius mild_off 3969, mild_on 3883, strong_off 4577, strong_on 4144, neg_on 5614 latent units (vacuous in every scenario); empirical g_max mild_off 0.91, mild_on 1.06, strong_off 1.65, strong_on 1.68, neg_on 1.28 (true port norms are at most 0.30). No non-finite training step occurred in any of the 40 members; maximum gradient norm before clipping 21-161.

## 5. Direct answers

**Does pH separate from AR(6) and the controls as nonlinearity and non-stationarity increase?** Only weakly, and
not monotonically. pH minus AR(6) at h = 6-12 (negative = pH better) is +0.082, +0.126, +0.172, -0.232, -0.077
for `mild_off`, `mild_on`, `strong_off`, `strong_on`, `neg_on`. AR(6) is better than pH in the first three
scenarios (in `strong_off` by 0.172 +- 0.128, with pH better in 1 of 9 countries), and pH is lower only in
`strong_on` (2.295 vs 2.527), where the paired difference is 1.1 standard errors and 6 of 9 countries, which is
within noise for two members and one panel. Naive persistence (2.329) also beats pH (2.468) in `strong_off`. The
sign change from `strong_off` to `strong_on` means the interaction (non-stationarity on top of strong
nonlinearity), not nonlinearity alone, is where pH is lowest, and that is the single cell worth repeating with
more seeds.
- Against control (a), pH minus a is +0.016, -0.109, +0.092, -0.249 +- 0.113, -0.044: the pH edge grows only in
  `strong_on` (about 2.2 standard errors, 6 of 9 countries; the two pH members 2.464 and 2.549 vs a's 2.926 and
  2.767 also separate there). Elsewhere it is within noise.
- Against control (b), pH beats both versions by about 0.36 in `mild_off` (7/9 and 8/9 countries, about 3
  standard errors), but that is the regime where (b) fits worst (final NLL -0.39..-0.65 against -1.11 for pH,
  learned sigma_native 0.41-0.49 pp against 0.25 pp). Learning kappa moved it only to 1.08-1.30 (v1 fixed
  value 1.5) and lowered MASE by up to 0.20 (`strong_off`: 2.491 learned vs 2.690 fixed; `strong_on`: 2.382 vs 2.585). The gap to (b) shrinks
  to -0.071, -0.023, -0.087, +0.025 elsewhere, all within noise.
- For pH the ensemble mean is lower than the average of its two members in all five scenarios (e.g. `strong_on`
  2.295 vs members 2.464, 2.549), so the ensemble size matters and E = 2 here is not comparable with E = 3 in v1.
- On the negative control all arms lie within 0.22 MASE of each other and of naive (4.063 to 4.280); accuracy does
  not reveal the misspecification.

**Does port-power attribution keep recovering the true ranking, and does it beat Shapley?** Not reliably.
- Top driver recovered (realized test-month ranking, driver 1 in every case): Pi in `mild_off`, `mild_on`,
  `strong_off`, not in `strong_on` (Pi puts driver 2 first, 12.66 vs 8.94). Shapley: not in `mild_off`, `mild_on`
  (it ranks driver 2 first), yes in `strong_off`, `strong_on`.
- Spearman with the realized ranking, Pi vs Shapley: 0.8 vs 0.4 (`mild_off`), 1.0 vs 0.4 (`mild_on`), 0.8 vs 0.8
  (`strong_off`), 0.8 vs 1.0 (`strong_on`). With four drivers and two members this is a coarse statistic. Pi wins in
  the mild scenarios and loses in `strong_on`, so "port power beats Shapley" does not hold across the grid.
- Null reference: the learned port of the exactly irrelevant driver 4 is not near zero. Pi(driver 1)/Pi(driver 4) is
  3.24 (`mild_off`), 1.26 (`mild_on`), 1.80 (`strong_off`), 1.28 (`strong_on`); in `mild_off` and `mild_on` driver 3
  is indistinguishable from the null (0.99 and 1.00). Port power therefore separates the top driver from the
  null clearly (3.2x) only in `mild_off`.
- Stability across members: Kendall W is 0.90, 0.10, 0.50, 1.00 (two raters), and `strong_on` has W = 1.0 while
  naming the wrong top driver, so W measures agreement between members, not correctness. Pooled Pi values in the
  non-stationary scenarios are 2.4-12.7 against 0.3-1.1 in `mild_off`, because centred drivers keep a large mean
  after the break and the learned `g_max` reaches 1.65 against a nominal true port norm of at most 0.30 (state-dependent factors up to about 1.6x).
- Deletion again disagrees with power: the driver with the largest delta^faith is driver 2 in `mild_off` (0.507 vs
  0.263 for driver 1), `mild_on` (0.717 vs 0.524) and `strong_off`'s driver 1 is first (0.406). Selecting the top-Pi
  driver gives delta^faith 0.495, 0.791, 0.530, 0.546 against random expectation 0.274, 0.450, 0.316, 0.425 and top
  Shapley 0.603, 0.871, 0.593, 0.751, so Shapley always yields the larger deletion effect and Pi always exceeds
  random. delta^MASE of the top-Pi deletion at h = 6-12 is +0.107, +0.109, -0.156, -0.037: deleting drivers lowers MASE
  in several cells, so a positive delta^MASE is not a safe faithfulness test.

**Calibration.** The horizon-rescaled spread lifts raw 95% coverage for pH from 0.49-0.80 to 0.88-0.96
(`mild_on` 0.49 -> 0.88, `strong_on` 0.80 -> 0.91) and lowers pH's CRPS in every scenario, confirming the v1 diagnosis that
the Ec. 4 spread is under-dispersed; the rescaling uses calibration origins only. After that, CRPS (hs) ranks pH
first only in `strong_on` (0.654 vs 0.670 b_learned, 0.686, 0.721) and `mild_off` ties/loses to (a) (0.617 vs 0.589).
ACI per-country 95% coverage including infinite intervals is 0.93-0.96 for every arm and cell, but the share of
infinite intervals is 0.24-0.35 for pH, driven by the memory rule (0.24-0.29) rather than alpha drift; on the
common finite sets pH's 95% interval score is the lowest in `strong_on` (6.85 vs 7.01, 7.62, 8.44) while in `strong_off`
(a) (7.04) and b_learned (7.77) are lower than pH (7.88). These differences are small and not
tested.

**Solver.** S = 4 passes the gate in `mild_off` (ratio 0.14), `mild_on` (0.33) and `strong_off` (0.39), and fails it
in `strong_on` (ratio 0.72, 35 iterations, and the fallback branch fired for the first time, 0.11% of substeps)
and `neg_on` (0.70). Every step still converged to 1e-10 at S = 4 with nominal drivers (balance error 0), but with
drivers x4 S = 4 reaches ratio 2.25 in `strong_on` (converged 0.89, residual 7.7) and even S = 8 reaches 1.65
(converged 0.985). At nominal drivers S = 1 is not a contraction in `strong_off` (ratio 1.24) or `strong_on` (1.09), and
S = 2 is not in `strong_on` (1.47). The state-dependent J, R, G of the
strong systems demand more substeps than v1 did (v1 S = 2 sufficed).

## What is not shown here

- Differences below roughly 0.1 MASE (two members) or about 2 paired standard errors are not separated from noise.
- In the strong scenarios persistence is hard to beat (naive MASE 2.33 and 2.59 at h = 6-12, against 3.36 and 4.29 in
  the mild ones), so persistence is hard to beat; a larger pH width (16) and 250 epochs may be
  limiting on the double well. Neither was varied.
- `mild_off` is the v1 data but not the v1 model (S = 4, nu = 0.5, 250 epochs, E = 2).
- No model confidence set, no repeated panels, no hyperparameter tuning per scenario.

## Deviations from the v2 brief and from r06

1. E = 2 members, 250 epochs, S = 4 (time cap), and `ph_single` dropped.
2. The first-release sigma is fixed from the revision spread (as v1); calibration blocks and origin grid are v1's.
3. Horizon-dependent spread is a post-hoc per-horizon factor estimated on calibration origins (outcomes resolved
   before the test start), applied identically to all arms; ACI itself is not changed by it.
4. The v2 truth ranking used for recovery is the realized mean |power| in the last 35% of months (drift and
   regime change it), listed in `generated_v2/TOY_v2.md`; the nominal ranking is 1, 2, 3, 4.
5. Energy-balance closure of the ground truth is verified by trapezoid quadrature (tolerance 0.05 in the test;
   measured maximum in `TOY_v2.md`).

## Recommendations for the protocol

- Do not treat Pi ranking as validated by one favourable cell: it recovered the top driver in 3 of 4 cells and was
  beaten by Shapley in the cell with the strongest nonlinearity and non-stationarity. Require the null-driver
  reference (Pi of a driver known to be irrelevant, or a permuted driver) in the H3 table, since the null Pi was
  within a factor 1.3-1.8 of the top driver in three of four cells.
- Require the solver gate (contraction ratio < 0.5, all steps converged) on every origin and escalate S
  when it fails (S = 8 was still not enough for 4x drivers in `strong_on`); v1's S = 2 is not enough for state-dependent J, R, G.
- Keep the declared infinite-interval rule (coverage with and without infinite, interval score on the common finite
  set) and the horizon rescaling or an equivalent horizon-dependent spread.
- Run at least 5 members and several panel seeds before the strong_on pH-vs-AR(6) and pH-vs-(a) differences are
  interpreted; the present sign pattern could reverse.
