# Temporal depth audit — r08

**Decision for deliberation, 2026-12-13.** Prioritize the Colombian monthly
track as a retrospective feasibility study of a specified ILO series, not a
replication of the national headline. Use the four-country quarterly track
as a descriptive comparison. Neither the earlier evaluation start nor the
alternative price series is a change to the active proposal or a registered
test. No model was trained. No joint first-release calendar was established.

## What survives

The unit below is an origin date shared by every country in a track and by
all three horizons. Counting a separate row per country, horizon, fit or
seed would inflate temporal support. Column entries for delayed inputs are
stress tests, not measured national publication lags.

| Track | Original | Price check | Delay 1 | Delay 2 | Targets before 2020 | Non-overlapping, price check |
|---|---:|---:|---:|---:|---:|---:|
| Colombia, monthly, earlier origins | 84 | 84 | 84 | 83 | 60 | 7 |
| Chile, Colombia, North Macedonia, Peru, quarterly, earlier origins | 25 | 17 | 16 | 15 | 9 | 5 |
| Same four plus Albania and Mexico, quarterly, earlier origins | 13 | 9 | 8 | 7 | 9 | 3 |
| Same four plus Albania, quarterly, original 2019–2024 grid | 8 | 8 | 8 | 7 | 0 | 2 |

The first three rows retain the exact series in the [earlier-origin
sensitivity](../expanded/early_sensitivity.csv), not a blend of editions.
The last row retains the [five-country comparison](../expanded/common_quarterly.csv).
These are alternatives, not extra independent replications.

- **Price check:** keep the frozen histories except for Peru. Substitute
  the existing ILO year-on-year CPI candidate throughout its window,
  starting no earlier than 2013 Q1. No joining to GEM before this date.
  This is a sensitivity check, not a certification of national geography.
- **Delay 1/2:** repeat the price check, moving the entire information
  cutoff back one or two native periods, with the target still at origin
  plus 6/9/12 months. Only earlier data can supply the required 48 months
  or 16 quarters. Missing values and intervening breaks still disqualify
  the entire matched date. This is not a vintage reconstruction.
- **Targets before 2020:** price check with all target dates before January
  2020. This isolates a different evaluation period, not the causal effect
  of the pandemic. The five-country grid loses all common 12-month dates.
- **Non-overlapping:** greedily select the earliest available origin, then
  advance by at least the longest horizon plus the assumed delay. This is
  a maximum-cardinality subset of equal-length, disjoint forward intervals.
  It does not estimate an effective sample size. Shared training histories,
  persistent shocks and cross-country dependence remain. Keep dense and
  spaced diagnostics distinct; do not use an independent-observation test.

| Price-check track | 6 months | 9 months | 12 months | Common first–last origin |
|---|---:|---:|---:|---|
| Colombia | 90 | 87 | 84 | Jan 2014–Dec 2020 |
| Four countries | 19 | 18 | 17 | 2016 Q4–2020 Q4 |
| Six countries | 11 | 10 | 9 | 2016 Q4–2018 Q4 |
| Five countries | 10 | 9 | 8 | 2019 Q1–2020 Q4 |

At two quarters of delay, the five- and six-country tracks fall below
the proposed minimum of eight common quarterly dates. The four-country
track retains 15. The six-country sensitivity cannot measure pandemic or
post-pandemic transfer: its last target is 2019 Q4. The Colombian and
four-country tracks end by 2021, before the Colombian 2022 frame boundary.
Only the earlier Colombian calendar passes the proposed monthly count
threshold for inference, which is necessary but not sufficient for power.

## Why the Peru correction matters

