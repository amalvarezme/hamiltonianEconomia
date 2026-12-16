# European quarterly flow matrices

Source: Eurostat, [Labour market transitions — quarterly data](https://doi.org/10.2908/lfsi_long_q),
`lfsi_long_q`, all national geographies, sex total, thousands of persons, NSA. The
[methodology](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Labour_market_flow_statistics_in_the_EU)
describes weighted, linked EU-LFS samples aged 15–74. The quarter is the destination,
not a release date. Survey redesigns, unmatched respondents and weighting matter.
Data retrieved December 16, 2026; exact public request, source update time and uncompressed
SHA-256 in [the manifest](eurostat_raw/manifest.json). JSON-stat indices are zero-based.
Attribution and [re-use](https://ec.europa.eu/eurostat/help/copyright-notice): © European Union,
Eurostat. National codes, orientation, missingness labels, probabilities, coverage and
diagnostics here are our transformations. Eurostat is not responsible for these results.

The snapshot covers 35 individual reporting geographies and 94 potential destination
quarters (2003-Q2 to 2026-Q3). EU27_2020 and EA21 are excluded, not treated as countries.
Country availability varies: do not infer an observed run from first/last quarters.
All nine cells per slot are retained, including absent fields, and their source flags:
b = break, d = definition differs, u = low reliability, including combinations.
The strict extract rejects a table if **any** cell is flagged, blank or has a zero
row denominator. Observed zero cells remain zero. Missing cells are never estimated
from residual margins. Break-free strata still need survey-specific review, especially
around 2021. This snapshot is not an archive of first releases.

The three-country subset overlaps 989 observed NSA cells in the earlier
[stock pilot](../latam-balkans-panel/eurostat.csv), checked one by one including flags.
Serbia 2025-Q4 is a regression fixture for direction and the circulation diagnostic;
the perturbed version exists only in the test and never in the observations.
