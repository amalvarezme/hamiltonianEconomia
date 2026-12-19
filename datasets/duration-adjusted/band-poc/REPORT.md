# Band-only Hamiltonian regularization: Colombia-style synthetic follow-up
**Primary verdict: no evidence of narrower, adequately covered bands from the regularizer.** This is deliberately not a test of the overall unemployment rate or of point prediction. The same shallow network encoder and fitted median for prolonged search were frozen; each arm updated only the two ordered widths of that network. The Hamiltonian supplied a soft penalty when the uncalibrated endpoints extended outside the attainable envelope; it supplied no probability and was not used for clipping at prediction time.

| Primary search clock, after calibration | Coverage | Mean band width | Interval score | Median MAE |
|---|---:|---:|---:|---:|
| No penalty | 99.32% | 10.141 | 10.345 | 1.390 |
| Generic width penalty | 99.32% | 10.141 | 10.345 | 1.390 |
| Hamiltonian envelope penalty | 99.32% | 10.141 | 10.345 | 1.390 |
| Same-width placebo envelope | 99.33% | 10.154 | 10.357 | 1.390 |

Units: prolonged-search people per 100 initially unemployed. The 90% interval score trades off width and misses; smaller is better. Coverage is of the clean latent target; calibration on partially reported outcome bands can overcover it. The Hamiltonian and generic weights were **zero in all three runs** on the search clock, selected on different tuning paths before scoring. Their raw and calibrated predictions are exactly equal to the no-penalty controls. The small difference versus the placebo alone does not support the intervention. Point forecasts are identical for all arms by design.

**Sensitivity, not a primary win.** On the minimum clock, two runs chose a positive H weight, but mean calibrated width changed only from 9.4199 to 9.4122 per 100, and coverage from 99.11% to 99.13%. Under the separately generated retention shock, primary search-clock coverage dropped to 69.88% across all held-out origins, including those preceding the shock. Hence neither the calibration nor the tested band restriction demonstrated robustness to misspecified transitions. Four real months are not a substitute for a held-out monthly series.

**Implication.** The Hamiltonian is an optional constraint on plausible future labor stocks; there is no evidence from this ablation that it must be built into the band estimator. Retain as a diagnostic and demand independently supported retention/entry assumptions before any stronger real-market claim. Keep Colombia as the main measurement case (both clocks on the same eligible universe); the four-month audit stays observational. Additional data are not needed to finish this synthetic screen, and there is no justification to download an entire panel simply to force the penalty to help. A real forecasting study would need consecutive monthly origins, publication dates and held-out outcome periods; a descriptive duration study is a different decision.

[Design](DESIGN.md) · [Full raw/calibrated summary](results/summary.csv) · [Frozen settings](results/fit-lock.json) · [Primary paired contrasts](results/verdict.json). Reproduce locally from here: `OPENBLAS_NUM_THREADS=1 /usr/bin/python3 -B band.py /tmp/new-band-poc` (fresh path) and `/usr/bin/python3 -B -m unittest -q`. No existing test families or GEIH person records used.