The [INEI national CPI methodology](https://www.inei.gob.pe/media/MenuRecursivo/metodologias/metodologia-ipcn_base-dic-2011-web_12-09-2013.pdf#page=7)
uses December 2011 as base and starts monthly publication in January 2012.
Use 2013 Q1 as the first full calendar-quarter endpoint whose prior-year
month is also in that publication window. Sixteen consecutive quarterly
inputs therefore first end in 2016 Q4.

We compared the March, June, September and December year-on-year rates
in the stored ILO and GEM series with INEI's national Table 5 in the
[2014 bulletin](https://www.inei.gob.pe/media/MenuRecursivo/boletines/informe-tecnico-n01_precios-dic2014.pdf#page=30)
for 2013–2014, the [2018 bulletin](https://www1.inei.gob.pe/media/MenuRecursivo/boletines/01-informe-tecnico-n01_precios-dic2018.pdf#page=31)
for 2015–2017, and the [2021 bulletin](https://www.inei.gob.pe/media/principales_indicadores/01-informe-tecnico-variacion-de-precios-dic-2021.pdf#page=31)
for 2018–2021. Compare the annual column, not monthly or cumulative change.
Round to hundredths of a percentage point before comparing. These are
validation checks on public tables, not additional data used for fitting.

| Official comparator | Quarter ends | ILO exact / within 0.01 pp | GEM exact / within 0.01 pp |
|---|---:|---:|---:|
| National, 2013–2021 | 36 | 24 / 36 | 0 / 0 |
| Metropolitan Lima, 2018–2021, table 4 of the 2021 bulletin | 16 | 0 / 0 | 16 / 16 |

Do not label the candidate GEM values as Peru's national CPI. The match
to Lima is numerical, not a verified crosswalk to the original supplier.
ILO's maximum rounded discrepancy from the reviewed national quarter ends
was 0.01 pp. This does not authenticate other months, prior releases or
historical vintages. No original panel value was overwritten.

## Target and publication checks

**Colombia.** The [ILO survey catalogue](https://webapps.ilo.org/surveyLib/index.php/catalog/7255)
and [DANE GEIH methodology](https://microdatos.dane.gov.co/index.php/catalog/782/study-description)
describe the survey, not a verified identifier match to the archived
BA_358 vintage. The following examples exceed rounding error.

| Reference | BA_358 (%) | National release (%) | Publication |
|---|---:|---:|---|
| April 2020 | 18.297 | 19.8 | [DANE, 2020-05-29](https://www.dane.gov.co/files/investigaciones/boletines/ech/ech/CP_empleo_abr_20.pdf) |
| 2020 Q2 | 19.231 | 20.3 | [DANE, 2020-07-30](https://www.dane.gov.co/files/investigaciones/boletines/ech/ech/CP_empleo_jun_20.pdf#page=6) |
| December 2020 | 13.160 | 13.4 | [DANE, 2021-01-29](https://www.dane.gov.co/files/investigaciones/boletines/ech/ech/CP_empleo_dic_20.pdf) |
| 2021 Q4 | 12.448 | 11.2 | [DANE, 2022-01-31](https://www.dane.gov.co/files/investigaciones/boletines/ech/ech/CP_empleo_dic_21.pdf#page=6) |

The [pandemic fieldwork changes](https://www.dane.gov.co/files/investigaciones/boletines/ech/ech/CP_ajustesmetodologicos_covid19_mar_20.pdf)
and redesign merit sensitivity checks. Do not assign a bulletin date to
an unmatched ILO value. Comparing quarterly and monthly versions of the
same survey is not independent replication.

**Peru.** The archived BX_375 unemployment rates for 2019, 2020 and 2021
Q2 are 3.274%, 10.680% and 5.017%. The [INEI August 2021 bulletin](https://www.inei.gob.pe/media/MenuRecursivo/boletines/03-informe-tecnico-empleo-nacional-abr-may-jun-2021.pdf#page=26)
reports 3.6%, 9.3% and 5.5% respectively. The [earlier bulletin](https://www1.inei.gob.pe/media/MenuRecursivo/boletines/03-informe-tecnico-n03_empleo-nacional-abr-may-jun-2020.pdf#page=23)
gave 8.8% for 2020 Q2. [ENAHO fieldwork](https://www.inei.gob.pe/media/difusion/cide4/files/basic-html/page25.html)
also changed during 2020. Different definitions or revisions are plausible,
not identified causes. Even if the price check passes, the employment
series remains subject to review.

**Remaining screens.** Keep Chile's non-overlapping national ENE windows,
North Macedonia's pre-2023 series, Albania's older BA_480 in the six-country
track and Mexico's pre-2020-break targets. The five-country track uses
the newer Albanian edition instead. See the [base audit](../README.md) and
[supplement](../expanded/README.md) for series-specific restrictions,
attribution and licenses. No series with a different geography is backfilled.

## Decision before training

Choose the estimand explicitly. A retrospective ILO-based study cannot be
described as predicting the first national releases. For that stronger claim
obtain matched national vintage histories and publication calendars for
both targets and predictors, then rebuild eligibility. Do not infer actual
release availability from the delay scenarios. No claim of sign recovery on
observed economic data is possible without independent reference mechanisms.

The [summary](summary.csv) counts dates per horizon before intersection.
[Windows](windows.csv) includes only dates common to all three horizons,
with the cutoff, input history, reference target and driver column.
It is an audit index, not a train/test split. Join the named series and
period in the [panel](../panel.csv) or the [supplement](../expanded/additional_series.csv).
The [manifest](manifest.json) identifies all source series and hashes.
Reproduce the calendar checks from the parent folder with
`python3 -B -m unittest -v test_audit_time` and `python3 -B audit_time.py`.
These commands reproduce the calendar calculations, not the manual reading
of the national publications. No network access or model fitting is needed.

## Enrollment check for protocol v01

`python3 -B enroll.py` (tests: `python3 -B -m unittest -v test_enroll`) runs
the enrollment check of the experiments protocol v01 on the `price_check`
variant of the COL-M, four-Q and six-Q tracks. It verifies the two locked
SHA-256 values, then records one decision per track, country and check in
[enrollment/checks.csv](enrollment/checks.csv): series identifier, survey
window, age and sex scope, geographic scope, adjustment and revision,
CPI definition, source terms, nonmissing inputs, Chilean target quarters,
break flags (panel flags and the archived ILO `OBSV_STATUS`) and the
pre-2020 target rule. [enrollment/keys.csv](enrollment/keys.csv) freezes
the 618 scenario, country, origin and horizon keys.
[enrollment/exclusions.csv](enrollment/exclusions.csv) is the exclusion
ledger; it lists every failed check and is archived even when empty.

Result on 2026-12-13: 88 pass, 0 fail, 3 not applicable, 20 limitations;
no track is blocked. The limitations are recorded, not resolved: for every
ILO series the geographic scope is `not_confirmed` (the archive assigns
scope only from explicit source qualifiers) and the seasonal-adjustment
state is not certified (no archived observation in any window carries the
ILO `A` status, which does not prove the series is unadjusted). The Chilean
ENE extract does not record the age bound of its labour force. These limits
qualify what the tracks describe; they are not a national-headline match.
No model was fitted.
