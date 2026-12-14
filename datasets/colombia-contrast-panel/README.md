# Colombia contrast panel

A harmonized panel of labour-force-survey series for Colombia, the focal
country, and six contrast countries, broken down by sex, age, education
level and unemployment duration. Every value is one published source value:
nothing is interpolated, converted between frequencies or spliced across
sources. Break flags are kept as the sources publish them.

| Group | Countries | Frequency | Why |
| --- | --- | --- | --- |
| Focal | Colombia (COL) | monthly and quarterly | v03 primary track; all variable types monthly since 2001 |
| Similar pattern | Chile (CHL), Uruguay (URY), Dominican Republic (DOM) | monthly and quarterly | Latin American pattern, co-move with Colombia outside 2020-21 |
| Opposite pattern | Serbia (SRB), Montenegro (MNE), North Macedonia (MKD) | quarterly | persistent long-term unemployment (54-78% of the unemployed vs 18% in Colombia) |

The country screen (ILOSTAT, 2012Q1-2024Q4) is recorded in
`odd/tasks/colombia-contrast-panel.md`.

## Files

- `sources.py`: every request (indicator, countries, filters) and the code maps.
- `fetch.py`: downloads the snapshots into `raw/` (gzipped) and writes `raw/manifest.json`
  with URL, retrieval date and the SHA-256 of the uncompressed bytes. Network only here.
- `build.py`: reads `raw/` and writes `panel.csv.gz` (long format), `coverage.csv`,
  `breaks.csv` and `manifest.json`. Unknown codes and duplicate cells stop the build.
- `test_build.py`: `python3 -m unittest test_build` (run inside this folder).

Rebuild: `python3 fetch.py && python3 build.py`. A new fetch changes the
snapshot; commit it as a new vintage, never edit `raw/` by hand.

## Panel columns

`country, freq (M|Q), period (YYYY-MM | YYYY-Qn), provider (ilostat|eurostat), dataset,
source_series, variable, unit, sex (T|F|M), age, education, isced, duration, dur_scheme,
dur_lo_m, dur_hi_m, category, value, status, is_break, role (primary|crosscheck), raw_file, raw_key`.

`raw_key` is the CSV line (ILOSTAT) or the JSON-stat flat index (Eurostat) of the source value.

| Variable | Meaning | Source |
| --- | --- | --- |
| `une_rate` | unemployment rate, % (by sex and age; by sex, age and education when `education` is set) | ILOSTAT `UNE_DEAP_SEX_AGE_RT`, `UNE_DEAP_SEX_AGE_EDU_RT`; Eurostat `lfsq_urgaed` |
| `une_count` | unemployed, thousands (by duration when `duration` is set; by category when `category` is set) | ILOSTAT `UNE_TUNE_SEX_AGE_DUR_NB`, `UNE_TUNE_SEX_CAT_NB`; Eurostat `lfsq_ugad` |
| `lf_count` | labour force, thousands (denominators for group shares) | ILOSTAT `EAP_TEAP_SEX_AGE_NB`, `EAP_TEAP_SEX_AGE_EDU_NB`; Eurostat `lfsq_agaed` |
| `informal_rate` | informal employment rate, % | ILOSTAT `EMP_NIFL_SEX_RT` |
| `lu3_rate` | unemployment plus potential labour force, % | ILOSTAT `LUU_XLU3_SEX_RT` |
| `ltu_rate`, `ltu_share`, `vltu_*` | long-term (12+ months) and very long-term (24+) unemployment | Eurostat `une_ltu_q` |
| `vacancy_count`, `vacancy_rate` | job vacancies, industry and services (B-S) | Eurostat `jvs_q_nace2` (MKD only) |

Harmonization rules:

- **Age** keeps the native span: ILOSTAT uses 15+, 15-24 and 25+; Eurostat uses 15-74, 15-24 and 25-74. Do not mix them in one comparison.
- **Education** uses ILOSTAT's harmonized aggregate scheme (less than basic = ISCED 0, basic = 1-2, intermediate = 3-4, advanced = 5-8). Its ISCED-97 and ISCED-11 detail schemes are not requested. Eurostat's ED0-2 (`low`) spans less-than-basic plus basic.
- **Duration** keeps the native bands with month bounds. ILOSTAT has an `aggregate` scheme (<6, 6-12, 12+) and a `details` scheme (<1, 1-3, 3-6, 6-12, 12-24, 24+); Eurostat has nine bands up to 48+.
- **Role**: Eurostat series that duplicate an ILOSTAT series for the same country are `crosscheck`. Eurostat is `primary` for North Macedonia's duration (ILOSTAT has 24 quarters), for long-term unemployment rates and for vacancies.
- **Quarterly vs monthly**: for Colombia, each ILOSTAT quarter equals the mean of its three months (largest gap 0.005 points, 2014-2019). Do not count both as independent evidence.

