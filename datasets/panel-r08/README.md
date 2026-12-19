# r08 — reconstructed retrospective unemployment panel

**Decision:** nine candidate countries have source-specific observations.
Four have enough *numerical* support for a common quarterly comparison:
Chile, Colombia, North Macedonia and Peru. Only Colombia reaches the monthly
screen, and it does not reach the prespecified 48 common monthly origins
for inference. No country has a verified joint first-release calendar here.
This is not authorization to fit models or evidence of forecast accuracy.

The reconstruction is independent of the [legacy E0 audit](../labor-panel-pa-balkans/e0/REPORT.md).
Neither the legacy panel nor its imputed series enter the build. The
[design brief](../labor-panel-pa-balkans/V4C_DESIGN.md) governs the support
screen, not a fitted benchmark. Source snapshots were obtained on December
12, 2026 in Bogotá. They have different underlying editions.

## How to read the tables

- [panel.csv](panel.csv): 2,665 source-specific unemployment rows, 25 series.
  Key: **series + period**, not country + date. There are 84 national
  candidate rows, 702 requiring definition review, 1,592 diagnostic rows
  and 287 excluded urban observations. Do not pool these as independent
  targets. Blank release dates mean unknown. For diagnostic rows the
  calendar bounds describe labels only, not certified survey windows.
- [signals.csv](signals.csv): 3,429 country-month records. Keep the original
  provider columns separate. Missing values are never zeros. Monthly
  inflation from the World Bank is derived from exactly 12-month-separated
  CPI levels. Use the linked INE series for Chile and MONSTAT for Montenegro
  where available, without switching providers within a country. Other
  countries use GEM in the reference screen. ILO CPI is an independent
  comparison column, not an automatic substitute. No policy-rate proxy is
  included; the optional GEM industrial measure is in constant US dollars,
  not a policy rate or a national production index.
- [support.csv](support.csv): 75 series-by-horizon screens. A true
  `supported` flag means **enough candidate reference windows**, not verified
  comparability, a release-ordered split, or approved enrollment.
- [origins.csv](origins.csv): 273 provisional series-origin-horizon links,
  including series with too few windows. Filter by the matching support
  row and `core_complete`. Join the target via `series,target_period`.
  Features must never be read from that target row. Use the same series
  restricted to `history_start ... origin` for the minimum history check.
- [common_quarterly.csv](common_quarterly.csv): common dates for the four
  provisional countries, 108 country-origin-horizon links. These correspond
  to **10, 9 and 8 distinct dates**, respectively, not 108 independent
  repetitions. [manifest.json](manifest.json) records provenance and hashes.
  There are no dated origins and no model runs.

## Support on the 2019–2024 grid

Count a window only when it includes 48 consecutive monthly or 16 quarterly
target observations through the reference cutoff, with no gaps or intervening
break through the future target. A break begins a new segment. Require
inflation and FX for every period of that minimum input history, not the
forecast horizon. Quarterly inputs use the final month's year-on-year rate
and the equally weighted mean of all three monthly FX averages. This
engineering definition is provisional; it is not an official quarterly FX
series. Missing any of the three months leaves the quarterly FX missing.
No quarterly target is copied into monthly rows. No quarterly rate is
constructed by averaging monthly percentages.

| Country | Target series considered | Core windows, 6 / 9 / 12 months or 2 / 3 / 4 quarters | Decision |
|---|---|---:|---|
| Chile | INE ENE, national non-overlapping quarters | 24 / 24 / 24 | Candidate. Check comparability of weights and survey disruptions before enrollment. |
| Colombia | ILO BA_358, monthly | 30 / 27 / 24 | Review. Descriptive support only; verify national universe, adjustment and GEIH frame. |
| Colombia | ILO BA_358, quarterly | 10 / 9 / 8 | Review. Do not treat as independent of the monthly survey. |
| North Macedonia | ILO BA_501, quarterly | 14 / 13 / 12 | Review. Respect the national 2023 redesign. |
| Peru | ILO BX_375, quarterly | 10 / 9 / 8 | Review. Confirm geography and CPI definition. Do not append urban EPE or EPEN. |
| Mexico | ILO BA_463, quarterly | 3 / 2 / 1 | Insufficient. The monthly archive contains only 39 months. |
| Albania | ILO BA_480, quarterly | 2 / 1 / 0 | Archive ends in 2019 Q4. |
| Bosnia and Herzegovina | ILO BA_493, quarterly | 0 / 0 / 0 | Only 15 periods before accounting for breaks. |
| Montenegro | MONSTAT, revised quarterly | 0 / 0 / 0 | One target window per horizon; FX missing. Do not append older, unrevised data. |
| Serbia | ILO BA_467, quarterly | 0 / 0 / 0 | 6 / 5 / 4 target-only windows; FX missing. |

