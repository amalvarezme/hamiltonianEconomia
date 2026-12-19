# v4b — local neural identification pilot

Frozen 2026-12-12 before fitting. A synthetic debugging exercise for r07
(Eqs. 1, 3, 7, 8), not the managed panel study. Uses the existing toy CPU
environment; no network, external data, tuning or training on test cases.
Append corrections; never replace failed criteria. No claim of H1–H3 success.

## Design

- Use v4a's upper triangular A in the first two coordinates, append an
  independent third mode with rate −1. Unit energy metric, ports 0.4 times
  (1,1,0), (0,1,0), (1,−1,1), (0,0,0), readout (1,1,0.5).
  Learn in known coordinates. The linear simulator makes independent
  reference contributions possible, not a realistic labor model.
- **Fixed:** known quadratic energy, J, R and ports. **Known H:** keep
  energy fixed, learn state-dependent J, R, G. **Learned H:** also train
  the quadratic factor and nonlinear energy correction. All three use the
  same trained two-hidden-layer decoder (24 units each, tanh) per seed.
  The fixed arm is an oracle-structure control, not a fair accuracy rival.
- Use the existing 3D PHCore (width 16) and implicit midpoint discrete
  gradient. Initialize the two fitted cores identically per seed, metric I,
  nonlinear energy output weights zero, interconnection bias zero, resistance
  factor bias 0.8 I. No access to true J or R targets. Fit instantaneous
  state rates given states and inputs, not derivatives of observed scalar
  unemployment. Fit the common decoder separately to true states and outputs.
- One shared synthetic sample of 4096 states uniform in [−2,2] and driver
  vectors uniform in [−1,1] (seed 40701). Eight paired initializations 0–7.
  Adam, 600 steps each, batch 128 with replacement, identical batches per
  pair, LR 0.005 then 0.001 after 450 steps, MSE, float64, single CPU thread.
  Fixed final checkpoint. No search. A timed first seed is included, not
  selected. Keep total local pilot below 15 minutes; stop if infeasible.
- Independent validation and test scenarios (40702 and 40703, 32 each).
  Initial states uniform [−0.5,0.5], constant driver paths with random
  signs and magnitudes uniform [0.5,1]. Rotate the four physical columns
  cyclically across the 32 games by relabeling the input interface for
  both simulator and network. One null port per game. Keep history fixed.
  Predict months 1, 6, 12 at two half-steps/month. Enumerate all 16 coalitions
  against zero; use signed baseline Shapley **separately** per horizon.

## Checks and endpoints

1. Use independent scalar midpoint recurrences and linear superposition for
   output and channel references. Verify the exact decoder control. Require
   convergence, maximum step/energy residual <1e−8, and signed accounting
   and efficiency errors <1e−8, including residuals. Reject nonfinite values.
   Report failures, not silent seed replacement. Only compare valid fits.
2. Admit seeds per arm by validation full-path output RMSE across the three
   horizons: at most 1.5 times the best + 0.01 synthetic output units.
   At least two required for spread. Report all seed errors, parameter
   counts and admitted IDs. Report median admitted test RMSE, active output
   SHAP MAE, null absolute output SHAP and signed J, −R and G MAE against
   the specified simulator. Channel deviations are **not** identification
   errors in unconstrained arms. Pilot recovery targets: active output MAE
   ≤0.05 and all fixed-arm component MAEs ≤0.10. No significance claims.
3. Use material signs outside ±0.01. On active cells (scenario, driver,
   horizon), count opposing signs across admitted seeds and separately flag
   ranges >0.05 without sign conflict. Withhold either flag. For output in
   every arm and J in the fixed arm, score signed ensemble-mean predictions
   on material references only; a zero prediction counts as wrong. Report
   coverage, retained error and the expected error for random withholding
   at identical coverage (unfiltered error). No risk estimate at zero coverage.
4. For the other two arms, test the limits of seed agreement. Use the exact
   a = ±0.5 skew/resistance perturbations of v4a, scaled here to ±0.25
   about the true J,R in the first two coordinates. This keeps H, the
   complete vector field, ports and outputs fixed, including for nonzero
   initial states. Define known ambiguity where these two analytical
   interaction Shapley values have materially opposite signs. Report the
   fraction flagged by ensemble spread on that subset. This is a stress
   test against the broader smooth pH class, not proof of equivalence within
   a particular finite network. Never assign true signs to ambiguous cases.

Cells share data and parameters. Rotations are not independent replications,
and unrestricted seed disagreement is not by itself structural ambiguity.

### Amendment 1 — before fitting, after the oracle check

The original design (SHA-256 dcdd86266b9db01fc9e8453faa5e5b5c2aa25ee6f6f789854746423fa5e41bdb)
produced zero material J sign conflicts on the 8-game smoke fixture and on
both analytic validation and test references (0/288 active cells each).
No predictions from a trained network had been observed. Keep that endpoint
as not estimable. Add a **separate exploratory** stress set on the same games,
not an independent confirmation. Do not change fitting, seeds or thresholds.

For z the first two midpoint coordinates, p = Kz, d = 0.001 + zᵀz,
add ±(zᵀz)K/d to J and [±(pzᵀ + zpᵀ) + 3ppᵀ]/d to R.
Both increments applied to z equal ±(zᵀz)p/d. In the orthonormal (z,p)
basis the resistance increment is t times [[0,±1],[±1,3]], t in [0,1).
Its least eigenvalue exceeds −0.303. Baseline R has least eigenvalue 0.5,
so the alternative remains strictly dissipative, and the quadratic energy
balance and the midpoint trajectories do not change. Use the same material
sign test and report the number of flagged active conflicts separately.
