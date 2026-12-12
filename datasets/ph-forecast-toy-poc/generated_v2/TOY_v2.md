# Port-Hamiltonian toy set v2 (generated; do not edit)

Seed `20261211`. Same seed, same bytes. v1 (`TOY.md`) is unchanged; `mild_off` reproduces v1 scenario `ph`.
Debugging set with known ground truth; not evidence for H1-H3.

## Grid
- `mild_off`: v1 `ph`. `mild_on`: v1 dynamics with non-stationary drivers and port drift.
- `strong_off`: strong nonlinearity, stationary drivers. `strong_on`: strong nonlinearity and non-stationarity.
- `neg_on`: v1 non-Hamiltonian negative control driven by the non-stationary drivers (no port drift).

## Common structure (as v1, see TOY.md)
- Panel: countries ['T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'T8', 'T9'], lengths [243, 220, 200, 180, 160, 140, 120, 100, 78]; first-release country T3; interpolated ['T5', 'T7', 'T9']; noise sd native 0.15, first release 0.6 pp. d = 3, K = 4, dt = 1, RK4 with 20 substeps/month.
- Port strengths ||g_k|| = [0.3, 0.16, 0.06, 0.0] (driver 4 exactly irrelevant, g_4 = 0 in every state and at every time).
- Base M = [[1.0, 0.1, 0.0], [0.1, 0.8, 0.1], [0.0, 0.1, 1.2]], A = [[0.0, 0.35, -0.1], [0.0, 0.0, 0.25], [0.0, 0.0, 0.0]], L = [[0.15, 0.0, 0.0], [0.05, 0.1, 0.0], [0.0, 0.03, 0.12]], eps = 0.04; per-country perturbation sd 0.1.

## Strong nonlinearity (`strong_*`)
- Energy H(x) = 1/2 x'Mx + 0.05 sum(sqrt(1+x_i^2)-1) + B2 (x1^2 - C2^2)^2 >= 0 (double well along x1; B2 = 0.5, C2 = 1.2, each perturbed per country; wells near x1 = +-1 and a barrier at x1 = 0).
- State-dependent dissipation R(x) = L(x)L(x)' + eps I with L(x) = 1.6 L (1 - 0.55 sigmoid(3.0 x1)): dissipation falls by up to 55% at high unemployment (slow recovery); eps > 0 is kept, so dH/dt <= -eps ||grad H||^2 + port power.
- State-dependent ports G(x) = G (1 + 0.6 tanh(1.5 x2)) (saturating); the zero column stays zero.
- Asymmetric readout y = u0 + 2.2 (softplus(1.5 c'x)/1.5 - 1): convex, so excursions up are larger and faster than declines.

## Non-stationarity (`*_on`)
- Driver mean break at 57% of each series by [1.2, -0.8, 0.6, 0.8] (sd units) after the 50% training cut, so the training mean used for centring no longer holds.
- GARCH(1,1) innovation volatility (alpha 0.12, beta 0.8) with a volatility break (x1.8) at 72%.
- Recession shocks: probability 0.012 per month plus one guaranteed shock in 68-90% of each series, innovation add-on [3.0, 2.0, -1.5, 1.0] times U(1, 1.6).
- Port drift: ||g_2|| multiplied by 1 + 0.8 t/L (ph scenarios only).

## Realized ground-truth port ranking (mean |grad H' g_k w_k|, pooled over countries; test = last 35%)
- `mild_off`: all months [0.2086, 0.0908, 0.0547, 0.0] ranking [1, 2, 3, 4]; test months [0.1529, 0.0793, 0.0491, 0.0] ranking [1, 2, 3, 4].
- `mild_on`: all months [0.5556, 0.2375, 0.1226, 0.0] ranking [1, 2, 3, 4]; test months [1.0847, 0.4706, 0.2324, 0.0] ranking [1, 2, 3, 4].
- `strong_off`: all months [0.3642, 0.0687, 0.0689, 0.0] ranking [1, 3, 2, 4]; test months [0.2627, 0.0673, 0.0728, 0.0] ranking [1, 3, 2, 4].
- `strong_on`: all months [0.6117, 0.1893, 0.1064, 0.0] ranking [1, 2, 3, 4]; test months [1.1353, 0.3249, 0.1733, 0.0] ranking [1, 2, 3, 4].
- `neg_on`: not defined (non-Hamiltonian).

## Realized diagnostics
- `mild_off`: mean driver shift (last 35% minus train) [-0.138, 0.274, 0.341, -0.138]; sd ratio [0.969, 1.017, 0.888, 0.971]; max energy-balance closure error 3.79e-05; min (D - eps|gradH|^2) 0.00e+00
- `mild_on`: mean driver shift (last 35% minus train) [1.291, -0.858, 0.761, 0.851]; sd ratio [1.735, 1.562, 1.608, 1.693]; max energy-balance closure error 2.09e-04; min (D - eps|gradH|^2) 0.00e+00; recession months [[-31, 64, 178, 216], [173], [1, 146], [-36, -19, 57, 129], [-28, 25, 131], [33, 35, 79, 106, 120], [58, 84], [20, 69, 85], [65]]
- `strong_off`: mean driver shift (last 35% minus train) [0.445, 0.034, -0.239, -0.095]; sd ratio [0.896, 1.005, 1.067, 0.89]; max energy-balance closure error 3.75e-03; min (D - eps|gradH|^2) 0.00e+00; x1 sign changes per country [9, 1, 5, 7, 2, 2, 1, 0, 2]; share of time x1>0 [0.48, 0.27, 0.6, 0.42, 0.99, 0.04, 0.48, 0.0, 0.55]
- `strong_on`: mean driver shift (last 35% minus train) [1.534, -0.848, 0.186, 1.209]; sd ratio [1.728, 2.155, 2.013, 2.451]; max energy-balance closure error 1.35e-02; min (D - eps|gradH|^2) 0.00e+00; x1 sign changes per country [11, 8, 8, 8, 0, 2, 4, 4, 1]; share of time x1>0 [0.8, 0.65, 0.85, 0.81, 1.0, 0.76, 0.93, 0.66, 0.96]; recession months [[17, 51, 101, 108, 204], [22, 75, 150], [-34, -3, 157, 178], [65, 90, 145, 165], [-34, 51, 103, 131], [-31, 22, 112, 121], [-34, 8, 102, 118], [83], [-34, 21, 53]]
- `neg_on`: mean driver shift (last 35% minus train) [1.393, -0.536, 0.247, 0.627]; sd ratio [1.281, 1.584, 1.508, 1.752]; recession months [[-44, 80, 109, 166], [-55, -53, -10, 2, 41, 176, 178], [57, 110, 159], [21, 36, 146, 150], [-30, 19, 72, 73, 107, 121, 124], [-49, -38, -19, 98], [-59, 15, 105], [25, 35, 78, 81], [52, 54, 68]]
