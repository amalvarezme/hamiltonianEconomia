# v4b.7 — A low average risk can hide an unreliable input

**The primary port 2 test failed.** Calibrating separately by port increased
mean useful recovery on port 2 from 11.90% to 26.10%, but two of the five
independent training blocks issued no port 2 signs. One of the other three
exceeded the 10% risk target. Risk is undefined when no signs are issued.
The 7.10% mean among reporting blocks is not a guarantee for a new fit.

This [preregistered pilot](PREREG_v4b7.md) used 30 newly trained networks:
six fits in each of five independent source samples. Each block also had
its own validation sample, 12 calibration systems and 12 test systems.
The [runner](evaluate_v4b7.py) froze choices before test generation. All
280 seed IDs were distinct. All models were retained for the fine gate.
The local CPU run took 173.2 seconds. There was no real panel evaluation.

## Definitions and comparison

Each cell is a driver at one origin and horizon. The 60 test systems
contributed 34,560 active cells. The original interaction gate reported
829; 33,731 were eligible for an internal-sum explanation. The latter
is a coarser target, not an inferred sign for the interaction alone.

Coverage is issued / eligible, recovery is correct / eligible, and risk
is unsupported / issued. A report is unsupported when the reference has
the opposite sign or magnitude at most 0.01. The calibration screen uses a
clustered standard error and a minimum count, not a finite-sample risk bound.
Reported percentages below are unweighted means of block ratios unless
marked pooled. Intervals are descriptive percentiles over 10,000 paired
resamples of five blocks, not cell-level uncertainty.

| Fallback rule | Coverage | Recovery | Risk | Systems above 10% risk |
|---|---:|---:|---:|---:|
| Unanimity | 55.98% | 55.22% | 1.33% | 0/60 |
| One calibrated rule for all active inputs | 83.77% | 78.99% | 5.68% | 13/60 |
| Calibrated by port | 67.51% | 65.31% | 3.17% | 2/60 |

The by-port rule met both aggregate targets. The recovery gain over
unanimity was 10.09 percentage points [−3.25, 21.59]; the data do not
establish a consistent gain. At exactly the same counts within each
system and port, selecting large absolute mean internal effects instead
produced 7.62% mean risk, versus 3.17% for by-port calibration.

| Port | Unanimity recovery / risk | Common recovery / risk | By-port recovery / risk | By-port systems above target |
|---|---:|---:|---:|---:|
| 1 | 84.72 / 0.01% | 93.97 / 0.02% | 94.04 / 0.06% | 0/60 |
| 2 | 11.90 / 21.94% | 68.13 / 12.50% | 26.10 / 7.10% | 7/36 |
| 3 | 68.34 / 2.21% | 74.80 / 5.71% | 75.18 / 5.52% | 15/60 |

All entries are percentages. Port 2 risk uses four reporting blocks for
unanimity, five for common calibration and three for by-port calibration.
Recovery includes all five blocks. The common rule missed the port 2 risk
target despite its high recovery. By-port recovery gains over unanimity
were +9.32 [4.98, 13.34], +14.20 [−23.71, 49.48] and +6.84 [2.94, 10.74]
points, respectively. Ports 1 and 3 passed the mean criteria, but port 3
still had local risk violations.

## What happened on port 2?

Models were ranked by validation forecast RMSE. The rule takes q concordant
material votes among the top k. All selected port 2 thresholds were 0.01.
The screen is the calibration risk estimate plus the prespecified margin.

| Block | q of k | Calibration screen | Test issued / eligible | Correct | Recovery | Test risk |
|---|---|---:|---:|---:|---:|---:|
| 0 | 3 of 3 | 3.02% | 1,023 / 2,227 | 1,016 | 45.62% | 0.68% |
| 1 | 3 of 3 | 8.67% | 312 / 2,280 | 281 | 12.32% | 9.94% |
| 2 | 2 of 3 | 6.58% | 1,872 / 2,304 | 1,672 | 72.57% | 10.68% |
| 3 | None qualified | — | 0 / 2,186 | 0 | 0% | Undefined |
| 4 | None qualified | — | 0 / 2,127 | 0 | 0% | Undefined |

Across blocks the rule issued 3,207 port 2 reports: 2,969 correct, 176
opposite and 62 with immaterial references. The failure was concentrated
at longer horizons. The following breakdown is pooled and descriptive;
horizon thresholds were not fitted retrospectively.

| Month | Eligible | Issued | Correct | Opposite | Near zero | Risk |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 3,839 | 1,033 | 1,030 | 0 | 3 | 0.29% |
| 6 | 3,750 | 1,387 | 1,307 | 47 | 33 | 5.77% |
| 12 | 3,535 | 787 | 632 | 129 | 26 | 19.70% |

At month 12 the common rule's port 2 risk was 26.75% and unanimity's
was 19.03%. Even the by-port rule's pooled month-12 risk across *all*
active inputs was just 1.96%. Thus an aggregate threshold obscures a
substantial conditional failure.

## Accounting for silence

The by-port fallback issued 22,832 reports: 22,086 correct, 309 opposite
and 437 near zero. The unaffected fine gate had 524 supported signs, 208
ambiguous and 97 unresolved. Combining the two resolutions gives **23,661
reports (68.46%)**, of which **22,610 were supported (95.56% of reports)**.
The corresponding pooled unsupported share of 4.44% is not the fallback-only
mean risk. The null diagnostic issued 148, 2,113 and zero fallback signs
under unanimity, common and separate calibration respectively, out of
11,519 eligible null cells. The last rule abstained completely; this is not
proof of a low conditional error. Full selections, risk screens, counts
and denominators appear in the [result record](results_v4b7.json).

## r08 discussion brief — not an approved revision

Keep deep port-Hamiltonian forecasting central and output SHAP conditional
on an explicit reference. Distinguish three levels: forecast attribution,
external versus combined internal response, and individual interaction or
resistance only under explicit representation restrictions. Report abstention
as an outcome. The simulator supports a test of the reporting rule; it does
not certify the signs of economic mechanisms.

1. **Prediction.** Test held-out 6–12 month forecasts per country and regime
   against persistence, seasonal naive, ETS, ARIMA, ARX and matched neural
   controls, including a stable non-Hamiltonian ODE. Separate structural gains
   from the benefit of generic stability. Assess measurement-aware uncertainty
   as a secondary endpoint.
2. **Mechanism recovery.** Keep identification and signed recovery in
   controlled systems with explicit admissible families and independent
   training samples. Test whether the coarser output contribution remains
   recoverable when the fine split is unsupported. Do not substitute exact
   Shapley closure for recovery.
3. **Selective reporting.** Evaluate coverage, useful recovery, opposite
   signs and near-zero references by variable and horizon. A silent subgroup
   cannot pass reliability. Any new horizon-specific rule needs fresh
   validation; v4b.7 cannot confirm a rule inferred from its own test table.

### Multinational protocol outline for deliberation

Start with the r07 nine-country panel and an availability audit per series,
not a presumption of comparable vintages. Freeze a country-by-driver release
calendar, reference paths, minimum native target support and rolling origins
before fitting. Separate release-ordered evaluations from retrospective
reconstructions. Fit transforms and tune only inside expanding training
windows, embargo unresolved targets, never interpolate from a future release,
and evaluate all arms on matched native targets. Report per-horizon MAE in
percentage points and country-macro MASE; retain country-level results,
coverage and interval scores. On observed data test only explanation stability,
reference sensitivity and reporting frequency. Simulator labels used by
this calibration procedure are not observable economic ground truth.
No model has been fitted to the panel in this pilot.
