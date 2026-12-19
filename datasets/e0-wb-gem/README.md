# World Bank GEM — 2004–2025 audit extract

The World Bank: [Global Economic Monitor](https://datacatalog.worldbank.org/search/dataset/0037798/global-economic-monitor): World Bank staff calculations based on Datastream (consumer prices and industrial production) and Datastream plus IMF International Finance Statistics (exchange rates). No underlying provider is specified for unemployment in the retrieved series metadata. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and the [World Bank dataset terms](https://www.worldbank.org/ext/en/legal/terms-conditions/datasets). No additional restrictions were listed in the retrieved metadata for these four indicators. This extract does not license the underlying third-party databases.

## Files and transformations

- `raw/indicators.json` and `raw/series-metadata.json` preserve indicator definitions from source 15. Corresponding retrieval logs are `metadata-request.json` and `series-metadata-request.json`.
- `requests.json` maps the eight successful observation queries to files in `raw/`, with URLs, UTC access times and SHA-256 of the uncompressed JSON. The local retrieval date was 2026-12-12 in Bogotá (2026-12-13 UTC). The responses report a database update on 2026-12-09. Neither date establishes when an individual observation first became public. This is a current snapshot, not a historical vintage archive.
- `observations.csv` contains only numeric values, sorted by ISO, period and indicator. No averaging, interpolation, seasonal adjustment or other transformation of values. For each row, read the original JSON at `source_file`, then select array element 1 and its zero-based `source_index` to recover the full record, including available flags and footnotes. The ISO code comes from `country.id`; `countryiso3code` was empty. This explains the local validation errors recorded in `unemployment-requests.json` for two preliminary requests without footnotes. Those responses were not used. Retained queries requested footnotes; the unemployment responses omitted the field.
- `coverage.csv` counts expected, returned (including nulls), and numeric records separately for all nine candidates and both frequencies. The quarterly queries returned only nulls; all 6,552 numeric records have monthly period labels. This is the reason for the constant-frequency warning in `qc.json`. There are no internal gaps between the first and last numeric records for each available series. SRB and MNE have no returned rows. The [country dimension](https://api.worldbank.org/v2/sources/15/country?format=json&per_page=500) lists neither code separately. No combined territory was substituted.

## Measurement limits

- `UNEMPSA_`: unemployment rate in percent. The code suggests seasonal adjustment, but the API does not document the method, survey, geographic scope or underlying frequency. A monthly label is not proof of a monthly national survey.
- `CPTOTNSXN`: consumer price index level, not seasonally adjusted; not a year-on-year rate.
- `DPANUSLCU`: official period-average local currency units per US dollar. The general definition describes annual averaging; the extract retains the reported monthly periods only.
- `IPTOTNSKD`: industrial production in constant 2005 US dollars, not seasonally adjusted. This optional proxy is not GDP.
