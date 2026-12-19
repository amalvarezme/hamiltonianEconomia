> **Review copy only — not published.** This is the Smith dry run for experiments-retrospective-unemployment-forecasting-and-selective-shapley-v01.md. The generated change note describes the prospective initial version. No experiment or execution is authorized by this copy.

# Retrospective unemployment forecasting and selective Shapley explanations

## Scope, design and claim boundaries

Retrospective unemployment forecasting and selective Shapley explanations. Scope, design and claim boundaries.

This first protocol converts the accepted retrospective design into falsifiable tests of [proposal r08](../proposals/research-concept-hamiltonian-informed-neural-forecasting-of-unemployment-r08.md). It supersedes no proposal. The decision to use earlier dates followed a coverage audit, not a comparison of losses. It does not authorize training. All pilot outcomes remain development evidence only.

**Dataset:** Frozen r08 panel and price_check calendar for three retrospective tracks, plus separate, newly seeded nonlinear systems for mechanism recovery and selection. No national first-release target, pooled monthly/quarterly sample or published historical information set is claimed.

**Validation scheme:** Paired moving-block bootstrap test on expanding monthly origins, 6 seeds (801–806) per neural arm and 1 repetition per seed; paired exact sign tests across 20 independent simulation blocks with 6 seeds per block; 10000 bootstrap repetitions per interval. Deterministic references run once. Seeds are not independent time periods or independent simulation blocks.

### What is being tested

- H1 [tests:E1]: the deep port-Hamiltonian (pH) forecaster has lower average scaled error than both matched neural controls at 6, 9 and 12 months. The monthly estimand is the archived Colombian series only. The two quarterly tracks are separate descriptive contrasts.
- H2 [tests:E2]: on identical fine abstentions, the internal sum yields fewer unsupported signs than selecting by mean internal magnitude at the same reporting count. It is a coarser explanation, not a recovered interaction sign.
- H3 [tests:E3]: port-specific calibration increases useful recovery over unanimity subject to minimum reporting and empirical risk targets in every prespecified input-by-horizon group. The sign references exist only in simulation.

## Data lock and time conventions

Use the source IDs in [the temporal manifest](../datasets/panel-r08/temporal/manifest.json) and the [origin index](../datasets/panel-r08/temporal/windows.csv). Require the exact SHA-256 values for panel.csv (b1887bcbce0f800e22fa1118b0d1aa5e1d6f03c3265931c6965efbeaf3703889) and windows.csv (f7d58a05a8300dd405898fb8dac6b8818ad28456f70fcb79b57fdbebcb7b2c61). Use the primary variant price_check only, at the intersection of all three horizons. A row is indexed by scenario, variant, ISO, series, origin and horizon. Freeze that key list and all source checks before fitting.

| Parameter | Fixed design |
|---|---|
| COL-M, primary | Colombia; 84 monthly origins, 2014-01 to 2020-12; 6, 9 and 12 months; first minimum history starts 2010-02. |
| four-Q, robustness | Chile, Colombia, North Macedonia, Peru; 17 quarter-end origins, 2016-Q4 to 2020-Q4; 2, 3 and 4 quarters. |
| six-Q, historical sensitivity | Same four plus Albania and Mexico; 9 quarter-end origins, 2016-Q4 to 2018-Q4; 2, 3 and 4 quarters. All target dates precede 2020. |
| Minimum input history | 48 consecutive months or 16 consecutive quarters. Minimum descriptive support: 24 monthly or 8 quarterly common origins. No MCS inference below 48 common monthly dates. |
| Exogenous paths | CPI annual change in percent and FX in local currency per USD. Select price_column from the origin index, GEM FX from gem_fx_lcu_usd. In Peru use ilo_inflation_yoy_pct from 2013-Q1 onward, not the metropolitan proxy. |
| Sensitivities | lag1 and lag2 move the entire cutoff, not the target, back 1 or 2 native periods. pre2020 limits targets to before 2020. Keep only matched dates, preserve country sets and do not relabel a short test as a pass. |

