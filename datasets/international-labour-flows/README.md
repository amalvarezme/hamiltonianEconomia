# International employment, unemployment and inactivity flows

[Usable matrices](matrices.csv) · [Coverage by source](coverage.csv) ·
[Colombia separately](colombia_historical.csv) · [Regional evidence](COLOMBIA.md) ·
[Hashes and counts](audit.json). Public aggregate estimates, frozen December 16, 2026.

| Source | Interval | First–last usable destination | Eligible 3×3 tables | Scope |
|---|---|---|---:|---|
| [Eurostat](EUROPE.md) | quarter | 2003-Q2–2026-Q3 | 1,842 | 34 countries, ages 15–74, NSA |
| [US BLS via FRED](USA.md) | month | 1990-02–2026-11 | 439 | 16+, NSA |
| [Australian Bureau of Statistics](AUSTRALIA.md) | month | 1991-02–2026-03 | 422 | 15+, destination weights |
| [Uruguay INE](LATIN_SOURCES.md) | month | 2022-01–2026-10 | 56 | 14+, two missing months |
| [Costa Rica INEC via BCCR](COLOMBIA.md) | quarter | 2015-Q3 | 1 | 15+, conditional percentages |

**2,760 eligible matrices in 38 countries, not a balanced panel.** Bosnia and Herzegovina
has partial cells but no complete table. Nine Colombian historical breakdowns are excluded
from the totals. Dates are reference periods, not release dates; gaps and different
vintages prevent an as-of interpretation. Do not sum or average monthly matrices into
quarterly probabilities. Multiplication would require extra Markov, cohort and timing
assumptions and would still be an estimate, not a published quarterly transition.

## Contract and diagnostics

- E = employed, U = unemployed, I = outside the labour force. First character = previous
  status, second = current. Thus EU means losing employment into unemployment, not all
  separations. The period is the destination month or quarter. Raw entries are in thousands
  of people, except Costa Rica (percent conditional on origin). Never pool raw levels.
- [Cells](cells.csv.gz) identify source observations by provider, country, reference period,
  frequency, adjustment, unit, age, states, value, flag and source_ref. [Full grid](audit_grid.csv.gz)
  retains partial and flagged tables and source-supplied empty slots. It is **not** a full
  Cartesian calendar: months omitted by a provider must be checked against its manifest.
- Eligibility requires nine numeric, nonnegative, unflagged cells and three positive row
  sums. Zero is observed; blank is not. p_XY divides XY by the sum over the three included
  destinations from X. Normalization is conditional on this universe, not exits from it.
  Age, weighting, adjustment and linkage designs are not made identical by normalization.
- kappa_max is a descriptive diagnostic. For the row-stochastic matrix P, find the
  stationary vector pi via the three-state tree formula, verify pi P = pi, and take the
  maximum of |pi_i P_ij − pi_j P_ji| / (pi_i P_ij + pi_j P_ji) over unordered pairs.
  Undefined cases remain blank. This uses a **frozen** transition matrix; pi is not the
  observed population. The measure is not a physical law, a causal estimate or a proof
  of Hamiltonian superiority. Reserve independent dates before calibrating any penalty.
- Of the 19 previous pilot countries, eight have at least one dated matrix here. On the
  2024–25 evaluation dates only Serbia (8) and North Macedonia (4) have eligible quarterly
  cells. This is date overlap, not a validated match of populations: 15–74 differs from 15+.
  A four-quarter forecast needs a four-quarter transition target, not a one-quarter matrix.

## Rebuild offline

From this directory, Python 3.10+ standard library only:

    python3 -B build.py /tmp/flow-rebuild
    python3 -B -m unittest discover -v

With no output argument the builder regenerates the six local output files. All direct
inputs are bundled, with compressed snapshots or small numerical extracts and source
locators. Use a fresh directory to compare versions. Generated files retain UTF-8 and LF.
For individual publishers, checksums, exclusions and reuse conditions see the linked notes.
