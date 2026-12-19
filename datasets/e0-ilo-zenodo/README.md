# ILOSTAT unemployment via Statistics of the World

Statistics of the World (2026), [*Statistics of the World: open high-frequency economic series*, version 2026-11-20](https://doi.org/10.5281/zenodo.24486853), Zenodo. Source: ILOSTAT, International Labour Organization (ILO). Data and package work: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [ILO data terms](https://www.ilo.org/rights-and-permissions) and [Statistics of the World reuse requirements](https://statisticsoftheworld.com/open-data). Neither provider endorses this independent extract. Statistics of the World selects dimensions and reports selecting a reviewed national source per country for the quarterly indicator; this extract does not reproduce or independently verify those selections.

## Scope and provenance

The full 102,910,363-byte source CSV streamed through a SHA-256 and MD5 check before the extract was saved. The hashes matched the published `SHA256SUMS` and Zenodo file metadata. Only the selected original CSV lines, including the original header, are retained in `source-rows.csv`. `line-numbers.json` maps those data rows in order to physical source lines (header = 1). `source.json` records the original file URLs, retrieval timestamps, checksums, schema and the two series metadata records. The published checksum list refers to **the full Zenodo files**, not the local filtered CSV of the same name.

We retained 2004–2025 observations for nine candidate economies, conditional on matching the two ILOSTAT series codes and CC-BY-4.0 at both series and row level. No youth rates, underutilization measures, other providers, estimates derived from levels, splices or gap filling. The package lists no distinct ICLS19 headline unemployment rate or ILOSTAT CPI series. The release date refers to the package, not to when individual values became public.

## Reading the files

- `observations.csv` sorts and renames columns. The frequency and period are the package's own labels; period_start is not a release date. Source flags are copied verbatim except that an empty field becomes `not_recorded`. The package does not define A and B specifically for these two series. Preserve them rather than assuming a seasonal adjustment, revision or break from the code alone.
- `ILO.UNEMP.RT.Q` is labeled both sexes, publisher 15+ classification (ICLS13), percent. `ILO.UNEMP.RT.M` is labeled monthly unemployment as a percentage of the labour force, without corresponding sex, age or ICLS detail. Neither series supplies the national survey code, original ILO series key, geographic scope below country, source notes or release dates per observation. Do not presume equivalence or combine frequencies.
- `coverage.csv` reports internal calendar gaps between observed endpoints. Some historical records labeled M are spaced three months apart (ALB, MKD, MNE); nominal frequency is not proof of independent monthly observations. Native QC covers stored rows only.
