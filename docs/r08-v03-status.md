# Unemployment forecasting | Stable v03 replay

**Checkpoint: 14 December 2026, 09:40 Bogotá (UTC−05:00).** The Colombian
stage was running. This is a dated progress note, not a live counter, a new
protocol revision or a final results report.

## What the study tests

Proposal r08 asks whether a port-Hamiltonian forecaster can explain
unemployment predictions without losing too much accuracy. Protocol v03
compares forecasts at 1, 3, 6, 9 and 12 months. The interpretation comparison
allows at most 5% higher mean absolute error than the best eligible fixed
control. E4 tests whether uncertainty helps identify which explanations to
report, comparing single models, deep ensembles, Monte Carlo dropout and
their combination.

## Progress at the checkpoint

| Stage | Verified evidence | Remaining work |
| --- | --- | --- |
| Colombia | 23 of 84 origins, 1,242 fits and 4,830 forecast rows; no failures in those records | Finish the remaining origins and check all five leads |
| Simulation | 20 paired blocks scheduled; none completed | Compare forecasts with OLS and attribution errors with the oracle |
| Report | Pending | Check failures, matched support, interval coverage and selective risk |

The replay uses the same observations and random seeds as the original v03
run. It does not add independent observations or simulation blocks. The two
versions must not be pooled.

## Why repeat the experiment?

The original run completed 82 of 84 Colombian origins without failures.
Two fits stopped in July and November 2020. Subtracting nearly equal
energies amplified rounding error in short solver steps. The stable version
cancels the quadratic contribution analytically and evaluates the nonlinear
increment more accurately, keeping the original acceptance limits.

| Training replay | Updates completed, original → stable | Stable maximum residual |
| --- | ---: | ---: |
| July 2020, seasonal correction with dropout | 220 → 300 | 1.51 × 10⁻¹¹ |
| November 2020, level without dropout | 112 → 300 | 2.93 × 10⁻¹¹ |

Both isolated replays completed all 3,600 monthly solves per fit below the
1 × 10⁻¹⁰ residual limit. All 94 software tests passed. These checks establish
numerical behavior on the two cases, not a gain in forecast accuracy.

## Interpretation limits

In the original simulation, the pH model had worse forecast and attribution
errors than OLS at 1 and 3 months. The comparisons were inconclusive at
longer leads. Neither a joint advantage nor improved explanation reliability
has been established. Colombian comparisons remain descriptive pending
assessment of time dependence.
