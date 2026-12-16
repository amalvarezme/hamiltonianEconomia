# European release reconstruction

The adapter reads the locally archived [cell snapshot](../international-labour-flows/cells.csv.gz)
(SHA-256 `a49644d965676367db2d6cbc6491b05ef5ffbdc88455599a32acde58da4a4356`).
It selects the Eurostat quarterly, unadjusted ages 15–74 series in thousands of
persons, as described in the [data notes](../international-labour-flows/EUROPE.md).
The period is the **destination** quarter, encoded as `4 * year + quarter - 1`.
Each matrix has E, U, I origins down rows and E, U, I destinations across columns.
The source is a revised snapshot, not a vintage archive. Timing here is by period,
not by what was known on a real-time publication date.

- **Clean:** all nine unflagged numeric cells and all three row totals positive;
  1,842 tables from 34 countries, identical in coverage and counts to the prior
  [transport-bounds extractor](../flow-value-poc/bounds.py).
- **Partial:** one to eight numeric cells, none flagged, and every missing cell
  flagged `u` (low reliability, not a zero or a known censoring bound). Neither
  breaks (`b`) nor definition differences (`d`), including combinations, qualify.
  This keeps 190 of 193 raw partial tables, across 13 countries, and preserves 384
  genuinely unavailable entries as NaN. The published MKD 2016-Q1 I→E value stays
  exactly zero. No totals, latent cells or margins are inferred by the loader.
- Of the 3,290 source slots, 1,197 have no numeric cells. Among 1,900 fully numeric
  tables, 58 fail the clean filter. The three excluded raw partial tables are
  ROU 2015-Q1, MNE 2019-Q1 and ISL 2021-Q1, all with breaks.

## Window census

Four consecutive history periods `q-4..q-1` precede each target `q`. The complete
benchmark requires all five clean tables and reproduces the prior two-cell
benchmark exactly: 393 train (2015–20), 65 validation (2021–22), 240 test (2023–25),
59 later (2026 Q1–Q3). Its 20 peers are fixed to the predecessor's retrospectively
selected cohort; it should not be treated as a random or prospectively selected
sample. Eligibility at the target determines scoring inclusion, not past values.

The natural stress set does not require those 20 peers. It requires a clean target,
an admissible partial table at `q-1`, and clean tables at `q-4..q-2`. In target
periods from 2023 onward it has only five cases:

| Country | Target | Unavailable transition at `q-1` |
|---|---|---|
| EST | 2025-Q3 | E→U |
| HRV | 2023-Q3 | E→U |
| HRV | 2025-Q4 | E→U |
| LVA | 2023-Q4 | I→U |
| MKD | 2023-Q3 | E→U |

The actual missingness is selective, not random, and these five retrospective
cases give no natural test of multiple missing cells or of 2026 target forecasts.
Colombia is outside this Eurostat linked-flow source; absence is not a clean
table and is not filled by nationally observed stocks.

## Historical partial and mask census

The middle column counts retained partial **release** tables by missing-cell
count `k=1 … 6`; the last counts **target** windows by year with exactly the
history structure of the natural set, before its 2023 start cutoff. A zero
window count need not mean zero partial releases.

| Year | Partial release counts for `k=1,2,3,4,5,6` | Natural-structure targets |
|---|---|---:|
| 2010 | 1, 2, 0, 0, 0, 0 | 0 |
| 2011 | 4, 2, 1, 0, 0, 0 | 1 |
| 2012 | 2, 2, 1, 0, 0, 0 | 1 |
| 2013 | 3, 2, 1, 0, 0, 0 | 1 |
| 2014 | 4, 1, 2, 0, 0, 0 | 1 |
| 2015 | 10, 3, 0, 0, 0, 0 | 0 |
| 2016 | 4, 4, 1, 0, 0, 0 | 1 |
| 2017 | 3, 1, 1, 1, 0, 0 | 0 |
| 2018 | 11, 4, 1, 0, 0, 0 | 3 |
| 2019 | 8, 2, 2, 0, 0, 0 | 1 |
| 2020 | 6, 5, 0, 0, 0, 0 | 1 |
| 2021 | 7, 2, 0, 0, 0, 0 | 0 |
| 2022 | 7, 3, 2, 2, 1, 1 | 2 |
| 2023 | 7, 4, 3, 3, 1, 1 | 3 |
| 2024 | 5, 4, 2, 4, 4, 0 | 0 |
| 2025 | 5, 2, 5, 4, 1, 2 | 2 |
| 2026 Q1–Q3 | 3, 7, 0, 2, 1, 0 | 0 |
| **Total** | **90, 50, 22, 16, 8, 4** | **17** |
