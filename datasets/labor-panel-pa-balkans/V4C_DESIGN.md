# Nine-country unemployment forecasting: eligibility and proposed evaluation

Discussion draft, 2026-12-12. This is a data audit and design brief for
the proposed r08. It is not a published protocol, a preregistration, or
authorization to fit a model. [r07](../../proposals/research-concept-hamiltonian-informed-neural-forecasting-of-unemployment-r07.md)
remains the managed base. No panel losses have been calculated.

## Decision required before enrollment

Audit all nine countries; do not predeclare nine eligible monthly series.
The [panel](panel_mensual_2005_2026.csv) is a search index for source
recovery, not an as-of dataset. SHA-256:
e232f98832fe858f2b0a7244a9dc65f63cb351d02bba95ac461da9437ea6fe91.
The [dictionary](diccionario_variables.csv) describes intended frequency.
The [source notebook](../../inputs/tesis-phd/notebooks/Verificacion_Objetivos_1_2_3_Tesis.ipynb)
expands quarterly values to three months (lines 243–271, 309–318, 351–407)
and allows derived unemployment values (576–609). The export lacks a
row-level source, native frequency, derivation flag, release and vintage.
Repeated triples are a warning, not a frequency classifier. Neither an
unverified value nor a quarterly duplicate counts as a monthly truth.

### Nominal inventory, not experiment results

Count numeric entries in `desempleo_mensual_pct`, not effective unemployment.
For each calendar month from January 2019 to December 2024 inclusive, count
it as a nominal origin at each horizon if at least 48 nonempty target rows
exist through that month and the corresponding future target is nonempty.
Count driver values at the origin independently of the target filter.
All counts precede release, frequency, definition and continuity checks.

| ISO | Numeric targets and span | Nominal origins 6 / 9 / 12 | Inflation / rate / production / FX out of 72 | All four | Audit priority |
|---|---|---|---|---:|---|
| COL | 235; 2005-01 to 2025-01 | 67 / 64 / 61 | 72 / 72 / 9 / 72 | 9 | Recover original releases; six internal missing months |
| CHL | 241; 2005-01 to 2025-01 | 67 / 64 / 61 | 72 / 72 / 29 / 72 | 29 | Check rolling survey windows before assigning frequency |
| MEX | 243; 2005-01 to 2025-03 | 69 / 66 / 63 | 72 / 72 / 34 / 72 | 34 | Separate INEGI first-release check from final series |
| PER | 240; 2005-01 to 2024-12 | 66 / 63 / 60 | 72 / 52 / 0 / 72 | 0 | Verify geography, reference window and rate definition; no production series |
| ALB | 228; 2005-01 to 2023-12 | 54 / 51 / 48 | 72 / 72 / 36 / 72 | 36 | Audit quarterly source first |
| BIH | 78; 2018-01 to 2024-06 | 25 / 22 / 19 | 72 / 72 / 60 / 72 | 60 | Check frequency breaks and short history |
| MKD | 240; 2005-01 to 2024-12 | 66 / 63 / 60 | 72 / 72 / 72 / 72 | 72 | Audit quarterly source first |
| MNE | 168; 2010-01 to 2023-12 | 54 / 51 / 48 | 72 / 72 / 72 / 72 | 72 | Audit quarterly source first |
| SRB | 168; 2008-04 to 2024-12 | 66 / 63 / 60 | 72 / 72 / 72 / 72 | 72 | Verify gaps and quarterly source first |

The 48-row screen is a feasibility count only, not an admissibility rule.
For BIH it first passes in December 2021. Complete quarters with identical
target triples during 2019–2025: ALB 20/20, MKD 24/24, MNE 20/20, SRB 24/24,
BIH 8/22 and MEX 6/25. The other three have none. Strict eligible counts
are **unknown**, not zero. The [INEGI archive](mexico-inegi-first-release-rates-2026-extension.json)
contains 33 national first releases, February 2024 through October 2026;
it cannot supply 48 dated training observations or verify other inputs.
Keep the [existing Mexico baseline](MEXICO_REFERENCE_BASELINE.md) separate.

### E0. Source and clock gate

Before performance analysis, build a manifest with ISO, original series ID,
source URL, target concept, age, geography, adjustment, unit, reference
start/end, calendar frequency, release timestamp, vintage, value, method,
direct/derived flag, break flags, licensing status and source hash.
Check data against the original authorities, not repeated-value heuristics.
Quarantine unresolved values. Publish an exclusion reason for every failed
country × series × horizon and freeze eligible origin IDs before fitting.

- **Monthly primary:** verified monthly national rates only. Report rolling
  three-month survey windows as a distinct estimand, not as a monthly point
  measurement. Use actual month-end information sets and targets 6, 9 and
  12 calendar months later. Require 48 distinct consecutive prior monthly
  targets and at least 24 matched test origins per horizon for inclusion
  in the descriptive monthly comparison.