**Enrollment check.** Use [the source audit](../datasets/panel-r08/temporal/README.md). Check series identifiers, survey windows, age and geographic scope, adjustments, CPI definitions, country terms, nonmissing inputs, nonoverlap of Chilean target quarters and the break flags. Archive an exclusion ledger even if empty. A failed check blocks that track until adjudicated; no substituting countries or mixing revisions. The screen describes these archived series, not equivalence to national headlines. Never move an official bulletin date to an unmatched archive observation.

**Information set.** At each reference cutoff use only rows through that date from the frozen edition. This is a retrospective pseudo-out-of-sample design. It cannot verify what was public in real time. Keep the first admissible history start in each track and variant fixed and expand to the current cutoff. Treat the index's later start field as a minimum-history check, not a sliding-window instruction. Separate training runs by country and frequency. Carry the last known scenario value forward through any imposed delay to the fixed target. Never use a future realized path. Fit normalization, transformations, model parameters, stopping rules and interval updates inside the cutoff. Exclude training labels whose reference period ends after that cutoff. Do not use interpolated, replicated or model-filled outcomes as truth.

**Regimes.** Report the full calendar first. Show targets before 2020 separately from 2020 onward as a calendar sensitivity, not a known-at-origin intervention or a causal effect. Also report the fixed nonoverlap_subset diagnostic. The largest sets with disjoint forward intervals have 7, 5 and 3 dates, respectively, under the primary variant. They share histories; these counts are not effective sample sizes. The quarterly tracks overlap and do not provide independent replication. In lag2, six-Q has only seven common dates: show that loss of support, do not score it. For any delay comparison reindex the zero-delay control to the same origins as the delayed variant. Do not interpret a calendar change as an effect of the delay.

## Experiment [exp:E1] — Forecasting under matched information

**Claim and priority.** H1; core monthly test and two descriptive quarterly checks. Equations [claims:1], [claims:2], [claims:3], [claims:4] and [claims:5]. Vary the latent dynamics, not the information set. The main comparison isolates pH structure from generic stability. Classical forecasts test whether a neural gain has practical meaning.

**Procedure.** At every origin refit on all admissible training windows. Use six native history steps at each training anchor. For each scored lead, minimize the mean Gaussian negative log likelihood across all fully resolved examples at that lead, then weight leads equally. The primary scenarios permit one joint rollout per member and origin. For delayed scenarios extend the rollout by the imposed lag, including in training. Use the same training-only standardization for all neural arms; report in original units. Zero-variance inputs map to a constant centered zero in all arms, with a flag. No fitting on an outcome before it resolves.

| Parameter | Fixed design |
|---|---|
| Shared neural shell | Two latent coordinates; tanh encoder with hidden widths 24 and 16; residual initial first coordinate; scalar decoder with hidden width 12 and bounded residual; two driver paths. |
| Core | r08 dissipative pH with learned quadratic metric plus bounded-gradient correction and state-dependent ports; control A unconstrained neural vector field; control B generic stable neural ODE with spectral bound 1 and damping 1.5. |
| Matching | Use width 16 in the pH core. For controls choose widths 4–128 by closest total trainable parameter count before seeing losses, ties to smaller width; require within 5% of pH. Same inputs, decoder, loss, update budget, seeds and substep policy. If matching fails, stop. |
| Training | Adam, 300 steps, batches of 64 windows with replacement, learning rate 0.01 through step 225 then 0.003. Final checkpoint; no search or test-driven retuning. These are study settings informed by the v4b.6–7 development runs, not universal defaults. |
| Solver | Float64, implicit midpoint with r08 discrete gradient for pH. Use 2, 4, 8 then 16 substeps per native step, doubling on nonconvergence or empirical contraction ratio above 0.5. At most 60 iterations, tolerance 1e−10, small-step cutoff 1e−6. Record counts, fallback frequency and residuals; reject nonfinite or unresolved solves or balance errors above 1e−8. |

Retain the r08 definiteness and skew constraints. Establish the solver assumptions on the operating domain before interpreting numerical stability; an empirical ratio is not a proof. Refit from scratch using paired seeds; use the arithmetic mean of the six forecasts. Record unsuccessful fits in a failure table with their keys. No replacing failed seeds or deleting a difficult origin for a single arm.

