# Peer-country coherence pilot · stages 1–4

Standalone, retrospective experiment on 19 economies. Not the older monthly protocol, not
a Hamiltonian experiment, and not a test of transfer to unseen economies. Colombia is a peer.
Inputs: eight historical quarterly triples of participation, employment/population and
unemployment rates. No education, vacancies, future covariates or auxiliary labels. See
[the survey lock and split](DATA.md), [references B0–B4](CONTROLS.md) and [neural methods](NETWORKS.md).

## Reproduction

Use an isolated environment with Python 3.14.10, NumPy 2.5.5 and PyTorch 2.15.0+cpu.
No network, credentials or downloads are needed with the recorded environment and raw files.
From this folder, point PY to the environment's absolute Python executable:

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
"$PY" -B -m unittest discover -v
"$PY" -B pilot.py probe FreshTiming
"$PY" -B pilot.py run FreshResults
"$PY" -B report.py FreshResults
```

Use fresh output paths. [Settings](config.json) and [source hashes](Results/run.json) identify
the release. A second CPU run reproduced the five numeric CSVs byte for byte, excluding runtime.
For both horizons networks use the same full training sample per seed, with checkpoints
chosen on the same validation dates; they see only the latest eight known quarters at inference.
Controls B2–B4 re-estimate at each origin using the available country history. Thus only
within-backbone comparisons isolate coherence. The neural models have no explicit country ID
or calendar-quarter feature. For h=4, B0 and B1 necessarily coincide.

## Results and decision boundaries

[Scores](Results/scores.csv) average errors, not forecasts, across five paired seeds,
countries and eligible target quarters. Controls are deterministic and forecast unemployment
only. MAE in percentage points (pp); smaller is better.

| Method | One quarter | Four quarters |
|---|---:|---:|
| Persistence | 0.4501 | 0.5217 |
| Same quarter last year | 0.5338 | 0.5217 |
| Dynamic regression, seasonal AR errors | 0.3244 | 0.6849 |
| Half seasonal change | 0.3286 | 0.5203 |
| Markov stock proxy | 0.4479 | 0.5667 |
| GRU free / projected / soft / exact | 0.4431 / 0.4436 / 0.4427 / 0.4433 | 0.5006 / 0.5019 / 0.4996 / 0.5016 |
| Transformer free / projected / soft / exact | 0.4440 / 0.4447 / 0.4428 / 0.4442 | 0.4996 / 0.5005 / 0.5045 / 0.5020 |

- Accounting gap: absolute E − P(1 − U/100), in pp. The share above 0.002 pp is a strict
  rounding-scale diagnostic, not a welfare or economic materiality criterion. Both C1 and C3
  have zero violations by construction, versus 89.47% and 95.79% for free GRU and Transformer
  at h=1. Those free mean gaps are only 0.0135 and 0.0234 pp. C2 is not a guarantee.
- For GRU at h=1, C3 minus C0 MAE is +0.00014 pp; C3 minus C1 is −0.00032 pp.
  Exact training does not establish a meaningful predictive benefit over post-processing.
  C3 beats the regression on only 2/19 countries at h=1. At h=4 the lowest observed MAE was
  the soft GRU, but its forecasts still violated the tolerance 85.05% of the time.
- [Paired contrasts](Results/paired.csv) average seed losses then countries within a date.
  Positive differences favour the reference. Resample dates in circular blocks of four,
  5,000 draws, same date indices per method and country within horizon. Report two-sided
  percentile 95% intervals and one-sided 95% upper bounds. The exploratory 5% relative
  screen requires the upper bound of model absolute error minus 1.05 times reference absolute
  error to be negative. At h=1 exact GRU passes that screen vs free GRU (−0.02144 pp)
  but fails vs regression (+0.13022 pp). The 5% rule is not a validated utility threshold.
- Only eight h=1 dates and five h=4 dates survive. The latter are 2024Q4–2025Q4; the
  horizons do not cover identical dates. Two or fewer effective four-quarter blocks and
  earlier exploration of the data preclude confirmatory inference. No p-values, adjusted
  rejections or claims of formal non-inferiority. Never count seeds or countries hit by
  common shocks as independent replications. No model ranking was used to retune the run.

[Predictions](Results/forecasts.csv) · [country metrics](Results/countries.csv) ·
[training and validation curves](Results/curves.svg) · [epoch history](Results/history.csv) ·
[timing probe](Timing/timing.json) · [per-fit runtime](Results/runtime.csv).