The monthly descriptive threshold is 24 per horizon; the quarterly one is
8. Market releases lag the reference cutoff, and the data here are revised
snapshots. Even if a history is numerically complete, a zero-lag simulation
is **not** a historical real-time forecast. For the common quarterly set,
first origin is 2019 Q1; last origin is 2021 Q2, 2021 Q1 or 2020 Q4 for
2, 3 or 4 quarters. All end targets are no later than 2021 Q4. Requiring
the same dates across all three horizons leaves only 8 origins. The short
window includes the pandemic. No confirmatory or nine-country inference
is justified by this screen.

## Provenance and restrictions

Each target row names the provider key and the one-based `extract_line`
(including the header) in its source CSV under [manifest.json](manifest.json).
For signals use ISO + month + the indicated source column/indicator; to
reproduce GEM inflation also use the same month one year earlier. The
source directories preserve the original URLs, timestamps and hashes.
An edition date is a database index, update or publication date **not**
the date the value first became public. The inputs below are local research
copies. Keep the original attribution and terms with each component;
no unified redistribution permission is asserted.

- [ILO via DBnomics](../e0-ilo-archive/README.md): 1,273 rates, 3,050 CPI
  changes. ILOSTAT public aggregate editions archived in 2024 and 2023,
  respectively; ILO CC BY 4.0 and DBnomics database terms as documented.
  Total sex and one total age band, not the marital-status table. Preserve
  original flags. Some national definitions and age limits remain unresolved.
- [World Bank Global Economic Monitor](../e0-wb-gem/README.md): 6,552
  monthly values. World Bank CC BY 4.0 subject to its dataset terms.
  No numeric quarterly observations in the requested API responses.
  UNEMPSA_ (1,308 rows) remains diagnostic because its survey, adjustment
  and underlying measurement windows are not fully specified. FX is
  DPANUSLCU, local currency per USD. No SRB/MNE substitute was used.
- [INE Chile ENE](../e0-chl-ene/README.md) and [linked CPI](../e0-chl-cpi/README.md):
  Instituto Nacional de Estadísticas de Chile, CC BY-SA 4.0. Changes:
  extracted the national aggregates and selected 64 calendar quarters
  from 190 rolling windows. The 180 linked CPI changes are used as
  published. Chilean adaptations retain CC BY-SA 4.0. They are not an
  INE product or endorsement.
- [MONSTAT](../e0-mne-monstat/README.md): Statistical Office of Montenegro,
  CC BY 4.0. National 15–89 LFS, 20 revised quarters, and 96 monthly CPI
  changes. MONSTAT is not responsible for this selection or interpretation.
  The hashes cover retained table extracts, not inaccessible PDF binaries.

The supporting materials for additional break safeguards are the
[GEIH redesign](https://www.dane.gov.co/files/investigaciones/boletines/ech/ech/Empalme_%20GEIH_%202005-2018.pdf),
[BHAS 2021 methodology](https://bhas.gov.ba/data/Publikacije/Saopstenja/2021/LAB_00_2021_Q1_1_HR.pdf)
and [North Macedonia's first-quarter 2023 notice](https://www.stat.gov.mk/PrikaziSoopstenie_en.aspx?id=98&rbr=14363).
Their additional quarterly flags are prefixed `audit_break_`; underlying
extracts are unchanged. A missing status vector is not evidence of no break.

**Definition checks still open.** The ILO Colombian January 2019 value
(12.435%) and the [national DANE bulletin](https://www.dane.gov.co/files/investigaciones/boletines/ech/ech/bol_empleo_ene_19.pdf)
(12.8%) cannot be interchanged. Check survey universe, vintage and adjustment.
For January 2024, Chile's linked rate was 3.8% vs 3.2376% derived from GEM;
Peru's 3.0239% GEM change is close to Lima's 3.02%, not the 2.95% national
headline in [INEI's report](https://www.inei.gob.pe/media/MenuRecursivo/boletines/02-informe-tecnico-variacion-de-los-indicadores-de-precios-enero-2024.pdf).
This warrants a geographic check, not an inference about the cause. Do
not freeze these three ILO review countries for estimation before reconciling
the series with the national authorities.

## Rebuild without network access

From this directory: `python3 -B -m unittest -v test_rebuild`, then
`python3 -B rebuild.py`. The builder reads only the five licensed extracts
and the dataset registry, checks QC and hashes, and rewrites its derived
tables and manifest. Keep the raw snapshots and registry together. Do not
use random group folds for this time series or treat this as the final
Smith preparation. No model, remote dataset or historical release calendar
was created.
