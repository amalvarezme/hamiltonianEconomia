<!-- proposal-workspace:artifact:v1 -->
# Held-out evaluation of the pooled seasonal autoregressive–neural hybrid, with Shapley and port-Hamiltonian readings

## Scope, design and claim boundaries

This plan tests [proposal r29](../proposals/research-concept-hamiltonian-informed-neural-forecasting-of-unemployment-r29.md). The model, its hyperparameters, the pandemic rule (Ec. 6) and the scoring rules (Ec. 10, Ec. 11) were frozen at r25, after the development re-runs. The reported model is that frozen hybrid, without GDP growth, and E10 to E20 give the main results, each with the status declared below; E21 to E25 are the robustness analysis with GDP growth. E26 to E28, added by v18, are exploratory and post hoc, and call the reported hybrid PSANH. From r29 on, PSANH is the combined version of E30, and PSANH-AR is the hybrid that E10 to E28 call PSANH or the hybrid. In E30, "PSANH" is PSANH-AR and "combined PSANH" is PSANH. Those experiments, their numbers and their verdicts do not change. E32, added by v22, is exploratory and post hoc: it gives every forecaster of the comparison the same rule for its inner choice, and repeats on PSANH the ablation of the seasonal start that E12 made on PSANH-AR. The hybrid has no working country embedding (r28, Ec. 2): the one in the code and the head weights that multiply it start at zero and never moved, so the hybrid knows the economy only through its seasonal levels, while its group embedding trains. Where the definitions of E10 name a country embedding, it was zero throughout. This plan adds no tuning: the hybrid without GDP growth changes none of them, and the version with GDP growth adds one input. The hybrid without GDP growth was scored once on the targets of 2023 to 2025, which had never been built before that run, and the version with GDP growth is scored once on the targets of 2026. The plan also reruns the development readings the proposal states (seasonal profiles, phase planes, attributions, exploratory lenses) on the same frozen pipeline so that every reported number comes from one code version. The held-out run recorded under v05 answers E10 to E15: v06 to v09 record definitions and declarations only, and change no experiment, threshold, test or result. v10 adds E16, an exploratory reading of the same forecasts as whole four-quarter trajectories, whose refits and readings are owed.

**Dataset:** Mixed panel of 28 economies: ILOSTAT quarterly series from 2000 Q1 where available, plus Eurostat lfsi_long_q linked employment, unemployment and inactivity transition rates for the 22 European and Balkan economies, and, as an input of E21 to E25, quarterly real GDP for 27 economies (Eurostat namq_10_gdp and the World Bank Global Economic Monitor); development targets through 2022 Q4; held-out test from 2023 Q1 to the last quarter ILOSTAT publishes for all 28 economies; for E21, E22, E24, E25, E26, E30 and E32, also the 2026 window, the targets of 2026 Q1 to Q3 observed in the same download; labour-market series from the one download frozen on 2026-12-18, and GDP from one new download after this revision is published.

**Validation scheme:** Paired bootstrap test of the absolute-error difference with 2,000 draws over target quarters and, separately, over economies, and over economies alone for the 2026 window, generator seed 0 per contrast; network seeds 801, 802 and 803 with the seed-mean forecast scored; four annual rolling-origin test folds (2023 to 2026, the last on the published part of 2026) as repetitions, one refit per fold and seed; one-sided upper 95% bounds for the confirmatory contrasts at alpha 0.05; for the exploratory E26, E27, E30 and E32 only, two-sided Wilcoxon signed-rank tests over economies with Holm's correction, for the exploratory E29 only, one-sided upper 95% bounds from 2,000 draws over origin quarters and over economies, and for the exploratory E28 only, economy-bootstrap intervals of Spearman correlations with the Benjamini–Hochberg correction.

### Questions and claims

- H8 [tests:E10]: on targets from 2023 onward, does the hybrid's paired absolute-error difference stay below zero against the per-country local linear models and both pooled ridge regressions at three and four quarters, and against the pooled LSTNet at one quarter? [claims:1] [claims:2] [claims:5] [claims:6] [claims:11]
- H13 [tests:E11]: do the 90% conformal intervals cover between 85% and 95% of outcomes in each of the four groups? [claims:10]
- H9 and H12 [tests:E12]: does the data-driven seasonal start keep the learned profiles stable and lower the one-quarter error in the five economies fixed by r25? [claims:3] [claims:4]
- H10 [tests:E13]: do the four observable planes fitted through 2022 form stable spirals that rotate one way in at least two thirds of the economies and decay with an interval excluding zero? [claims:8]
- Pillar P9 [tests:E14]: how do the exact group Shapley values distribute the held-out forecasts across the nine input groups by horizon and group? [claims:7]
- H11 and H14, exploratory [tests:E15]: do the cycle-implied changes track the four-quarter error, and does the flows' attribution share fall with the relaxation rate and the circulation of the flow chain? [claims:9]
- TR1 to TR4, exploratory and post-hoc [tests:E16]: read as whole four-quarter trajectories, does the hybrid's path error and increment error stay below the comparators', do the per-horizon intervals of Ec. 10 cover whole paths, and does a simultaneous band calibrated by group cover them? [claims:10] [claims:11]
- TA1 and TA2, exploratory and post-hoc [tests:E17]: read through the exact group attribution of whole forecast paths, does an input group's share differ between the European paths the per-horizon intervals miss and those they cover, and do clusters of the attributions' local biplot agree with the groups of economies beyond relabellings of the same economies? [claims:7]
- EC1 to EC3, exploratory and post-hoc [tests:E18]: how do the held-out errors distribute over the 28 economies, and how many persons do they amount to? [claims:11]
- TB1 and TB2, exploratory and post-hoc [tests:E19]: how do the hybrid's errors compare with the comparators' in the Great Recession, the euro-area debt crisis and the pandemic? [claims:11]
- OF1 and OF2, exploratory and post-hoc [tests:E20]: how close do the hybrid's implied annual changes come to the outcome, beside the projections of the International Monetary Fund? [claims:11]
- H15 [tests:E21]: on the one-quarter targets of 2026 Q1 to Q3, does the paired absolute-error difference of the hybrid with GDP growth minus the pooled LSTNet with GDP growth have a one-sided upper 95% bound below zero? [claims:1] [claims:2] [claims:5] [claims:6] [claims:11]
- Secondary, no claim [tests:E22]: on the same quarters, what are the errors by horizon of the hybrid with and without GDP growth and of every comparator, and the coverage and width of the 90% intervals? [claims:10] [claims:11]
- Exploratory [tests:E23]: what do E10 to E12 and E14 to E20 give on targets to 2025 when they are repeated with GDP growth as an input? [claims:3] [claims:4] [claims:7] [claims:9] [claims:10] [claims:11]
- Exploratory [tests:E24]: how do the errors change when GDP growth is lagged one quarter or replaced by that of another economy? [claims:11]
- Exploratory [tests:E25]: how do the errors of the hybrid with and without GDP growth compare with those of a per-country flow model on the economies it covers? [claims:11]
- Exploratory and post hoc [tests:E26]: at one quarter and over the whole path of one to four quarters, how do the errors of eight forecasters from five families compare, and what does the seasonal term add to a pooled LSTNet that knows the economy? [claims:2] [claims:11]
- Exploratory and post hoc [tests:E27]: how far does each pooled forecaster that reads all inputs lean on the groups its exact attribution ranks first, and how well do the seeds of the networks agree? [claims:7]
- Exploratory and post hoc [tests:E28]: is the slow turn of the phase planes reflected in what the hybrid attributes and forecasts, by group and by economy? [claims:7] [claims:8]
- Exploratory and post hoc [tests:E29]: do the seven contrasts of E10 keep their upper bounds below zero when the folds are cut by the origin of the forecast instead of the date of its target? [claims:11]
- Exploratory and post hoc [tests:E30]: does a combined PSANH, chosen for the whole path on 2012 to 2018 and not confirmed on 2019 to 2022, lower the path error on 2023 to 2025 without losing the one-quarter accuracy or the exact attribution? [claims:7] [claims:11]

E10 and E11 are confirmatory and scored once. E12 is confirmatory for its held-out part (the H9 error contrast and the held-out fold correlations) and a development rerun for H12. E13 and E15 use no held-out target. E14 is descriptive and carries no verdict. E16 is exploratory, was declared after the per-horizon held-out results were seen, and supports no claim of the paper. E17 is exploratory, was declared after the E14 and E16 results were seen, and supports no claim of the paper. E18, E19 and E20 are exploratory, were declared after the held-out results and a feasibility probe of E18 and of the stored development folds of E19 were seen, and support no claim of the paper. E21 is confirmatory for the robustness version with GDP growth, and scored once on 2026 targets that the pooled hybrid and its comparators had never been given. E22 is secondary. E23, E24 and E25 are exploratory and support no claim of the paper. E26, E27 and E28 are exploratory and post hoc, were declared after the held-out results of E10 and E16, the 2026 readings and the probes they name had been seen, and support no claim of the paper. E29 and E30 are exploratory and post hoc, and support no claim of the paper: E29 had been computed before v19 was written, and E30 scores once a version that failed its confirmation rule on 2019 to 2022.

## Data lock and time conventions

