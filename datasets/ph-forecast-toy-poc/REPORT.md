# Port-Hamiltonian toy proof of concept: report

**Status of the evidence.** Everything below comes from one seeded synthetic panel (seed 20261211), a
single ensemble of E = 3 members per arm, one training run, and no significance test. It is debugging
evidence for the implementation and the protocol. It is not evidence for H1, H2 or H3, and no ordering of
arms below should be read as a result. All numbers are copied from `results/results.json`
(`results/run_log.txt` has the run log). Generating parameters: `generated/TOY.md`.

Setup actually run: 9 countries, 78-243 months; the first 50% of each country trains the models, the next
15% is calibration-only (ACI warm-up, never scored), the last 35% is test; rolling origins every 2 months
with horizons 1-12 (315 origins, 205 test origins); no refit between origins. Arms: `ph_class` (pH, Ec. 4
class variances), `ph_single` (pH, single variance), `a_class` (control a), `b_class` (control b, kappa fixed
at 1.5), plus naive and AR(6). Parameter counts: pH 1214, a 1233 (+1.6%), b 1203 (-0.9%). Training: 300
epochs, d = 3, S = 2 substeps, 24 parallel CPU workers; total wall time 7 min 54 s (training 451 s,
per-member 198-304 s), under the 15-minute budget.

## Results

### Accuracy (MASE on native test months; macro mean over countries)

| arm | scenario `ph` h=6-12 | `ph` h=1-12 | negative control h=6-12 | negative control h=1-12 |
| --- | --- | --- | --- | --- |
| ph_class | 2.223 | 1.811 | 4.824 | 3.903 |
| ph_single | 2.260 | 1.831 | 4.994 | 4.033 |
| a_class | 2.269 | 1.837 | 5.083 | 4.121 |
| b_class | 2.522 | 2.156 | 5.064 | 4.192 |
| AR(6) | 2.150 | 1.822 | 4.276 | 3.535 |
| naive | 3.362 | 2.894 | 5.653 | 4.775 |

On the matched-structure panel the pH arm has the lowest MASE of the four neural arms at h=6-12 (2.223 vs
2.269 for control a and 2.522 for control b), but the gap to control a is 0.046, with E = 3 and no test.
AR(6), a linear model without drivers, is lower than every neural arm (2.150). On the negative control all
arms are far worse (pH 4.824) and AR(6) is again best (4.276); the pH arm still ranks first among the neural
arms there (4.824 vs 5.083 and 5.064), so accuracy did not reveal the misspecification.

### Calibration and density (scenario `ph`; scored months: native + first-release, against the released value)

| arm | CRPS | raw Gaussian cov. 80% / 95% | learned sigma native / interp (pp) | ACI per-country 95%: cov incl. inf / finite only / frac infinite / IS (finite) |
| --- | --- | --- | --- | --- |
| ph_class | 0.660 | 0.390 / 0.549 | 0.238 / 0.231 | 0.960 / 0.948 / 0.239 / 6.30 |
| ph_single | 0.632 | 0.423 / 0.614 | 0.251 (tied) | 0.960 / 0.949 / 0.215 / 5.99 |
| a_class | 0.657 | 0.404 / 0.576 | 0.263 / 0.259 | 0.964 / 0.952 / 0.237 / 6.00 |
| b_class | 0.729 | 0.553 / 0.717 | 0.492 / 0.537 | 0.955 / 0.934 / 0.311 / 6.92 |

- The class-aware pH variant did not beat its single-variance variant on CRPS (0.660 vs 0.632) or on the
  finite-interval score (6.30 vs 5.99); only on first-release months scored against the released value is
  it marginally better (0.763 vs 0.768). The first-release sigma (0.586 pp) is a fixed input, not a learned
  one (see deviations).
- The predictive spread of Ec. 4 (`Var_ens + sigma^2_class`) is badly under-dispersed at medium and long
  horizons: uncalibrated Gaussian intervals cover 39% (nominal 80%) and 55% (nominal 95%) for `ph_class`.
  Nominal ACI coverage is therefore reached only through large conformal multipliers, and CRPS on
  `N(yhat, sigma_hat^2)` mostly measures that under-dispersion.
- ACI at alpha* = 0.2, per-country memory: coverage 0.826 (including infinite intervals as covered), 0.821
  finite only, infinite 2.7% of scored items. At alpha* = 0.05: 0.960 / 0.948, infinite 23.9% (22.9% because
  the per-country, per-horizon memory had fewer than 19 scores, 1.0% because alpha_t drifted to <= 0). No
  empty intervals occurred. Pooling the score memory across countries (an addition, not in r06) removes the
  memory shortage but moves infinities to alpha drift: 16.9% (alpha* = 0.2) and 31.9% (alpha* = 0.05)
  infinite, coverage 0.823 and 0.958.