**Attribution on observed data.** For the two-input panel use four coalitions as in r08 Eq. 8. Hold the initial state fixed. Replace excluded future paths with training means. Report differences in percentage points separately at each horizon. As a sensitivity, replace the reference by the training median. Show the rate of sign agreement and flips across members and references, with denominators. Do not import the synthetic materiality cutoff into the panel, label a driver causal or infer which internal sign is true.

**Performance measures.** Primary loss is mean absolute scaled error (MASE). For each country and track, freeze the mean absolute seasonal difference on the initial training prefix (lag 12 months or 4 quarters), shared by methods. Only consecutive within-segment pairs count. If zero or undefined, report MAE in unemployment percentage points and mark the scaled comparison inconclusive. Compute per-horizon mean loss across matched origins and then weight horizons and countries equally within track. Report pH minus each control, where negative favors pH.

Secondary diagnostics: MAE in points, persistence and seasonal benchmarks, failure rates, and initial versus delayed cutoffs. Report 80% and 95% predictive coverage, interval width and score, CRPS, and frequencies of empty or unbounded intervals. Use r08 Eq. 5 with a rolling window of 24 resolved scores per horizon, step 0.01, nominal initialization, no clipping and separate update streams. Start after 20 resolved forecasts, show support and mark shorter streams not estimable. Never score unbounded sets as finite or delete them silently. The selected series have no certified contemporaneous measurement class. Use a shared variance and do not call that a measurement-class ablation. Evaluate a class-aware alternative only in a future design with verified revision histories. Compute CRPS on the equally weighted predictive Gaussian mixture. Interval diagnostics are not a second path to an H1 pass.

**Inference and decision matrix.** For Colombia average the three scaled losses at each common origin, retaining the three model losses jointly. Use a 90% model confidence set (MCS, range statistic, alpha 0.10) and one-sided paired moving-block tests of negative mean pH-minus-control loss. Resample contiguous blocks of 12 origins with replacement, truncate to the original count, and keep all arms and horizons together. Use a null-centered bootstrap for p-values, percentile 95% paired intervals for effect sizes, seed 81001, 10000 repetitions. Holm-adjust the two primary contrasts at family alpha 0.05. Show sensitivities with block lengths 6 and 18. Never join separated dates across a gap. Record loss dependence and instability around the pandemic; if the assumptions of the block analysis are untenable, report descriptively only.

**Success criterion:** pH remains in the MCS, both matched controls are excluded, and both contrasts are negative with adjusted p below 0.05. One decisive favorable contrast is partial support; a decisive opposite effect contradicts the affected comparison. No decisive evidence, missing support, an incomplete comparison or invalid inference is inconclusive, not equivalence. Publish all horizon-specific directions even if they disagree with the average. The quarterly tracks never change the primary verdict.

**Illustrations and report.** Before aggregate tables, plot history, inputs, actual targets and forecasts for the first and last matched origin of every country and track, with the six-member range clearly labeled as variability, not a confidence interval. Plot latent energy, forcing, dissipation and balance residual along the same paths. Include the data-fit and log-scale loss terms and total by step, mean and SD over seeds. Classification plots do not apply. Discuss forecast error, structural attribution limits and the cost of missing support.

| Track | ISO | Origin | Horizon | Arm | Target | Forecast | Lower | Upper | Failure |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

| Track | Horizon | Method | Dates | MASE | MAE (pp) | CRPS | Coverage | Interval score | Empty | Unbounded |
|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | |

**Comparison and cost.** The two matched controls are study-defined ablations, not reproductions of another paper. Use the methods below as context on the same dates. Fit ARX by conditional OLS with intercept, two explicit outcome lags and the two exogenous variables; recurse using forecasts, not future outcomes. This differs from regression with ARIMA errors. Use a single fixed specification per neural arm to avoid a search dominated by very short histories. Record package versions and commit hashes before implementation.

