# v4b.2 — output-only learning and a bounded perturbation test

Design freeze, 2026-12-12, before generating or fitting v4b.2. This is a
local synthetic debugging exercise for r07, not a managed panel experiment.
Keep v4b unchanged. Record amendments below, never tune against test results.

## Question and limits

Can an explicit search over equivalent representations distinguish ambiguous
from sign-stable interaction SHAP better than spread across neural fits at
equal reporting coverage? "Stable" is relative to the family below, **not**
global identification. Unlike v4b, the models never train on states, rates,
energy, mechanism labels, or oracle interventions. Only a scalar history, its
inputs, an announced future input scenario and scalar targets are available.
The observation map and quadratic energy are known. This is a controlled
test of a structural assumption shared with the oracle, not discovery of the
correct equivalence class from data.

## Simulator and split

- Two states, H = ||x||²/2, Kx = (−x₂,x₁), J = 0.35 K, observation y = x₁.
  R is diagonal with entries 0.58 + 0.15 tanh(2x₁+x₂) and
  0.58 − 0.15 tanh(x₁−2x₂). Port columns are (0.4,0.3), (0,0.45),
  (0.3,−0.35), (0,0). Independent initial states uniform [−0.6,0.6].
  Six months of independent inputs uniform [−1,1], observe y after each.
  Draw a new constant scenario independently of history. Each path is a
  four-vector uniform [−1,1] scaled by a common factor (0.2, 0.6, 1.2,
  1.8 cycling across games), so tests span weak and strong excitation.
  Use independent random permutations of driver labels for the Shapley game,
  with the corresponding inverse mapping into physical inputs. Never treat
  those permutations as additional observations.
- NumPy seeds 42701/42702/42703: 2048 training, 64 validation, 128 test
  origins. One month = two implicit midpoint steps. Use independent NumPy
  fixed-point reference trajectories; compare the Torch oracle before fitting.
  Nonlinear dependence must not vanish under an input scaling test.

## Neural fit and diagnostics

- Eight seeds 10–17. Train a tanh encoder (30→24→16→1) for the hidden
  coordinate; the latest y initializes the observed coordinate. Fit port
  matrix, rotation rate (0.1 to 0.6) and state-dependent diagonal resistance
  (0.4 to 0.8, tanh MLP 2→12→2 with sigmoid output). These are restrictions
  on the fitted canonical model; the reporting audit below allows non-diagonal
  resistance. Adam on scalar-output MSE months 1–6, batch 64 with replacement,
  300 steps, lr 0.01 for 225 then 0.003. No checkpoint selection or search.
  Float64 CPU, one thread. First timed fit included. Local budget 15 minutes.
- Admit by full-scenario validation RMSE (months 1,6,12) ≤ 1.5 times the
  minimum + 0.01. Need at least two fits. No replacements. Report failures;
  require convergence and <1e−8 absolute midpoint, energy, Shapley efficiency
  and signed accounting errors. Score ensemble test RMSE, active output
  Shapley MAE and null leakage. Output Shapley uses 16 zero-reference
  coalitions, fixed history per game, separately at 1, 6 and 12 months.

## Analytical labels and competing screens

At every midpoint z put p = Kz, s = zᵀz, d = 0.2 + s. For all a in
[−0.8,0.8] add a(s/d)K to J and [a(pzᵀ+zpᵀ)+3|a|ppᵀ]/d to R.
The two increments act identically on z, so the trajectory is unchanged.
The minimum eigenvalue of the R increment is bounded below by
0.8(3−sqrt(13))/2 > −0.243. Thus all alternatives are strictly dissipative.
Interaction SHAP over this interval is affine in a. Endpoint values give
the entire range. Use only the simulator for reference labels, never as
input to a fitted screen. Verify both perturbed fields and resistance.

For reference interval [L,U] let m = min(U,−L). Ambiguous if m > 0.01;
sign-stable if m < −0.01; otherwise unresolved. Require at least 30 active
cells of each resolved class, else report the contrast as not evaluable.
Do not relabel unresolved cases. Rank all active cells, including unresolved,
without using truth. Higher score means withhold first:

1. Structural: mean of per-fit m from the fitted endpoint perturbations.
2. Seed spread: maximum minus minimum canonical interaction across fits.
3. Output magnitude: absolute ensemble output SHAP, a simple excitation proxy.

Primary: withhold exactly 50% (stable index tie break). Report sensitivity
on ambiguous cases and false-positive rate on stable cases. Require higher
sensitivity AND lower false-positive rate than seed spread to call the
pairwise comparison favorable. Also compare with magnitude; no claim of
added value over both unless both comparisons pass. Repeat descriptively
at 25% and 75% withheld. Report wrong signs only on retained stable cases
(ensemble canonical J, absolute value ≤0.01 counts as wrong), including
the no-screen reference. Also show the direct structural rule m > 0.01.
No formal significance or panel extrapolation: cells share origins and fits.