- Negative control, `ph_class`: ACI per-country 95% coverage 0.956 (finite only 0.932), infinite 35.4%;
  80% coverage 0.780 (finite only 0.768).

### Port power, Shapley and deletion (pH ensemble `ph_class`, test origins, horizon 12)

| quantity | scenario `ph` | negative control |
| --- | --- | --- |
| pooled mean Pi_k, drivers 1-4 | 0.880, 0.679, 0.504, 0.279 | 2.061, 2.374, 2.726, 1.976 |
| Pi ranking (best first) | 1, 2, 3, 4 (true: 1, 2, 3, 4) | 3, 2, 1, 4 |
| Spearman(Pi, true port strength) | 1.0 | 0.2 |
| top driver recovered by member 1/2/3 | yes / yes / yes | no / no / no |
| irrelevant driver ranked last, member 1/2/3 | yes / no / yes | yes / no / yes |
| origins whose top-Pi is driver 1 / min-Pi is driver 4 | 45.9% / 48.8% | 20.5% / 20.0% |
| Kendall W across members (pooled / mean per origin) | 0.911 / 0.819 | 0.378 / 0.745 |
| mean abs Shapley, drivers 1-4 | 0.100, 0.484, 0.137, 0.049 | 0.275, 0.612, 0.108, 0.110 |
| Shapley ranking | 2, 3, 1, 4 | 2, 1, 4, 3 |
| Shapley efficiency max error | 4.4e-16 | 4.4e-16 |

Deletion over the horizon (`ph`, ensemble-mean forecast, `faith` in percentage points, `dMASE` = MASE with
deletion minus MASE without):

| selection | delta^faith | dMASE h=6-12 | dMASE h=1-12 |
| --- | --- | --- | --- |
| top Pi (per origin) | 0.502 | +0.062 | +0.127 |
| top Shapley (per origin) | 0.604 | -0.176 | +0.002 |
| random expectation (mean over 4 drivers) | 0.267 | -0.028 | +0.010 |
| fixed driver 1 / 2 / 3 / 4 | 0.276 / 0.527 / 0.180 / 0.086 | +0.102 / -0.163 / -0.013 / -0.037 | +0.080 / +0.000 / -0.018 / -0.023 |

On the matched-structure panel the pooled Pi ordering reproduces the generating port ranking exactly
(Spearman 1.0), every member puts driver 1 first, and two of three put the irrelevant driver last. Shapley
on the same model does not recover the true top driver (rank 3 for driver 1) but ranks the irrelevant one
last. The learned irrelevant driver is not near zero: pooled Pi of driver 4 is 0.279 against 0.880 for driver
1 (nothing in r06 pushes `g_4` to zero). On the negative control the ranking is not recovered and is not
stable across members (pooled W 0.378).

### Numerical behaviour of the implicit step (pH, first ensemble member's test origins unless noted)

- Trained S = 2, tolerance 1e-10: converged fraction 1.0, maximum step residual 2.5e-12 (`ph`) and 1.7e-11
  (negative control), maximum discrete-balance error 7.5e-13 and 3.7e-12, up to 18 and 27 fixed-point
  iterations. The balance identity `dH - h(-D+P) = gbar' r` is checked to 1e-12 in the unit tests.
- Fallback branch (`||dx|| < rho = 1e-6`): frequency 0.0 in all forecast rollouts. It only fires under a
  vanishing substep (unit test, h = 1e-9) or an artificially large rho.
- Substep sweep with nominal drivers (maximum contraction ratio of the fixed-point map / maximum iterations
  to 1e-10, `ph` then negative control): S=1 0.456 / 23 and 0.849 / 60 (not converged within 60 iterations,
  converged fraction 0.995); S=2 0.213 / 14 and 0.442 / 24; S=4 0.155 / 10 and 0.237 / 13; S=8 0.070 / 7 and
  0.127 / 9.
- Substep sweep with drivers multiplied by 4: S=1 diverges on both scenarios (ratio 1.06 and 1.08, residual
  17.0 and 21.6, converged fraction 0.946 and 0.800); S=2 reaches ratio 0.722 (`ph`, converged fraction
  0.995) and 1.10 (negative control, residual 2.4e-3, converged fraction 0.985); S >= 4 converges
  everywhere.
- Capping the iterations at 8 (tolerance 1e-10) leaves the converged fraction at 0.02 for S=2, with
  residuals up to 0.034 (`ph`, x4 drivers) and 0.44 (negative control, x4 drivers).
