# r08 coverage supplement — five provisional countries, still eight common origins

**Retrospective feasibility only.** This supplement leaves the [original
reconstruction](../README.md), release-date gate, study calendar and model
untouched. No fitted scores, historical availability claims or new protocol.
All nine countries remain in the audit. The new sources add observations,
not independent replications of previously observed country-periods.

## What changes on the original 2019–2024 origin grid

Albania adds one candidate to Chile, Colombia, North Macedonia and Peru.
The [matched grid](quarterly_grid.csv) contains 28 quarters per country,
2015 Q1–2021 Q4, including history and targets. The [origin map](common_quarterly.csv)
has 135 country-origin-horizon links rather than 108. They correspond to
10 common dates at two quarters, nine at three and eight at four. The
intersection across horizons is 2019 Q1–2020 Q4, still **eight dates**,
including the pandemic. This is a 25% increase in country links, not in
time support. No monthly country is added. No joint real-time origin
has been verified.

The common comparison retains the earlier four series and uses the new
Albanian edition for its entire contribution. Never append one release to
another. The source-concordance check for Albania found 20 overlapping
quarters, all within 0.001 percentage points of ILO BA_480. That is not
proof of national comparability. [INSTAT's quality report](https://www.instat.gov.al/media/12469/38labour-force-survey_esqrs_final_en.pdf)
documents the national quarterly survey from 2012 through at least 2022 Q1;
the actual five-country comparison ends in 2021 Q4. The
[census revision](https://www.instat.gov.al/media/14995/lfs-q4-2024.pdf)
affects estimates from 2023 Q1. We conservatively reset at that quarter.
Even truncating the Albanian series at 2022 Q1 leaves 11/10/9 individual
origins, enough for the same matched dates.

### Native-window screen

All counts below are numbers of origin dates, not numbers of raw rows.
As in the prior screen, require 16 consecutive quarters or 48 consecutive
months to the origin, complete targets through the horizon, and inflation
and period-average exchange rates for the minimum history. The descriptive
threshold is 8 dates per quarterly horizon and 24 per monthly horizon.
The proposed monthly inference threshold of 48 dates remains unmet.

| ISO | Quarterly support previously → with supplement, 2 / 3 / 4 quarters | Disposition |
|---|---|---|
| ALB | 2/1/0 → 14/13/12 | New candidate; use one new edition with a 2023 safeguard. |
| BIH | 0/0/0 → 1/1/1 | Survey redesign in 2021 and short post-break history. |
| CHL | 24/24/24 → unchanged | Keep national INE calendar quarters. Rolling labels are not monthly point targets. |
| COL | 10/9/8 → unchanged | Keep the original BA_358 track; the 2022 boundary still binds. Monthly: 30/27/24. |
| MEX | 3/2/1 → 6/5/4 | Do not bridge the 2020 survey changes. Monthly: 0/0/0 → 7/7/7, still insufficient. |
| MKD | 14/13/12 → unchanged | Retain the authority's 2023 safeguard. |
| MNE | 0/0/0 → unchanged | Retain the revised MONSTAT series. No confirmed monthly-average FX. |
| PER | 10/9/8 → unchanged | Retain BX_375 under review. New quarterly series starts in 2022; do not join to earlier surveys. |
| SRB | 0/0/0 → unchanged | Target-only candidate dates rise from 6/5/4 to 7/6/5. FX still unverified. |

The five-country design inherits the definition checks on the first four
countries, especially Colombia's survey frame and Peru's CPI geography.
The new edition does not establish an original survey code or per-period
publication date. Its A and B flags are retained verbatim. We treat B as
a conservative segmentation barrier for this screen, not as an assertion
about what every flag means. Extra national breaks are independent of those
flags. The indicator labels do not certify seasonal adjustment. Consult
[the source inventory](../../e0-ilo-zenodo/README.md) and the
[r08 design brief](../../labor-panel-pa-balkans/V4C_DESIGN.md).

## Earlier-origin sensitivity — outside the approved calendar

The [separate sensitivity](early_sensitivity.csv) allows origins from
2014 rather than 2019, with the same history lengths, series boundaries,
covariate completeness and final cutoff. It uses **only the old source
editions**, including BA_480 for Albania. It does not extend them with
newer values. This is a post-audit design option, not a replacement test.

| Track | Countries | Dates at 6 / 9 / 12 months | Shared across horizons |
|---|---|---|---|
| COL-M | Colombia | 90 / 87 / 84 | Jan 2014–Dec 2020 |
| four-Q | Chile, Colombia, North Macedonia, Peru | 27 / 26 / 25 | 2014 Q4–2020 Q4 |
| six-Q | Same four plus Albania and Mexico | 15 / 14 / 13 | 2015 Q4–2018 Q4 |

The six-country track has only pre-pandemic targets (through 2019 Q4).
It cannot establish post-pandemic transfer. A larger grid is not automatic
eligibility: the original series definitions and vintage limitations still
apply. Freeze any alternative evaluation window before viewing losses.

## Source and replication notes

- [Additional unemployment](additional_series.csv): 1,170 observations,
  830 monthly labels and 340 quarterly labels. Statistics of the World
  (2026), [open high-frequency series, 2026-11-20](https://doi.org/10.5281/zenodo.24486853),
  source ILOSTAT, International Labour Organization, CC BY 4.0. We selected
  the nine countries, normalized period labels, added screening flags
  and joined reference-period inputs. Original row numbers, license evidence
  and checksums are in [the filtered archive](../../e0-ilo-zenodo/README.md).
  Historical sparse monthly labels, Chilean overlapping windows, Peru's
  mixed scope and the superseded Montenegro series stay diagnostic.
- [Overlap](overlap.csv) compares exact country-periods with older ILO
  series, not with the legacy interpolated panel. Differences in overlapping
  Mexican monthly values reach 0.177 percentage points; only one edition
  can contribute to any given country track.
- [FX checks](fx_checks.csv): 2,184 monthly records from FAO, FAOSTAT
  Exchange rates, 2026, CC BY 4.0, accessed 2026-12-13 UTC. The
  [official catalogue](https://data.fao.org/catalog/iso/d247b19f-e165-4f71-818a-45f4ca791b85)
  establishes units and frequency, not the within-month statistic. We
  compare with GEM without replacing any value. Use EUR only for Montenegro;
  see [FAO extract and credit](../../e0-fao-fx/README.md). No endorsement
  by the providers is implied. Preserve the original INE share-alike and
  other terms in the [base attribution notes](../README.md).
- [New support](new_support.csv) and [new windows](new_windows.csv)
  describe each new edition independently. A numeric pass is a review
  candidate, not a validated sample. [Manifest](manifest.json) records
  frozen input and output hashes. The original country results are not
  overwritten.

From the parent directory run `python3 -B -m unittest discover -s .`,
then `python3 -B expand.py`. The offline build reads the original licensed
extracts and the new ones, checks their provenance and preserves separate
editions. No training, data uploads or end-of-period FX substitution.
