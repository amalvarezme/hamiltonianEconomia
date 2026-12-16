# Macroeconomic context

Source: World Bank, [Global Economic Monitor (GEM)](https://datacatalog.worldbank.org/search/dataset/0037798/global-economic-monitor), source 15, CC BY 4.0 under the [World Bank dataset terms](https://www.worldbank.org/ext/en/legal/terms-conditions/datasets). Credit the World Bank for the source observations and this pilot for the transformations. This extract does not license the underlying third-party databases. See the [field metadata and source audit](../e0-wb-gem/README.md) from the earlier extract.

| CSV field | Monthly GEM level | Interpretation of positive change |
| --- | --- | --- |
| `cpi_yoy` | `CPTOTNSXN`: consumer price index, not seasonally adjusted | Higher consumer price index |
| `fx_yoy` | `DPANUSLCU`: period-average local currency units per US dollar | More local currency units per dollar (local currency depreciation if the unit is unchanged) |
| `industry_yoy` | `IPTOTNSKD`: industrial production, constant 2005 US dollars, not seasonally adjusted | Higher industrial production; not GDP |

Every value is a percentage change: `100 * (mean(level[q]) / mean(level[q - 4]) - 1)`. Each mean needs all three finite, positive monthly levels; null or flagged monthly values and partially observed quarters stay missing. There is no filling, clipping, annual-to-quarter conversion, or unit-break harmonization. `macro.csv` has one row per valid country-quarter in the [original survey panel](../peer-coherence-pilot/panel.py), including rows with no macro values. Blanks mean missing and are not zero. `period` is the economic quarter (`YYYYQn`); the model, not this builder, must look up the previous full economic quarter and distinguish missing data from zero growth.

## Frozen provenance

[`macro_raw/manifest.json`](macro_raw/manifest.json) records six [anonymous API requests](https://datahelpdesk.worldbank.org/knowledgebase/articles/898581-api-basic-call-structures) restricted to the 19 pilot countries; it gives exact URLs, UTC retrieval times, raw sizes and SHA-256 hashes of uncompressed JSON. Queries ranged from 1976M01 to 2025M12, split at 2001M01; GEM served 1987M01–2025M12, with both nonnumeric and numeric records. All response headers report a 2026-12-09 source update. The survey panel is not joined by file row number: GEM places ISO3 in `country.id`, while `countryiso3code` is empty. Neither Serbia nor Montenegro returned rows; combined territories were not substituted. Australia returned no numeric CPI observations.

The fresh queries use the same definitions as the earlier extract, not the project's constructed data. Comparing 2004M01–2025M12 across the shared CHL/COL/MEX/MKD rows produced exact equality for all 3,168 numeric observations (1,056 per indicator), after verifying the earlier files against their request hashes. The downloaded release is a retrospective snapshot. When values were first released is unknown; a one-quarter lag does not turn revised data into point-in-time data.

GEM source 15 has no comparable policy-rate field in the [retrieved indicator list](../e0-wb-gem/raw/indicators.json), and no harmonized alternative was verified for this pilot. Policy rates are excluded, not filled or proxied. The Australian industrial series has 63 nonpositive monthly levels (treated as missing) and unusually large ratios even between positive levels (+13,050.86% in 1993Q3, −98.06% in 2015Q2). Treat those as possible source comparability problems, not verified economic movements. They remain untrimmed under the common positive-level rule.

## Measured coverage before lagging

| Country | Panel rows | CPI YoY | FX YoY | Industry YoY |
| --- | ---: | ---: | ---: | ---: |
| AUS | 191 | 0 | 152 | 62 |
| BRA | 56 | 56 | 56 | 56 |
| CAN | 200 | 152 | 152 | 127 |
| CHL | 64 | 64 | 64 | 64 |
| COL | 76 | 76 | 76 | 76 |
| CRI | 62 | 62 | 62 | 62 |
| DOM | 44 | 44 | 44 | 28 |
| FRA | 112 | 107 | 107 | 103 |
| GBR | 133 | 133 | 133 | 133 |
| KOR | 104 | 104 | 104 | 104 |
| LKA | 78 | 42 | 78 | 58 |
| MEX | 108 | 108 | 108 | 108 |
| MKD | 84 | 84 | 84 | 84 |
| MNE | 64 | 0 | 0 | 0 |
| MNG | 64 | 64 | 64 | 64 |
| PHL | 99 | 99 | 99 | 99 |
| SRB | 60 | 0 | 0 | 0 |
| THA | 56 | 56 | 56 | 56 |
| URY | 112 | 112 | 112 | 92 |
| **Total** | **1,767** | **1,363** | **1,551** | **1,376** |

Of these panel keys, 216 have no macro value and 1,278 have all three. The earliest usable panel values are 1988Q1 for CPI/FX and 1992Q1 for industry; all three extend through 2025Q4.

## Offline reproduction

From the repository root, with the first pilot's existing Python environment:

```sh
implementations/peer-coherence-pilot/.venv/bin/python -B datasets/peer-context-pilot/macro.py --check
```

Omit `--check` to regenerate `macro.csv` from the pinned raw and panel snapshots. No request or new dependency is needed.
