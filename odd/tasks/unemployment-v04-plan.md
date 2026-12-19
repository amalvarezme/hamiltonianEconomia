# Unemployment forecasting | v04 research handoff

**14 December 2026 — proposal for discussion, not an approved protocol.**
The user requested “deja guardado tu plan para trabajar en otra sesion”.
The stable v03 replay is finished. Do not restart it or edit its records.

## Resume here

The first decision is whether to prioritize **reliable selective explanations**
over a claim of general forecast superiority. The proposed constraint is to
retain the existing 5% MAE margin at each horizon. Confirm this direction
before drafting a successor through experimental deliberation. No new coding,
training, cloud use, submission or publication has been authorized by this note.

Research question: can a residual port-Hamiltonian (pH) forecaster identify
when to report a fine explanation, report only an aggregate, or abstain,
while remaining competitive with the best eligible fixed forecast?

## Evidence to carry forward

The [v03 log](unemployment-v03.md) records the numerical repair and replay.
The stable implementation is `implementations/unemployment-forecast-worktrees/full-v03-stable`,
branch `feat/full-v03-stable`, commit `6d89d50`. Its local report is at
`.implementation/campaigns/v03-stable-replay-20261214-085440/results/report/`
relative to that worktree. Use this report, not the earlier incomplete run
or the public progress snapshot. The repeats share seeds and are not independent.

| Finding | Implication for v04 |
| --- | --- |
| Focal seasonal decay3 hybrid MAE gaps at 1/3/6/9/12 months: +23.14%, +18.11%, +14.97%, +16.39%, +21.77%. | No horizon passes the margin for that fixed hybrid. Do not select winners on test data. |
| At 6 months the mean-input control gains 4.38% overall but loses 11.0% before target year 2020. At 12 months MC dropout loses 4.57% overall and 12.01% excluding target year 2020. | These splits are post hoc diagnostics. The mean-input path is a negative control, not evidence of driver attribution. |
| Hybrid raw CRPS improves versus the deep ensemble at all leads. At 12 months its nominal 95% calibrated interval covers 40/53 cases, including 16 unbounded intervals; finite coverage is 24/37. | Separate point accuracy, distribution quality, interval usefulness and sign reliability. Colombian inference remains descriptive. |
| Of 840 hybrid origin–lead–driver cases, 323 central 90% output attribution ranges exclude zero, 124 internal sums keep a sign across draws, and no fine interaction sign survives the representation check. | These are different criteria. Do not infer economic causality or make a fine sign appear identified by shrinking uncertainty. |
| Synthetic prediction and output attribution are adverse vs OLS at 1/3 months and inconclusive later. At 3 months port 1 gains 1.72 percentage points in useful recovery vs unanimity, at different reporting rates. Port 3 has 4.34% mean block risk but 26/240 systems breach the 10% limit. | Test selection quality at equal reporting rates and examine failures per system, not just average risk. |

Check `summary.json`, `significance.json`, `significance_e4.json` and
`tables/{forecasts,margins,intervals,selective,system_screens,verdicts}.json`.
The [r08 proposal](../../proposals/research-concept-hamiltonian-informed-neural-forecasting-of-unemployment-r08.md)
and [v03 protocol](../../experiments/experiments-retrospective-unemployment-forecasting-and-selective-shapley-v03.md)
remain the reference documents.

## Proposed sequence after approval

1. **Test the selection claim first.** Audit whether saved outputs suffice
   to compare global and per-port calibration at identical release counts
   within each block, system, port and horizon. Preserve the fine abstentions
   and model fits. Freeze ranks and tie handling without test labels. Report
   correct releases per eligible case, risk per release, silence, opposite
   signs, near-zero references and the fraction of systems exceeding 10% risk.
   Compare against magnitude and unanimity; distinguish native coverage from
   matched coverage. Never treat a silent system as zero risk.
2. **Isolate the residual architecture.** Compare a fixed statistical baseline
   alone, baseline plus a pH residual, and baseline plus matched A/B residuals.
   Use only rolling, past-only baseline errors for training. Learn any
   horizon-specific residual weight inside the training window. Attribute
   baseline and correction separately and verify that they add to the forecast.
3. **Ablate regularization and uncertainty.** Start with prediction loss alone.
   Test stability, ambiguity and calibration penalties separately before combining
   them. Check for trivial zero effects against the simulation oracle. Compare
   delayed adaptive calibration with the current rule on identical eligible dates;
   report finite coverage, width, interval score, unbounded rates and total costs.
4. **Freeze evaluation before new tests.** Keep 1/3/6/9/12 months and the
   per-lead MAE ceiling of 1.05 times the best eligible fixed control. Predefine
   temporal regimes, dependence checks, multiplicity correction, minimum
   coverage and recovery, and a per-system risk criterion. Use equal tuning
   budgets nested inside training. Reserve unused synthetic seeds and genuinely
   unseen temporal data for independent confirmation; otherwise label findings
   exploratory. Do not claim joint success from different models or horizons.
5. **Decision gate.** Review scope, cost and falsification criteria with the
   user before implementation or launch. Preserve the stable solver, its
   1e-10 residual limit and the original evidence. Defer geographic expansion
   and larger compute budgets until the synthetic ablations justify them.
