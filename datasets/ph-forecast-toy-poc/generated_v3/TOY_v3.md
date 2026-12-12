# Port-Hamiltonian toy set v3 (generated; do not edit)

Panel seed `0`; same seed, same bytes. Written by `generate_v3.py`; scenario definitions are frozen in `PREREG_v3.md`. Debugging set with known ground truth; not evidence for H1-H3.

## Base generator (v2 `strong_on` family, true pH, never the model's own psi form)
- d = 3, K = 4 non-stationary centred AR(1) drivers (phi [0.9, 0.8, 0.85, 0.7], mean break at 58%, GARCH volatility with a x1.8 break at 72%, recession shocks, driver-2 port drift), plus one PLACEBO driver w5: stationary AR(1) phi 0.8, own RNG stream, not in the dynamics.
- Energy H = 1/2 x'Mx + 0.05 sum(sqrt(1+x_i^2)-1) + B2 (x1^2 - C2^2)^2 (double well, B2 0.5, C2 1.2); state-dependent R(x) = L(x)L(x)' + 0.04 I and G(x); port strengths ||g_k|| = [0.3, 0.16, 0.06, 0.0] (driver 4 exactly zero); strong asymmetric readout (as v2).
- Panel: countries ['T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'T8', 'T9'], base lengths [243, 220, 200, 180, 160, 140, 120, 100, 78], first release T3, interpolated ['T5', 'T7', 'T9']; base native noise 0.3 pp, first release 4.0x. Train 50%, test from 65%.

## Scenarios (one factor from base)

| scenario | deviation | lengths | native sd | horizon / scored band | mean y_true sd / native sd |
|---|---|---|---|---|---|
| `base` | - | [243, 220, 200, 180, 160, 140, 120, 100, 78] | 0.3 | 12 / h 6-12 | 4.05 |
| `short` | all countries 60 months | [60, 60, 60, 60, 60, 60, 60, 60, 60] | 0.3 | 12 / h 6-12 | 3.48 |
| `lownoise` | native sd 0.10 | [243, 220, 200, 180, 160, 140, 120, 100, 78] | 0.1 | 12 / h 6-12 | 12.16 |
| `highnoise` | native sd 0.60 | [243, 220, 200, 180, 160, 140, 120, 100, 78] | 0.6 | 12 / h 6-12 | 2.03 |
| `longh` | horizon 24, lengths +12 | [255, 232, 212, 192, 172, 152, 132, 112, 90] | 0.3 | 24 / h 13-24 | 4.02 |
| `extrap` | drivers 1-4 shifted by (2.5, -2.0, 1.5, 2.0) from 62% of each series | [243, 220, 200, 180, 160, 140, 120, 100, 78] | 0.3 | 12 / h 6-12 | 3.31 |
| `obs2` | second observed channel c2'x (extra input to every model) | [243, 220, 200, 180, 160, 140, 120, 100, 78] | 0.3 | 12 / h 6-12 | 4.05 |
| `misspec` | threshold / Markov-switching VAR: regime x1 > 0.3, flip prob 0.04, Phi_s = exp(c_s (J-R)M), c = (1.0, 0.4), gain (1.0, 1.6), soft clip 5.0 | [243, 220, 200, 180, 160, 140, 120, 100, 78] | 0.3 | 12 / h 6-12 | 9.32 |
| `neg` | v2 non-Hamiltonian negative control | [243, 220, 200, 180, 160, 140, 120, 100, 78] | 0.3 | 12 / h 6-12 | 4.71 |

## Realized ground-truth port ranking, seed 0 (mean |grad H' g_k w_k|, pooled over countries; test = last 35%)
- `base`: all months [1.158, 0.2436, 0.1617, 0.0] ranking [1, 2, 3, 4]; test months [2.4455, 0.4798, 0.3414, 0.0] ranking [1, 2, 3, 4]; driver 5 (placebo) has no port.
- `short`: all months [0.6173, 0.1661, 0.0945, 0.0] ranking [1, 2, 3, 4]; test months [0.7833, 0.3001, 0.1178, 0.0] ranking [1, 2, 3, 4]; driver 5 (placebo) has no port.
- `lownoise`: all months [1.158, 0.2436, 0.1617, 0.0] ranking [1, 2, 3, 4]; test months [2.4455, 0.4798, 0.3414, 0.0] ranking [1, 2, 3, 4]; driver 5 (placebo) has no port.
- `highnoise`: all months [1.158, 0.2436, 0.1617, 0.0] ranking [1, 2, 3, 4]; test months [2.4455, 0.4798, 0.3414, 0.0] ranking [1, 2, 3, 4]; driver 5 (placebo) has no port.
- `longh`: all months [0.9813, 0.2325, 0.1382, 0.0] ranking [1, 2, 3, 4]; test months [1.9347, 0.4403, 0.2686, 0.0] ranking [1, 2, 3, 4]; driver 5 (placebo) has no port.
- `extrap`: all months [1.427, 0.3243, 0.2417, 0.0] ranking [1, 2, 3, 4]; test months [3.1775, 0.7024, 0.5643, 0.0] ranking [1, 2, 3, 4]; driver 5 (placebo) has no port.
- `obs2`: all months [1.158, 0.2436, 0.1617, 0.0] ranking [1, 2, 3, 4]; test months [2.4455, 0.4798, 0.3414, 0.0] ranking [1, 2, 3, 4]; driver 5 (placebo) has no port.
- `misspec`, `neg`: no port-Hamiltonian structure, ranking undefined.

## Diagnostics
- `base`: share of test-period driver values outside the training range, drivers 1-4: [0.358, 0.269, 0.344, 0.169]; max energy-balance closure error 7.34e-03; min(D - eps|gradH|^2) 0.00e+00
- `short`: share of test-period driver values outside the training range, drivers 1-4: [0.529, 0.466, 0.455, 0.328]; max energy-balance closure error 1.31e-02; min(D - eps|gradH|^2) 0.00e+00
- `lownoise`: share of test-period driver values outside the training range, drivers 1-4: [0.358, 0.269, 0.344, 0.169]; max energy-balance closure error 7.34e-03; min(D - eps|gradH|^2) 0.00e+00
- `highnoise`: share of test-period driver values outside the training range, drivers 1-4: [0.358, 0.269, 0.344, 0.169]; max energy-balance closure error 7.34e-03; min(D - eps|gradH|^2) 0.00e+00
- `longh`: share of test-period driver values outside the training range, drivers 1-4: [0.33, 0.227, 0.328, 0.134]; max energy-balance closure error 1.87e-02; min(D - eps|gradH|^2) 0.00e+00
- `extrap`: share of test-period driver values outside the training range, drivers 1-4: [0.675, 0.706, 0.537, 0.486]; max energy-balance closure error 2.18e-02; min(D - eps|gradH|^2) 0.00e+00
- `obs2`: share of test-period driver values outside the training range, drivers 1-4: [0.358, 0.269, 0.344, 0.169]; max energy-balance closure error 7.34e-03; min(D - eps|gradH|^2) 0.00e+00
- `misspec`: share of test-period driver values outside the training range, drivers 1-4: [0.288, 0.276, 0.182, 0.242]; regime spectral radii [0.956, 0.982]; share of time in regime 2 [0.61, 0.75, 0.47, 0.69, 0.64, 0.73, 0.63, 0.81, 0.65]
- `neg`: share of test-period driver values outside the training range, drivers 1-4: [0.45, 0.262, 0.318, 0.208]
