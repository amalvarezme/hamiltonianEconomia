# Claim, evidence, and limit

Companion to the [revised proposal draft](REVISED-PROPOSAL.md).
Public-only Colombia; distinguish measurement, conditional scenarios and
synthetic performance. This is not a new confirmatory protocol.

| ID | Claim this evidence supports | Evidence | Claim it does not support |
|---|---|---|---|
| M1 | In the four eligible weighted GEIH cross sections, the search-only classification produces a larger long-search share than the shorter clock, even at the lower logical bound. At ≥52 the month-specific bounds span 1.21–2.38 pp across months; at >52 they span 0.52–2.32 pp. | [Same-population GEIH clock audit](../colombia/spaced-months-2024/REPORT.md). This summary is the min and max across month-specific bounds, not a pooled interval. | Neither a population-level confidence statement nor an annual average, trend, or individual transition. The distinction itself is known. |
| M2 | Exact reports of 52 weeks account for 2.90–3.95% of the eligible weighted denominator across these four cuts; their local concentration makes the inclusive/strict distinction material. | [Boundary check below](#boundary-check-50-to-54-reported-weeks). The observed search-only lower tail-count difference ≥52 minus ≥53 equals the exact-52 mass in each cut. | Does not show what proportion of respondents rounded, in which direction, or what their underlying duration was. |
| S1 | At April→October and 26-week aging, broad search-clock assumptions overlap the observed range at ≥52 but not >52 when reports are taken as classified. | [Scenario grid](../decision-poc/public-results/colombia-scenarios.csv): ≥52, model 5.54–22.28 vs observed 7.67–8.40; >52, model 5.44–22.05 vs observed 4.24–4.97. Units per 100 at origin. | Neither statistical rejection nor validation of national rates. Two historical comparisons overlap; assumed and observed ranges mean different things. |
| S2 | The strict contrast can be explained by the amount of change needed in a dynamic assumption or in the reporting assumption. | [Scenario explanations](../decision-poc/explanations/scenarios.csv), [joint contact frontier](../decision-poc/interaction-results/joint-frontier.csv) and [boundary stress below](#strict-cutoff-reporting-stress): common retention floor 52.56%, asymmetric 55%/50.24%, or allowing 13.75% of mass reported at 52 to be *possibly* over 52 in the observed October count. Each holds the other assumptions stated in its analysis fixed. | No estimated rate, estimate of misreporting, policy response, or optimal intervention. A contact need not imply full inclusion. |
| E1 | The adjoint, forward cohorts and the LP can explain the same feasible endpoints under identical constraints. Outcomes can be decomposed and numerical contacts independently checked. | [Decision and explanation audit](../decision-poc/REPORT.md#explainability-audit). | The Hamiltonian is not a unique source of accuracy, information or explainability. Width allocations depend on chosen scenario sets. |
| N1 | No general decision or predictive superiority: the calibrated survival comparator correctly resolved 393/640 stable synthetic cases with one error; the attainable range resolved 177/640 without error. The primary band penalty selected zero. | [Decision audit](../decision-poc/REPORT.md), [band-only ablation](../band-poc/REPORT.md), and [unseen-shift result](../latent-transition-poc/REPORT.md). | No real forecast experiment, transport guarantee, or reason to hide the successful stable learned-dynamics result or failed stress. |
| X1 | Mexico and Chile show sensitivity to duration grouping, unknown categories and imputation in their own published units. | [Native measurement aggregates](../decision-poc/public-results/transfer-measurement.csv): 33 Mexico months and eight Chile quarters. | No common clock, independent national neural tests, or validation of Colombian transition assumptions. |

## Boundary check: 50 to 54 reported weeks

Percent of the **full eligible weighted denominator** in each month;
duration unknowns stay in that denominator and out of the exact-week
numerators. Last column is the unweighted number of exact-52 records,
not the effective sample size. The pattern is consistent with reporting
concentration, but does not identify why it occurs.

| 2024 reference month | 50 weeks | 51 weeks | 52 weeks | 53 weeks | 54 weeks | Exact-52 records |
|---|---:|---:|---:|---:|---:|---:|
| January | 0.5341% | 0.0108% | 2.9009% | 0.1047% | 0.0518% | 100 |
| April | 0.6095% | 0.0830% | 3.2271% | 0.0359% | 0.0453% | 88 |
| July | 0.4027% | 0.0074% | 3.1958% | 0.1432% | 0.0543% | 111 |
| October | 0.7555% | 0.0000% | 3.9491% | 0.0117% | 0.0266% | 94 |

Reproduction: use the four files and within-month join in
[the archived GEIH audit](../colombia/spaced-months-2024/REPORT.md). Keep
`DSI=1`, age 15–74 and `P7430=1`; sum `FEX_C18` for each exact `P7250`
response and divide by total eligible weight. Treat blank/998/999 as unknown.
Verify exact-52 mass also by subtracting the [search-clock horizon-0 lower
counts](../decision-poc/public-results/colombia-stocks.csv) for cutoffs 52 and
53. All four denominators and this exact-52 identity were checked with decimal
arithmetic. No respondent records were written.

[The DANE technical description](https://microdatos.dane.gov.co/index.php/catalog/819/study-description)
specifies complex stratification and clustering. Neither explicit sampling
unit/stratum nor replicate-weight columns were verified in the two local
CSV modules used here. Report the design-based variance as unavailable for
this audit; do not substitute the record key, a socioeconomic stratum or a
simple-random-sample formula.

## Strict cutoff reporting stress

Same April→October search-clock case with 26-week aging and the broad
assumptions. If a record reported as 52 is allowed to mean 51–53 weeks rather
than exactly 52, October's strict logical upper increases by **3.43095**
per 100 initially unemployed (April denominator); the lower stays at
**4.24207**. April's origin eligibility cutoff is 27 weeks under the strict
horizon, so this perturbation does not change it. The strict scenario thus
stays **5.44465–22.04929**, while the expanded observed range is
**4.24207–8.40393** and overlaps it. This is a reporting sensitivity,
not an adjustment imposed on the data.

With the unperturbed observed upper of **4.97299**, the earliest contact is
attained once ((5.44465-4.97299)/3.43095approx13.75%) of the *weighted
exact-52 mass* may be above 52. The inputs are the two frozen April search
rows in [the public grid](../decision-poc/public-results/colombia-scenarios.csv):
strict scenario lower minus strict observed upper, divided by inclusive
minus strict observed upper. This fraction is a fragility threshold,
not an estimate of reclassification or a national probability.
