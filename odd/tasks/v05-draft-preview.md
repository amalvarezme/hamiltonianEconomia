# Held-out evaluation of the pooled seasonal autoregressive–neural hybrid, with Shapley and port-Hamiltonian readings

## Scope, design and claim boundaries

This plan tests [proposal r25](../proposals/research-concept-hamiltonian-informed-neural-forecasting-of-unemployment-r25.md). The model, its hyperparameters, the pandemic rule (Ec. 6) and the scoring rules (Ec. 10, Ec. 11) were frozen at r25, after the development re-runs. This plan adds no tuning and changes none of them. It scores the frozen hybrid once on targets that have never been built, and it reruns the development readings the proposal states (seasonal profiles, phase planes, attributions, exploratory lenses) on the same frozen pipeline so that every reported number comes from one code version.

**Dataset:** Mixed panel of 28 economies: ILOSTAT quarterly series from 2000 Q1 where available, plus Eurostat lfsi_long_q linked employment, unemployment and inactivity transition rates for the 22 European and Balkan economies; development targets through 2022 Q4; held-out test from 2023 Q1 to the last quarter ILOSTAT publishes for all 28 economies; one frozen download after this revision is published.

**Validation scheme:** Paired bootstrap test of the absolute-error difference with 2,000 draws over target quarters and, separately, over economies, generator seed 0 per contrast; network seeds 801, 802 and 803 with the seed-mean forecast scored; four annual rolling-origin test folds (2023, 2024, 2025 and the published part of 2026) as repetitions, one refit per fold and seed; one-sided upper 95% bounds for the confirmatory contrasts at alpha 0.05.

### Questions and claims

- H8 [tests:E10]: on targets from 2023 onward, does the hybrid's paired absolute-error difference stay below zero against the per-country local linear models and both pooled ridge regressions at three and four quarters, and against the pooled LSTNet at one quarter? [claims:1] [claims:2] [claims:5] [claims:6] [claims:11]
- H13 [tests:E11]: do the 90% conformal intervals cover between 85% and 95% of outcomes in each of the four groups? [claims:10]
- H9 and H12 [tests:E12]: does the data-driven seasonal start keep the learned profiles stable and lower the one-quarter error in the five economies fixed by r25? [claims:3] [claims:4]
- H10 [tests:E13]: do the four observable planes fitted through 2022 form stable spirals that rotate one way in at least two thirds of the economies and decay with an interval excluding zero? [claims:8]
- Pillar P9 [tests:E14]: how do the exact group Shapley values distribute the held-out forecasts across the nine input groups by horizon and group? [claims:7]
- H11 and H14, exploratory [tests:E15]: do the cycle-implied changes track the four-quarter error, and does the flows' attribution share fall with the relaxation rate and the circulation of the flow chain? [claims:9]

E10 and E11 are confirmatory and scored once. E12 is confirmatory for its held-out part (the H9 error contrast and the held-out fold correlations) and a development rerun for H12. E13 and E15 use no held-out target. E14 is descriptive and carries no verdict.

## Data lock and time conventions

