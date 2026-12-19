# Measurement can mimic a violation of Hamiltonian optimality

**Decision.** Real aggregate series exist for a proxy sensitivity study, but this stress test fails the predeclared joint transfer screen. A rejection using the current national vacancy indicators is not evidence that employers ignored future hiring benefits. This result does not invalidate the mathematical restriction under accurate observation.

**Feasibility first.** [Source audit](FEASIBILITY.md) and [saved Eurostat availability counts and queries](mk-availability.json). North Macedonia has 53 quarters jointly reporting unadjusted vacancy counts and both E↔U flow estimates in 2012–2025, not 53 measures of recruiting effort. The relevant methodological issues are the population of firms, stock vs action, how hiring effort maps into vacancy postings, and common reference dates. The real series were not used to fit or score the diagnostic, and the simulated disturbances below are not estimates of national measurement error.

**Paired synthetic data.** For each of 240 held-out families we kept both choices, unemployment, separation hazards and relative cost unchanged while changing only the measurement channel. 160 separate optimal calibration families. The Hamiltonian checks the existence of one common cost satisfying the projected marginal conditions; inverse DP solves the two-stage Bellman problem and checks action errors on the same available paths. Both have the same nominal specificity target, not necessarily the same observed rejection rate. Inverse DP is matched to the optimizing generator family and has known state dynamics in this experiment.

| Observation process | Eligible / 240 | Optimal rejected: reference threshold | Optimal rejected: adapted threshold | Swapped detected: adapted | Feedback detected: adapted |
|---|---:|---:|---:|---:|---:|
| Reference | 240 | 7 | 7 | 239 | 240 |
| Higher noise | 240 | 222 | 3 | 80 | 188 |
| Only 60% of effort recorded | 240 | 199 | 3 | 115 | 182 |
| Random missing months | 168 | 1 | 7 | 166 | 168 |
| Delayed releases at initial cutoff | 163 | 4 | 4 | 156 | 163 |
| Delays reconciled at correct reference dates | 240 | 7 | 7 | 239 | 240 |
| Noise, undercoverage, missingness and delays together | 61 | 56 | 5 | 10 | 12 |

These are counts in 240 families per behavior, not percentages of the eligible subset. The 222 rejections from noise include 215 families newly rejected at **identical optimal behavior**. Increasing measurement noise from .012 to .05 or multiplying the observed effort by .60 are illustrative perturbations on the normalized action scale. Missing and late data induce abstention, never a zero-effort assumption. Waiting for the known delayed data exactly restores reference decisions, but cannot solve permanent undercoverage.

**Why recalibration is not a solution by itself.** Under joint degradation 179/240 families cannot be evaluated. Of the 61 eligible optimal families, 5 were rejected (8.2%) and all remaining 56 had wide cost ranges. Detection was 10/240 (4.2%) for wrong timing and 12/240 (5.0%) for feedback: both far below the 70% criterion; eligibility (25.4%) also fails. The adapted inverse-DP comparator under the same masks rejected 3/61 optimal and detected 11/240 swapped and 32/240 feedback. Even with all families eligible under noise alone, inverse DP detected 199/240 swaps vs 80/240 for the Hamiltonian, at the cost of 17 vs 3 false rejections; this is not a comparison at identical realized false-positive rates.

**Implication for a real study.** First estimate effort measurement error against an independent employer-side measure (e.g. recruiting hours or expenditures per vacancy across two dated decisions); define the unit, hazard denominator, action scale and information horizon. Run both diagnostics across externally supported error bounds. If the results change across admissible proxy mappings, report measurement sensitivity or inconclusive, not suboptimal labor-market behavior. The current public panel supports a descriptive timeline and this feasibility exercise, not structural cost identification, employer intention, policy effects or improved forecasts.

[Prospective protocol](DESIGN.md) · [Calibration lock](results/pretest-lock.json) · [All summaries](results/summary.json) · [Paired classifications](results/paired.csv). From the parent directory: `/usr/bin/python3 -B -m unittest -q` and `OPENBLAS_NUM_THREADS=1 /usr/bin/python3 -B measurement_stress.py --output /tmp/new-stress-run` (fresh directory). Public aggregate availability can be re-queried with `python3 measurement-stress/availability.py`; future releases may change those counts.