## Coverage (total cells)

| Country | Rate | Education | Duration | Informality | Other |
| --- | --- | --- | --- | --- | --- |
| COL | M 2001-07..2026-09 | M 2001-07..2026-09 | M 2001-07..2026-09 | M 2006-04..2026-09 | LU3 and categories Q 2001..2026 |
| CHL | M 2010-02..2026-08 | M 2010-02..2026-08 | M 2010-02..2026-08 | M 2017-08..2026-08 | LU3 Q 2010..2026 |
| URY | M 1998-02..2026-06 | M 2001-01..2026-06 | M 2006-01..2026-06 | M 2006-01..2026-06 | LU3 Q 1998..2026 |
| DOM | M 2000-04..2026-06 (148 months; continuous from 2015) | M 2000-04..2026-06 | M 2015-01..2026-06 | M 2015-01..2026-06 | LU3 Q 2015..2026 |
| SRB | Q 2008-Q2..2026-Q1 | Q same | Q same; Eurostat 2010-Q2..2026-Q3 | Q 2008..2026 | Eurostat long-term rates 2010..2026 |
| MNE | Q 2010-Q1..2025-Q4 | Q 2011-Q1..2025-Q4 | Q 2011-Q1..2025-Q4 | none | Eurostat long-term rates 2011..2025 |
| MKD | Q 2004-Q1..2026-Q3 | Q 2005-Q1..2026-Q3 | Eurostat Q 2006-Q1..2026-Q3 | Q 2009..2026 | vacancies Q 2012-Q1..2025-Q4 |

## Known gaps and breaks

- **Colombia 2020**: duration and education are missing for March-May 2020, informality for March-July 2020. The gaps are kept. The headline rate is complete.
- **Breaks flagged by the sources**: COL 2007, 2010, 2022 (2018 sampling frame); CHL 2010, 2017, 2019-12/2020; DOM 2015, 2020; URY 2001, 2004, 2013, 2019, 2020, 2021; SRB 2014, 2021; MNE 2014, 2019, 2021 (Eurostat only); MKD 2006 (ILOSTAT), 2014 and 2021 (Eurostat). ILOSTAT does not flag every break Eurostat flags for the same country: use the union.
- **Release dates**: no source here gives first-release vintages. Any forecast evaluation on this panel is retrospective, not real time.
- **Bosnia and Herzegovina** is not included (quarterly series only from 2020-21).

## Not in this panel yet

- **Chile job-ad index (BCCh IALI)**: the page is behind bot protection; it needs a manual download or the central bank's API credentials.
- **Serbia registered vacancies and registration duration (NSZ)**: monthly PDF bulletins only; administrative counts are not comparable with survey unemployment.
- **Colombia registered vacancies (SPE)**: no public series confirmed.
- **Occupation or area sought, search method, sampling errors**: not in any harmonized source. For Colombia they would come from the GEIH microdata (DANE), whose variable names have not yet been verified here.
- Uruguay, the Dominican Republic and Montenegro have no vacancy series found.

## Colombia checks

- ILOSTAT monthly Colombia is a **single-month** estimate, not a moving quarter: quarters equal the mean of their months and month-to-month changes show no smoothing (lag-1 autocorrelation of changes -0.07, 2014-2019).
- 2019 annual rate: ILOSTAT 15+ mean of months 10.29%; OECD infra-annual 10.37%; OECD annual LFS 15-74 10.95%. The gap is consistent with different population weights (DANE reweighted the series to the 2018 census), but that cause is **not confirmed**.

## Sources and terms

- ILOSTAT data API, <https://rplumber.ilo.org/data/indicator/>; terms at <https://ilostat.ilo.org/>.
- Eurostat dissemination API, <https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/>; reuse under the Eurostat copyright notice with acknowledgement of the source.
- Retrieval date and checksums: `raw/manifest.json`.
