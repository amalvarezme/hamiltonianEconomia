# Local implementation plan — r08 / v01

**13 December 2026, Bogotá. First target: a complete, paired COL-M table.**
Use local CPU as the planning baseline. No campaign is authorized by this
document. The [proposal](../../proposals/research-concept-hamiltonian-informed-neural-forecasting-of-unemployment-r08.md)
defines the claims; the [protocol](../../experiments/experiments-retrospective-unemployment-forecasting-and-selective-shapley-v01.md)
defines the tests. Keep the [r06 toy log](../../odd/tasks/ph-toy-poc.md)
and the earlier vacancy pilot as historical work, not the current checklist.

## Critical path

**Local rehearsal update:** [additive E1](timing/README.md) completed the
six primary and twelve delayed cost probes. The original state-dependent
B [failed at update 147](timing/rehearsal_e1.json). Retain that failure
and disclose the subsequent choice of a learned state-independent input
matrix for B, matching the additive reading of r08. The pH model still
has state-dependent ports. This changes the comparator, not the thresholds.
The timing runner is not a per-origin scoring implementation.

| Work | Reuse | Required before advancing |
| --- | --- | --- |
| E0 — eligibility | [Enrollment](enroll.py), [manifest](temporal/enrollment/manifest.json) | Recheck the locked panel and window hashes at launch. Match all 618 primary keys, track status and exclusions. Preserve 20 limitations. Join by series, native period and cutoff. Fail closed on drift. |
| E1 / H1 — equations 1–5 | [Dynamics](../ph-forecast-toy-poc/models.py), [timing shell](timing/probe_e1.py) | Build a separate per-origin runner. Pass the numerical and leakage checks below, then rehearse the full output path without inspecting comparative losses for tuning. |
| E1 — first table | COL-M, 84 origins, leads 6/9/12 | Refit pH, A and B with seeds 801–806, 300 updates per fit, plus all protocol references. Reconcile 1,512 neural fit records and 252 origin–lead keys, including failures. Report scores in original units and scaled losses. |
| E1 — remaining evidence | Four-Q and six-Q, leads 2/3/4 | Complete both descriptive quarterly tracks, lag1 and eligible lag2 checks, matched zero-delay comparisons, regime and nonoverlap diagnostics. Do not score six-Q lag2. Never pool frequencies or count overlapping tracks as replications. |
| E2 / H2 — equations 6–10 | [v4b.6](../ph-forecast-toy-poc/evaluate_v4b6.py), [v4b.7](../ph-forecast-toy-poc/evaluate_v4b7.py) | Use 20 new blocks with base 60000 + 1000b, six students each. Test the 16 coalitions against the independent oracle, nulls, decomposition invariants, sensitivities and matched-count recovery. No pilot weights or results. |
| E3 / H3 — equations 9–10 | Same E2 fits and held-out systems | Freeze rankings and calibration choices before test generation. Retain counts by block × input × horizon. Evaluate unanimity, pooled and input-specific rules. Apply the joint ten-slot Holm family and v01 criteria for all nine groups. No releases means undefined risk, not zero risk. |

## Correctness before speed

1. Freeze the implementation choices left open by the timing probe (future
   driver paths, decoder residual bound and control A layout) before scoring.
   Bind each output to the code, environment, input hashes, scenario, series,
   cutoff, origin and seed. Do not mutate the pilot into a production result.
2. Test that changing data after the cutoff cannot alter fitting or forecasts.
   Flag zero-variance features and map them to centered zero. Use only resolved
   targets, equal lead weights and the registered delayed rollout lengths.
3. In training **and** prediction, check the returned state after the last
   differentiable update. Retry 2/4/8/16 substeps on nonconvergence or ratio
   above 0.5. Never accept a failed final attempt solely because it reached
   16. Retain residuals, fallback counts and worst pH balance separately by
   phase. Test deliberate nonfinite inputs, exhausted retries and balance error
   above 1e-8. Log failures without substituting seeds or dropping hard cases.
   Check the operating-domain assumptions separately from empirical diagnostics.
