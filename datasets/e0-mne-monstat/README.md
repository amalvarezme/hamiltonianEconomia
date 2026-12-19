# Montenegro — national survey unemployment and CPI inflation

Source: Statistical Office of Montenegro (MONSTAT). The releases below are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under [MONSTAT's terms](https://monstat.org/eng/page.php?id=2242&pageid=1). We selected national totals, converted table rows to dated observations and translated labels. The statistical values retain the source precision. MONSTAT neither endorses this extract nor accepts responsibility for its transformation or interpretation.

## Coverage and breaks

- **Labour Force Survey**: 20 quarters, 2021Q1–2025Q4. Table 2 reports unemployment as a percentage of the labour force, national total, both sexes. The methodology defines the active population as employed and unemployed people aged 15–89. This is not administrative registration. Table 1 counts in thousands support a cross-check: the published percentages agree within 0.08 percentage points with the ratio of rounded counts. Do not overwrite them with a recomputed ratio.
- The [17 September 2026 revision](https://www.monstat.org/eng/novosti.php?id=4416) supersedes the original 2021–2025 releases. The 2021 survey redesign, revised household weights, and alignment with the 2023 census preclude treating this as an uninterrupted pre-2021 series. Earlier observations were not joined. This vintage cannot establish real-time availability in 2021–2025.
- **All-items CPI**: 96 months, 2018M01–2025M12. Table 1 of four December releases directly reports percentage changes versus the same month one year earlier. These are not index levels, HICP, monthly changes or year-average inflation. No rebasing, imputation or stitching of index levels was performed. Prior full-year monthly rows were not verified; the [2026 classification change](https://www.monstat.org/DS/CPI/CPI_EN_September_2026.html) is outside this period.

## Evidence

The official spreadsheet requests returned HTTP 403. The extracts contain numeric lines from the web-readable official PDF tables instead. Hashes in `sources.json` verify these text extracts, **not** the original PDF or spreadsheet binaries. The LFS extract contains Table 1 then Table 2, separated by a blank line. Each CPI extract has year followed by January through December. The `source_id` field joins to `sources.json` via `source`. The document date identifies the source edition, not the first release of each observation. No observation-level quality flags were inferred. No coverage outside the stated ranges is claimed.

- [Labour Force Survey: Revision of Quarterly and Annual Data for the Period 2021–2025](https://monstat.org/uploads/files/ARS/2026/rev/Labour%20Force%20Survey%20revision.pdf), Tables 1 and 2, pages 2–3; issued 2026-09-17, accessed 2026-12-13 UTC.
- [Consumer price indices, December 2019](https://monstat.org/userfiles/file/cijene/cpi/2020/CPI_Eng_Dec_2019.pdf), Table 1, annual inflation rate, January–December, page 1; issued 2020-01-16, accessed 2026-12-13 UTC.
- [Consumer price indices, December 2021](https://monstat.org/uploads/files/cijene/CPI/2021/12/CPI_Eng_Dec%202021.pdf), Table 1, annual inflation rate, January–December, page 1; issued 2022-01-18, accessed 2026-12-13 UTC.
- [Consumer price indices, December 2023](https://monstat.org/uploads/files/cijene/CPI/2023/12/CPI_EN_Decembar_2023.pdf), Table 1, annual inflation rate, January–December, page 2; issued 2024-01-16, accessed 2026-12-13 UTC.
- [Consumer price indices, December 2025](https://monstat.org/uploads/files/cijene/CPI/2025/12/CPI_EN_Decembar_2025.pdf), Table 1, annual inflation rate, January–December, page 2; issued 2026-01-15, accessed 2026-12-13 UTC.
