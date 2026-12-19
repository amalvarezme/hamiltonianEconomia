# First Colombian two-clock pilot — January 2024
**Scope:** one observed reference month; descriptive measurement audit, **not** a forecast, employer behavior test, or national Hamiltonian-performance result.

## Source and quality checks
- Source: DANE GEIH, January 2024, [ANDA catalog](https://microdatos.dane.gov.co/index.php/catalog/819/get-microdata). User-downloaded `Ene_2024.zip`, SHA-256 `cb57a0fa869b8e05505273433814fa7014c709a0fd2d444024c0418b5785c97a`. Read only the Characteristics and Non-employed CSV modules; Latin-1 and semicolon-delimited. No respondent rows or identifiers are saved here. Do not publish source records.
- The join found no duplicated person keys, no month mismatch and no unemployed person without a corresponding characteristics row. 70,648 records in Characteristics; 4,942 with `DSI=1`; 4,287 unemployed sample records ages 15–74 with qualifying prior work (`P7430=1`). These are sample records, not people counts inferred for the country.
- Expanded `DSI=1` mass before restrictions: **3,192,955.297313917**, versus **3,192,955.2973140198** persons in the [official January annex](https://www.dane.gov.co/files/operaciones/GEIH/anex-GEIH-ene2024.xlsx), Total nacional JR27 converted from thousands. Difference is below 0.001 person. Restricted weighted denominator: **2,806,465.878942563**. Exactly matching the national marginal does not validate the survey's duration responses.
- P7250 values 998/999 are handled as unknown, consistent with [DANE's historical capture rules for this item](https://www.dane.gov.co/files/investigaciones/fichas/metodologia_GEIH-01_V9.pdf#page=119). No inference that these codes are long episodes or that they are randomly missing. In the restricted January sample 48 search responses were unknown; their weighted mass was about 0.95% of the restricted denominator. The [2024 dictionary](https://microdatos.dane.gov.co/index.php/catalog/819/data-dictionary/F66) and [intake protocol](../MARCO2018.md) specify the scope and uncertainty in months-to-weeks conversion.

## What changes when the clock changes?
Over the same weighted universe, the search-only definition classifies more people as long search than the minimum of search time and time since last qualifying job. The gap is the share for whom search reaches the threshold but last-work time is below it.

| Threshold | Weighted people additionally classified by search-only clock | Gap in percentage points |
|---|---:|---:|
| At least 52 completed weeks | 33,850–47,714 | 1.21–1.70 |
| Strictly more than 52 completed weeks | 17,079–39,621 | 0.61–1.41 |

These are logical ranges conditional on the reported durations, the denominator and the working day envelope for completed calendar months plus residual weeks. They include ambiguous threshold crossings and missing search durations, not sampling uncertainty, recall error or uncertainty about qualifying prior work. A week threshold is not an exact twelve-month anniversary. No extrapolation to people with no prior qualifying work, a trend, or an effect of policy.

The regularized neural test remains negative. This pilot shows why comparing definitions matters in real data, not that a Hamiltonian would improve prediction in Colombia. Use more harmonized months to test stability; do not infer future persistence from a single cross-section.

See [two-row aggregate output](clock-gap.csv). The local CLI reproduced this CSV byte for byte using only the two modules, and a separate day-threshold calculation recovered both weighted endpoints.
