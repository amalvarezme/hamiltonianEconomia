# v4b — Forecast agreement and internal ambiguity in trained networks

**Result.** The learned models recovered output Shapley values within the
pilot margin. Agreement across initializations did not certify the sign
of the interaction channel. A constructive stress test found opposite
interaction signs with identical dynamics in cases where the ensemble
would have reported a sign. This is a synthetic debugging result, not an
unemployment forecast, a test of causal effects or a verdict on H1–H3.

## What was trained

See the [frozen design and amendment](PREREG_v4b.md), [runner](evaluate_v4b.py)
and [seed-level metrics and source hashes](results_v4b.json). One synthetic
training sample, eight paired initializations, three arms. For each seed the
same two-hidden-layer decoder was used in all arms. Two neural cores learned
the state rate from fully observed synthetic states and inputs. Only the
third arm learned the energy. The fixed arm used the true dynamics, not a
separately estimated forecast model. The analytical generator is linear;
the learned cores can depend nonlinearly on state. The pilot deliberately
omits the history encoder, release noise and panel estimation.

All 24 arm/seed evaluations passed the numerical checks. The first paired
fit and evaluation took 5.99 s including setup; all eight took 27.26 s
cumulative on local CPU. No failed seeds were replaced. The largest numerical
check over validation and test was below 9.21e−11 (limit 1e−8). Candidate
selection used validation RMSE within each arm; the test set did not select
seeds. The fixed arm excluded seed 7 and the other two excluded seed 3.

## Results on held-out scenarios

Medians over seven admitted fits per arm, in synthetic output units. RMSE
uses all drivers present. MAEs compare signed contributions to one specified
simulator at 1, 6 and 12 months; channel deviations in the two flexible arms
are **not** errors against a uniquely identified mechanism.

| Arm | Trainable parameters | RMSE | Output SHAP MAE | Null absolute SHAP | J MAE | −R MAE | G MAE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed energy and structure | 721 | 0.01540 | 0.00685 | 0 | 0.01656 | 0.03713 | 0.04750 |
| Known energy, learned structure | 1,295 | 0.03004 | 0.01107 | 0.00217 | 0.04193 | 0.07985 | 0.09494 |
| Learned energy and structure | 1,345 | 0.03356 | 0.01368 | 0.00291 | 0.16534 | 0.11200 | 0.11239 |

All median output SHAP MAEs were below 0.05. All fixed-arm channel MAEs
were below 0.10. Learning energy increased the median J deviation about
3.94-fold relative to learning structure alone, while output SHAP MAE rose
about 1.24-fold. This is descriptive, not an estimate of a causal effect of
learning energy: the model classes and parameter counts differ.

### Reporting coverage is not accuracy

Each arm has 288 active cells (32 scenarios × 3 active paths × 3 horizons).
The 96 null cells are excluded. Count material opposite signs first; count
width-only flags separately. The threshold is 0.05 in absolute units, not
normalized by horizon or channel magnitude.

| Arm | Output reported | J reported | J conflicts / width only | −R conflicts / width only | Grouped internal reported |
|---|---:|---:|---:|---:|---:|
| Fixed | 288 | 188 | 0 / 100 | 0 / 164 | 116 |
| Known H | 275 | 132 | 0 / 156 | 12 / 175 | 104 |
| Learned H | 274 | 103 | 0 / 185 | 28 / 161 | 99 |

The ensemble-mean sign error was zero for output in each arm and for J in
the fixed arm, before and after screening. Expected error under random
withholding at the same coverage was also zero. **The screen did not show
an advantage over random withholding.** No true J sign was assigned to the
flexible arms. Bias shared across initializations is invisible to a range
check, and the fixed arm still loses coverage to decoder variation.

### Primary ambiguity check: not estimable

The original perturbation produced no materially opposite interaction signs
(0/288). This was found before training during an oracle test. It is not
evidence for successful ambiguity detection. The original endpoint stays
empty in the JSON (null coverage).

### Amended stress test: exploratory

The amendment was chosen after seeing the empty analytical references, not
after seeing neural predictions. It changes the factorization, not the field,
training sample, threshold or data split. The two admissible smooth
factorizations disagree materially on **288/288** interaction signs. A
separate numerical check formed the two matrices explicitly, propagated by
matrix midpoint solves and averaged over all 24 player orders. It confirmed
both conflict masks, a minimum sampled resistance eigenvalue of 0.19758 or
larger and maximum field discrepancy below 1.01e−15.

| Arm | Known ambiguous cells flagged | Ambiguous cells still reported |
|---|---:|---:|
| Known H | 156/288 (54.2%) | 132/288 (45.8%) |
| Learned H | 185/288 (64.2%) | 103/288 (35.8%) |

Every flag came from width, not an observed J sign reversal across fitted
seeds. The higher flag rate is not necessarily better discrimination: there
are no unambiguous negatives in the amended set. The counterexamples are in
the smooth pH class and need not lie in the exact finite neural architecture.
They are not a claim that the fitted networks form exact equivalent pairs.

## What to test next

Before a panel study, freeze a separate synthetic test with a mixture of
identified and ambiguous cases. Compare a representation check based on
explicit admissible perturbations against seed spread alone, at equal
reporting coverage. Measure ambiguity sensitivity and false positives
separately. Score sign error only where a sign is identifiable. Use new
test scenarios, a nonlinear generator and a setting without state supervision
to distinguish the limits of this favorable pilot from forecasting with a
learned encoder. No further training is authorized by this report.