**Download.** One download of the ILOSTAT quarterly series through the ILOSTAT API (rplumber.ilo.org) [pending-verification], with the [Rilostat documentation](https://ilostat.github.io/Rilostat/articles/Rilostat.html) [verified: 2026-12-18] as the reference for the bulk tables, and one download of lfsi_long_q, documented in the [Eurostat metadata](https://ec.europa.eu/eurostat/cache/metadata/en/lfsi_long_esms.htm) [verified: 2026-12-18]. Both happen after this revision is published and before any held-out model is trained. The download date, the retrieval timestamps and a hash of every raw file are recorded in the run manifest. No second download replaces the first: Eurostat revises seasonally adjusted flows four times a year, and a later vintage would mix information sets.

**Test window.** The last quarter of the test is the last quarter for which ILOSTAT publishes the 15+ unemployment rate of all 28 economies in the frozen download. The 2026 fold holds only the quarters of 2026 inside that window. Origins and horizons follow the development panel: an origin enters a fold when its target falls in the fold year and its eight-quarter window satisfies the development rules.

**Breaks.** The break flag of the development panel is set from the source flags of the frozen download. France 2024 Q1 (Mayotte) lies inside the test window and is flagged; no target is dropped for it.

**Pandemic quarters.** The flagged quarters 2020 Q2 to 2021 Q1 keep their reduced training weight (Ec. 6) in every held-out fold. Pandemic residuals stay in the conformal calibration set (Ec. 10).

**Rolling folds.** Each held-out fold Y trains on targets dated before Y, chooses the ridge penalty and the epoch count on year Y−1 with separate labels, refits, and scores targets dated in Y, exactly as in development. Development folds 2012 to 2022 are not rerun for E10 and E11; their errors supply the conformal calibration residuals and the development tables already reported.

## Experiment [exp:E10] — Held-out forecast contrasts (H8)

**Claim and priority.** Core, confirmatory. H8 of r25. The hybrid of Ec. 2 to Ec. 6 against the comparators of r25 on the held-out folds. Estimated cost: about five minutes of local CPU for the four folds, three seeds and the zero-start arm of E12 together, by scaling the measured development run of eleven folds; a timing probe on fold 2023 confirms it before the full run.

**Hypothesis.** On targets from 2023 onward, the upper 95% bound of the paired absolute-error difference is below zero against per-country local linear models and against both pooled ridge regressions at three and four quarters, and against a pooled LSTNet at one quarter.

**Variables.** Independent: the forecaster (hybrid or comparator). Dependent: the absolute error in percentage points of each target cell. Controlled: windows, folds, origins, horizons, inner selection rule, scaled loss and pandemic weight for every trained model.

**Protocol.** Seven confirmatory contrasts: local linear at h3 and h4, pooled ridge with country effects at h3 and h4, pooled ridge with country seasonal effects at h3 and h4, pooled LSTNet at h1. For each, Ec. 11 over the common cells, with the quarter bootstrap and the economy bootstrap of the validation scheme. All other contrasts (persistence, seasonal naive, per-country SARIMA regression at h1, the pooled LSTNet at h2 to h4, the architecture factorial arms) are reported with two-sided intervals and carry no claim. Main scores exclude no held-out quarter; the 2020–2021 stress table of development is not extended.

**Informative complements (no verdict).** The panel test of [Qu, Timmermann and Zhu (2024)](https://ideas.repec.org/a/eee/intfor/v40y2024i3p918-941.html) [verified: 2026-12-18] with economies as clusters, and a moving-block bootstrap over target quarters following [Künsch (1989)](https://projecteuclid.org/journals/annals-of-statistics/volume-17/issue-3/The-Jackknife-and-the-Bootstrap-for-General-Stationary-Observations/10.1214/aos/1176347265.full) [verified: 2026-12-18], with a block length of at least the horizon. Both are reported beside the frozen intervals and never change a verdict.

**Success criterion:** Every one of the seven confirmatory contrasts has its upper 95% bound below zero under the quarter bootstrap and under the economy bootstrap.

**Performance measures.** Primary: MAE in percentage points by horizon, the loss of Ec. 11. Secondary, read beside it and deciding nothing: RMSE, because large misses matter to users of unemployment forecasts; MASE against the seasonal naive forecast following [Hyndman and Koehler (2006)](https://www.doi.org/10.1016/J.IJFORECAST.2006.03.001) [verified: 2026-12-18], because it compares economies with different unemployment levels on one scale.

**Hypothesis matrix.** Verdicts are assigned in this order.

- Supported: all seven upper bounds below zero under both bootstraps.
- Not supported: some contrast has a mean difference at or above zero.
- Partially supported: every mean difference negative and every contrast passing under at least one of the two bootstraps.
- Inconclusive: every mean difference negative but some contrast passing under neither bootstrap, or a fold that did not finish.

Under r25 any verdict other than supported refutes H8; the other labels state how it failed, for the discussion.

**Novelty claim.** The proposal's own additions over LSTNet (embeddings, seasonal term, data-driven start, scaled loss) carry a development gain only at one quarter. The comparison that can contradict the claim is the pooled LSTNet at h1 under both bootstraps. The four-quarter gain belongs to LSTNet's highway and is reported as such.

**Qualitative analysis.** Not a separate attribution: E14 carries the Shapley reading. Here the prediction examples below illustrate the forecasts and never replace the test.

**Discussion type.** comparative, generalization, cost.

**Expected report.** Illustrative artefacts first.

- (a) Representation: the split of each held-out forecast into the highway, the core with the embeddings and the seasonal term (Ec. 2), by horizon and group, as stacked bars on the four economies of item (c).
- (b) Loss: the per-term curves of Ec. 5 per epoch, mean and sd across seeds, for fold 2023: the scaled, pandemic-weighted squared error, the country-embedding penalty, the seasonal-deviation penalty, the group-pattern penalty and their total. The run records each term separately.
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

**Protocol.** Ec. 8 on four-quarter moving averages standardized within economy, with the country bootstrap of r25. Two robustness treatments, reported beside and never judged: calendar-year means and quarterly values minus quarter-of-year means. The Slutsky–Yule surrogate check of the development results is rerun. The port-Hamiltonian reading is stated per plane only where R is positive semidefinite in the draws.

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

**Comparison.** The surrogate cycles of the development check are the internal control.

## Experiment [exp:E14] — Exact group attribution of the held-out forecasts (P9)

**Claim and priority.** Core, interpretability. Pillar P9, Ec. 7. Descriptive, no verdict. Cost: included in E10's run.

**Protocol.** Exact group Shapley values over the nine input groups for every held-out forecast, by horizon and group, with absent groups set to missing through the network's own masks; efficiency is checked per forecast. Shares of the absolute attribution are reported per group of economies and horizon, beside the development shares.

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

## Shared reporting and execution boundaries

Every run stores a manifest with the download hashes, the code commit, the fold and seed list, per-seed checkpoints, per-epoch losses, unrounded predictions and errors. Comparison names follow the significance-table rows so that `Results/discussion.json` can cite them. The held-out targets are built once, after this revision is published, and scored once; no model, rule or threshold changes after they are built. A failed fold is rerun only for an execution fault, recorded with its cause, never after looking at its errors.

**Cost and placement.** The full run is estimated at well under 20 minutes locally and runs locally; if the timing probe on fold 2023 projects more than 20 minutes, it moves to a cloud host instead. No hyperparameter search: r25 froze the hyperparameters, and tuning now would use the held-out targets.

## Method references and limits

| Baseline | Repository and venue | Role and deviation |
|---|---|---|
| Persistence and seasonal naive | [statsforecast](https://github.com/Nixtla/statsforecast) [verified: 2026-12-18], scaling of MASE in International Journal of Forecasting 2006 | Last value and same quarter of the previous year; computed locally |
| Per-country local linear model | [statsmodels](https://github.com/statsmodels/statsmodels) [verified: 2026-12-18], Python in Science Conference 2010 | Reference model family; the local implementation of the development runs is used |
| Per-country SARIMA regression at one quarter | [statsmodels](https://github.com/statsmodels/statsmodels) [verified: 2026-12-18], Python in Science Conference 2010 | SARIMAX with the development orders; carries no claim |
| Pooled ridge with country effects and with country seasonal effects | [scikit-learn](https://github.com/scikit-learn/scikit-learn) [verified: 2026-12-18], Journal of Machine Learning Research 2011 | Same windows and folds; penalty chosen on the preceding year |
| Pooled LSTNet | [LSTNet](https://github.com/laiguokun/LSTNet) [verified: 2026-12-18], SIGIR 2018 | Ported to the current PyTorch; same windows, folds and scaled loss, no embeddings or seasonal term |

**References for the protocol.** Rolling-origin evaluation follows [Tashman (2000)](https://ideas.repec.org/a/eee/intfor/v16y2000i4p437-450.html) [verified: 2026-12-18] and the pitfalls of [Hewamalage, Ackermann and Bergmeir (2023)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9718476) [verified: 2026-12-18]. The paired bootstrap of Ec. 11 matches the practice of [fev-bench (2025)](https://arxiv.org/html/2509.26468v2) [verified: 2026-12-18]. [Diebold and Mariano (1995)](https://econpapers.repec.org/RePEc:bes:jnlbes:v:13:y:1995:i:3:p:253-63) [verified: 2026-12-18] is the single-series origin of the panel test used in E10. Group Shapley code: [shapr](https://github.com/NorskRegnesentral/shapr) [verified: 2026-12-18] and [shap](https://github.com/shap/shap) [verified: 2026-12-18]; conformal time-series code: [conformal-rnn](https://github.com/kamilest/conformal-rnn) [verified: 2026-12-18].

**Threats to validity.**

- About 13 to 14 target quarters: the quarter bootstrap resamples few units, and at two to four quarters overlapping errors are serially correlated, which a bootstrap of single quarters understates. The block bootstrap is reported beside it, but the frozen verdict uses Ec. 11.
- 28 economies, and 5 for H9, are within the few-cluster range where economy bootstraps can over-reject.
- H9's five economies and the H14 statistics were chosen on development data; their held-out or exploratory status is stated with every result.
- Seasonally adjusted Eurostat flows are experimental and revised; the single frozen download fixes one vintage.
- The France 2024 Q1 break lies inside the test window.
- The coverage range of H13 can be missed by a calibrated method by chance when a group's effective sample is small; group sizes are reported.

**Deliberately left out.** A hyperparameter search (frozen at r25); new comparators found after r25, including recent foundation forecasting models, because adding them after the freeze would change the confirmatory family; a Friedman ranking over folds, because four folds cannot reach significance; forecasts of the 2020–2021 quarters on held-out models; monthly data.