- **Quarterly comparison:** use a comparable official quarterly rate once,
  or construct one from original compatible unemployment and labor-force
  counts across nonoverlapping months as the ratio of sums, not a simple
  mean of rates. Never aggregate replicated quarterly rows. Quarter-end
  origins, targets 2, 3 and 4 quarters ahead; require 16 consecutive
  training quarters and 8 matched test quarters per horizon for descriptive
  reporting. Keep loss scales separate. Neither track rescues a failed
  claim on the other. A nine-country result requires all nine in that track.
- **Release evidence:** in the dated track every value and training label
  must have been published by the origin. Forecast from the last observed
  date through any release gap to the same target date for all methods.
  Use the first published target as the dated endpoint. Without historical
  vintages, evaluate only source-verified reference periods at a common
  frozen snapshot, separately labeled retrospective. Never backfill an
  origin with a later endpoint. Do not mix the two tracks. If only the
  retrospective track qualifies, real-time performance remains untested.
- **Inputs:** inflation and exchange rate are the only candidates present
  for all 72 origin rows in all nine countries. Check that price changes,
  currency units, reference windows and release lags are comparable. Use
  country-specific training transforms only. Treat the policy rate and
  industrial production as optional paired additions. Exclude substitute
  interest rates, incomparable adjustment regimes, unavailable or stale
  series, latent proxies and look-ahead interpolation. Freeze an admissible
  maximum age of one additional native period beyond the documented release
  schedule; a missing schedule blocks the dated track. A missing core input
  blocks the multivariate comparison, not a separate univariate benchmark.
  Do not replace an unavailable series by zeros. Use the last released
  input path for every exogenous arm, never realized future drivers.

## Proposed evaluation contract

**Dataset:** the audited subset of the nine-country panel just defined,
plus independently generated systems for the signed-mechanism tests.

**Validation scheme:** proposed test origins 2019-01 through 2024-12, or
2019Q1 through 2024Q4. Freeze dates and country roles without model scores.
Fit separately by country and frequency; expanding windows, monthly or
quarterly refits. Tune only on earlier rolling origins whose labels have
resolved by the current date. Purge training examples whose forecast
window overlaps unavailable labels. Fit scaling, selection and calibration
inside the applicable window. Use six common neural initialization seeds
801–806, one run per seed and specification. Average members for point
predictions. Seeds quantify fit instability, not independent countries.
Use one deterministic run for classical methods. The seed count and
support thresholds are design choices, not claimed field standards.

### Forecasting [exp:E1] — H1 [tests:E1]

Core. Vary only the latent core between pH, an unstructured network and a
generic stable neural ODE. Share history, decoder, loss, future inputs,
training schedule, numerical method where applicable, validation and tuning
budget; trainable counts within 5%. Fix one configuration per arm before
evaluation; any tuning requires a new nested and equally budgeted design.
Always report persistence, seasonal persistence, ETS, ARIMA and ARX, plus
NHITS as an optional neural reference. Run the driver extension on the
intersection of its eligible origins with the core arm, refitting both.
No selection of countries or horizons by model performance.

Primary loss: absolute error divided by the mean absolute seasonal difference
from the training sample (lag 12 or 4). Undefined scale: report MAE in
percentage points, mark MASE unavailable; no epsilon substitution. Average
over origins per country and horizon, then weight horizons and countries
equally. Report signed paired differences, MAE, interval coverage at 80%
and 95%, finite interval scores, unbounded/empty frequencies and CRPS.
Update calibration only when labels are released. Record failed fits rather
than removing unfavorable origins for one method.

Inference is conditional on a common calendar. Primary monthly comparison:
use a 90% model confidence set on matched origin losses over the three
core neural arms; preserve all methods, countries and horizons together
in 10,000 calendar-block bootstrap draws, mean block length 12 months.
Report 95% paired intervals, and Holm-adjusted one-sided loss contrasts
against both controls at family alpha 0.05. Do not treat overlapping forecasts
as independent. Require at least 48 common monthly test origins for this
test; report block-length sensitivity at 6 and 18 months. Short panels,
quarterly tracks and separate regime breakdowns are descriptive, not a
second test. Small effective samples limit inference even beyond this gate.
Supported only if pH has lower loss, excludes both controls from the set
while remaining in it, and passes both adjusted contrasts. One clear win
is partial; clear losses are negative; insufficient support or imprecise
differences are inconclusive. Neural wins do not establish an advantage
over persistence or classical forecasts.

### Resolution [exp:E2] — H2 [tests:E2]

Core synthetic test. Reserve 20 new independent training blocks with
six fits each, 12 calibration and 12 test systems per block. Proposed
block bases 60000 + 1000b for b = 0,...,19; use v4b.7 disjoint offsets.
Freeze new parameter draws and a held-out representation family before
generation. Include known nulls, rotated inputs and controls with fixed
energy and structure. Never reuse v4b.2–7 outcomes as confirmation.
Check numerical closure separately. On the same fine abstentions compare
the signed within-fit sum and consensus against the magnitude-ranked
internal mean, using the same reporting count per system and driver.
Measure unsupported share and correct recovery, conditional on explicit
admissible representations. Unknown signs are not true zeros. A benefit
requires a positive paired reduction in unsupported share and at least
50% useful recovery. Zero reporting is inconclusive, not success.

