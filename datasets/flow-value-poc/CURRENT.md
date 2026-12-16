# When does circulation affect the unemployment forecast?

**Exploratory T1 (S1/S2), not a v03 experiment.** Can a frozen directional
component matter for the projected linked-sample unemployment rate, and when
does it improve accuracy? The test can fail: exposure may be small even when
flow predictions materially differ; positive exposure may increase error.

```sh
implementations/peer-coherence-pilot/.venv/bin/python -B -m unittest discover -s datasets/flow-value-poc -p test_current.py -v
implementations/peer-coherence-pilot/.venv/bin/python -B datasets/flow-value-poc/current.py
implementations/peer-coherence-pilot/.venv/bin/python -B datasets/flow-value-poc/current.py --check
```

The second command creates a **fresh** `CurrentResults` only. Use `--check` to
compare already-present artifacts byte for byte without writing.

## Identification and scoring

- Replay [the frozen pilot](../circulation-transformer-pilot/DATA.md), 2023–25,
  without retraining. Pin each prediction and run manifest SHA; check the
  manifest's input hashes and split counts; use `windows.load` and the audited
  [matrix release](../international-labour-flows/README.md). Match each
  `*_100` to its own `*_frozen_0` at identical date/seed, not a separately fitted
  `*_0`. Recompute CSV losses and rates, including `seasonal_100` (year-ago
  matrix applied to the same lagged linked-sample shares).
- Let *x* be the previous flow table's destination shares, *P* and *P₀* the
  paired transition matrices, and *π* their common stationary row distribution.
  Verify *x(P − P₀) = (x − π)(P − P₀)*. Distinct matrices therefore give the
  same projected shares at stationarity, but distance from stationarity alone
  cannot tell which direction survives multiplication.
- Let *e₀,u₀* be the frozen-zero projected E/U shares, *Δe,Δu* the full-minus-zero
  share changes, and *L₀,L* the respective E+U shares (zero, full). The exact
  unemployment-rate shift in percentage points is
  `Δr = 100·e₀·Δu/(L·L₀) − 100·u₀·Δe/(L·L₀)`.
  Report both terms, absolute terms, and cancellation separately. By the
  reverse triangle inequality, `|loss₀ − loss_full| ≤ |Δr|` for any actual rate.
  This is a **ceiling**, not a predicted gain or a causal contribution.
- The observable exposure is the five-seed mean of `|Δr|` on one date, not the
  change in an ensemble prediction. The fixed exploratory 0.01 pp cutoff was
  not tuned; one date-level gate retains full above or at the cutoff and uses
  frozen zero otherwise. Average paired losses over seeds before comparing
  dates, then average dates within country and countries equally (per subset).
  High and low groups can contain different countries; compare methods on the
  *same* dates of each subgroup. No seeds are treated as independent samples.
  Screen correlations are descriptive, country-centered (equal country weight),
  and exposure and gain are algebraically coupled.
- Ex-post only: replace *x* with the actual target flow table's origin shares.
  These are not independent observations or available at forecast time. As a
  diagnostic, also apply the true target transition to the lagged *x*; the
  resulting error isolates the mismatch from using two adjacent matched cohorts
  even when the transition itself is correct.

## Results

Balanced quarterly: 20 Eurostat countries × 12 dates (240), distinct from the
19-country stock forecasting panel. Colombia is **not** in this flow replay;
its historical averages cannot supply these contiguous windows. The broader Q
cohort (27 countries, 280 dates, including the balanced 20) and monthly
Australia/USA/Uruguay (97 dates) are separate. No frequencies or providers are
harmonized. All error and movement values below are percentage points.

| Q common | Matrix MAE: full / zero / seasonal | Rate MAE: full / zero / seasonal | Rate wins vs zero / seasonal | Rate exposure |
|---|---:|---:|---:|---:|
| Markov | 1.5103 / 1.6628 / 1.4852 | .3522 / .3595 / .3223 | 15 / 7 of 20 | .0348 |
| CTMC | 1.5429 / 1.6812 / 1.4852 | .4505 / .4601 / .3223 | 16 / 1 of 20 | .0340 |
| PH | 1.6732 / 1.7637 / 1.4852 | .3648 / .3646 / .3223 | 9 / 7 of 20 | .0087 |

Observed rate movement is .4291 pp, much larger than the directional forecast
exposure. The high group (146/161/70 dates) gains .0126/.0127/−.0020 pp against
its own frozen zero, but all three high groups lose to seasonal in mean rate
error. In the low groups, gains are −.0004/+.0004/+.0001 pp. Gating hardly
changes overall rate MAE. The typical unemployment term dominates the employment
term (mean magnitudes for PH: .0085 vs .0004 pp). Exposure correlates with
realized paired gain more strongly than distance or κ for quarterly Markov
and CTMC, but **negatively** for PH; a mechanical ceiling is not a selector.

Using actual origins, quarterly exposure becomes .0349/.0341/.0090 pp; the
mismatch-only rate error is .0153 pp. Thus mismatched margins matter on the
scale of small ablation gains but do not explain away the weak exposure in
this sample. In monthly data, PH full beats seasonal (.2240 vs .2446 pp), but
its frozen zero is slightly better still (.2238 pp); only two dates qualify
as high PH exposure. Also, broadening Q to incomplete countries flips the
small PH gain (+.0008 pp): do not infer a uniform ranking.

[Summary](CurrentResults/summary.json) reports scope-level results, paired
subgroups, coverage, and hashes. [Country table](CurrentResults/country.csv)
reports all available test dates per country (the seven additional quarterly
countries are labeled `Q_additional`). Results are retrospective on published
linked samples, not release-vintage forecasts, independent official stocks,
statistical inference, or evidence supporting a Hamiltonian-specific gain.
