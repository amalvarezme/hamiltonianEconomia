# Does the Hamiltonian improve a release-masked unemployment forecast?
**Verdict: not supported in this synthetic pilot.** On 32 independent held-out simulation families the Hamiltonian arm forecast the rate better than the simple flow extrapolator but worse than both matched network controls. Do not present the first contrast as evidence of Hamiltonian-specific value.

| Arm | Unemployment MAE | Inflow MAE | Outflow MAE |
|---|---:|---:|---:|
| Accounting only | 1.606 | 1.350 | 1.834 |
| Generic regularization | 1.634 | 1.599 | 1.757 |
| Hamiltonian / PMP | 1.655 | 2.421 | 1.969 |
| Flow extrapolation | 2.314 | 0.895 | 1.449 |

Errors are percentage points of the synthetic labor force. The 1,152 forecast origins/views per arm are **not independent**; the bootstrap resamples full families. Paired unemployment MAE differences, PMP minus comparator: +0.049 pp vs accounting (95% interval +0.031 to +0.066); +0.021 pp vs generic (+0.004 to +0.038); −0.659 pp vs flow (−0.674 to −0.643). No post-test retuning. Protocol/code freeze: ce11217.

**Where the mechanism mattered.** Under the simulated optimal policy, unemployment MAE was 1.320 for PMP, 1.329 for accounting, and 1.289 for generic regularization. Even in that favorable setting the economically motivated constraint did not beat both controls. With the non-optimizing policy PMP rose to 1.990, versus 1.882 for accounting. In the full sample its flow errors were also worse than accounting. These subgroup comparisons are descriptive, not a new primary endpoint. A forecast can fit unemployment better than a reference while explaining gross flows worse.

**Scope.** A short two-decision horizon, one transition family, synthetic proxy noise, rate-only supervision, fixed hidden features and a single working cost restrict the conclusion. The tests do not establish that all Hamiltonian methods fail, nor that any simulated co-state is an observed economic value. The 32 test families are now spent. A future regime-adaptive penalty or independently supervised flows would be a new hypothesis with a new holdout, not a repair to this result.

## Transfer to observed data
- **H1 (flow accuracy).** Use independently measured employment-to-unemployment and unemployment-to-employment survey transitions as separate targets. The prior Eurostat audit found 60 joint quarters for North Macedonia and 46 for Serbia; exclude the 2020Q4–2021Q1 discontinuity, align population, units and denominators, and separate exits to inactivity. Retrospective targets are not automatically contemporaneous features. The toy does not model labor-force entry or exit.
- **H2 (rate forecasting).** Mexico's archived first-release unemployment values and seasonal/persistence references permit reference scoring, not a new matched empirical result. First releases carry different lags from this toy. Before fitting, verify each predictor's first available vintage, and a defensible measurement link between a vacancy indicator and effort, at each origin. Do not fill missing real controls with simulated ones. If a valid measurement is absent, label a latent-control analysis separately, without structural interpretation.
- **Evidence against using the existing panel as-is.** On all 2,349 paired nonmissing rows (2,358 total), the vacancy series equals 0.82 times the Shimer hiring proxy to published rounding, and separations exactly match the Shimer separation proxy. This is redundancy, not a proof of causal direction, unit equivalence or provenance. Neither pair supplies independent validation. Reproduce with `python3 empirical_gate.py ../labor-panel-pa-balkans/panel_mensual_2005_2026.csv`.
- **H3.** Leave both historical fixtures, calibration and test results frozen. The v2 point-recovery pilot tests actions, not the primary endpoint here.

For traceability see [design and replay](README.md), [scores by regime, mechanism and information set](results/scores.json), [paired predictions](results/predictions.csv), and [real-input audit](results/real-input-audit.json). No new national data, managed revision or remote deployment is part of this run.