- Float32 discrete gradient: relative error of the correction grows as the step shrinks, 6e-6 at
  `||dx||` ~ 0.1, 2.6e-5 at 0.01, 4.3e-4 at 1e-3, 1.8e-2 at 1e-4, 3.3e-2 at 1e-5; in float64 it is
  negligible. All runs use float64.
- Training stability: no non-finite loss in any of the 24 members; maximum gradient norm before clipping
  (clip 1.0) 28.6-44.9 for the `ph` pH members and 35.1-64.7 for the negative-control pH members; mean NLL
  fell from 8.6-14.7 (first epoch, all arms) to -1.11..-1.27 for the pH members.
- Ultimate-boundedness bound of A1 for `W = 3`, member 1: ball radius 4005 (`ph`) and 5341 (negative
  control) in latent units, with `lambda_min(M)` = 0.132 and 0.120, `L_psi` = 0.199 and 0.361, empirical
  `g_max` = 0.88 and 1.07, `epsilon` = 0.01. The sublevel set it implies (`H` up to 4.0e6 and 7.8e6) is
  vacuous next to the O(1) states the model visits.

## What works and what fails

Works: exact structure (J skew, R >= epsilon I, discrete energy balance to solver tolerance), exact
Shapley, stable training at the chosen scale, the implicit solve at S = 2 with nominal drivers, ACI
reaching nominal finite coverage, and recovery of the driver ordering from port power on a system that is
port-Hamiltonian by construction.

Fails or is fragile:
- The pH arm does not beat AR(6), a linear model, and its edge over control a is 0.046 MASE.
- The class-aware variant gave no gain over the single-variance variant, and the first-release variance is
  not learnable from training data (no first-release month falls in the training span).
- The Ec. 4 spread is far under-dispersed; interval quality is carried entirely by ACI multipliers.
- Infinite intervals are frequent at 95% (23.9% per-country, 31.9% pooled), so interval scores are only
  defined on a subset that differs by arm.
- Port power ordering is not a deletion effect: deleting driver 1, which has the largest Pi, changes the
  forecast by 0.276 pp, less than deleting driver 2 (0.527 pp). Deleting a driver often lowers MASE, because
  carried-forward drivers are poor forecasts of the driver path.
- On the negative control the pH model fits as well as on the matched panel (final NLL -1.27 to -1.19) and
  forecasts about as well as the controls; only the instability of the Pi ranking (W = 0.378 pooled) and the
  failed ground-truth recovery signal the mismatch, and the latter is unobservable on real data.
- Under larger drivers or a smaller substep count the fixed-point map stops being a contraction (S = 1
  diverges at 4x drivers, S = 2 reaches ratio 1.10 on the negative control).
- Control (b) with kappa = 1.5 fixed fits much worse in training (final NLL -0.31..-0.45 against -1.11..-1.16
  for pH) and learns a native sigma of 0.492 pp against 0.238 pp; kappa = 1.5 forces a decay rate of at
  least 0.5 per month on every state direction, much faster than the 15-20 month time scale of the generated
  data, which is a probable cause, not a tested one.

## Deviations from r06 (as implemented)

1. No expanding-window refit: one fit on the first 50%, calibration block 50-65%, rolling origins afterwards.
   r06 does not fix the grid, so this is a budget choice.
2. Training uses the realised future drivers inside each 12-month window (teacher forcing); forecasts use the
   carried-forward last driver (A3). The mismatch is real and not studied here.
3. The implicit step is differentiated through 2 differentiable fixed-point iterations after a no-grad solve
   to tolerance, not through the full iteration or implicit differentiation.
4. First-release sigma is fixed to the spread of (released - true) over the first half of the first-release
   span (0.586 pp; generating value 0.60 pp); native and interpolated sigmas are learned. The remaining
   months' truth would not be known at the origin.
5. J, R and G are state-dependent through a small network evaluated at the midpoint (A2); `||g_k|| <= g_max`
   and `L_psi` are not enforced (`L_psi` is computed analytically, `g_max` empirically).
6. Ec. 6 is implemented as the sum over substeps of `(Delta t / S) |gbar' g_k w_k|` with the absolute value
   inside each substep, because r06's single-step formula does not say where the absolute value goes.
7. SHAP: value function is the horizon-mean ensemble forecast with absent drivers set to the training mean
   (zero); ranking by absolute value. r06 leaves the value function open.
