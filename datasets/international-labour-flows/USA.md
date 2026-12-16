# United States — BLS Current Population Survey

The [BLS research series on labour force status flows](https://www.bls.gov/cps/cps_flows.htm) estimates transitions for the civilian noninstitutional population aged 16 and over. The same survey households are interviewed in consecutive months for much of the sample. BLS uses that overlap to estimate gross flows and reconciles the estimates to the published stocks; the cells here are the agency's published gross-flow levels, not flows inferred from stock changes.

## Snapshot and coverage

USA values are **monthly, not seasonally adjusted, in thousands of persons**. The period is the destination month. Rows denote the prior-month state; columns denote the current-month state. BLS writes `N` for *not in the labour force*; this dataset uses `I`.

| Origin → destination | E | U | I |
|---|---|---|---|
| E | LNU07000000 | LNU07400000 | LNU07800000 |
| U | LNU07100000 | LNU07500000 | LNU07900000 |
| I | LNU07200000 | LNU07600000 | LNU08000000 |

The nine total-population series were downloaded together, in one [FRED CSV response](https://fred.stlouisfed.org/graph/fredgraph.csv?id=LNU07000000,LNU07400000,LNU07800000,LNU07100000,LNU07500000,LNU07900000,LNU07200000,LNU07600000,LNU08000000), on 2026-12-16. [The snapshot manifest](cps_raw/manifest.json) records the request, series IDs, hashes of both the original response and its gzip archive, and extraction checks. The November 2026 matrix matches the [BLS current-month table](https://www.bls.gov/web/empsit/cps_flows_current.htm) as published at retrieval. `source_ref` identifies the archive, BLS series, and FRED observation date. No seasonal-adjustment variant is included and no series are filled or spliced.

- **1990-02 to 2026-11:** 442 destination-month slots, 440 with all nine numeric cells.
- **1994-01:** BLS could not link households across the CPS redesign. The nine NSA values were estimated with statistical models by BLS rather than from linked interviews. They are retained with the `modeled` flag; exclude this month for analyses requiring estimates based on linked interviews.
- **2025-10 and 2025-11:** all nine cells per month are absent (`missing`). October CPS data were not collected during the shutdown; the November transition also needs October as its origin month. December 2025 estimates were released later and are present. See the [BLS recent-month table and footnote](https://www.bls.gov/web/empsit/cps_flows_recent.htm) and the [shutdown FAQ, question 16](https://www.bls.gov/cps/methods/2025-federal-government-shutdown-impact-cps.htm).

## Denominators and reuse

The three states are labour-force statuses **inside** the CPS scope. Other inflows and outflows in the BLS table (such as turning 16, deaths, and population adjustments) cross the scope boundary and are excluded from this 3×3 dataset, not treated as inactivity. Consequently, the nine cells alone do not add up to the published CPS stock totals. A row-normalised probability uses the published three-state row sum and conditions on staying in the three-state universe; it does not measure the chance of leaving that universe. An unchanged employment status does not imply staying with the same employer.

Data source: U.S. Bureau of Labor Statistics, Labour Force Status Flows from the Current Population Survey, series in the table above, distributed by FRED, Federal Reserve Bank of St. Louis, retrieved 2026-12-16. BLS statistical data are in the public domain; BLS [requests source attribution](https://www.bls.gov/opub/copyright-information.htm).