### Reporting risk [exp:E3] — H3 [tests:E3]

Core synthetic test on the same independent blocks, no additional fitting.
Compare unanimity, pooled and by-input calibration on identical abstentions.
Freeze the candidate grid and support screen from the v4b.7 design. Report
every input × horizon separately; do not retroactively fit a horizon rule.
An input-specific reporting claim requires at least 10% useful recovery,
at most 10% unsupported share, and nonzero releases in every independent
block for that group. A claim of improved recovery additionally requires
a positive paired gain over unanimity. Silence blocks a pass; distinguish
silence, wrong material signs and near-zero references.

For E2 and E3 use paired whole-training-block differences, 10,000 block
bootstrap replicates for 95% intervals and exact paired sign tests for
directional median improvements, dropping ties and reporting their count.
Use Holm at 0.05 over the primary E2 comparison and the nine active
input-by-horizon E3 contrasts. A pass in only some settings is partial;
a measured threshold breach is negative, and absent support or unresolved
uncertainty is inconclusive. Separate empirical targets from statistical
superiority. On real data report only release frequency, disagreement
across fits and sensitivity to reference paths. Never claim to measure
sign error from unobserved economic mechanisms.

## Reports, costs and boundaries

First show the earliest and latest eligible origin per country, not the
best forecasts. Plot history, targets, controls and calibrated bands from
six members plus resolved calibration residuals. Include latent energy,
discrete balance residual, signed SHAP at each resolution and withheld
cases. Show corresponding synthetic paths with reference contributions.
Plot loss terms and totals by epoch as mean ± SD across seeds. No
classification or embedding figure applies to these continuous outcomes.

| ISO | Track | Source | Native frequency | Releases | Eligible origins | Exclusion |
|---|---|---|---|---|---|---|
| | | | | | | |

| ISO | Origin | Horizon | Arm | MASE | MAE (pp) | Coverage | Interval score | CRPS | Failures |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

| Driver | Horizon | Rule | Eligible | Reported | Correct | Opposite | Near zero | Silent blocks |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

| Contrast | Unit | Test | Statistic | Raw p | Adjusted p | Correction | Effect | CI | n | Alpha |
|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | |

Compute envelope, not authorization: E0 metadata only. For one common
input specification and vintage track, at most 9 × (72 + 24) × 3 × 6 =
15,552 outer neural fits before eligibility cuts, excluding internal
validation, optional models and extensions. A second complete specification
would double that bound. E2 and E3 share 120 fits; scaling the v4b.7 pilot
linearly suggests about 12 CPU minutes only if simulation cost is unchanged.
No measured panel runtime is available. Require a separate timing probe
and placement decision before launch. No remote authorization is implied.

## Evidence and outstanding gates

The following are method or source references, not evidence that all
countries have suitable releases. No directly matching nine-country
benchmark or standard seed count was verified. Country-specific source
recovery, release metadata, version pins and a support/power assessment
remain open. The following links were checked during design:

- [ILO data facility](https://ilostat.ilo.org/data/bulk/) [verified: 2026-12-12] and
  [Eurostat quarterly unemployment](https://ec.europa.eu/eurostat/databrowser/view/UNE_RT_Q/default/table?lang=en) [verified: 2026-12-12] are candidate provenance sources.
- [Forecasting: Principles and Practice, forecasting toolbox](https://otexts.com/fpp3/toolbox.html) [verified: 2026-12-12] motivates rolling evaluation, simple forecasts and seasonal scaling.
- [Forecast package](https://github.com/robjhyndman/forecast) [verified: 2026-12-12] and
  [Hyndman and Khandakar, Journal of Statistical Software, 2008](https://www.jstatsoft.org/article/view/v027i03) [verified: 2026-12-12] provide implementation and method references for ETS and ARIMA. Use the same package's naive, seasonal naive and fixed-order regression with exogenous inputs as classical controls.
- [NHITS, AAAI 2023](https://ojs.aaai.org/index.php/AAAI/article/download/25854/25626) [verified: 2026-12-12] and
  [NeuralForecast](https://github.com/Nixtla/neuralforecast) [verified: 2026-12-12] provide an optional deep multi-horizon comparator.
- [Hansen, Lunde and Nason, Econometrica 2011](https://ideas.repec.org/a/ecm/emetrp/v79y2011i2p453-497.html) [verified: 2026-12-12] and
  [MCS implementation](https://cran.r-project.org/web/packages/MCS/index.html) [verified: 2026-12-12] motivate the set procedure. Synchronized panel resampling requires independent verification.
- The matched neural controls are study-defined ablations, not replications of a published baseline. See [local core definitions](../ph-forecast-toy-poc/models.py). Implementation parity for this panel is [pending-verification].
