# Toy v3 pre-registration (written 2026-12-12, before any v3 result exists)

Spec: `odd/tasks/ph-toy-poc.md` T4/S8. Toy results are debugging evidence about the pH architecture on a
known-truth generator, never H1-H3 evidence on real data. This file is frozen: after any v3 result exists a
change may only be appended as a dated amendment section at the end.

## 1. Generator and scenarios

Ground truth is the v2 `strong_on` family: a strictly dissipative port-Hamiltonian latent system
(d = 3, K = 4 non-stationary centred AR(1) drivers, double-well energy, state-dependent R(x) and G(x),
asymmetric softplus readout, driver 4 exactly irrelevant, g_4 = 0), never the model's own softplus-MLP
psi/architecture. A fifth driver, `w5`, is a PLACEBO: a stationary centred AR(1) (phi 0.8) drawn from its own
RNG stream, independent of the generator; it enters the data and every model as input but never the dynamics.
Every model takes K+1 = 5 drivers. Panel seed s in 0..N-1 fixes parameters, drivers and noise (same seed, same bytes).

Base (`base`): 9 countries, lengths [243, 220, 200, 180, 160, 140, 120, 100, 78] (mean 160), native noise sd
0.30 pp (medium SNR), first-release sd 1.20 pp (4x native), interpolated and first-release classes as v1/v2,
horizon 12 scored on h 6-12, one observed channel, test drivers as generated (non-stationary), common random
numbers across scenarios (same parameters, same latent paths, same noise stream where the factor allows).

One factor at a time from base:

| scenario | deviation from base |
|---|---|
| `short` | every country 60 months |
| `lownoise` | native sd 0.10 pp (first release 0.40) |
| `highnoise` | native sd 0.60 pp (first release 2.40) |
| `longh` | horizon 24, scored on h 13-24; each length +12 months so the number of test origins matches base |
| `extrap` | extra step shift [+2.5, -2.0, +1.5, +2.0] (sd units) on drivers 1-4 from month floor(0.62 L): test drivers leave the training range; placebo not shifted |
| `obs2` | second observed channel z = c2'x + native noise (c2 = [-0.3, 1.0, 0.5] perturbed 5% per country), given to every model as extra encoder input history; targets unchanged |
| `misspec` | stable non-pH generator: threshold / Markov-switching nonlinear VAR (two regimes switched at x1 > 0.3 plus 4% random regime flips, tanh-bounded state), same G, same drivers, same readout, same noise as base |
| `neg` | v2 `neg_on` non-Hamiltonian negative control, base noise |

## 2. Arms and protocol

pH (nu 0.5, class variance), control a (unstructured), control b (learned kappa), AR(6) pooled least squares,
naive. Parameter counts of pH/a/b within 5%. Width 16, epochs 250, 3 members per arm, batch 128, lr 4e-3, same
rolling origins as v2 (train 50%, calibration to 65%, test beyond). pH and b use adaptive substeps (S from 2,
ladder 2/4/8/16, raised for a month when the fixed-point contraction ratio > 0.5 or not converged). Same
infinite-interval rule as v2 (infinite counted covered in `coverage_incl_infinite`, excluded in
`coverage_finite_only`, interval score on the common finite set). The powered run uses seeds 0..9 (N = 10) x 9
scenarios = 90 units, after the operator authorizes a launch.

## 3. Predicted pH-favourable cells (direction: pH MASE below the comparator)

Predicted favourable (family A): `short` (small data: structure regularizes), `highnoise` (low SNR: the energy
structure limits fitting noise), `longh` (long horizon: dissipation keeps trajectories bounded and mean-reverting
with the right slow modes while AR(6) recursion and unstructured nets drift), `extrap` (driver extrapolation:
saturating ports and a bounded energy keep forecasts finite where unconstrained maps extrapolate), `obs2`
(partial observability: the second channel pins the latent state the pH core evolves).

Predicted neutral or not favourable: `base` (v2 `strong_on` showed an advantage within noise), `lownoise`
(data-rich, high SNR: flexible controls catch up), `misspec` and `neg` (no port-Hamiltonian structure to exploit;
pH may lose). These are secondary (family B) and descriptive.

## 4. Primary contrasts and tests

Unit statistic: macro-over-countries MASE in the scored h-band (h 6-12, h 13-24 for `longh`) of the ensemble
mean of each arm, native test months. Per cell and per comparator c in {AR(6), control a}: D_s = MASE_pH,s -
MASE_c,s over panel seeds s (paired; negative favours pH). Test: exact two-sided Wilcoxon signed-rank (zero
differences dropped, mid-ranks); paired t reported alongside. Family A = 5 cells x 2 comparators = 10 hypotheses,
Holm at 0.05. A cell-comparator is claimed pH-favourable only if Holm-adjusted p < 0.05 AND mean D < 0. Family
B = {base, lownoise, misspec, neg} x 2 comparators, Holm separately, descriptive. Control b and naive are
reported (mean D, wins, unadjusted p) without a claim. A dose table lists mean MASE per arm, mean D and win rate
per scenario in factor order.

## 5. H3 (port-power attribution), true-pH scenarios only (base, short, lownoise, highnoise, longh, extrap, obs2)

Pi_k = pooled mean accumulated absolute port power on test origins (sum over horizon, ensemble members averaged),
for the five drivers incl. placebo. Per cell, over seeds:
- H3a: Pi's top driver among all five equals the realized top test-period driver (ground-truth ranking from the
  generator); passes if at least 7 of 10 seeds (chance 1/5, binomial tail < 0.001).
- H3b: Pi_k > Pi_placebo for each true driver k in {1, 2, 3} in at least 8 of 10 seeds; the irrelevant driver 4 is
  reported against the same null (a rate >= 0.8 or <= 0.2 means Pi is not a calibrated null reference).
- H3c: mean over seeds of Spearman(Pi, Shapley) over the five drivers >= 0.8; Spearman(Pi, realized test power)
  over drivers 1-4 reported.
Shapley is exact over 32 coalitions with the training-mean baseline on the same ensemble.

## 6. Solver

Reported, not tested: mean and maximum S used, share of months at the cap (16), gate pass (all converged,
residual < 1e-8, contraction < 0.5), per scenario.

Smoke runs (tiny epochs) check that the pipeline executes; their numbers are not evidence and are not used for
any claim here.