4. Rehearse a monthly and quarterly case, including a delay, a failed fit,
   restart and deterministic aggregation. Require the same keys and outputs
   after restart. Keep rehearsals outside confirmatory results.
5. Verify the six-member mean, fixed seasonal MASE scale, MAE, intervals,
   mixture CRPS and four-coalition attribution with both references. Use
   paired monthly blocks, 10,000 resamples, 90% MCS and Holm for the two H1
   contrasts. Apply v01's support rules. A partial queue is not an H1 verdict.

## Time budget and optimization order

The [new timing record](timing/additive_e1.json) replaces the historical
cost forecast. Multiply each scenario's single-thread fit and prediction
times for all three arms by its monthly and quarterly country-origin counts
and six seeds. Use the last Colombian origin as the proxy at each frequency.
There are 3,708 + 3,528 + 2,574 = 9,810 scheduled neural fits at most.

| E1 component | Monthly origins | Quarterly country-origins | CPU hours |
| --- | ---: | ---: | ---: |
| Primary (includes COL-M at 5.03 CPU hours) | 84 | 122 | 8.51 |
| One-period delay | 84 | 112 | 11.85 |
| Two-period delay (no six-Q) | 83 | 60 | 8.83 |
| **E1 neural total** | **251** | **294** | **29.20** |

**Plan for 12 local workers if separately authorized.** At the measured
[sustained throughput](timing/README.md#local-throughput), 20 workers
instead of 12 would save about seven minutes over the whole E1 estimate,
while tying up eight more workers. The projections are cumulative:

| Workers | COL-M only | All primary | All E1 neural fits including delays |
| ---: | ---: | ---: | ---: |
| 8 | 59 min | 1 h 40 min | 5 h 43 min |
| 12 | 43 min | 1 h 13 min | 4 h 11 min |
| 20 | 42 min | 1 h 11 min | 4 h 04 min |

The delay estimates use their own measured rollouts, not the automatic
zero-delay extrapolation. These are **neural fit estimates**, not delivery
times. They exclude runner implementation, references, attribution, interval
updates, reporting and inference. The [v01 cost discussion](../../experiments/experiments-retrospective-unemployment-forecasting-and-selective-shapley-v01.md#L104)
suggests roughly 12 CPU minutes for primary E2 only from an earlier pilot.
That is not a new measurement. E2 stress arms and E3 replay still need
timing. Never shrink the design or select origins by observed losses.

1. Keep the exact B cache confined to gradient-free solver iterations.
   Never share differentiable normalization nodes across calls. The new
   largest cost is pH; profile the discrete gradient before considering
   further changes. Keep float64 and v01 tolerances.
2. Queue paired origin–seed units, not separate campaigns by arm. Reuse one
   rollout across leads; prepare cutoff-specific arrays once. Limit numerical
   libraries to one thread per worker. Compare throughput and peak memory at
   8, 12 and 20 processes on identical units. Select by completed valid units
   per minute; stop scaling if swapping or failures increase.
3. Save resumable unit results with a completion marker after validation.
   Reject duplicates and incompatible stamps. Order time-dependent interval
   updates chronologically after parallel prediction. Share E2 fits with E3.

## Placement decision

The local inventory lists one Colab Pro owner and no stored Kaggle workers.
Earlier account checks are snapshots, not reservations or launch consent.
A previous toy CPU measurement under load was slower on Colab; it is not an
E1 GPU benchmark. Do not depend on remote capacity for today's first table.

Before any run over the local 20-minute limit, obtain a campaign-specific
exception or an approved alternative. Remote checks and transfers require
explicit scope and account authorization. Reconsider remote execution only
after a comparable rehearsal including setup, quota, session margin and
environment checks. For a multi-owner split require at least 1.5× speedup and
30 minutes saved versus the best single account. Keep paired arms together;
do not mix incompatible machines or pool timing across hosts.