| Baseline | Repository and method reference | Purpose |
|---|---|---|
| Persistence and seasonal persistence | [forecast](https://github.com/robjhyndman/forecast) [verified: 2026-12-13], Hyndman and Khandakar, Journal of Statistical Software 2008 | Last observation and last matching season |
| ETS and automatic ARIMA | [forecast](https://github.com/robjhyndman/forecast) [verified: 2026-12-13], Journal of Statistical Software 2008 | Classical state-space and serial-dependence references; training-only AICc selection |
| ARX | [statsmodels](https://github.com/statsmodels/statsmodels) [verified: 2026-12-13], Seabold and Perktold, Python in Science Conference 2010 | Explicit lagged response with identical input scenarios |
| NHITS, optional | [NeuralForecast](https://github.com/nixtla/neuralforecast) [verified: 2026-12-13], Challú et al., AAAI 2023 | Multi-horizon neural reference if the same histories and input paths are supported; never a substitute for the matched pair |

At most 206 primary-calendar country-origin fits per specification, or 3708 neural fits across the three core arms and six seeds. The two delayed audits add at most 196 and 143 country-origins respectively after applying the eight-date gate. The pre-2020 diagnostic is a subset, not another refit. Count overlaps separately in the budget but never as independent evidence. Time one representative monthly and quarterly fit per arm before scheduling. A local estimate over 20 minutes requires a separate approved execution route. No launch is implied.

## Experiment [exp:E2] — Recovery when fine explanations are withheld

**Claim and priority.** H2, core synthetic comparison. Equations [claims:6], [claims:7], [claims:8], [claims:9] and [claims:10]. The hypothesis concerns recovery of the internal sum, not the claim that latent power ranks inputs better than SHAP.

**Data and controls.** Generate 20 independent blocks indexed by b from 0 through 19. For each, let L = 60000 + 1000b. Use the nonlinear main-arm plant, scalar decoder, observation law and output-only training of datasets/ph-forecast-toy-poc/evaluate_v4b6.py and the split layout of evaluate_v4b7.py. Use L and L+1 as source training and validation seeds for 2048 and 64 origins, respectively. Fit six students with seeds L+10 through L+15. Draw 12 calibration systems with system/path seeds L+100+i and L+200+i and 12 test systems with L+300+i and L+400+i, i from 0 to 11. Generate 64 origins per system. Do not reuse an earlier pilot trajectory, parameter draw or trained model. Separate scalar observations from simulator-only states. No oracle signal enters model fitting or validation ranking.

Train the neural simulation model for 300 Adam steps on scalar MSE at months 1 through 6, batch 64 with replacement, same learning-rate schedule as E1, fixed quadratic energy and state-dependent gains. Evaluate months 1, 6 and 12. Port identity must follow the physical input after any relabeling. Use the same initial state, training histories, system draws and seeds for paired policies. The known metric is a synthetic restriction, not a property assumed of unemployment. Use all six members; a failed block is reported, not replaced. Use the independent NumPy midpoint reference and all 24 insertion orders to verify subset enumeration. Require finite, converged steps and maximum absolute state, output, energy and Shapley defects below 1e−8.

**Attribution protocol.** Use four labeled input paths, including the null, and all 16 zero-reference coalitions with the same history. Use the three fixed-energy families S, D and L in PREREG_v4b4.md, directional axis fixed to the observed coordinate, amplitude bound 0.8. The letter L in that family name denotes the localized gate, not the block seed. Project through the discrete gradient of the nonlinear readout; sum signed contributions across actual substeps before taking ranges. Withhold a fine interaction sign unless its full family-and-member hull is above +0.01 or below −0.01 in simulator units. Keep the output attribution available.

For each eligible fine abstention add interaction and signed resistance **within each fit**. Compare their unanimous material sign with the sign of their ensemble mean ranked by absolute magnitude. Match the number reported separately within block, test system and active driver, across its origins and horizons. Break ties by origin then horizon. Abstentions are neither correct nor errors. Opposite signs and immaterial references are separate unsupported categories. Use the generator's known combined internal contribution as truth; never select one arbitrarily preferred fine decomposition. Explicitly verify that the permitted alternatives preserve the port map and internal sum for this readout and grid.

**Secondary falsification.** Repeat attribution scoring with the energy shear X from the v4b.4 audit held outside the fitted gate. Preserve all forecast paths; recompute the matrix decomposition for the actual state-dependent field and project through the same nonlinear decoder. If admissibility or the range cannot be established, report the check as unavailable. Report ambiguity detection separately from wrong signs. Also repeat as paired stress arms with the physical port-2 rotation and a simpler linear-readout/constant-port ablation (remove the nonlinear readout residual and fix port gains at one in both generator and student, retaining the nonlinear resistance and the history encoder), with fresh block draws and otherwise identical supervision. Do not mix their results with the primary sample or interpret a rotation as an isolated causal effect. Check the null and report leakage by horizon.

**Measures and inference.** Primary effect: the unsupported fraction for the matched magnitude rule minus that for consensus, calculated after summing counts within each training block. Secondary: correct releases per eligible case, reported fraction, MAE of signed contributions and output attribution, and null releases. Require every block to have eligible and released cases. If the magnitude comparator and fallback both make zero reports for a particular system and driver, retain that cell group in the eligibility denominator and report its silence. Never use a zero denominator to compute a risk. Compare the paired effect to zero with a one-sided exact sign test over independent blocks. Report the median difference, paired win fraction among non-ties and paired 95% whole-block bootstrap intervals. Drop zero differences only in the sign test; list ties. The family shared with E3 uses Holm at 0.05. Use 10000 whole-block resamples, seed 81002, preserving all systems and groups within a block.

**Success criterion:** positive median improvement with Holm-adjusted p below 0.05, positive lower confidence bound and mean correct recovery at least 50%. Require defined matched risk in every block. Directional evidence with recovery below the floor is partial; adjudicate a clear adverse contrast as not supported. If all reporting ceases, inference lacks support or numerical checks fail, the comparison is inconclusive. Do not treat an accounting identity as empirical evidence of recovery.

**Illustrations, interpretation and cost.** For the first test system in the first and last block, show the first origin's history, scalar forecasts and truth, six-member range, component paths and oracle intervals for every input. Show decomposition residuals and the first eligible and first withheld cases if present; report absence otherwise. Overlay the paired sign and magnitude decisions, then show per-step MSE mean and SD over fits. No classification embedding is involved. Discuss information retained and lost under coarsening. E2 needs 120 primary fits; the two stress arms add 240 if executed. The shear check reuses trajectories. Treat stress contrasts as descriptive. Show solver failures or missing controls explicitly. A fourfold scaling of the previous five-block pilot suggests about 12 CPU minutes for the primary stage only if costs are unchanged. Re-estimate all arms by timing before scheduling.

| Block | System | Driver | Horizon | Fine state | Rule | Eligible | Issued | Correct | Opposite | Immaterial | MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | | |

The comparator is a deterministic ranking of the same network outputs, not a separately trained network. Exact Shapley attribution is the common measurement method, not a competitor.

## Experiment [exp:E3] — Calibration and failures by input and horizon

**Claim and priority.** H3, core selective reporting test [claims:9] [claims:10]. Share E2's main fits, systems, fine gate and paired cells without refitting. Estimate the incremental value of input-specific calibration over unanimity. Compare pooled calibration separately. This is an empirical risk screen, not a conformal guarantee on selected signs.

**Selection protocol.** Before opening a block's test systems, rank members by source validation RMSE with seed as tie breaker. On the 12 independent calibration systems evaluate the fixed grid from PREREG_v4b7.md. Use the top 3, 4, 5 or 6 fits; require any quorum from strict majority through unanimity and an absolute vote threshold in {0.01, 0.025, 0.05, 0.10, 0.20, 0.40}. A correct sign must match a reference beyond ±0.01. Keep all fits for the fine gate. Compare unanimity over all six at 0.01, one pooled rule across active inputs, and separate rules for each input. Do not select rules separately for horizons after inspecting results.

Require at least ten reports in each calibration system for a candidate. For unsupported counts u and release counts n by system, set r = sum(u)/sum(n). Let SE = sqrt((12/11) times sum of squared deviations (u − r n)) / sum(n). Require r + 1.645 SE at most 0.10. Select the most reports, then smaller screen value, larger number of fits, larger quorum and larger threshold. Freeze the choice before test generation. If none qualifies, withhold the group. Do not calibrate the common policy on nulls; diagnose the known null separately. Scores and release counts are fixed without test labels. The screen is not a bound after grid search.

**Measures and inference.** For each of three active inputs and three horizons, aggregate numerators and denominators inside each block before averaging blocks equally. Distinguish zero eligibility, zero releases and zero unsupported signs. Primary paired effect for each of nine groups: useful recovery under separate calibration minus unanimity. Use the exact sign test, tie handling, median difference, win fraction and 95% intervals of E2. The ten-hypothesis family comprises the E2 comparison and these nine tests. Preserve all ten correction slots, assigning p = 1 for adjustment only when a contrast is not estimable. For coverage and risk give whole-block intervals, block-specific counts and the worst supported group. Report every system exceeding 10% risk. Do not present release-weighted pooling as a guarantee for a new block.

**Success criterion:** in each input-by-horizon group require positive eligibility and reports in all 20 test blocks, mean coverage and useful recovery each at least 10%, mean unsupported share at most 10%, and positive recovery gain with Holm-adjusted p below 0.05 and positive lower bound. Report the matched-count magnitude selector for each rule as a descriptive check. A group without releases cannot pass; risk stays undefined. Report each breach, including individual blocks above the target. Full support requires all nine groups. Some passing groups give partial support only; measurable risk breaches contradict the corresponding group claim. Undefined denominators or inadequate evidence are inconclusive, never a pass. A pooled gain does not change these judgments.

**Illustrations, interpretation and cost.** Show the same examples as E2 with pre-test decisions and reference signs. Plot risk versus coverage, marking silence explicitly; provide a heat map by physical input and horizon and a separate null panel. Reuse E2 convergence traces, not new training. No new regularizer or classification task. Report lost coverage, false releases and differences between groups. There are 60 grid rules per selection pool; E3 uses no new fits. Time the policy replay separately. On E1 data, show reference-path sensitivity and member agreement only. Never transfer a simulated sign error rate to a real macroeconomic input.

| Block | Input | Horizon | Policy | Eligible | Issued | Correct | Near zero | Opposite | Coverage | Recovery | Risk | Silent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | | | |

## Shared reporting and execution boundaries

The following empty table is required for each experiment, including negative and inconclusive decisions. Include convergence plots before significance and aggregate tables. Record training loss and validation metrics, timings, source hashes, configuration, software versions, seed IDs, failures and output hashes. No test-driven reallocation of budget. A missing first-release archive rules out a real-time claim. The six-country track cannot support post-pandemic conclusions. Synthetic held-out systems test only the declared simulator family.

| Experiment | Contrast | Unit | Test | Statistic | Raw p | Adjusted p | Correction | Effect | Confidence interval | n | Ties | Alpha | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | | | | |

Source lock: the current r08 document, not the earlier two-clock draft or the retired proposals, governs these hypotheses. The automatically reproduced appendix is restricted to the local data guidance. The operative study design, model equations by reference, hypothesis mapping and calendar above carry the active proposal explicitly. Archive the exact r08 hash with the final protocol.

The earlier five-country schedule is not pooled into the approved tracks. Policy rates and industrial production are excluded from the common comparison for lack of compatible support. No unrestricted hyperparameter search, extra calendar chosen by accuracy, substitution of a pilot result or automatic launch is permitted. The protocol does not authorize a remote host, training, publication of datasets or a submission.

## Method references and limits

No exact published benchmark or universal seed count was identified for these three matched calendars. Six paired fits are a design choice. The following sources motivate methods; none is a claim about performance on these data.

- [Chicago Fed Letter on unemployment nowcasting](https://www.chicagofed.org/publications/chicago-fed-letter/2025/506) [verified: 2026-12-13] motivates persistence and MAE, not the longer horizons here.
- [Forecast evaluation and scaling](https://otexts.com/fpp3/toolbox.html) [verified: 2026-12-13] and [rolling MASE](https://otext.robjhyndman.com/hyndsight/rolling_mase.html) [verified: 2026-12-13] inform the fixed training scale and rolling origins.
- [R forecast manual](https://cran.r-project.org/web/packages/forecast/refman/forecast.html) [verified: 2026-12-13] and [AutoReg](https://www.statsmodels.org/stable/generated/statsmodels.tsa.ar_model.AutoReg.html) [verified: 2026-12-13] distinguish the univariate references and explicit ARX.
- [MCS manual](https://cran.r-project.org/web/packages/MCS/MCS.pdf) [verified: 2026-12-13] documents the model confidence set and block resampling. [Holm adjustment](https://search.r-project.org/R/refmans/stats/help/p.adjust.html) [verified: 2026-12-13] addresses multiple testing.
- [Stable port-Hamiltonian networks, NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/48cf746df45ef6f74f53805136b4b348-Abstract-Conference.html) [verified: 2026-12-13] and [reference implementation](https://github.com/CPShub/sphnn-publication) [verified: 2026-12-13] are architectural precedents, not economic benchmarks.
- [SHAP, NeurIPS 2017](https://github.com/shap/shap) [verified: 2026-12-13] and [exact enumeration](https://shap.readthedocs.io/en/stable/example_notebooks/api_examples/explainers/Exact.html) [verified: 2026-12-13] motivate marginal contributions. The hierarchy is over output channels, not an Owen partition of features.
- [Laberge et al., JMLR 2023](https://www.jmlr.org/papers/v24/23-0149.html) [verified: 2026-12-13] motivates selective reporting under multiplicity. [Conformal risk control, ICLR 2024](https://openreview.net/pdf/482dcb57a6da0d60fce0a3b533b80bcbe99b03f6.pdf) [verified: 2026-12-13] is not a guarantee for a nonmonotone conditional reporting ratio.

## Reference Sources

### guidance/data-paper/r08-retrospective.md

\# Data guidance for r08: retrospective unemployment and controlled simulations

Local study documentation, 2026-12-13. This is not an external publication, a release calendar or an approved training split. Repository-relative paths below identify the sources. The claim authority is proposals/research-concept-hamiltonian-informed-neural-forecasting-of-unemployment-r08.md (SHA-256 68a4743bf204cf96f37393dbfca7c862986fc54f0fe1109071ef392abbaa620c). Earlier proposals and the archived flow guide do not define these tests.

\## Observational evidence

The target is a rate in percentage points of the labor force in a fixed source edition. Use datasets/panel-r08/panel.csv and datasets/panel-r08/temporal/{manifest.json,windows.csv,summary.csv,README.md}. Hash the inputs and reproduce the calendar audit before fitting. Never join on country and date alone. Use the exact series, period, price_column and cutoff named by each window. Preserve the source terms in datasets/panel-r08/README.md and the individual source directories.

The price_check variant is the proposed primary calendar. COL-M uses ILO BA_358, total sex and the archive's total age band. It is not a reconstruction of DANE first publications. The four-Q comparison uses Chile's national INE ENE calendar quarters, Colombia BA_358, North Macedonia BA_501 and Peru BX_375. The six-Q sensitivity adds Albania BA_480 and Mexico BA_463 from the same older ILO archive. Do not append newer editions. The country sets overlap; they are not independent replications. Bosnia and Herzegovina, Montenegro and Serbia remain outside these comparisons.

The primary input pair is year-on-year CPI change and local currency per US dollar. For Peru use the archived ILO CPI candidate only from 2013 Q1: the GEM series tracked metropolitan Lima in the audit. For Chile use the linked INE changes. Elsewhere use the panel's GEM-derived inflation. Quarterly inputs use the final month's annual price change and the equal-weight mean of three available monthly FX averages. No zero fills, overlapping survey windows, treasury-rate substitutes or monthly copies of quarters. The absence of a historical vintage archive precludes real-time claims.

The approved basis uses 84 shared monthly dates, 17 shared quarterly dates for four countries and nine for six. These are calendar counts before model checks. No track may silently lose a country, date or horizon. The scenarios with delayed inputs are stress tests. Do not pool them with the primary calendar or treat a non-overlapping subset as independent. Resolve outstanding geographic, survey and frequency questions or explicitly restrict interpretation to the named archived series.

\## Evidence boundary

Only a simulator supplies reference mechanism signs. The development series in datasets/ph-forecast-toy-poc/ is not a confirmatory sample. Use independent training, calibration and test systems, preserve groups and distinguish opposing signs from near-zero effects. The fine interaction and the internal sum are different quantities. Never count withheld cases as correct, transfer a synthetic risk threshold as an economic guarantee, or use an observed forecast to establish a causal mechanism.

## Changes

**What:** Initial revision.

**Why:** First published version.