**Download.** One download of the ILOSTAT quarterly series through the ILOSTAT API (rplumber.ilo.org) [pending-verification], with the [Rilostat documentation](https://ilostat.github.io/Rilostat/articles/Rilostat.html) [verified: 2026-12-18] as the reference for the bulk tables, and one download of lfsi_long_q, documented in the [Eurostat metadata](https://ec.europa.eu/eurostat/cache/metadata/en/lfsi_long_esms.htm) [verified: 2026-12-18]. Both were made on 2026-12-18, after v05 was published and before any held-out model was trained. The download date, the retrieval timestamps and a hash of every raw file are recorded in the run manifest. No second download replaces the first: Eurostat revises seasonally adjusted flows four times a year, and a later vintage would mix information sets. The GDP input of E21 to E25 comes from one new download after this revision is published, which adds that series and replaces no file of the first.

**Test window.** Except for the 2026 window of E21, E22, E24, E25, E26, E30 and E32, the last quarter of the test is the last quarter for which ILOSTAT publishes the 15+ unemployment rate of all 28 economies in the frozen download. The 2026 fold holds only the quarters of 2026 inside that window; in those seven experiments it holds the targets of 2026 Q1 to Q3 of every economy whose rate is observed. Origins and horizons follow the development panel: an origin enters a fold when its target falls in the fold year and its eight-quarter window satisfies the development rules. The folds of E10 are cut by the date of the target, so beyond one quarter a model can have been fitted on targets dated after the origin of the forecast, never on the target or a later quarter. E29 gives the reading with folds cut by the origin, and E30 and E32 use such folds throughout.

**Breaks.** The break flag of the development panel is set from the source flags of the frozen download. France 2024 Q1 (Mayotte) lies inside the test window and is flagged; no target is dropped for it.

**Pandemic quarters.** The flagged quarters 2020 Q2 to 2021 Q1 keep their reduced training weight (Ec. 6) in every held-out fold. Pandemic residuals stay in the conformal calibration set (Ec. 10).

**Rolling folds.** Each held-out fold Y trains on targets dated before Y, chooses the ridge penalty and the epoch count on year Y−1 with separate labels, refits, and scores targets dated in Y, exactly as in development. Development folds 2012 to 2022 are not rerun for E10 and E11; their errors supply the conformal calibration residuals and the development tables already reported.

## Experiment [exp:E10] — Held-out forecast contrasts (H8)

**Claim and priority.** Core, confirmatory. H8 of r25. The hybrid of Ec. 2 to Ec. 6 against the comparators of r25 on the held-out folds. Estimated cost: about five minutes of local CPU for the four folds, three seeds and the zero-start arm of E12 together, by scaling the measured development run of eleven folds; a timing probe on fold 2023 confirms it before the full run.

**Hypothesis.** On targets from 2023 onward, the upper 95% bound of the paired absolute-error difference is below zero against per-country local linear models and against both pooled ridge regressions at three and four quarters, and against a pooled LSTNet at one quarter.

**Variables.** Independent: the forecaster (hybrid or comparator). Dependent: the absolute error in percentage points of each target cell. Controlled: windows, folds, origins, horizons and inner selection rule for every trained model; the scaled loss applies to the networks, and the ridges are fitted without weights; the pandemic weight applies to the hybrid, and the pooled LSTNet was trained without it (method table).

**Protocol.** Seven confirmatory contrasts: local linear at h3 and h4, pooled ridge with country effects at h3 and h4, pooled ridge with country seasonal effects at h3 and h4, pooled LSTNet at h1. For each, Ec. 11 over the common cells, with the quarter bootstrap and the economy bootstrap of the validation scheme. All other contrasts (persistence, seasonal naive, per-country SARIMA regression at h1, the pooled LSTNet at h2 to h4, the architecture factorial arms) are reported with two-sided intervals and carry no claim. Main scores exclude no held-out quarter; the 2020–2021 stress table of development is not extended.

**Definitions as run.** Persistence forecasts a zero change, the last observed rate carried forward. Seasonal naive forecasts the rate of the same quarter of the previous year, so its change at horizon h is u(o+h−4) − u(o). The per-country local linear model is a direct regression of each horizon's change on a constant, the last four standardized unemployment rates and quarter dummies, fitted on the economy's own training windows with a ridge penalty of 0.01 per sample on the slopes. The per-country SARIMA regression at one quarter regresses the unemployment rate on the participation and employment rates four quarters earlier, with SARIMA(1,0,0)×(1,0,0)₄ errors whose two autoregressive coefficients are chosen from a grid of nine stationary values in [−0.9, 0.9] each, with presample errors reset to zero at each survey break. The pooled ridge regressions fit each horizon on a constant, the flattened standardized window, quarter dummies and country indicators, with the slope penalty and ten times that penalty on the country effects, chosen on the preceding year; the second variant adds country-by-target-quarter dummies under the same tenfold shrinkage. Both pooled ridges choose the slope penalty from the grid 0.001, 0.01, 0.1, 1 and 10 by the mean absolute error on the preceding year. The architecture factorial crosses two cores, a one-layer attention encoder over the embedded window read at its last state or the LSTNet core (convolution, recurrent layer and skip recurrence of period four, dropout 0.2), with two linear paths, a ridge skip on the flattened window with quarter dummies and country effects, warm-started from the ridge solution, or the autoregressive highway on the last four unemployment rates. The attention core of the two attention arms embeds each quarter's inputs linearly to width 16, adds a learned positional embedding, applies one Transformer encoder layer with two heads, feed-forward width 32 and no dropout, and reads the last state; the head maps that state, joined to the country embedding of width 8 and the group embedding of width 4, to the four horizons. All four arms keep the country and group embeddings, the seasonal levels started from the training data, the scaled loss, the folds, seeds, inner epoch selection and refit, and are trained without the pandemic weight. MASE scales each economy's absolute errors by the mean absolute lag-four difference of its unemployment rate over the quarters before 2023, following Hyndman and Koehler (2006). The seasonal-profile correlations of E12 are Pearson correlations.

**Informative complements (no verdict).** The panel test of [Qu, Timmermann and Zhu (2024)](https://ideas.repec.org/a/eee/intfor/v40y2024i3p918-941.html) [verified: 2026-12-18] with economies as clusters, and a moving-block bootstrap over target quarters following [Künsch (1989)](https://projecteuclid.org/journals/annals-of-statistics/volume-17/issue-3/The-Jackknife-and-the-Bootstrap-for-General-Stationary-Observations/10.1214/aos/1176347265.full) [verified: 2026-12-18], with a block length of at least the horizon. Both are reported beside the frozen intervals and never change a verdict.

**Success criterion:** Every one of the seven confirmatory contrasts has its upper 95% bound below zero under the quarter bootstrap and under the economy bootstrap.

**Performance measures.** Primary: MAE in percentage points by horizon, the loss of Ec. 11. Secondary, read beside it and deciding nothing: RMSE, because large misses matter to users of unemployment forecasts; MASE against the seasonal naive forecast following [Hyndman and Koehler (2006)](https://www.doi.org/10.1016/J.IJFORECAST.2006.03.001) [verified: 2026-12-18], because it compares economies with different unemployment levels on one scale.

**Hypothesis matrix.** Verdicts are assigned in this order.

- Supported: all seven upper bounds below zero under both bootstraps.
- Not supported: some contrast has a mean difference at or above zero.
- Partially supported: every mean difference negative and every contrast passing under at least one of the two bootstraps.
- Inconclusive: every mean difference negative but some contrast passing under neither bootstrap, or a fold that did not finish.

Under r25 any verdict other than supported refutes H8; the other labels state how it failed, for the discussion.

**Novelty claim.** The proposal's own additions over LSTNet (group embedding, seasonal term, data-driven start) carry a development gain only at one quarter. The comparison that can contradict the claim is the pooled LSTNet at h1 under both bootstraps. The four-quarter gain belongs to LSTNet's highway and is reported as such.

**Qualitative analysis.** Not a separate attribution: E14 carries the Shapley reading. Here the prediction examples below illustrate the forecasts and never replace the test.

**Discussion type.** comparative, generalization, cost.

**Expected report.** Illustrative artefacts first.

- (a) Representation: the split of each held-out forecast into the highway, the core with the embeddings and the seasonal term (Ec. 2), by horizon and group, as stacked bars on the four economies of item (c).
- (b) Loss: the per-term curves of Ec. 5 per epoch, mean and sd across seeds, for fold 2023: the scaled, pandemic-weighted squared error, the country-embedding penalty (zero throughout, because that embedding never trained), the seasonal-deviation penalty, the group-pattern penalty and their total. The run records each term separately.
- (c) Prediction examples: one economy per group, the one with the median fold-2022 seasonal amplitude in its group (chosen before the run, never by error), showing the eight-quarter input window, the hybrid forecast, the pooled LSTNet and the pooled ridge with country seasonal effects against the outcome, with the conformal interval of Ec. 10 and the Monte Carlo dropout band of 50 passes pooled over the three seeds.
- (d) Separability: not applicable, the task is regression with no classes or clusters to separate.

![E10 loss terms per epoch](Results/illustrative/e10-loss-terms.png)

![E10 forecast decomposition by horizon and group](Results/illustrative/e10-decomposition.png)

![E10 prediction examples, one economy per group](Results/illustrative/e10-examples.png)

![E10 convergence curves, training and inner-validation loss per epoch, mean and sd across seeds, per fold](Results/illustrative/e10-convergence.png)

| Contrast | Mean difference | Quarter bootstrap upper bound | Economy bootstrap upper bound | Panel test statistic | Block bootstrap upper bound | Verdict |
|---|---|---|---|---|---|---|
| Local linear h3 | | | | | | |
| Local linear h4 | | | | | | |
| Ridge with country effects h3 | | | | | | |
| Ridge with country effects h4 | | | | | | |
| Ridge with country seasonal effects h3 | | | | | | |
| Ridge with country seasonal effects h4 | | | | | | |
| Pooled LSTNet h1 | | | | | | |

| Forecaster | MAE h1 | MAE h2 | MAE h3 | MAE h4 | RMSE h1 | RMSE h4 | MASE h1 | MASE h4 |
|---|---|---|---|---|---|---|---|---|
| Hybrid | | | | | | | | |
| Pooled LSTNet | | | | | | | | |
| Ridge with country seasonal effects | | | | | | | | |
| Ridge with country effects | | | | | | | | |
| Local linear | | | | | | | | |
| SARIMA regression | | | | | | | | |
| Seasonal naive | | | | | | | | |
| Persistence | | | | | | | | |

| Comparison | Test | Statistic | Raw p | Adjusted p | Correction | Effect size | Interval | n | alpha |
|---|---|---|---|---|---|---|---|---|---|
| E10-H8-local-linear-h3 | | | | | | | | | |
| E10-H8-local-linear-h4 | | | | | | | | | |
| E10-H8-ridge-country-h3 | | | | | | | | | |
| E10-H8-ridge-country-h4 | | | | | | | | | |
| E10-H8-ridge-seasonal-h3 | | | | | | | | | |
| E10-H8-ridge-seasonal-h4 | | | | | | | | | |
| E10-H8-lstnet-h1 | | | | | | | | | |

The correction column reads "none (intersection-union)" for the seven rows, following [Berger (1982)](https://apps.dtic.mil/sti/pdfs/ADA091607.pdf) [verified: 2026-12-18]; the effect size is the mean difference in percentage points with the MAE ratio beside it.

**Comparison.** The baselines table under Method references lists every comparator with its repository and venue. The pooled LSTNet is a 2018 comparator: the searches of this run found no 2023–2026 neural benchmark for quarterly multi-country unemployment.

## Experiment [exp:E11] — Held-out conformal coverage (H13)

**Claim and priority.** Core, confirmatory. H13 of r25, Ec. 10. Cost: negligible, computed from E10's errors.

**Hypothesis.** On targets from 2023 onward, 90% conformal intervals calibrated by horizon and group, with pandemic residuals kept in the calibration set, cover between 85% and 95% of outcomes in each of the four groups.

**Variables.** Independent: the group. Dependent: the share of held-out outcomes inside the interval. Controlled: alpha, the calibration rule, the fallback to the horizon alone below 20 earlier errors.

**Protocol.** For each held-out fold, the calibration set holds the hybrid's absolute errors on all earlier folds, the pandemic quarters and the earlier held-out folds included. Coverage is pooled over horizons within each group and also reported by horizon. This is group-conditional split conformal in the sense of [Lei et al. (2018)](https://ideas.repec.org/a/taf/jnlasa/v113y2018i523p1094-1111.html) [verified: 2026-12-18]; marginal coverage assumes exchangeability, which [Barber et al. (2023)](https://doi.org/10.1214/23-AOS2276) [verified: 2026-12-18] show drift can break. A deterministic range check, with no p-value, so no multiplicity correction joins it to H8.

**Success criterion:** Coverage between 85% and 95% in each of the four groups.

**Performance measures.** Primary: coverage by group. Secondary: mean interval width in percentage points, because a wide interval covers trivially; coverage by horizon, because pooling can hide a horizon that misses.

**Hypothesis matrix.**

- Supported: all four groups inside the range.
- Partially supported: three of the four groups inside.
- Not supported: two or more groups outside.
- Inconclusive: a fold that did not finish.

Under r25 any verdict other than supported refutes H13.

**Novelty claim.** None: calibrated intervals are a reporting duty of the forecaster, not a contribution. The comparison is the nominal 90%.

**Qualitative analysis.** Not applicable beyond the intervals drawn in E10's prediction examples.

**Discussion type.** generalization, failure-analysis.

**Expected report.** Illustrative artefacts: (a), (b) and (d) do not apply, there is no new representation, loss or class structure in a calibration step; (c) is carried by E10's prediction examples, which draw these intervals.

| Group | Outcomes | Coverage | Mean width | Coverage h1 | Coverage h2 | Coverage h3 | Coverage h4 | Verdict |
|---|---|---|---|---|---|---|---|---|
| Europe | | | | | | | | |
| Balkans | | | | | | | | |
| Pacific Alliance | | | | | | | | |
| Other Latin America | | | | | | | | |

**Comparison.** The nominal level only; the [conformal time-series benchmark of Sabashvili (2026)](https://arxiv.org/html/2601.18509v1) [verified: 2026-12-18] found horizon-specific split conformal the preferred choice, which Ec. 10 follows.

## Experiment [exp:E12] — Seasonal start and profile stability (H9, H12)

**Claim and priority.** Core. H9 is confirmatory on its held-out part; H12 is a development rerun. Cost: the zero-start arm doubles E10's training and is included in its estimate; H12 needs one extra fit through 2019, a few minutes locally.

**Hypotheses.** H9: against a zero start, starting the seasonal profiles from the training data keeps every fold's lowest seed-pair profile correlation at or above 0.9 and lowers the one-quarter absolute error, with an upper 95% bound below zero, in the five economies with the largest seasonal amplitude in fold 2022. H12: the learned country seasonal profiles agree with a correlation of at least 0.9 across seeds and between the model trained through 2022 and the model trained through 2019.

**Variables.** Independent: the start (data or zero). Dependent: the lowest seed-pair correlation of the 28 by 4 profiles per fold; the one-quarter absolute error. Controlled: everything else of the hybrid.

**Protocol.** Both arms on the four held-out folds with the three seeds. The five economies are those r25 fixed on development data: Finland, Colombia, Türkiye, Peru and Serbia; they are not re-chosen. The H9 contrast uses Ec. 11 at h1 over their held-out cells with both bootstraps. The economy bootstrap over five economies has only 126 distinct resamples, so its interval is coarse; it is kept because r25 froze the rule. H12 compares the seed-mean profiles of fold 2020 (trained through 2019) and fold 2022 by correlation of the flattened levels, and the seeds of fold 2022 pairwise.

**Success criterion:** H9: every held-out fold's lowest seed-pair correlation at or above 0.9 with the data start, and the h1 upper bound below zero under both bootstraps in the five economies. H12: every correlation at or above 0.9.

**Performance measures.** Primary for H9: the h1 mean absolute-error difference in the five economies. Deterministic: the correlations. Secondary: the seasonal amplitudes by seed and start, which show whether a zero start collapses them.

**Hypothesis matrix.**

- Supported: H9 met on every held-out fold and under both bootstraps; H12 met on every correlation.
- Partially supported: the correlations met but the h1 bound below zero under only one bootstrap.
- Not supported: a held-out fold below 0.9, or a mean h1 difference at or above zero.
- Inconclusive: a negative mean difference with neither bound below zero, or a fold that did not finish.

Under r25 any verdict other than supported refutes H9; H12 is judged by its threshold alone.

**Novelty claim.** The data-driven start of Ec. 4 against the zero start, on the five most seasonal economies at h1.

**Qualitative analysis.** The learned profiles themselves: a heat map of the 28 by 4 seasonal levels per start, rows ordered by group, which should show the zero start flattening the five economies if H9 holds.

**Discussion type.** ablation, sensitivity.

**Expected report.** (a) The heat maps of the learned seasonal levels, data start and zero start side by side, fold 2022 and the last held-out fold. (b) Not applicable: the start changes no loss term. (c) Carried by E10. (d) Not applicable: no classes.

![E12 learned seasonal levels by start](Results/illustrative/e12-profiles.png)

| Fold | Lowest seed-pair correlation, data start | Lowest seed-pair correlation, zero start |
|---|---|---|
| Held-out 2023 | | |
| Held-out 2024 | | |
| Held-out 2025 | | |
| Held-out 2026 | | |

| Contrast | Mean difference h1 | Quarter bootstrap upper bound | Economy bootstrap upper bound | Verdict |
|---|---|---|---|---|
| Data start minus zero start, five economies | | | | |

| Profile agreement | Correlation |
|---|---|
| Seeds of fold 2022, lowest pair | |
| Trained through 2019 against through 2022 | |

**Comparison.** The zero-start arm is the internal control; no external baseline applies.

## Experiment [exp:E13] — Phase planes of observable cycles (H10)

**Claim and priority.** Core, post hoc. H10 of r25, Ec. 8. Uses data through 2022 only and no model. Cost: seconds.

**Hypothesis.** For the planes of unemployment against the long-term share, vacancies and informality, and of the employment rate against the wage share, the dynamics fitted through 2022 form a stable spiral, rotate one way in at least two thirds of the economies and decay with an interval excluding zero.

**Variables.** Independent: the plane and the treatment of the seasonal pattern. Dependent: the eigenvalues of the pooled A, the rotation share, the decay and the share of bootstrap draws with a positive semidefinite R.

**Protocol.** Ec. 8 on four-quarter moving averages standardized within economy, with the country bootstrap of r25. Two robustness treatments, reported beside and never judged: calendar-year means and quarterly values minus quarter-of-year means. The Slutsky–Yule surrogate check of the development results is rerun. The port-Hamiltonian reading is stated per plane only where R is positive semidefinite in the draws. Added in v13, after the held-out results had been seen, so exploratory and post hoc: on the same 500 Slutsky–Yule surrogate draws of each moving-average plane (the generator seeded with zero and consumed in the order of the development checks, so the draws reproduce the recorded surrogate rotation and decay), the run records the share of draws whose fitted R is positive semidefinite and the share of draws whose smallest eigenvalue of R is at least the observed one, the same form as the rotation share of the surrogate check. The port-Hamiltonian reading of a plane is stated as distinguished from smoothing only when that second share is below 0.05; otherwise it is stated as not distinguished from smoothing. This reading decides no hypothesis and leaves the H10 verdict unchanged.

**Success criterion:** For each plane: a complex eigenvalue pair with negative real part, at least two thirds of the economies rotating with the pooled sign, and a decay interval excluding zero.

**Performance measures.** Deterministic per plane; the PSD share of R reads the port-Hamiltonian label, not the verdict.

**Hypothesis matrix.**

- Supported: all four planes meet the criterion.
- Partially supported: some planes meet it.
- Not supported: no plane meets it.
- Inconclusive: a plane with too few economies to fit (fewer than ten).

**Novelty claim.** The J−R reading of observable labour-market planes; no forecast comparison applies, the planes do not depend on the forecaster.

**Qualitative analysis.** The phase portraits of each plane with the pooled flow field and the economies' smoothed trajectories, which should show one rotation direction for the plane to hold.

**Discussion type.** interpretability, sensitivity.

**Expected report.** (a) The phase portraits. (b), (c) and (d) do not apply: no trained model, loss, forecast or classes.

![E13 phase portraits of the four planes](Results/illustrative/e13-planes.png)

| Plane | Treatment | Eigenvalue real part | Rotation share | Decay interval | PSD share of R | Verdict |
|---|---|---|---|---|---|---|
| Long-term share | Moving average | | | | | |
| Vacancies | Moving average | | | | | |
| Informality | Moving average | | | | | |
| Wage share | Moving average | | | | | |

| Plane | Treatment | Surrogate PSD share of R | Share of surrogates with smallest eigenvalue of R at least the observed | Reading |
|---|---|---|---|---|
| Long-term share | Moving average | | | |
| Vacancies | Moving average | | | |
| Informality | Moving average | | | |
| Wage share | Moving average | | | |

**Comparison.** The surrogate cycles of the development check are the internal control.

## Experiment [exp:E14] — Exact group attribution of the held-out forecasts (P9)

**Claim and priority.** Core, interpretability. Pillar P9, Ec. 7. Descriptive, no verdict. Cost: included in E10's run.

**Protocol.** Exact group Shapley values over the nine input groups for every held-out forecast, by horizon and group, with absent groups set to missing through the network's own masks; efficiency is checked per forecast. The country-identity group acts through the seasonal levels only. Shares of the absolute attribution are reported per group of economies and horizon, beside the development shares.

**Success criterion:** Efficiency holds for every forecast within 1e-6 percentage points; no attribution claim is judged.

**Performance measures.** Attribution shares by input group; the efficiency residual.

**Hypothesis matrix.** No hypothesis: descriptive. A broken efficiency check marks the run not supported as an implementation and stops the reading.

**Novelty claim.** Exact group values through the network's own masks, against the sampled approximations of [SHAP](https://papers.nips.cc/paper/7062-a) [verified: 2026-12-18]; [groupShapley](https://arxiv.org/abs/2106.12228v1) [verified: 2026-12-18] is the closest exact-group reference.

**Qualitative analysis.** Attribution share maps by horizon and group of economies, and the attribution of the four economies of E10's examples.

**Discussion type.** interpretability.

**Expected report.** (a) The share maps. (b) Not applicable. (c) The per-economy attributions on E10's examples. (d) Not applicable.

![E14 attribution shares by input group, horizon and group of economies](Results/illustrative/e14-shares.png)

| Input group | Share h1 | Share h2 | Share h3 | Share h4 |
|---|---|---|---|---|
| Own unemployment history | | | | |
| Youth and prime-age unemployment | | | | |
| Participation and employment | | | | |
| Long-term share | | | | |
| Education composition | | | | |
| Unemployment by education | | | | |
| Flows | | | | |
| Country identity | | | | |
| Break and pandemic flags | | | | |

**Comparison.** The development shares of r25 are the reference; no external baseline applies.

## Experiment [exp:E15] — Exploratory cycle and flow lenses (H11, H14)

**Claim and priority.** Optional, exploratory. H11 (Ec. 9) on the held-out years; H14 (flow lens) on development data through 2022. Cost: seconds after E10 and E14.

**Hypotheses.** H11: in European economies, the four-quarter change of unemployment implied by the Goodwin and Beveridge cycles, fitted only on data before each evaluation year, correlates positively with the hybrid's four-quarter error. H14: in European and Balkan economies, the flows' share of the network's one-quarter attribution falls with the relaxation rate of the flow chain across economies, and with the strength of its circulation within each economy.

**Protocol.** Spearman correlations with country-bootstrap intervals, Benjamini–Hochberg across the exploratory family following [Benjamini and Hochberg (1995)](https://cris.tau.ac.il/en/publications/controlling-the-false-discovery-rate-a-practical-and-powerful-app-2/) [verified: 2026-12-18]. With 22 economies the bootstrap is in the few-cluster range of [Cameron, Gelbach and Miller (2008)](https://econpapers.repec.org/RePEc:tpr:restat:v:90:y:2008:i:3:p:414-427) [verified: 2026-12-18], which is stated.

**Success criterion:** A country-bootstrap interval excluding zero with the predicted sign; H14 needs both its pooled relaxation correlation and its within-economy circulation correlation.

**Hypothesis matrix.** Supported: the criterion met. Partially supported: for H14, one of its two correlations. Not supported: an interval excluding zero with the opposite sign. Inconclusive: an interval containing zero. Exploratory verdicts never support a claim of the paper.

**Novelty claim.** None confirmatory; the readings are reported as exploratory.

**Qualitative analysis.** Scatter plots of each correlation with the economies labelled.

**Discussion type.** interpretability, failure-analysis.

**Expected report.** (a) The scatter plots. (b), (c) and (d) do not apply.

![E15 exploratory correlations](Results/illustrative/e15-lenses.png)

| Reading | Spearman | Country bootstrap interval | Adjusted p | Verdict |
|---|---|---|---|---|
| H11 Goodwin | | | | |
| H11 Beveridge | | | | |
| H14 relaxation, between economies | | | | |
| H14 circulation, within economies | | | | |

**Comparison.** None external.

## Experiment [exp:E16] — Exploratory whole-trajectory readings of the held-out forecasts

**Claim and priority.** Optional, exploratory and post-hoc. It reads the forecasts of E10 and the intervals of E11 as whole four-quarter trajectories, which r25 states only horizon by horizon (Ec. 10, Ec. 11). The per-horizon held-out results were already seen when this experiment was declared, so no reading here is confirmatory, none changes a verdict of E10 or E11, and none supports a claim of the paper. Estimated cost: a timing probe on one calibration fold before the run; by the development log about 10 to 15 minutes of local CPU for the eleven calibration refits of the hybrid and the three held-out refits of the pooled LSTNet, and seconds for the readings; above 20 minutes the refits move to a cloud host.

**Trajectories.** A trajectory is the four forecasts h = 1 to 4 that one fitted model issues from one origin. E10 stored each target cell in the fold of its target year, so two thirds of the stored h1 to h4 sets mix two fitted models. E16 therefore forecasts every horizon of an origin with the fold model whose year holds that origin's first target: its h1 cell is the stored E10 cell, and its h2 to h4 cells come from re-inference of the stored checkpoints of the hybrid, with the three seeds averaged as in E10. A trajectory enters when all four targets lie in the test window. The later horizons of some origins thus come from a model trained on less data than the one E10 scored, so trajectory errors are not compared term by term with E10's MAE by horizon.

**Reproduction rule.** Two models have no stored checkpoint for this use: the pooled LSTNet in the held-out folds, and the hybrid in the development folds 2012 to 2022 that supply the calibration trajectories. Both are refitted with the frozen code, seeds 801, 802 and 803, the same folds, labels, inner selection and pandemic weight. A refit is admitted only when it reproduces every target cell it shares with the stored files within 0.001 percentage points; a refit that does not is excluded from E16 and reported with its largest deviation. The per-country local linear models, the pooled ridges, persistence and the seasonal naive forecast are closed-form and are refitted per fold under the same rule. The SARIMA regression forecasts one quarter only and has no trajectory.

**Groups.** Europe, the Balkans and Latin America, the last pooling the Pacific Alliance and Other Latin America, because Other Latin America holds two economies and too few calibration trajectories for a group quantile.

**Hypotheses.** TR1: the hybrid's horizon-averaged absolute error per trajectory is lower than each comparator's. TR2: the hybrid's error on the forecast increments between consecutive horizons is lower than each comparator's. TR3: trajectories lie wholly inside the per-horizon 90% intervals of Ec. 10 less often than 90% of the time. TR4: a 90% simultaneous conformal band over the four horizons, calibrated by group, covers whole trajectories between 85% and 95% of the time in each group.

**Variables.** Independent: the forecaster, and for TR3 and TR4 the interval construction. Dependent: the trajectory error, the increment error, the joint coverage and the band width. Controlled: origins, folds, seeds, groups, alpha and the calibration rule.

**Protocol.**

- TR1, path accuracy. For each trajectory, the mean over h = 1 to 4 of the absolute error, and the mean over h of the absolute error divided by the economy's seasonal naive scale of E10 (MASE). The paired difference per trajectory against each comparator is the average superior predictive ability quantity of [Quaedvlieg (2021)](https://ideas.repec.org/a/taf/jnlbes/v39y2021i1p40-53.html) [verified: 2026-12-19] with equal weights. Its interval comes from the quarter bootstrap and the economy bootstrap of the validation scheme, resampling origin quarters and the 28 economies; Quaedvlieg's own bootstrap test is reported beside it as a complement, because its critical values rest on time asymptotics that about twelve target quarters do not reach. His uniform variant is not used: [Monschang, Trede and Wilfling (2026)](https://www.wiwi.uni-muenster.de/cqe/en/publication/171979119) [verified: 2026-12-19] report severe size distortions for it.
- TR2, path shape. For h = 2 to 4, the absolute error of the forecast increment, the forecast change from h−1 to h against the observed one, averaged per trajectory; h1 is left out because its increment is its own error. Contrasts and intervals as in TR1. The contrast with the pooled LSTNet compares two networks that both issue all horizons from one output layer; the contrasts with the local linear models and the pooled ridges, which fit each horizon separately, mix the forecasting strategy with the model class, and are read that way. [Ben Taieb et al. (2012)](https://www.arxiv.org/abs/1108.3259) [verified: 2026-12-19] compare multi-step strategies on accuracy only, and the searches of this run found no published increment or coherence measure for them.
- TR3, joint coverage of the per-horizon intervals. The share of trajectories whose four outcomes all lie inside the 90% intervals of Ec. 10, each with the half-width E11 calibrated for its horizon and group and centred on the trajectory's own forecast, so that TR3 and TR4 share one centre; by group, with an economy-bootstrap interval, following the comparison of [Jordà, Knüppel and Marcellino (2013)](https://econpapers.repec.org/RePEc:eee:intfor:v:29:y:2013:i:3:p:456-468) [verified: 2026-12-19] and the argument of [Wolf and Wunderli (2015)](https://uzh.ch/cmsssl/econ/dam/jcr:ffffffff-935a-b0d6-0000-00004279c92d/jtsa_2015.pdf) [verified: 2026-12-19] that marginal intervals strung together do not reach the joint level. The intervals as E11 built them, centred on the stored E10 cell of each target's fold, which for two thirds of the trajectories is another fitted model's forecast, are reported beside it and decide nothing.
- TR4, simultaneous band. The nonconformity score of a trajectory is the largest over h of its absolute error divided by a scale for that horizon and group, the rectangular scaled region of Jordà, Knüppel and Marcellino (2013). The scale is the mean absolute error at that horizon in that group on the development folds 2012 to 2016, so the scale and the quantile never use the same trajectories. For an origin forecast by the fold-Y model, the quantile is the split-conformal 90% quantile of the scores of every trajectory whose four targets are dated from 2017 to the end of year Y−1, pandemic quarters included as in E11; a group with fewer than 20 such trajectories falls back to the pooled quantile. The band at horizon h is the forecast plus or minus the quantile times the scale. Two references are reported beside it: the per-horizon intervals of Ec. 10, and a Bonferroni band at alpha/4 per horizon as in [CF-RNN (Stankevičiūtė, Alaa and van der Schaar, 2021)](https://proceedings.neurips.cc/paper/2021/hash/312f1ba2a72318edaaa995a67835fad5-Abstract.html) [verified: 2026-12-19], which is unbounded in a group with fewer than 39 calibration trajectories and is reported as such. Overlapping trajectories break exchangeability, which [Barber et al. (2023)](https://doi.org/10.1214/23-AOS2276) [verified: 2026-12-18] show can weaken coverage; the searches of this run found no work that calibrates a simultaneous multi-step band by group.
- All p-values of TR1 and TR2 come from the bootstrap draws and are adjusted by Benjamini–Hochberg across the E16 family. TR3 and TR4 are deterministic readings of coverage with an economy-bootstrap interval and no p-value.

**Success criterion:** TR1 and TR2: for a contrast, the Benjamini–Hochberg adjusted one-sided p-value below 0.05 under both the quarter and the economy bootstrap. TR3: the economy-bootstrap upper bound of a group's joint coverage below 0.90. TR4: joint coverage between 0.85 and 0.95 in each of the three groups.

**Performance measures.** Primary: the horizon-averaged MAE per trajectory in percentage points (TR1), and the joint coverage of whole trajectories (TR3, TR4). Secondary, read beside them and deciding nothing: the horizon-averaged MASE, because it puts economies with different unemployment levels on one scale; the increment MAE (TR2), because two paths with the same average error can differ in shape; the mean band width by horizon, because a wide band covers trivially.

**Hypothesis matrix.** Exploratory verdicts, assigned per contrast or per group, never support a claim of the paper.

- Supported: the criterion met.
- Partially supported: for TR1 and TR2, the criterion met under one of the two bootstraps; for TR4, two of the three groups inside the range.
- Not supported: for TR1 and TR2, a mean difference at or above zero; for TR3, a lower bound at or above 0.90; for TR4, one or no group inside the range.
- Inconclusive: an interval that spans the criterion, or a refit excluded by the reproduction rule.

**Novelty claim.** None confirmatory. Two readings bear on the proposal's novelty and are reported as exploratory: TR2 against the pooled LSTNet, the only contrast inside one forecasting strategy, says whether the hybrid's additions change the shape of the forecast path and not only its level; TR4 against the per-horizon intervals of Ec. 10 says whether a band calibrated by group over the whole trajectory covers paths that the per-horizon intervals miss.

**Qualitative analysis.** Trajectory examples (item c below). No attribution: E14 carries it.

**Discussion type.** comparative, generalization, failure-analysis.

**Expected report.** Illustrative artefacts first.

- (a) Representation: not applicable, E16 adds no model and reads stored forecasts.
- (b) Loss: not applicable, the refits reuse the frozen loss and E10 draws its terms.
- (c) Prediction examples: the four economies of E10's item (c), from the origin 2023 Q4, fixed before the run and never chosen by error: the observed path, the hybrid, the pooled LSTNet and the per-country local linear model over h = 1 to 4, with the simultaneous band of TR4 and the per-horizon intervals of Ec. 10.
- (d) Separability: not applicable, the task is regression.

![E16 trajectory examples with simultaneous and per-horizon intervals](Results/illustrative/e16-trajectories.png)

![E16 joint coverage and band width by group and construction](Results/illustrative/e16-coverage.png)

| Contrast | Trajectories | Mean path MAE difference | Quarter bootstrap upper bound | Economy bootstrap upper bound | Mean path MASE difference | Adjusted p | Verdict |
|---|---|---|---|---|---|---|---|
| TR1 pooled LSTNet | | | | | | | |
| TR1 local linear | | | | | | | |
| TR1 ridge with country effects | | | | | | | |
| TR1 ridge with country seasonal effects | | | | | | | |
| TR1 seasonal naive | | | | | | | |
| TR1 persistence | | | | | | | |
| TR2 pooled LSTNet | | | | | | | |
| TR2 local linear | | | | | | | |
| TR2 ridge with country effects | | | | | | | |
| TR2 ridge with country seasonal effects | | | | | | | |

| Group | Economies | Trajectories | Calibration trajectories | Joint coverage, per-horizon intervals | Joint coverage, per-horizon intervals as built | Joint coverage, simultaneous band | Joint coverage, Bonferroni band | Width h1 | Width h4 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| Europe | | | | | | | | | | |
| Balkans | | | | | | | | | | |
| Latin America | | | | | | | | | | |

| Refit | Folds | Shared cells | Largest deviation | Admitted |
|---|---|---|---|---|
| Hybrid, development folds | | | | |
| Pooled LSTNet, held-out folds | | | | |
| Closed-form comparators | | | | |

| Comparison | Test | Statistic | Raw p | Adjusted p | Correction | Effect size | Interval | n | alpha |
|---|---|---|---|---|---|---|---|---|---|
| E16-TR1-lstnet | | | | | | | | | |
| E16-TR1-local-linear | | | | | | | | | |
| E16-TR1-ridge-country | | | | | | | | | |
| E16-TR1-ridge-seasonal | | | | | | | | | |
| E16-TR1-seasonal-naive | | | | | | | | | |
| E16-TR1-persistence | | | | | | | | | |
| E16-TR2-lstnet | | | | | | | | | |
| E16-TR2-local-linear | | | | | | | | | |
| E16-TR2-ridge-country | | | | | | | | | |
| E16-TR2-ridge-seasonal | | | | | | | | | |

The test column reads "paired bootstrap, quarter and economy"; the correction column reads "Benjamini–Hochberg (exploratory family)"; the effect size is the mean path difference in percentage points with the ratio of path MAEs beside it.

**Comparison.** The comparators of E10 under the method references, with the pooled LSTNet refitted under the reproduction rule.

**Left out of E16.** The uniform multi-horizon test (size distortions); the multivariate Diebold–Mariano test of [Mariano and Preve (2012)](https://econpapers.repec.org/RePEc:eee:econom:v:169:y:2012:i:1:p:123-130) [verified: 2026-12-19], oversized in moderate samples; the energy and variogram scores, because the linear comparators issue no predictive samples and the Monte Carlo dropout spread is not a calibrated predictive distribution; copula and online multi-step conformal methods such as [CopulaCPTS](https://arxiv.org/abs/2212.03281) [verified: 2026-12-19], which need a second calibration split the groups cannot supply; shape distances such as DTW, built for long horizons; and a per-horizon version of the network, which would isolate the forecasting strategy but needs new training beyond reproduction.

## Experiment [exp:E17] — Exploratory attribution of the forecast trajectories and its local biplot

**Claim and priority.** Optional, exploratory and post-hoc. It reads the trajectories of E16 through the exact group attribution of E14 (pillar P9, Ec. 7), which r25 and E14 state horizon by horizon. The per-horizon attributions and the E16 readings were already seen when this experiment was declared, so no reading here is confirmatory, none changes a reading of E14 or E16, and none supports a claim of the paper. Estimated cost: a timing probe on fold 2023 before the run; by E10's run, where one hybrid fold with its attributions took about 140 seconds, about 5 to 10 minutes of local CPU for the attributions of the three held-out folds, and seconds for the embeddings; above 20 minutes the attributions move to a cloud host.

**Trajectories.** The 252 held-out trajectories of E16, each issued by the fold model whose year holds the origin's first target, with the three seeds averaged as in E10. The groups are E16's: Europe, the Balkans and Latin America.

**Attributed quantities.** Part A attributes the forecast path, not its error. For each trajectory, the exact group Shapley values of E14 over the nine input groups, absent groups set to missing through the network's own masks, are computed at h = 1 to 4 with the trajectory's own fold model and every horizon under the same masking. Shapley values are linear in the attributed output ([Chen, Lundberg and Lee, Nature Communications 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9349278) [verified: 2026-12-19]), so two path quantities are attributed exactly from them: the level, the mean of the four forecasts, with group value the mean over h of the per-horizon group values; and the shape, the forecast at h = 4 minus the forecast at h = 1, with group value the h = 4 group value minus the h = 1 group value. The seed average is attributed the same way, as the mean of the per-seed values. [Biccari et al. (2026)](https://arxiv.org/abs/2602.22882) [verified: 2026-12-19], a preprint, argue that an attribution rule with efficiency, symmetry, dummy and additivity decomposes component-wise across outputs; the searches of this run found no peer-reviewed exact group attribution of multi-horizon forecasts.

**Reproduction and efficiency rule.** For every trajectory, the level and shape values of the nine groups sum to the level and shape of the forecast minus those of the all-missing input within 1e-6 percentage points. The h = 1 values of a trajectory come from the same fold model that E14 attributed, so they reproduce the stored E14 values within 1e-6 percentage points. A trajectory that breaks either check is excluded and reported with its largest residual; more than one excluded trajectory stops the reading as an implementation fault.

**Part A, readings.**

- A1, shares. The share of the absolute level attribution and of the absolute shape attribution by input group, per group of economies, beside E14's per-horizon shares.
- A2, missed and covered paths in Europe. In Europe, the only group with trajectories outside the per-horizon intervals of E16's TR3, centred as v11 states, each economy holding both kinds gives two vectors: the mean share of the absolute level attribution of each input group over its missed trajectories and over its covered ones. The paired difference across those economies is tested per input group, aggregating per economy first because the trajectories of one economy are repeated measures ([Winkler et al., NeuroImage 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4644991/) [verified: 2026-12-19]).

**Part B, local biplot of the attributions.** The UMAP-based local biplot of [Pérez-Rosero, Manrique-Cabezas et al. (Computation 2025)](https://www.mdpi.com/2079-3197/13/5/116) [verified: 2026-12-19], applied to the attribution vectors instead of the raw inputs, so that each biplot arrow is an input group. The point of a trajectory is its 16 attribution values, level and shape of the eight input groups other than country identity, in percentage points and unscaled; country identity is left out of the embedding because at one quarter it holds the largest share in E14, which would sort the points by economy and say nothing about the groups. UMAP ([McInnes, Healy and Melville, 2018](https://arxiv.org/abs/1802.03426) [verified: 2026-12-19]) embeds them in two dimensions with the paper's settings: a minimum distance of 0.75 and a number of neighbours of the rounded half square root of N, which gives 8 for 252 trajectories, Euclidean metric. K-means runs on the embedding with 3 to 6 clusters and 10 initialisations, and the number of clusters is the one with the largest mean silhouette, as in the paper. Each cluster gets its SVD biplot of the cluster's centred attribution matrix, aligned to the cluster's UMAP coordinates by the affine map of the paper's Eq. 6, and the paper's Eq. 7 ranks the input groups within the cluster. The local biplot is implemented from the paper's equations; the authors' [repository](https://github.com/UN-GCPDS/Unemployment-Rate-Prediction) [verified: 2026-12-19] is the reference, and the unhyphenated address printed in the paper does not resolve.

- B1, agreement with the constructed groups. The adjusted mutual information between the K-means clusters and the three groups of economies, primary because it suits unbalanced references with small clusters ([Romano et al., JMLR 2016](https://www.jmlr.org/papers/v17/15-627.html) [verified: 2026-12-19]; [Vinh, Epps and Bailey, JMLR 2010](https://www.jmlr.org/papers/v11/vinh10a.html) [verified: 2026-12-19]); the adjusted Rand index of [Hubert and Arabie (1985)](https://doi.org/10.1007/BF01908075) [verified: 2026-12-19] is reported beside it and decides nothing, because with groups of 19, 6 and 3 economies it mostly reads agreement on Europe. The null relabels the 28 economies into groups of the same sizes, every trajectory of an economy moving with it as one exchangeability block (Winkler et al., 2015), 9,999 relabellings with generator seed 0; the p-value is one-sided, the share of relabellings whose adjusted mutual information is at least the observed one, counting the observed labelling. Relabelling economies rather than trajectories keeps the economy identity that the own-history groups still carry inside the null, so it cannot pass for group structure.
- B2, stability. The embedding, the clustering and B1 are repeated for UMAP seeds 0 to 4, seed 0 being the one drawn; the adjusted mutual information, its p-value and the trustworthiness of the layout at 8 neighbours ([trustworthiness, Venna and Kaski 2001](https://scikit-learn.org/stable/modules/generated/sklearn.manifold.trustworthiness.html) [verified: 2026-12-19]) are reported per seed. UMAP layouts change between runs ([umap-learn reproducibility notes](https://umap-learn.readthedocs.io/en/latest/reproducibility.html) [verified: 2026-12-19]) and distort global distances ([Chari and Pachter, PLOS Computational Biology 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10434946) [verified: 2026-12-19]), so only clusters and local arrows are read, never the distance between clusters.
- B3, robustness. K-means on the 16 attribution values themselves, with the number of clusters of seed 0, and its adjusted mutual information with the groups, reported beside B1 and deciding nothing, because clustering a UMAP layout can create or merge clusters.
- B4, overlays, qualitative. The seed-0 layout coloured three ways: by group of economies; for Europe, by TR3 status, missed or covered; and by the economy's cycle phase at the origin, the angle of its point on the long-term share plane of E13, with E13's moving averages and within-economy standardization and the pooled centre fitted through 2022. The phase uses observed data up to the origin only and no forecast; it describes where each economy stood in its cycle and carries no test, because E13's per-economy rotation classes are too unbalanced for an agreement measure.

**Hypotheses.** TA1: in Europe, the per-economy share of at least one input group in the level attribution differs between missed and covered trajectories. TA2: the K-means clusters of the attribution embedding agree with the three groups of economies more than relabellings of the same economies into groups of the same sizes.

**Variables.** Independent: the path quantity (level or shape), the TR3 status (A2), the UMAP seed (B2). Dependent: the attribution shares, the paired share differences, the adjusted mutual information and the trustworthiness. Controlled: trajectories, fold models, seeds 801 to 803, masks, groups, the UMAP and K-means settings and the relabelling scheme.

**Protocol.**

- A2 test. The exact two-sided Wilcoxon signed-rank test of the per-economy difference, missed minus covered, per input group, with the rank-biserial correlation as effect size and its economy-bootstrap 95% interval (2,000 draws, generator seed 0); p-values adjusted by Benjamini–Hochberg across the nine input groups, the exploratory family. The test runs only when at least 10 European economies hold both kinds of trajectory: below 10, the smallest exact p-value times nine does not fall below 0.05, so the shares are reported without a test.
- B1 test as stated above, at alpha 0.05, run per UMAP seed.

**Success criterion:** TA1: a Benjamini–Hochberg adjusted p-value below 0.05 for at least one input group, with at least 10 paired economies. TA2: the one-sided relabelling p-value of the adjusted mutual information below 0.05 in at least four of the five UMAP seeds.

**Performance measures.** Primary: the share of the absolute level attribution by input group and group of economies (A1, A2) and the adjusted mutual information between clusters and groups (B1). Secondary, read beside them and deciding nothing: the shape shares, because two paths of the same level can bend differently; the adjusted Rand index, for comparison with the clustering literature; the trustworthiness, because a layout that loses its neighbourhoods makes its clusters unreadable; the silhouette of the chosen partition; the robustness agreement of B3.

**Hypothesis matrix.** Exploratory verdicts, never supporting a claim of the paper.

- Supported: TA1, the criterion met; TA2, the criterion met.
- Partially supported: TA1, an adjusted p-value below 0.05 for a group whose rank-biserial interval spans zero; TA2, the relabelling p-value below 0.05 in two or three seeds.
- Not supported: TA1, no adjusted p-value below 0.05 with at least 10 paired economies; TA2, the relabelling p-value below 0.05 in at most one seed with the seed-0 adjusted mutual information at or below the median of its relabellings.
- Inconclusive: TA1, fewer than 10 paired economies or a run stopped by the efficiency rule; TA2, the p-value below 0.05 in at most one seed while the seed-0 adjusted mutual information lies above the median of its relabellings.

**Novelty claim.** None confirmatory. One reading bears on the proposal's interpretability and is reported as exploratory: whether the exact group attribution of whole forecast paths, read through a local biplot, separates the groups of economies that the pooled design builds in, which E14's per-horizon shares show only group by group. The closest precedent for clustering attribution vectors is [Zheng et al. (PLOS Digital Health 2026)](https://ideas.repec.org/a/plo/pdig00/0001267.html) [verified: 2026-12-19], who cluster patients in the SHAP space.

**Qualitative analysis.** The local biplot panels of B4, read cluster by cluster: which input groups lead each cluster's arrows, which groups of economies fill it, where the European missed paths fall, and how the cycle phase at the origin spreads across clusters. They illustrate TA2 and never replace its test.

**Discussion type.** interpretability, generalization, failure-analysis.

**Expected report.** Illustrative artefacts first.

- (a) Representation: not applicable, E17 reads no internal quantity of the network; the attributions are taken at its inputs through the masks of E14.
- (b) Loss: not applicable, no model is trained.
- (c) Prediction examples: the level and shape attributions of the four economies of E16's item (c), from the origin 2023 Q4, fixed before the run and never chosen by attribution.
- (d) Separability: the seed-0 UMAP layout of the 252 held-out attribution vectors with its K-means clusters and their local biplots, coloured as in B4, UMAP seed 0 and K-means seed 0.

![E17 level and shape attribution shares by input group and group of economies](Results/illustrative/e17-shares.png)

![E17 local biplot of the trajectory attributions, coloured by group, TR3 status and cycle phase](Results/illustrative/e17-ulbiplot.png)

| Input group | Level share Europe | Level share Balkans | Level share Latin America | Shape share Europe | Shape share Balkans | Shape share Latin America |
|---|---|---|---|---|---|---|
| Own unemployment history | | | | | | |
| Youth and prime-age unemployment | | | | | | |
| Participation and employment | | | | | | |
| Long-term share | | | | | | |
| Education composition | | | | | | |
| Unemployment by education | | | | | | |
| Flows | | | | | | |
| Country identity | | | | | | |
| Break and pandemic flags | | | | | | |

| Check | Trajectories | Largest residual | Excluded |
|---|---|---|---|
| Efficiency, level | | | |
| Efficiency, shape | | | |
| Reproduction of the E14 values at one quarter | | | |

| Input group | Paired economies | Median share, missed | Median share, covered | Rank-biserial | Interval | Raw p | Adjusted p |
|---|---|---|---|---|---|---|---|
| Own unemployment history | | | | | | | |
| Youth and prime-age unemployment | | | | | | | |
| Participation and employment | | | | | | | |
| Long-term share | | | | | | | |
| Education composition | | | | | | | |
| Unemployment by education | | | | | | | |
| Flows | | | | | | | |
| Country identity | | | | | | | |
| Break and pandemic flags | | | | | | | |

| UMAP seed | Clusters | Silhouette | Adjusted mutual information | Relabelling p | Adjusted Rand index | Trustworthiness |
|---|---|---|---|---|---|---|
| Seed 0 | | | | | | |
| Seed 1 | | | | | | |
| Seed 2 | | | | | | |
| Seed 3 | | | | | | |
| Seed 4 | | | | | | |
| Attribution space, no embedding | | | | | | |

| Cluster | Trajectories | Europe | Balkans | Latin America | Leading input groups |
|---|---|---|---|---|---|
| Cluster A | | | | | |
| Cluster B | | | | | |
| Cluster C | | | | | |

The cluster table carries as many rows as the silhouette chooses, three to six.

| Comparison | Test | Statistic | Raw p | Adjusted p | Correction | Effect size | Interval | n | alpha |
|---|---|---|---|---|---|---|---|---|---|
| E17-TA1-own-history | | | | | | | | | |
| E17-TA1-youth-prime | | | | | | | | | |
| E17-TA1-participation-employment | | | | | | | | | |
| E17-TA1-long-term | | | | | | | | | |
| E17-TA1-education-composition | | | | | | | | | |
| E17-TA1-unemployment-education | | | | | | | | | |
| E17-TA1-flows | | | | | | | | | |
| E17-TA1-country-identity | | | | | | | | | |
| E17-TA1-flags | | | | | | | | | |
| E17-TA2-ami | | | | | | | | | |

The TA1 rows read "Wilcoxon signed-rank, exact, per economy" with the Benjamini–Hochberg correction (exploratory family) and the rank-biserial effect size; the TA2 row reads "economy relabelling, one-sided" with no correction, the adjusted mutual information as effect size and n the number of trajectories of seed 0.

| Parameter | Value |
|---|---|
| UMAP dimensions | 2 |
| UMAP minimum distance | 0.75 |
| UMAP neighbours | 8 |
| UMAP seeds | 0, 1, 2, 3, 4 |
| K-means clusters | 3 to 6 by mean silhouette |
| K-means initialisations | 10 |
| Relabellings | 9,999 |
| Bootstrap draws | 2,000 |
| Minimum paired economies for A2 | 10 |

**Comparison.** E14's per-horizon shares are the reference for A1, and relabellings of the same economies are the reference for B1; no external baseline applies.

**Left out of E17.** The attribution of the trajectory error, which the operator set aside for the forecast path (2026-12-19): the absolute error is not linear in the outputs, so its group values would lose exact efficiency. Embeddings per group of economies, because the Balkans hold 27 trajectories and Latin America 54, too few for a layout with 8 neighbours. t-SNE, which shares UMAP's limits on global distances, while the local biplot this experiment applies is built on UMAP. An agreement test against E13's per-economy rotation classes, which are too unbalanced for it. The development trajectories, because no attribution is stored for the development refits and E17 adds no refit.

## Experiment [exp:E18] — Exploratory reading of the held-out errors by economy and in persons

**Claim and priority.** Optional, exploratory and post-hoc, requested by a coauthor's review on 2026-12-23. It re-reads the stored E10 predictions by economy; nothing is refitted. A feasibility probe of these errors was seen before this experiment was written, so no reading is confirmatory, none changes a verdict of E10 to E17, and none supports a claim of the paper. Estimated cost: seconds.

**Protocol.**

- EC1, errors by economy. For each of the 28 economies and each horizon, the mean absolute error over the 12 held-out quarters of the hybrid, the pooled LSTNet, the per-country local linear model, the pooled ridge with country seasonal effects, the seasonal naive forecast, persistence and, at one quarter, the SARIMA regression on the cells it scores, with its cell count. Every economy is reported, including those where the hybrid loses. The same means are given for the four groups.
- EC2, count of economies. Per comparator and horizon, the number of economies where the hybrid's mean absolute error is lower on common cells. No test is run per economy: twelve serially dependent quarters do not support one.
- EC3, errors in persons. The hybrid's mean absolute error of each economy times the mean labour force aged 15 and above of that economy over the held-out quarters, from the ILOSTAT series of the frozen download, in thousands of persons. It is an accounting translation that holds the labour force at its observed mean, not a forecast of the number of unemployed.

## Experiment [exp:E19] — Exploratory reading of the errors in turbulent episodes

**Claim and priority.** Optional, exploratory and post-hoc, requested by the same review because the held-out window 2023 to 2025 holds no broad recession. No reading is confirmatory and none supports a claim of the paper. Estimated cost: about 4 minutes of local CPU for the refits of four new folds, one process per fold.

**Episodes.** By target quarter, fixed before the new folds are run: the Great Recession, 2008 Q1 to 2009 Q4; the euro-area debt crisis, 2011 Q1 to 2013 Q4; the pandemic, 2020 Q1 to 2021 Q4; and, as calm references, 2014 Q1 to 2019 Q4 and the held-out window 2023 Q1 to 2025 Q4.

**Folds.** Folds 2012 to 2022 use the stored development predictions. Folds 2008 to 2011 are new: the frozen hybrid, the pooled LSTNet and the comparators of E10 are fitted with the frozen settings, seeds 801, 802 and 803, and the fold rules of E10, each on targets dated before its year. No setting changes. An economy enters a fold when the development window rules admit it, and the number of economies and cells is reported per episode. An economy without a target in the inner validation year or with too few training windows for a per-country model is reported as missing for that model, never imputed.

**Information limits stated with every result.** The hybrid was selected on folds 2012 to 2022, so its errors there are optimistic. Folds 2008 to 2011 took no part in that selection, but the design was chosen with knowledge of later data, and their training series are short. Pandemic targets carry no reduced weight before they are observed, and a fold trained before 2020 cannot know the pandemic.

**Protocol.** TB1: per episode and horizon, the mean absolute error of each forecaster on common cells. TB2: the paired absolute-error difference of the hybrid against each comparator per episode at one and four quarters, with two-sided 95% intervals from the quarter bootstrap and the economy bootstrap, 2,000 draws each and generator seed 0. The intervals decide nothing.

## Experiment [exp:E20] — Exploratory comparison with the unemployment projections of the International Monetary Fund

**Claim and priority.** Optional, exploratory and post-hoc, requested by the same review. No reading is confirmatory and none supports a claim of the paper. Estimated cost: seconds beyond one download.

**Source.** The unemployment rate (series LUR) of the World Economic Outlook, April and October vintages from October 2022 to April 2025, read through the DBnomics mirror, for example [the April 2023 vintage](https://api.db.nomics.world/v22/series/IMF/WEO:2023-04?limit=1000) [verified: 2026-12-23]. Each file is stored with its retrieval date and SHA-256 hash. The Fund is the official forecaster used because one source covers 27 of the 28 economies; Montenegro has no projection. The projections of the Organisation for Economic Co-operation and Development and of the European Central Bank leave out part of the panel and are not used.

**Target.** The change of the annual mean unemployment rate from year Y−1 to year Y, for Y = 2023, 2024 and 2025. Changes are compared because the Fund follows national definitions whose level can differ from the ILOSTAT rate. The outcome is the difference of the annual means of the ILOSTAT quarterly rate; an economy enters a year when all eight quarters are observed.

**Forecasts.** The Fund's forecast is the projection for Y minus the value for Y−1 in the same vintage. The hybrid's, and each comparator's, is the mean of its four forecasts issued from origin Y−1 Q4 by the fold-Y model minus the observed annual mean of Y−1. SARIMA forecasts one quarter only and is left out.

**Information sets.** The April vintage of Y is the main comparison: it is published after the fourth quarter of Y−1 and may also use early news of Y, an advantage of the Fund. The October vintage of Y−1 is a reference: it precedes the fourth quarter of Y−1, an advantage of the hybrid. The hybrid reads the frozen 2026 download and not the data as first released, an advantage of the hybrid in both.

**Protocol.** OF1: the mean absolute error of the annual change by forecaster, overall, by year and by group, on common economy-years. OF2: the paired absolute-error difference of the hybrid against each vintage, with a two-sided 95% interval from the economy bootstrap, 2,000 draws and generator seed 0; three years are too few for a bootstrap over time, and none is run. The interval decides nothing.

## Experiment [exp:E21] — Fresh test of the hybrid with GDP growth, 2026 (H15)

**Claim and priority.** Confirmatory, one contrast, scored once. H15: on the one-quarter targets of 2026 Q1 to Q3, the paired absolute-error difference of the hybrid with GDP growth minus the pooled LSTNet with GDP growth has a one-sided upper 95% bound below zero. If it does not, H15 is reported as not supported, and no version is chosen by its error. v16 held here that the model with GDP stays the reported model; v17 withdraws that clause after the outcome of E21 was seen, and H15 was tested once and is not supported.

**Fresh window.** The download frozen on 2026-12-18 holds the unemployment rate of 27 economies for 2026 Q1, 26 for Q2 and 21 for Q3. The pooled hybrid and its comparators have never been given a target dated 2026 or later: their evaluation code stops at 2025 Q4. The quarters are not new to the project, though: earlier studies of other forecasters, on the unemployment share of the Eurostat linked tables, scored the same 59 economy-quarters of 2026 Q1 to Q3, and the panel file built from the frozen download already holds the 2026 rates. Those results took no part in the design of the hybrid with GDP growth. Before this revision only the availability of the 2026 rates was counted. Every economy with an observed target enters; none is imputed. Fold 2026 follows the rules of E10: training on targets dated before 2026, the ridge penalty and the epoch count chosen on 2025 with separate labels, one refit per seed, seeds 801, 802 and 803, the seed-mean forecast scored.

**GDP input.** One series: the four-quarter log growth rate of quarterly real GDP, times 100, up to the origin quarter, with an availability mask, standardised on the training windows. Source: Eurostat namq_10_gdp, chain-linked volumes, not seasonally adjusted, for the 22 European and Balkan economies, and the World Bank Global Economic Monitor, seasonally adjusted, for Colombia, Chile, Mexico, Peru and Uruguay. The Dominican Republic has no series and stays masked. One new download after this revision is published, with its hashes in the run manifest. GDP is read as revised at that download, not as first released, so its measured value may overstate its real-time value. The series, the transformation and the timing are those of arm B of the development pilot in datasets/gdp-pilot.

**Bound.** 2,000 bootstrap draws over economies, generator seed 0, at alpha 0.05. Three target quarters are too few for a bootstrap over quarters, so the difference is reported for each quarter instead, and serial dependence stays a stated limit.

## Experiment [exp:E22] — Secondary readings of the 2026 window

**Claim and priority.** Secondary, no claim. On 2026 Q1 to Q3: the mean absolute error by horizon of the hybrid with and without GDP growth and of every comparator, on common cells; the paired difference of the hybrid with against without GDP growth at one and four quarters, with a two-sided 95% interval from the economy bootstrap; and the coverage and mean width of the 90% intervals, calibrated on every earlier fold of the same model. Both versions of the hybrid are reported in full.

## Experiment [exp:E23] — Exploratory repetition of the evaluation with GDP growth, targets to 2025

**Claim and priority.** Exploratory. The targets of 2023 to 2025 were scored under E10 to E12 with the hybrid without GDP growth, and this revision was written knowing those results, so no reading here confirms anything. The verdicts of E10 to E12 belong to the hybrid without GDP growth, stay on record and are reported beside these.

**Protocol.** E10 to E12, E14 to E20 are repeated with GDP growth as an input, under their own definitions, folds, seeds, thresholds and bootstraps. Development folds 2012 to 2022 are refitted to supply the conformal residuals, and must reproduce arm B of the pilot within 0.001 percentage points when they read the same GDP values. E13 is not repeated: its planes do not use the forecaster. The pooled LSTNet, both pooled ridges with all inputs and the factorial arms receive GDP growth; the per-country local linear model, SARIMA, persistence and the seasonal naive forecast keep their design, and the local linear model with GDP growth is reported apart. The Shapley attribution has ten groups, GDP growth being the tenth, and is exact over their 1,024 coalitions. Every table gives the hybrid with and without GDP growth.

## Experiment [exp:E24] — Exploratory sensitivity to the timing and the identity of GDP growth

**Claim and priority.** Exploratory. On targets of 2023 to 2026, two further arms of the hybrid: GDP growth lagged one quarter, a conservative publication lag, and a placebo that gives each economy the GDP growth of another, by the fixed permutation of the pilot. Reported: mean absolute errors by horizon, and paired differences of the current, lagged and placebo arms against the hybrid without GDP growth and of the current arm against the placebo, with two-sided 95% intervals from the economy bootstrap and, for 2023 to 2025, the quarter bootstrap. The development pilot is reported with them: its inclusion rule, written before it ran, was not met, because the gain was not established with the lagged series and the placebo did as well. GDP growth enters the model by the authors' decision on economic grounds.

## Experiment [exp:E25] — Exploratory comparison with a flow model

**Claim and priority.** Exploratory. The per-country flow model of datasets/flow-model-pilot, after [Barnichon and Garda (2016)](https://crei.cat/wp-content/uploads/users/working-papers/1-s2.0-S0014292115001555-main.pdf) [verified: 2026-12-23], unchanged, on the economies its coverage rule admits, for targets of 2023 to 2026. It is an adaptation: it has no vacancies, no GDP and no benefit claims, reads quarterly linked transition rates, and departs from the authors' estimates for the United Kingdom at four quarters. It covers no Latin American economy. Reported: mean absolute errors by horizon on common cells beside the hybrid with and without GDP growth, SARIMA, the local linear model and persistence, with two-sided 95% intervals of the paired differences.

## Experiment [exp:E26] — Exploratory comparison of forecaster families at one quarter and over the whole path

**Claim and priority.** Exploratory and post hoc. The two views, one quarter and the whole path of one to four quarters, were chosen on 2026-12-24 after E10, E16 and the 2026 readings had been seen, because they answer two questions a user asks: the next quarter and the course of the year. It supports no confirmatory claim; the seven contrasts of E10 keep their results and are reported in full, and so is the three-quarter reading of 2026, which has no whole path.

**What was known.** The errors of PSANH, the pooled LSTNet, both ridges, the local linear model, persistence and the seasonal naive on 2023 to 2025 in both views, and those of the SARIMA regression at one quarter. Not scored on any target after 2022 when this was written: SARIMA beyond one quarter, gradient boosting and the LSTNet with country. On 2012 to 2022 they had been probed: at one quarter PSANH 0.463 pp, the pooled LSTNet 0.495 and the LSTNet with country 0.507 on the same cells (datasets/psanh-variants-pilot); gradient boosting was closer to PSANH than SARIMA.

**Forecasters.** Eight, by family. References: persistence and the seasonal naive. Economics: the per-country SARIMA regression of E10, iterated to four quarters; the regressors of a target are dated four quarters before it, so they are observed at the origin, and later steps use the model's own earlier ones. Linear: the per-country local linear model and one pooled ridge, the one with country seasonal effects, which reads the same inputs as PSANH. Classical machine learning: gradient boosting ([scikit-learn](https://github.com/scikit-learn/scikit-learn) [verified: 2026-12-18], histogram trees, one model per horizon) on the ridge's inputs plus the season of the target, learning rate 0.05, 200 iterations, at least 20 samples per leaf, the networks' weight by economy, nothing tuned. Networks: the pooled LSTNet and PSANH. A ninth forecaster reads what the seasonal term adds: the pooled LSTNet with a group embedding and a country embedding, both started from normal draws so that they train, and neither seasonal term nor pandemic weight. PSANH itself has no working country embedding (r28).

**Protocol.** The folds, samples, labels, seeds and one download of E10. One quarter: the E10 cells. Whole path: the trajectories of E16, one fitted model per origin, mean absolute error over the four quarters. Each comparison uses the cells or paths both forecasters issue. The unit is the economy: its mean paired difference enters a two-sided Wilcoxon signed-rank test, with Holm's correction over the eight comparators of a view, and the matched-pairs rank-biserial correlation as effect size; the paired t-test is reported as a complement, because the differences depart from normality at one quarter. Economy-bootstrap and quarter-bootstrap 95% intervals accompany each mean difference. Average ranks of the eight forecasters, on the origins they all forecast, are reported with the Friedman test and carry no pairwise verdict. The tests treat economies as independent, although they share common shocks, and this is stated.

**2026.** The three new comparators are also scored on 2026 Q1 to Q3, and the errors of every forecaster at one to three quarters are reported without a test; no whole path exists there.

**Verdicts.** Ahead or behind: Holm-adjusted Wilcoxon p below 0.05. Not separated: otherwise; never read as equivalence. All results are reported whatever they are.

**Data.** The held-out targets of E10 and, as in E21, E22, E24 and E25, the 2026 window of the frozen download.

**Expected report.** Four tables. The average ranks cover the eight forecasters, not the LSTNet with country.

| Forecaster | MAE, one quarter | Average rank, one quarter | MAE, whole path | Average rank, whole path |
|---|---|---|---|---|
| Persistence | | | | |
| Seasonal naive | | | | |
| SARIMA | | | | |
| Local linear | | | | |
| Ridge with country seasonal effects | | | | |
| Gradient boosting | | | | |
| Pooled LSTNet | | | | |
| LSTNet with country | | | | |
| PSANH | | | | |

| PSANH against | Economies | Mean difference | Economy bootstrap interval | Quarter bootstrap interval | Rank-biserial correlation | Wilcoxon p | Holm-adjusted p | Paired t-test p | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| One quarter: Persistence | | | | | | | | | |
| One quarter: Seasonal naive | | | | | | | | | |
| One quarter: SARIMA | | | | | | | | | |
| One quarter: Local linear | | | | | | | | | |
| One quarter: Ridge with country seasonal effects | | | | | | | | | |
| One quarter: Gradient boosting | | | | | | | | | |
| One quarter: Pooled LSTNet | | | | | | | | | |
| One quarter: LSTNet with country | | | | | | | | | |
| Whole path: Persistence | | | | | | | | | |
| Whole path: Seasonal naive | | | | | | | | | |
| Whole path: SARIMA | | | | | | | | | |
| Whole path: Local linear | | | | | | | | | |
| Whole path: Ridge with country seasonal effects | | | | | | | | | |
| Whole path: Gradient boosting | | | | | | | | | |
| Whole path: Pooled LSTNet | | | | | | | | | |
| Whole path: LSTNet with country | | | | | | | | | |

| Friedman test over economies | Economies | Origins | p |
|---|---|---|---|
| One quarter | | | |
| Whole path | | | |

| Forecaster, 2026 Q1 to Q3 | MAE, one quarter | MAE, two quarters | MAE, three quarters |
|---|---|---|---|
| Persistence | | | |
| Seasonal naive | | | |
| SARIMA | | | |
| Local linear | | | |
| Ridge with country seasonal effects | | | |
| Gradient boosting | | | |
| Pooled LSTNet | | | |
| LSTNet with country | | | |
| PSANH | | | |

## Experiment [exp:E27] — Exploratory comparison of the attributions of the pooled forecasters

**Claim and priority.** Exploratory and post hoc. The exact group Shapley values of E14, with the same nine groups and masks, for the four pooled forecasters that read all inputs: ridge, gradient boosting, LSTNet and PSANH. For PSANH, LSTNet and the ridge a probe on 2023 to 2025 had been seen; gradient boosting had not been attributed. The per-country models read one economy's own rates and have no groups to compare.

**Protocol.** One quarter and whole path, the latter with the mean absolute attribution over the four quarters. Measures: the efficiency residual; the deletion ratio, the change of the forecast when the first one, two or three groups by absolute attribution are masked over the mean change for every other choice of as many groups; and, for the networks, the agreement between seeds, as the cosine of the attribution vectors of one forecast and as the Spearman correlation of the panel's shares. Tests: the Wilcoxon signed-rank test over economies on the logarithm of the ratio, PSANH against each other forecaster, with Holm's correction over the nine comparisons of a view (three forecasters by one, two and three groups), and economy-bootstrap intervals. For an additive model the first group moves the forecast most by construction, so a high ratio of the ridge reflects its form.

**Reading limits.** The ratio says whether a forecaster leans on the groups its attribution ranks first, not which explanation is economically right. A low agreement between seeds for single forecasts restricts the reading of the shares to averages over the panel, and the paper says so.

**Expected report.** Three tables. The agreement between seeds is reported for the two networks only.

| Forecaster and view | Efficiency residual | Deletion ratio, first group | Deletion ratio, first two groups | Deletion ratio, first three groups | Cosine between seeds | Spearman between seeds |
|---|---|---|---|---|---|---|
| One quarter: Ridge | | | | | | |
| One quarter: Gradient boosting | | | | | | |
| One quarter: LSTNet | | | | | | |
| One quarter: PSANH | | | | | | |
| Whole path: Ridge | | | | | | |
| Whole path: Gradient boosting | | | | | | |
| Whole path: LSTNet | | | | | | |
| Whole path: PSANH | | | | | | |

| PSANH against | Ratio of deletion ratios | Economy bootstrap interval | Wilcoxon p | Holm-adjusted p |
|---|---|---|---|---|
| One quarter: Ridge, first group | | | | |
| One quarter: Ridge, first two groups | | | | |
| One quarter: Ridge, first three groups | | | | |
| One quarter: Gradient boosting, first group | | | | |
| One quarter: Gradient boosting, first two groups | | | | |
| One quarter: Gradient boosting, first three groups | | | | |
| One quarter: LSTNet, first group | | | | |
| One quarter: LSTNet, first two groups | | | | |
| One quarter: LSTNet, first three groups | | | | |
| Whole path: Ridge, first group | | | | |
| Whole path: Ridge, first two groups | | | | |
| Whole path: Ridge, first three groups | | | | |
| Whole path: Gradient boosting, first group | | | | |
| Whole path: Gradient boosting, first two groups | | | | |
| Whole path: Gradient boosting, first three groups | | | | |
| Whole path: LSTNet, first group | | | | |
| Whole path: LSTNet, first two groups | | | | |
| Whole path: LSTNet, first three groups | | | | |

| Input group and view | Share, ridge | Share, gradient boosting | Share, LSTNet | Share, PSANH |
|---|---|---|---|---|
| One quarter: Own unemployment history | | | | |
| One quarter: Youth and prime-age unemployment | | | | |
| One quarter: Participation and employment | | | | |
| One quarter: Long-term share | | | | |
| One quarter: Education composition | | | | |
| One quarter: Unemployment by education | | | | |
| One quarter: Flows | | | | |
| One quarter: Country identity | | | | |
| One quarter: Break and pandemic flags | | | | |
| Whole path: Own unemployment history | | | | |
| Whole path: Youth and prime-age unemployment | | | | |
| Whole path: Participation and employment | | | | |
| Whole path: Long-term share | | | | |
| Whole path: Education composition | | | | |
| Whole path: Unemployment by education | | | | |
| Whole path: Flows | | | | |
| Whole path: Country identity | | | | |
| Whole path: Break and pandemic flags | | | | |

## Experiment [exp:E28] — Exploratory bridge between the phase planes, the attributions and the forecasts

**Claim and priority.** Exploratory and post hoc. The planes of E13 describe observed series and do not enter PSANH. This reading asks whether the slow turn they describe is reflected in what PSANH attributes and forecasts, by group and by economy. A probe on 2012 to 2022 had been seen; 2023 to 2025 had not.

**Protocol.** The long-term unemployment, Beveridge and Goodwin planes, fitted on data through 2022 only and applied at each origin of the 252 trajectories of E16 whose four-quarter averages exist, give the change of the unemployment rate they imply over four quarters. Three Spearman correlations per plane: with PSANH's attribution to the own unemployment history at four quarters, with PSANH's forecast change, and with the observed change; economy-bootstrap 95% intervals (2,000 draws) and Benjamini–Hochberg over the nine. The informality plane covers too few economies and is left out. The correlations with the forecast change are also given for each group of economies with at least five economies.

**Joint table.** For each economy: the direction it turns in each plane, the input group with the largest share of PSANH's attribution at one quarter and over the path, its cluster in the local biplot when one holds most of its paths, and PSANH's errors in both views. It is descriptive and carries no test.

**Verdicts.** Reflected: an adjusted p below 0.05 and an interval above zero. Otherwise not established. No result is read as a cause of unemployment nor of a forecast.

**Expected report.** Three tables; the last one has one row for each of the 28 economies.

| Implied change against | Paths | Economies | Spearman correlation | Economy bootstrap interval | Raw p | Adjusted p | Verdict |
|---|---|---|---|---|---|---|---|
| Long-term unemployment plane: attribution to the own unemployment history | | | | | | | |
| Long-term unemployment plane: forecast change | | | | | | | |
| Long-term unemployment plane: observed change | | | | | | | |
| Beveridge plane: attribution to the own unemployment history | | | | | | | |
| Beveridge plane: forecast change | | | | | | | |
| Beveridge plane: observed change | | | | | | | |
| Goodwin plane: attribution to the own unemployment history | | | | | | | |
| Goodwin plane: forecast change | | | | | | | |
| Goodwin plane: observed change | | | | | | | |

| Forecast change by group of economies | Economies | Long-term unemployment plane | Beveridge plane | Goodwin plane |
|---|---|---|---|---|
| Europe | | | | |
| Latin America | | | | |

| Economy | Turn in each plane | Leading input group, one quarter | Leading input group, whole path | Cluster in the local biplot | PSANH error, one quarter | PSANH error, whole path |
|---|---|---|---|---|---|---|
| Each economy | | | | | | |

## Experiment [exp:E29] — Exploratory reading of the held-out contrasts with folds cut by the origin

**Claim and priority.** Exploratory and post hoc. E10 cuts its folds by the date of the target: the model of year Y, fitted on targets dated before Y, issues every forecast whose target falls in Y. At two to four quarters the origin of such a forecast can precede the last training target by up to three quarters. The model never saw the target or a later quarter, but it had seen values that did not exist at the origin, which strict time-series cross-validation does not allow. The one-quarter forecasts of E10 and the whole paths of E16 and E26, issued by the model fitted before the first target of the origin, are free of it.

**What was known.** Everything: this reading was computed on 2026-12-24 from forecasts already stored, before this revision was written. It changes no rule and no result of E10, whose seven contrasts keep the design under which they were declared.

**Protocol.** The seven contrasts of E10 on the 252 trajectories of E16, whose forecasts come from the model fitted on targets dated before the first target of the origin. One-sided upper 95% bounds from 2,000 draws over origin quarters and over economies, seed 0. The same cells under the design of E10 are given beside them.

**Verdicts.** Kept: both upper bounds below zero. Not kept: otherwise. Wherever the paper reports a contrast of E10 at three or four quarters, it reports this reading with it, and errors by horizon beyond one quarter are taken from these trajectories.

| Contrast | Trajectories | Mean difference, fold cut by the origin | Upper bound, quarters | Upper bound, economies | Mean difference, design of E10 on the same cells | Verdict |
|---|---|---|---|---|---|---|
| Local linear, three quarters | | | | | | |
| Local linear, four quarters | | | | | | |
| Ridge with country effects, three quarters | | | | | | |
| Ridge with country effects, four quarters | | | | | | |
| Ridge with country seasonal effects, three quarters | | | | | | |
| Ridge with country seasonal effects, four quarters | | | | | | |
| Pooled LSTNet, one quarter | | | | | | |

## Experiment [exp:E30] — Exploratory evaluation of a combined PSANH

**Claim and priority.** Exploratory. It asks whether a version of PSANH chosen for the whole path lowers its error on 2023 to 2025 without losing the one-quarter accuracy or the exact attribution. It is scored once, supports no confirmatory claim, and does not replace the frozen hybrid of E10 to E28, whose results are reported beside it.

**The version.** The average, with fixed weight 0.5, of two forecasts. The first is the network of PSANH with the pooled ridge, warm-started, in place of the autoregressive highway: the arm "LSTNet core + ridge" of the factorial of E10, with the data start of the seasonal levels and the pandemic weight. The second is the per-country SARIMA of E26, iterated to four quarters. Where SARIMA abstains, the network stands alone. Nothing is tuned.

**What was known.** The version was selected among nine single changes, the average of PSANH and the pooled ridge, the best pair of changes and the averages with SARIMA on origins of 2012 to 2018, where its path error was 15.1% below PSANH's (datasets/path-pilot). Its confirmation on 2019 to 2022, read once, failed the rule declared for it: the path error was 0.7% lower, with an economy-bootstrap interval of [-0.055, +0.042] pp, and the one-quarter error 2.2% higher against a limit of 1%. The shortfall came from fold 2021. In both windows its path error was below that of SARIMA, the ridge, gradient boosting, LSTNet and the averages of the last three with SARIMA. On 2023 to 2025 the errors of PSANH, of SARIMA and of every comparator were known, and so were those of the factorial arm without the pandemic weight under the folds of E10, 0.022 pp above PSANH's at one quarter and 0.065 pp above at four; the error of the combined version, and of any average with SARIMA, had not been computed. With three seeds the networks of fold 2021 moved by up to 3 pp for single forecasts when only the dropout draws changed, so errors are also given by seed.

**Protocol.** Folds 2023, 2024 and 2025 cut by the origin: fold Y holds the origins from the last quarter of Y-1 to the third quarter of Y, and every model of the fold is fitted on targets dated before Y. The inner choice of the epochs and of the ridge penalty uses the origins of fold Y-1, with inner models fitted on targets dated before Y-1. Seeds 801, 802 and 803, seed-mean forecast scored. The two views, cells, tests and corrections of E26: mean absolute error at one quarter and over the whole path; two-sided Wilcoxon signed-rank test over economies with Holm's correction over the eight comparators of a view, which are the current PSANH and the seven other forecasters of E26 without the LSTNet with country; paired t-test as a complement; economy and quarter bootstrap 95% intervals; average ranks with the Friedman test over nine forecasters.

**Controls.** The averages of the pooled LSTNet, the ridge and gradient boosting with SARIMA, with the same weight. If one of them has a path error as low as the combined version's, the gain belongs to the combination and not to PSANH, and this is said. PSANH, LSTNet and the ridge are also refitted with the inner choice of this experiment, so that no difference is due to it.

**Attribution.** Exact group Shapley values of the average over the nine groups and masks of E14. The SARIMA equations are held fixed and a masked series sits at its mean over the fitted quarters, so its forecast is linear in the own unemployment history and in participation and employment. The efficiency residual, the deletion ratios of E27 in both views and the shares are reported beside those of PSANH.

**2026.** Errors at one to three quarters for the targets of 2026 Q1 to Q3, without a test, from a fold 2026 cut by the origin like the others and fitted on targets dated before 2026.

**Verdicts.** Ahead or behind: Holm-adjusted Wilcoxon p below 0.05. Not separated: otherwise, never read as equivalence. Attribution kept: efficiency residual at most 1e-6 pp, and a deletion ratio of the first group whose economy-bootstrap interval lies above one in both views. Everything is reported whatever it is, with the failed confirmation beside it.

| Forecaster | MAE, one quarter | Average rank, one quarter | MAE, whole path | Average rank, whole path |
|---|---|---|---|---|
| Combined PSANH | | | | |
| PSANH | | | | |
| Persistence | | | | |
| Seasonal naive | | | | |
| SARIMA | | | | |
| Local linear | | | | |
| Ridge with country seasonal effects | | | | |
| Gradient boosting | | | | |
| Pooled LSTNet | | | | |

| Combined PSANH against, in each view | Mean difference | Economy bootstrap interval | Quarter bootstrap interval | Rank-biserial correlation | Holm-adjusted p | Paired t-test p, Holm-adjusted | Verdict |
|---|---|---|---|---|---|---|---|
| PSANH | | | | | | | |
| Persistence | | | | | | | |
| Seasonal naive | | | | | | | |
| SARIMA | | | | | | | |
| Local linear | | | | | | | |
| Ridge with country seasonal effects | | | | | | | |
| Gradient boosting | | | | | | | |
| Pooled LSTNet | | | | | | | |

| Control | MAE, one quarter | MAE, whole path | Combined PSANH minus control, whole path | Economy bootstrap interval |
|---|---|---|---|---|
| LSTNet and SARIMA | | | | |
| Ridge and SARIMA | | | | |
| Gradient boosting and SARIMA | | | | |
| PSANH, inner choice cut by the origin | | | | |
| LSTNet, inner choice cut by the origin | | | | |
| Ridge, inner choice cut by the origin | | | | |

| Attribution of the combined PSANH | One quarter | Whole path |
|---|---|---|
| Efficiency residual | | |
| Deletion ratio, first group | | |
| Deletion ratio, first two groups | | |
| Deletion ratio, first three groups | | |

| Combined PSANH, 2026 Q1 to Q3 | One quarter | Two quarters | Three quarters |
|---|---|---|---|
| MAE | | | |

## Experiment [exp:E31] — Exploratory readings of the adopted PSANH

**Claim and priority.** Exploratory and post hoc. From r29 on, PSANH is the combined version scored in E30, and PSANH-AR is the hybrid of E10 to E28. E31 gives for PSANH the readings the paper reported for PSANH-AR: intervals, attribution, local biplot, seasonal profiles, errors by economy, in crises and against the Fund, and the link with the phase planes. It chooses nothing: no reading can change the model, its weight or its intervals.

**What was known.** The point errors, ranks, deletion ratios, shares over the panel and the results of 2026 (E30). The interval method was compared with six others on development folds (datasets/uncertainty-pilot): none replaced it, and it is used here unchanged. For the combined version on 2015 to 2019 it covered 92.9%, with 93.6% of the paths inside a band of this kind; on origins 2021 Q2 to 2022 Q3, 90.1% and 89.3%. On 2023 to 2025 the intervals of PSANH-AR covered 96.3%, so too wide intervals are expected here too, because pandemic errors stay in the calibration set. No interval, biplot, seasonal level or error by economy or episode of PSANH on 2023 to 2025 had been computed.

**Data.** The stored folds 2023 to 2025 of E30. Development forecasts of folds 2012 to 2022 as stored by the pilot that selected the version (datasets/path-pilot), seed means. Folds 2008 to 2011 are fitted once with the code of E30, for the crisis of 2008 to 2009 only. The networks of folds 2023 to 2025 are refitted with the same seeds to read their seasonal levels, and must reproduce the stored forecasts within 0.001 pp; otherwise the profiles are not read.

**Readings.**
- R1, intervals. Ec. 10 at 90%, by horizon and group, horizon alone below 20 errors; the interval issued at origin o uses only errors whose target is dated o or earlier, from fold 2012 on. Coverage, mean width and interval score by group and horizon, for PSANH and, by the same rule, PSANH-AR (its development forecasts with folds cut by the origin, and its stored forecasts of E30 with the inner choice cut by the origin).
- R2, path band. Ec. 13 at 90%, from resolved paths. Share of paths with the four outcomes inside, by group, beside the same share for the intervals of R1, and mean width.
- R3, attribution. Shares of the mean absolute Shapley value by horizon and group of economies; agreement between seeds as in E27.
- R4, local biplot. The procedure of E17, Part B, unchanged, on the attributions of the 252 paths.
- R5, seasonal profiles. Lowest correlation between two seeds of the levels of Ec. 3, by fold.
- R6, economies. Error at one quarter and over the path by economy, and the number of economies where PSANH is below each forecaster.
- R7, crises. One-quarter error on targets of 2008 to 2009, 2011 to 2013 and 2020 to 2021, on the cells common to every forecaster of E19, with an economy-bootstrap interval for each difference.
- R8, the Fund. E20 with the paths of PSANH.
- R9, phase planes. The nine correlations of E28 with the attributions and forecasts of PSANH, adjusted by Benjamini-Hochberg over the nine.

**Verdicts.** None for the paper's claims. R1 and R2 read calibrated between 85% and 95%, and otherwise too wide or too narrow. R9 reads established below an adjusted p of 0.05. All else is descriptive. Everything is reported whatever it is.

| Interval, by group | Outcomes | Coverage, PSANH | Mean width, PSANH | Interval score, PSANH | Coverage, PSANH-AR | Mean width, PSANH-AR | Interval score, PSANH-AR |
|---|---|---|---|---|---|---|---|
| Europe | | | | | | | |
| Balkans | | | | | | | |
| Pacific Alliance | | | | | | | |
| Other Latin America | | | | | | | |
| All | | | | | | | |

| Path band, by group | Paths | All four inside the band | Mean width | All four inside the separate intervals |
|---|---|---|---|---|
| Europe | | | | |
| Balkans | | | | |
| Latin America | | | | |
| All | | | | |

| Episode, one quarter | Common cells | PSANH | PSANH-AR | SARIMA | Local linear | Pooled LSTNet | Persistence |
|---|---|---|---|---|---|---|---|
| 2008 to 2009 | | | | | | | |
| 2011 to 2013 | | | | | | | |
| 2020 to 2021 | | | | | | | |

| Reading | Value |
|---|---|
| Lowest seed-pair correlation of the seasonal levels, 2023 to 2025 | |
| Seed agreement of the attributions, one quarter and path | |
| Clusters of the local biplot and agreement with the groups | |
| Economies where PSANH is below each forecaster, one quarter and path | |
| Annual error against the Fund's April and October projections | |
| Correlations with the phase planes, established of nine | |

## Experiment [exp:E32] — Exploratory like-for-like comparison and seasonal start of PSANH

**Claim and priority.** Exploratory and post hoc. E32 changes no model, weight, interval rule or threshold. It gives every forecaster of the comparison the same rule for its inner choice, and repeats on PSANH the ablation of the seasonal start that E12 made on PSANH-AR.

**What was known.** In E30 and E31 the rows of the pooled LSTNet and of the ridge come from E26, where epochs and penalty were chosen with the inner fold cut by the date of the target, while PSANH chose them with the inner fold cut by the origin. E30 refitted both with the rule of PSANH and stored the forecasts. Their errors on 2023 to 2025 had been read before this experiment was declared: over the whole path 0.458 pp for LSTNet (0.537 in E26) and 0.461 pp for the ridge (0.482), against 0.399 pp for PSANH; at one quarter 0.368, 0.367 and 0.300 pp. With seven comparators the Holm-adjusted p over the path is 0.038 against LSTNet and 0.035 against the ridge; with PSANH-AR as an eighth comparator, 0.051 and 0.044. PSANH-AR, refitted in the same way, has 0.423 pp over the path. Not computed before this declaration: any forecast of PSANH with the seasonal levels started at zero; the attributions of the refitted LSTNet and ridge; and the readings by economy, by episode, against the Fund and on 2026 with those refits.

**Data and folds.** The folds, seeds, cells and views of E30 and E31, with folds cut by the origin for the fit and for the inner choice.

**Readings.**
- R1, accuracy. PSANH against persistence, seasonal naive, SARIMA, the local linear model, gradient boosting, and the refitted ridge and LSTNet: mean absolute error at one quarter, over the path and by step; two-sided Wilcoxon signed-rank test over the 28 economies with Holm's correction over the seven comparators of a view; economy and quarter bootstrap 95% intervals; mean ranks and Friedman test over the eight forecasters. The network alone, the network with the highway in place of the linear skip, and the averages of LSTNet, the ridge and gradient boosting with SARIMA stand beside them, with uncorrected p. The Holm-adjusted p with the highway version as an eighth comparator is reported too.
- R2, seasonal start. The networks of folds 2023 to 2025 and of the development folds 2012 to 2019 and 2022 are refitted with the seasonal levels started at zero, in the inner and in the final fit, and averaged with the same SARIMA forecasts. Data start minus zero start: mean difference in absolute error at one quarter and over the path, in Finland, Colombia, Turkiye, Peru and Serbia and in all 28 economies, for PSANH and for its network alone, with the two bootstrap intervals. Lowest correlation between two seeds of the levels, by fold, under each start.
- R3, attribution. Exact group Shapley values, shares, deletion ratios and agreement between seeds, as in E27, for the refitted LSTNet and ridge on the origins of 2023 to 2025. The refits must reproduce the forecasts stored by E30 within 0.001 pp; otherwise the reading is not made.
- R4, the readings of E31 by economy, by episode and against the Fund, and the errors of 2026, with the refitted LSTNet and ridge in place of those of E26 and E22.
- R5, the group condition of the intervals. Coverage, mean width and interval score of the intervals of PSANH calibrated by horizon and group, and by horizon alone, on the outcomes of E31.

**Verdicts.** R1: ahead or behind below an adjusted p of 0.05, otherwise not separated, never read as equivalence. R2: the data start lowers the error in a reading when both 95% intervals lie below zero, raises it when both lie above, and otherwise shows no difference. The rest is descriptive. Everything is reported whatever it is.

| Forecaster | MAE, one quarter | Rank | Holm p | MAE, path | Rank | Holm p |
|---|---|---|---|---|---|---|
| PSANH | | | | | | |
| SARIMA | | | | | | |
| Gradient boosting | | | | | | |
| Ridge, refitted | | | | | | |
| Pooled LSTNet, refitted | | | | | | |
| Local linear | | | | | | |
| Seasonal naive | | | | | | |
| Persistence | | | | | | |

| Data start minus zero start | Economies | One quarter | Economy interval | Quarter interval | Path | Economy interval | Quarter interval |
|---|---|---|---|---|---|---|---|
| PSANH, 2023 to 2025 | five | | | | | | |
| PSANH, 2023 to 2025 | all | | | | | | |
| Network alone, 2023 to 2025 | five | | | | | | |
| Network alone, 2023 to 2025 | all | | | | | | |
| PSANH, development folds | all | | | | | | |
| Network alone, development folds | all | | | | | | |

**Cost and placement.** Local, CPU, well under 20 minutes with one process per fold.

## Shared reporting and execution boundaries

Every run stores a manifest with the download hashes, the code commit, the fold and seed list, per-seed checkpoints, per-epoch losses, unrounded predictions and errors. Comparison names follow the significance-table rows so that `Results/discussion.json` can cite them. The targets of 2023 to 2025 were built and scored once for the reported model, the hybrid without GDP growth, under E10 to E12. The hybrid with GDP growth, the robustness version, is scored once on the targets of 2026 (E21), and its reading of 2023 to 2025 (E23) is exploratory because that window had already been scored. No rule or threshold changes after a target is built. A failed fold is rerun only for an execution fault, recorded with its cause, never after looking at its errors.

**Cost and placement.** The full run is estimated at well under 20 minutes locally and runs locally; if the timing probe on fold 2023 projects more than 20 minutes, it moves to a cloud host instead. No hyperparameter search: r25 froze the hyperparameters, and tuning now would use the held-out targets.

## Method references and limits

| Baseline | Repository and venue | Role and deviation |
|---|---|---|
| Persistence and seasonal naive | [statsforecast](https://github.com/Nixtla/statsforecast) [verified: 2026-12-18], scaling of MASE in International Journal of Forecasting 2006 | Last value and same quarter of the previous year; computed locally |
| Per-country local linear model | [statsmodels](https://github.com/statsmodels/statsmodels) [verified: 2026-12-18], Python in Science Conference 2010 | Reference model family; the local implementation of the development runs is used |
| Per-country SARIMA regression at one quarter | [statsmodels](https://github.com/statsmodels/statsmodels) [verified: 2026-12-18], Python in Science Conference 2010 | SARIMAX with the development orders; carries no claim |
| Pooled ridge with country effects and with country seasonal effects | [scikit-learn](https://github.com/scikit-learn/scikit-learn) [verified: 2026-12-18], Journal of Machine Learning Research 2011 | Same windows and folds; penalty chosen on the preceding year |
| Pooled LSTNet | [LSTNet](https://github.com/laiguokun/LSTNet) [verified: 2026-12-18], SIGIR 2018 | Ported to the current PyTorch; same windows, folds and scaled loss, no embeddings or seasonal term, and without the hybrid's pandemic weight (Ec. 6) |
| Per-country SARIMA regression iterated to four quarters | [statsmodels](https://github.com/statsmodels/statsmodels) [verified: 2026-12-24], Python in Science Conference 2010 | The regression of E10, whose later steps use its own earlier ones; exploratory, E26, E30 and E32 only |
| Pooled gradient boosting | [scikit-learn](https://github.com/scikit-learn/scikit-learn) [verified: 2026-12-24], Journal of Machine Learning Research 2011 | Histogram trees, one model per horizon, on the ridge's inputs plus the season of the target; nothing tuned; exploratory, E26, E27, E30 and E32 only |
| LSTNet with group and country embeddings that train | [LSTNet](https://github.com/laiguokun/LSTNet) [verified: 2026-12-24], SIGIR 2018 | The pooled LSTNet plus both embeddings, started from normal draws; no seasonal term and no pandemic weight; exploratory, E26 only |

**References for the protocol.** Rolling-origin evaluation follows [Tashman (2000)](https://ideas.repec.org/a/eee/intfor/v16y2000i4p437-450.html) [verified: 2026-12-18] and the pitfalls of [Hewamalage, Ackermann and Bergmeir (2023)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9718476) [verified: 2026-12-18]. The paired bootstrap of Ec. 11 matches the practice of [fev-bench (2025)](https://arxiv.org/html/2509.26468v2) [verified: 2026-12-18]. [Diebold and Mariano (1995)](https://econpapers.repec.org/RePEc:bes:jnlbes:v:13:y:1995:i:3:p:253-63) [verified: 2026-12-18] is the single-series origin of the panel test used in E10. Group Shapley code: [shapr](https://github.com/NorskRegnesentral/shapr) [verified: 2026-12-18] and [shap](https://github.com/shap/shap) [verified: 2026-12-18]; conformal time-series code: [conformal-rnn](https://github.com/kamilest/conformal-rnn) [verified: 2026-12-18]. The Wilcoxon signed-rank and Friedman tests of E26 follow the recommendation of [Demšar (2006)](https://jmlr.org/papers/v7/demsar06a.html) [verified: 2026-12-24] for comparisons over several data sets, here economies.

**Threats to validity.**

- About 13 to 14 target quarters: the quarter bootstrap resamples few units, and at two to four quarters overlapping errors are serially correlated, which a bootstrap of single quarters understates. The block bootstrap is reported beside it, but the frozen verdict uses Ec. 11.
- 28 economies, and 5 for H9, are within the few-cluster range where economy bootstraps can over-reject.
- H9's five economies and the H14 statistics were chosen on development data; their held-out or exploratory status is stated with every result.
- Seasonally adjusted Eurostat flows are experimental and revised; the single frozen download fixes one vintage.
- The France 2024 Q1 break lies inside the test window.
- The coverage range of H13 can be missed by a calibrated method by chance when a group's effective sample is small; group sizes are reported.

**Deliberately left out.** A hyperparameter search (frozen at r25); new comparators found after r25, including recent foundation forecasting models, because adding them after the freeze would change the confirmatory family: the flow model of E25 and the three comparators v18 adds in E26 are exploratory only and stay outside that family; a Friedman ranking over folds, because four folds cannot reach significance: the ranking of E26 is over economies, not folds; the training weight halved every ten years, which was selected and met its confirmation rule on the development folds, because adopting it after the held-out results were seen would make its evaluation exploratory, so it is future work; forecasts of the 2020–2021 quarters on held-out models; monthly data; adopting the combined PSANH of E30 as the main model, because it failed its confirmation rule on 2019 to 2022: that decision is left to the operator after E30.

## Changes

**What:** v22 adds E32, exploratory and post hoc. It compares PSANH with seven forecasters when every one of them makes its inner choice by the same rule, with the inner fold cut by the origin, and repeats on PSANH the ablation of the seasonal start that E12 made on PSANH-AR. It also gives, with the refitted LSTNet and ridge, the attributions, the readings of E31 by economy, by episode and against the Fund, and the errors of 2026, and it reads what the group condition adds to the intervals. E32 changes no model, weight, interval rule or threshold. As with E31, the list of questions does not name it. The scope, the dataset line, the validation scheme, the test window and two rows of the method table now name E32 where it applies. The plan stays bound to r29. No threshold, fold, seed, model, hyperparameter, number or verdict of E10 to E31 changes, and none of them is scored again. The rest of the text is that of v21 and is read with the same four notes. "The reported model" and "the reported hybrid" mean PSANH-AR. The correlations and the Benjamini–Hochberg correction that the validation scheme gives to E28 only also serve reading R9 of E31. The adoption of the combined PSANH, listed as left out and left to the operator after E30, has been decided. "This revision" means v19 in E29 and v16 elsewhere, the runs and the download v16 announces are done, and the last sentence of E24, that GDP growth enters the model by the authors' decision, holds only for the robustness version.

**Why:** The operator asked on 2026-12-24 for the paper to present only the final PSANH. The comparison of E30 and E31 used, for the pooled LSTNet and the ridge, forecasts whose inner choice was cut by the date of the target, while PSANH made its own with the inner fold cut by the origin, so the comparison was not like for like. The ablation of the seasonal start had been made on PSANH-AR only. E32 declares both readings; its paragraph on what was known lists the errors that had been read before it was declared and what had not been computed. The results recorded under v05 to v21 are unchanged under v22.

**Results carried from:** v05

