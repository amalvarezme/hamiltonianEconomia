# IA-HLN v4 · Will the explanation survive the next disclosure?

A forecast can be accurate while its explanation changes when an agency
reveals missing transitions. V3 verified a correction **holding the masked
representation fixed**. That is not the same question as recomputing the
network with the complete release. This experiment tests both.

[Joint proposition and counterexamples](JOINT.md) · [Normalized cycle proof](BOTTLENECK.md)
· [Skew response proof](CAYLEY.md) · [Priority limits](PRIORITY.md) ·
[Protocol and replay](PLAN.md) · [Settings](plan.json)

## The intervention

Use actual linked worker counts (weighted thousands) from the frozen
[Eurostat panel](../ia-hln-v3/RELEASES.md). History through q−2 learns a
shared encoder with shrunk country offsets and a continuous stress proxy.
The partially disclosed table into q−1 enters the skew channel **only**
through the set of possible normalized net cycles. The encoder cannot
rewrite the structural map as those cells arrive. No q table is used before
scoring. The OLS anchor uses released predictors and can change; no claim
of an immutable total forecast or causality.

The box uses pre-2015 empirical 99th percentiles from 328 eligible adjacent
pairs: ±2 thousand for E and U separately, ±0.82783% for total mass, no
destination restrictions. These are assumptions, not simultaneous confidence
intervals. In 2023–25 the true table satisfied them for 236/240 origin windows;
in the later dates 59/59. A release can be feasible but exclude truth. Natural
partial data cannot reveal that failure.

## A measured quantity, not a latent score

Only 47/240 complete historical origin tables and 23/59 later tables have a
strict directed triangle after bilateral cancellation, versus 235/240 and
59/59 nonzero sums of signed net flows. The latter statistic is not wrong;
it answers a different question. The hard case is not filling in plausible
numbers but determining whether **every** completion has the same direction.

| Simulated releases | Strict directions | Certified zero | Abstain | Wrong strict | All errors |
|---|---:|---:|---:|---:|---:|
| 2023–25, 240 × 28 | 631 | 3,657 | 2,432 | 10 | 11 |
| 2026 Q1–Q3, 59 × 28 | 294 | 720 | 638 | 0 | 0 |

These count releases, not seed copies. No error is inside the assumptions.
Independent edge bounds gave the same sign classifications here. Joint
optimization strictly narrowed magnitude bounds on 1,913 of 6,660 feasible
primary masks and 686 of 1,652 later masks, with modest changes in mean
width (.07805→.07744 and .09564→.09454 pp). The worst-case analytical
separation need not be typical. See [cycles](Results/cycles.csv) and
[widths](Widths.csv).

## Frozen-mask accuracy vs actual release revision

In 2023–25 the original v3 GRU made 3 sign errors across 10,829 assertions
when evaluated with fixed weights per masked case. Re-encoding with each
fully observed table instead reversed 607 signs. Attention reversed 1,513
out of 10,892 (versus one frozen-mask error). The earlier metric was correct
for its narrower question. [Full audit](Results/v3.csv).

V4 issued 1,881 GRU and 1,873 attention corrections out of 20,160 replicas
per encoder. There were zero strict reversals but **30 erasures each**:
the true response turned out to be zero, outside the initial assumed set.
All were from three Czech country-quarters (targets 2023 Q3, 2024 Q2 and
2024 Q3). Each one counts as a retraction. No forecast is dropped from MAE.

### Equal-count comparison, post hoc

For each split, seed and encoder, retain the same number of declarations from
each version, taking the largest absolute corrections first. Pair origins,
mask IDs, targets and OLS anchors before ranking. Policies may select different
cases and explain different channels. Test-wide ranking is diagnostic, not
a deployable online policy. Counts pool repeated masks and seeds, not
independent cases. A reversal or disappearance is a failure.

| Period | Encoder | Quota | v3 failures | v4 failures |
|---|---|---:|---:|---:|
| 2023–25 | GRU | 1,881 | 0 | 30 |
| 2023–25 | Transformer | 1,873 | 145 | 30 |
| 2026 | GRU | 868 | 3 | 0 |
| 2026 | Transformer | 879 | 131 | 0 |

[Quota details](Revision.csv). This is a counterexample to a universal v4
improvement. At most 50 unique country-quarters received any v4 correction
in the main experiment; the 28 masks per window represent only 12 distinct
publication patterns. All masks are from before 2015. The 2026 stress uses
available later dates but is not an unseen real-time release.

## Predictive cost

| Target U MAE (pp) | OLS | GRU joint | Attention joint |
|---|---:|---:|---:|
| Masked 2023–25 | .36461 | .36412 | .36352 |
| Masked 2026 | .41517 | .41547 | .41360 |
| Full 2023–25 | .35333 | .35239 | .35082 |
| Full 2026 | .41386 | .41559 | .41167 |
| Five genuine partial releases | .53534 | .53534 | .53534 |

The one-sided upper differences on the primary masked panel are −.00025
and −.00082 pp vs OLS, both under the .020 exploratory margin. First average
within dates over masks, countries and seeds; use the v3 circular four-quarter
bootstrap (5,000 draws, seed 1732). Only 12 dates, prior data inspection,
multiple controls and no new vintages: not a confirmatory inference.
The small average movements (.00162/.00443 pp) are consistent with frequent
abstention. Static attention (.36264), rational attention (.36260) and the
prior no-flow GRU (.36202; different training procedure) all beat the joint
attention model on that panel. The pH form is not needed for non-retraction.

In 102 GRU and 72 attention primary replicas with strict cycle direction,
the response had an extreme missed by checking only endpoints. The endpoints
alone nevertheless gave the correct strict-sign test after this filter, as
predicted analytically. [Arm results](Results/summary.csv) ·
[paired screen](Results/comparisons.csv) · [fits](Results/fits.csv).

## Real release and geographic limitations

The genuine partial windows were Estonia 2025 Q3, Croatia 2023 Q3 and
2025 Q4, Latvia 2023 Q4, and North Macedonia 2023 Q3. Four had a certified
zero cycle; Latvia was unresolved. No strict joint assertion was possible;
all used OLS. No hidden truth is claimed. Missingness is not randomized.

For Colombia [73 stock scenarios](Results/colombia.csv) all allow both
orientations and zero. For 2025 Q3→Q4 the interval is [−4.1362,+4.6690] pp
of a hypothetical common working-age cohort. The separately published
[rounded mean table](../international-labour-flows/COLOMBIA.md) has a zero
residual triangle for the total, but not for every subgroup. This is not the
mean of the annual cycles. No quarterly flow estimate is justified. Preserve
[the earlier national comparison](../ia-hln-v3/Results/national_reference.csv)
with macro and education inputs separately; the linked model never sees
synthetic vacancies or borrowed Colombian flow labels.

## Verification and file interpretation

All 36 fits tested 11,155 compatible single-cell additions per model on the
primary masks and 2,773 later. No conditional response interval expanded;
36 primary follow-up disclosures per model were incompatible with the proxy
box. Full structural re-encoding matched point evaluation exactly in the
archive. [Checks](Results/nested.csv). In compressed outputs, mask 0 denotes
an actual input, not a simulated pattern. For natural gaps, k and the
measured response are unavailable; no observed flip rate exists. Forecasts
are linked U, not official national rates. Follow [PLAN](PLAN.md), then:

```sh
"$P" -B "$D/revision.py" | diff - "$D/Revision.csv"
"$P" -B "$D/revision.py" --widths | diff - "$D/Widths.csv"
```
