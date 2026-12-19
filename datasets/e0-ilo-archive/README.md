# ILOSTAT via DBnomics — archived observations, not current releases

Source: International Labour Organization (ILO), ILOSTAT, redistributed by DBnomics. These public ILO statistical tables and their reference metadata are covered by [ILO's Data terms](https://www.ilo.org/rights-and-permissions), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [DBnomics terms](https://docs.db.nomics.world/legal-terms/) retain source-provider terms for the data and separately license the DBnomics aggregate database under [ODbL](https://opendatacommons.org/licenses/odbl/1-0/). The registry decision concerns the ILO content, not relicensing DBnomics' compilation. No microdata. This independent extraction selected series, renamed fields, decoded labels and reshaped observations; no provider endorsement is implied.

## Vintage evidence

| ILO indicator | DBnomics dataset retrieval | Evidence after 3 May 2023 |
|---|---|---|
| [Unemployment by sex and age](https://db.nomics.world/ILO/UNE_DEAP_SEX_AGE_RT) | 2024-02-20 | [Chile, September 2023](https://db.nomics.world/ILO/UNE_DEAP_SEX_AGE_RT/CHL.BA_460.AGE_10YRBANDS_TOTAL.SEX_T.M), 9.292% |
| [Consumer price change](https://db.nomics.world/ILO/CPI_NCYR_COI_RT) | 2023-11-07 | [Colombia, September 2023](https://db.nomics.world/ILO/CPI_NCYR_COI_RT/COL.GA_360.COI_COICOP_CP01T12.M), 10.99% |

Both tables contain observed survey or price reference periods after the ILO licensing cutoff, independent of the archive timestamp. Older observations belong to these archived editions, not separately retrieved historical editions. The coverage windows differ. Exact ILO publication dates and first national release dates were not supplied. The archive does not cover 2024 or 2025 observations. Do not treat index dates or period starts as first releases, or use this extract to backfill later releases without a comparability review.

## Files and interpretation

- `sources.json` records exact public API requests, local retrieval timestamps in UTC and SHA-256 of the original JSON payloads in `raw/`. Each file includes provider, dataset (including index timestamp and directory hash), dimensions, source labels and observations. No direct ILO bulk response was used.
- `observations.csv`: 1,273 unemployment and 3,050 CPI observations. Use `indicator`, `series_code` and native `period` as the key. Within the corresponding JSON file, find the series in `series.docs` by code, then use the zero-based `source_index` on its observation arrays. Never combine the two frequencies as independent measurements. A monthly label does not certify a single-month survey window.
- Unemployment is percent, both sexes (`SEX_T`), one total age category (`AGE_10YRBANDS_TOTAL`). No ages were summed. Peru's urban BA_1532 and national BA_16208 remain separate from each other and from household survey BX_375. Geographic scope is only assigned from explicit source qualifiers. Other source names alone do not confirm coverage, even when a survey title contains “National”. The CPI series is the general COICOP 2012 household consumption category (`COI_COICOP_CP01T12`), year-on-year percent, not price levels.
- `obs_status`: B = source-marked break, including at some series starts; unflagged = empty status in a supplied vector; not_provided = status vector absent, not evidence that a series has no breaks. The archive does not establish that all original source notes survived redistribution.
- `coverage.csv` lists all 27 source/frequency combinations, first and last observations, 26 break flags and exact internal calendar gaps. An absent slot may reflect a different reporting schedule. No gap filling, aggregation, splicing, seasonal transformation or harmonization was applied. Native QC checks the rows present, not continuity.
