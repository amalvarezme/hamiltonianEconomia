# Port-Hamiltonian toy set (generated; do not edit)

Seed: `20261211`. Same seed, same bytes. Everything below is produced by `generate.py`.
This is a debugging set with known ground truth, not evidence for H1-H3.

## Panel
- Countries: T1, T2, T3, T4, T5, T6, T7, T8, T9 with lengths [243, 220, 200, 180, 160, 140, 120, 100, 78] months (monthly steps, dt = 1).
- First-release country: T3, last 24 months, noise sd 0.6 pp (`y_true` keeps the underlying value, used as scoring truth).
- Interpolated countries: T5, T7, T9; observed every third month (the last month is observed), linear interpolation in between, class `interpolated`; months before the first quarterly observation are flat-extrapolated and also flagged.
- Native noise sd: 0.15 pp. Observation = unemployment rate in percent.
- Columns of `*_panel.csv`: scenario, country, t, class, y_obs, y_true, w1..w4. `*_latent.csv` holds the latent state (debugging only, never a model input).

## Scenario `ph` (ground-truth strictly dissipative port-Hamiltonian system)
- `xdot = (J - R) grad H(x) + G w`, d = 3, K = 4; ground truth integrated by RK4 with 20 substeps per month and zero-order-hold drivers; 60 burn-in months discarded.
- `H(x) = 1/2 x'Mx + psi(x)`, `psi(x) = 0.05 * sum_i (sqrt(1 + x_i^2) - 1) >= 0`.
- Base `M` = [[1.0, 0.1, 0.0], [0.1, 0.8, 0.1], [0.0, 0.1, 1.2]].
- Base `A` (J = A - A') = [[0.0, 0.35, -0.1], [0.0, 0.0, 0.25], [0.0, 0.0, 0.0]].
- Base `L` (R = L L' + eps I) = [[0.15, 0.0, 0.0], [0.05, 0.1, 0.0], [0.0, 0.03, 0.12]], eps = 0.04.
- Port directions (unit columns of G) = [[1.0, 0.0, 0.0], [0.19518, 0.9759, 0.09759], [0.0, 0.287348, 0.957826], [0.57735, 0.57735, 0.57735]] (one row per driver).
- Port strengths `||g_k||` = [0.3, 0.16, 0.06, 0.0]: driver 1 strong, drivers 2 and 3 moderate, driver 4 exactly irrelevant (`g_4 = 0`).
- Drivers: centred AR(1), phi = [0.9, 0.8, 0.85, 0.7], unit stationary variance, independent across drivers and countries.
- Readout: `y = u0 + 2.0 tanh(c'x)`, base `c` = [1.0, 0.6, -0.4], `u0 ~ U(5, 12)` per country.
- Per-country perturbation: entries of M, A, L, c multiplied by `1 + 0.1 z` (z standard normal); port strengths multiplied by `1 + 0.10 z` (the zero column stays exactly zero).
- Ground-truth port ranking by strength: [1, 2, 3, 4] (driver 1 top, driver 4 irrelevant).
- Realized mean absolute port power `|grad H' g_k w_k|` pooled over countries: [0.208638, 0.090775, 0.054698, 0.0]; ranking (best first): driver [1, 2, 3, 4].

## Scenario `neg` (negative control, no dissipative energy structure)
- `x1' = x2 - 0.05 x1`, `x2' = -omega^2 x1 + mu (1 - c(x1)^2) x2` with `c(x1) = 3 tanh(x1/3)`, `x3' = -0.1 x3 + c tanh(x1 x2)`, plus `G w` with the same G as above; omega = 0.3, mu = 0.25, c = 0.2.
- Regime switch per country at a month drawn in 40-70% of the length: omega multiplied by 1.5 and c sign flipped. Switch months: {'T1': 159, 'T2': 103, 'T3': 136, 'T4': 95, 'T5': 93, 'T6': 87, 'T7': 48, 'T8': 44, 'T9': 44}.
- Readout uses the state scaled by 0.7; same measurement classes as `ph`.
- Negative energy damping near the origin makes the unforced system inject energy (a limit cycle), so no `H` with `dH/dt <= 0` exists; the port ranking is not defined for this scenario (G is the same, so driver 1 is nominally the strongest actuator).
