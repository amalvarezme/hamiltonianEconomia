# Before the Colombian field test: distinguish a clock effect from selective missingness
**Decision.** Report the difference on paired records *and* its admissible range on the full known-previous-worker denominator. A successful synthetic coverage check does not validate a Colombian prevalence, a forecast or a Hamiltonian advantage.

## What the statistic measures
For an unemployed previous worker let S be completed weeks searching and L weeks since last qualifying employment. At h=52 or 53, the difference between the indicators for S and min(S,L) is exactly 1 when S >= h and L < h, otherwise 0. On complete pairs the difference between the two weighted long-duration counts therefore gives the exact crossing mass C. Among unpaired records, only those with a long or unknown search duration can add to that mass (U). Using the previous-worker weight W, the range is [100 C/W, 100 (C+U)/W]. Both endpoints can be attained from the released bin information without contradicting its support flags. Individual known last-job information discarded by the monthly aggregate could tighten the range. These are logical bounds conditional on weights and reports; they do not include design variance. First searchers and unknown prior history are recorded separately, not silently assigned a clock. Blank estimates mean a zero denominator.

**Different endpoint:** this is a descriptive difference at an observed reference month for known previous workers aged 15–74. It is not the earlier simulated two-quarter persistence gap per 100 initially unemployed.

## Verified synthetic stress
In 128 fresh synthetic families of 400 records, the bounds covered the true gap at both thresholds in every family under complete, random and selective masking. With no missing values, the bounds collapsed to the true value. The test of coverage is a structural check, not independent evidence of forecasting skill.

| Missingness scenario | Average bias of complete pairs, >=52 weeks (pp) | Mean bound width (pp) |
|---|---:|---:|
| Complete | 0.00 | 0.00 |
| Roughly one quarter uniformly masked | +0.02 | 18.99 |
| Same number masked, preferentially at a clock crossing | −7.33 | 20.42 |

For >52 weeks the selective-mask bias was −6.98 pp and width 20.30 pp. Selection is known by design, not estimated in Colombia. Some bounds remain wide: containing the truth is not sufficient for an informative comparison.

## Real aggregate checks, not Colombian estimates
On the existing Mexican and Chilean releases, calculated lower and upper shares of strictly more than 12 months using declared long cases and unspecified durations, with the same period denominator. Mexico's 33 monthly missingness-only widths span 2.96–8.46 pp. May 2025: 1.76–5.95%. Chile, 2025-Q2: 11.67–17.96% from known dates, versus 15.27–16.75% conditional on the June-imputation rule. Narrower after imputation means less unresolved mass *under that assumption*, not more direct observation. Neither calculation treats exactly 12 months as strictly longer.

## Use, locally
From this directory, with standard Python:
- `python3 -B audit.py geih /path/to/authorized-geih-aggregates.csv /path/to/new-clock-gaps.csv`. Input is the **aggregate output** of [geih.py](../colombia/geih.py), not individual responses. Audit each month; do not pool differently weighted releases without checking survey design.
- `python3 -B screen.py /tmp/new-clock-audit` (fresh directory); the lock, synthetic-only records and scores reproduce offline.
- `python3 -B audit.py pacific /tmp/new-pacific-duration-bounds.csv` reads the local observed counts. Native sources and reuse information are in the [Pacific source notes](../pacific/README.md).
- `python3 -B -m unittest -q` checks thresholds, differing denominators, zero support and input failures.

[Prospective design](DESIGN.md) · [Synthetic scores](results/scores.csv) · [Observed Mexico/Chile bounds](results/pacific-observed.csv). No observed GEIH result is available until an authorized aggregate is supplied; no real-data behavioral verdict or publication.
