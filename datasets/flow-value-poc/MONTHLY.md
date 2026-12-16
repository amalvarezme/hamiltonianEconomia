# Colombia: literal prior-year monthly benchmark

This additional, separately designed check addresses the jury's monthly time scale.
It was specified after reviewing the quarterly study, **not** as independent confirmation.
It uses [ILOSTAT survey rates](https://ilostat.ilo.org/databases/lfs/) for Colombia,
sex total, harmonized age 15+, survey BA:358, unadjusted monthly P, E, U. See
[exact queries, dates and uncompressed SHA-256](monthly_raw/manifest.json).
The three rates were read directly, not synthesized from the earlier thesis notebook.
2007–25 has 228 observations; 2026 was not evaluated. Use the release as revised, not
as an archive of first-release values. This remains a national **rate** exercise, not
worker-level transition identification.

## What was held fixed

One-month-ahead expanding origins; targets use the same 24 dates for all arms.
Require at least 24 uninterrupted preceding months and reset the lag calculation
at ILOSTAT breaks (2007, 2010, 2022 starts). Training targets through 2018: 96.
Validation 2019–21: 36. Evaluation January 2024–December 2025: 24. Forecasts for
later test months can use earlier observed months, never future outcomes.
Earlier segments contribute to conditional regression coefficients, not to cross-break lags.

- Same month last year: use the entire published triple at t−12 for target t.
- Dynamic regression: estimate each rate from the other two at lag 12 with errors
  SARIMA(1,0,0)×(1,0,0)[12], conditional grid fitting and presample innovations as
  specified in [the quarterly controls](../peer-coherence-pilot/CONTROLS.md), with
  annual rather than quarterly seasonal lag. This is a regularized conditional
  implementation, not automatic order selection. `raw_anchor` retains all three raw rates;
  `protected` keeps the exact unemployment forecast and reconciles P and E.
- Same corrections and penalties as [the rate proof](FORECAST.md), eight lagged
  **monthly** triples, target month indicators instead of quarter and no country
  effects. Economic channels retain the last eight **quarterly** tokens up to the
  quarter before the origin quarter (no monthly interpolation). No vacancy proxy.
- Seven trained arms × five matched seeds (801–805), 40 epochs, CPU float64.
  Controls and projections require no fitting of additional networks.
  First judge error in U, then inspect P/E as safeguards. A violation is an absolute
  gap above 0.002 pp. The exploratory δ=0.020 pp, ±0.015 pp correction cap and prior
  5% relative comparison were fixed before this monthly run.

## Findings

| Method | U MAE pp | Participation MAE | Employment MAE | Violation share |
|---|---:|---:|---:|---:|
| Same month last year | 0.8543 | 0.4811 | 0.8664 | 0% |
| Dynamic regression, raw | 0.2860 | 0.4029 | 0.3295 | 100% |
| Same regression, U fixed | 0.2860 | 0.3821 | 0.3410 | 0% |
| Free neural correction | 0.3390 | 0.3799 | 0.3752 | 90% |
| Nonlinear post-projection | 0.3377 | 0.3809 | 0.3754 | 0% |
| Exact training | 0.3372 | 0.3819 | 0.3778 | 0% |
| Isotropic shrinkage | 0.4247 | 0.3679 | 0.3570 | 0% |
| Permuted storage weights | 0.3947 | 0.3730 | 0.3646 | 0% |
| Storage H, no cap | 0.3094 | 0.3818 | 0.3630 | 0% |
| H with correction cap | 0.2898 | 0.3820 | 0.3595 | 0% |
| Isotropic with cap | 0.2898 | 0.3521 | 0.3388 | 0% |

**The best U result needs no neural correction.** Keeping U unchanged removes violations
without changing U by design. It improves P but slightly worsens E vs the raw regression.
Do not credit H with zero violations. Without the cap H improves on exact training,
isotropic and permuted weights, but its upper difference vs the regression is +0.0315 pp,
above the margin. Under the cap the upper difference is +0.00501 pp. All 120 energy
corrections increase U, 118 reach the cap. A capped free correction scores 0.28977,
essentially the same: this is **not** evidence of a distinctive H advantage.
The no-value masks control scores 0.3249 before clipping vs 0.3094 for H with values
but the masks arm, like exact training, has no storage penalty. Compare masks with
**exact** (0.3372), not H, to isolate economic values; the values do not improve this
monthly result. In the [supplemental matched design](MatchedResults/scores.csv),
holding H fixed, values vs masks give 0.3094 vs 0.3026 before capping and
0.28978 vs 0.28978 after. The annual block resampling (5,000 paired circular draws, block 12)
has only two effective blocks; no formal non-inferiority or significance is claimed.

[Scores](MonthlyResults/scores.csv) · [paired upper bounds](MonthlyResults/paired.csv) ·
[forecast ledger](MonthlyResults/forecasts.csv) · [fit histories](MonthlyResults/history.csv) ·
[attributions](MonthlyResults/attributions.csv). Use the [root replay instructions](README.md).