8. MASE is scored on native months only (scale: in-sample naive one-step MAE; quarterly countries use the
   3-month native difference divided by sqrt 3). Intervals and CRPS are scored on native and first-release
   months against the released value; first-release CRPS against the true value is stored separately
   (`crps_first_release_vs_truth`). Interpolated months are never scored.
9. ACI uses gamma = 0.05, window 60, unclipped alpha, quantile index `ceil((n+1)(1-alpha))`; if it exceeds n
   the interval is infinite (counted as `inf_memory`). The pooled-memory variant is an addition.
10. Kappa is fixed at 1.5 for control (b). A learned variant (`1 + softplus(theta)`) is implemented
    (`learn_kappa=True`) but was not run.
11. No model confidence set, Diebold-Mariano test or repeated seeds.

## r06 equations that are wrong or unimplementable as written

- Ec. 3: for the quadratic part of `H` the midpoint rule is already the exact discrete gradient, so the
  correction term only acts through `psi` (here `nu = 0.05` times a softplus). The exact discrete energy
  balance is therefore nearly free; the correction mostly adds a `1 / ||dx||^2` division whose float32 error
  reaches 3% at `||dx||` ~ 1e-5.
- Ec. 3 / A2 as a pair: the balance is exact only at the exact implicit solution; the implemented residual
  bookkeeping (`dH - h(-D+P) = gbar' r`, with the fallback error added) works, but A2's "S such that the map is
  a contraction" needs the Lipschitz constants of a learned, state-dependent `J, R, G`, which are not
  available. The measured contraction ratio above is the usable substitute.
- A1: the boundedness radius `(sqrt(K) g_max W / epsilon + L_psi) / lambda_min(M)` is correct for continuous
  time but vacuous here (4005 latent units), and for the discrete scheme it holds for `gbar`, not
  `grad H`; the test only confirms that rollouts stay inside it.
- Ec. 4: the stated spread `Var_e + sigma^2_m(t+h)` has no horizon dependence, which is what makes the
  Gaussian density under-dispersed; first-release variance is unidentifiable from a training span that
  contains no first-release month.
- Ec. 6 is ambiguous when substeps are used (see deviation 6).

## Recommendations for the experiments protocol

1. **Scoring infinite intervals.** Declare before scoring: report coverage both counting infinite intervals
   as covered and on finite intervals only, report the frequency of infinite and empty intervals per arm and
   horizon, and compare interval scores only on the common set of items where every arm is finite. Require a
   minimum calibration memory per horizon stream (19 scores for alpha* = 0.05); with 15% calibration and
   per-country streams it was missed for 22.9% of items. State whether the memory is per country or pooled:
   pooling traded memory shortage for alpha drift (31.9% infinite at 95%). Add a clipped-alpha run as a
   declared sensitivity analysis (not measured here).
2. **Substep accounting.** Fix S once for all arms, report the measured contraction ratio, maximum iterations,
   converged fraction and maximum residual per origin, and treat a ratio above 0.5 or any non-converged step
   as a protocol failure that raises S. S = 2 sufficed for nominal drivers on the matched panel; S >= 4 was
   needed for 4x drivers and for the negative control. Sum Pi over substeps with `Delta t / S` and put the
   absolute value inside each substep, and say so in Ec. 6.
3. **A1/A2.** Replace the unverifiable Lipschitz condition by empirical gates (solver diagnostics above) and
   report `g_max`, `L_psi` and `epsilon`; the boundedness claim should be an empirical check of energy and
   state norms, not the radius formula. Keep float64, set `rho` at or above 1e-6 and larger in float32.
4. **kappa fixed vs learned.** A fixed kappa = 1.5 made control (b) clearly worse than the other arms on this
   panel and likely handicaps it; before the protocol freezes the comparison, include kappa (or a learned
   `kappa > 1`) in the shared tuning budget, otherwise a win over (b) will be uninformative.
5. **H2 design.** Make the predictive spread horizon-dependent (or score density only after conformal
   rescaling), obtain the first-release variance from the release audit rather than from training data, and
   report CRPS next to raw Gaussian coverage so that under-dispersion is visible.
6. **H3 design.** Pi ranking, Shapley and deletion measure different things here. Report the full
   delta^faith and delta^MASE table per fixed driver, use delta^faith as the faithfulness metric, treat a
   negative delta^MASE as informative about the carried-forward driver path rather than as a failure, fix
   the Shapley value function in advance, and keep the Kendall W requirement (it separated the matched
   panel, 0.911, from the negative control, 0.378). Expect the irrelevant driver's Pi to be well above zero.
7. **Baselines.** Add AR(p) and naive to the protocol's mandatory comparisons (AR(6) was best here) and run
   several ensemble seeds before reading any difference below about 0.1 MASE.
