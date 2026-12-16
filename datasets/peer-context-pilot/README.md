# Calendar, country and economic inputs · second peer pilot

The [locked design](DESIGN.md) extends the [19-economy pilot](../peer-coherence-pilot/README.md).
This is a matched retrospective ablation, not a new test sample or a Hamiltonian study.
Each model uses the same quarterly labour history, seeds 801–805, 40 epochs and validation rule
as before. No test performance was used to change hyperparameters. **base** reproduces
every prior neural prediction exactly. Q = target quarter, I = country ID, E = lagged
CPI, exchange-rate and industrial-production changes plus advanced education share and masks.
The quarter indicator is not a general test of all seasonal models, nor is an ID a causal
measure of institutions.

## What changed?

Unemployment MAE (percentage points), exact accounting at training (C3), equal country weights.
All 19 economies are evaluated on eight target quarters at h=1 and five at h=4.

| Information | GRU h=1 | Transformer h=1 | GRU h=4 | Transformer h=4 |
|---|---:|---:|---:|---:|
| Base | 0.4433 | 0.4442 | 0.5016 | 0.5020 |
| Q only | 0.4411 | 0.4415 | 0.5011 | 0.5182 |
| I only | 0.4440 | 0.4446 | 0.6039 | 0.6319 |
| E only | 0.4408 | 0.4451 | 0.5493 | 0.5601 |
| Q + I | 0.4341 | 0.4390 | 0.5742 | 0.6058 |
| Q + I + masks | 0.4330 | 0.4389 | 0.5560 | 0.6100 |
| Q + I + E | 0.4358 | 0.4384 | 0.5567 | 0.5733 |
| Regression with SARIMA errors | 0.3244 | 0.3244 | 0.6849 | 0.6849 |
| Damped seasonal change | 0.3286 | 0.3286 | 0.5203 | 0.5203 |

- At h=1 full context improved C3 in 12/19 economies for GRU and 14/19 for Transformer.
  The average marginal contribution of Q across four matched settings was −0.00717 and
  −0.00474 pp, respectively. Neither model caught the seasonal statistical references.
- At h=4 full context hurt C3 in 15/19 and 14/19 economies respectively. Across four
  conditioned comparisons, adding the country ID raised MAE by 0.04373 and 0.06055 pp.
  This is not evidence that all ways of modelling country differences are harmful.
- Versus QI with availability masks, actual economic values changed h=1 MAE by +0.00280
  and −0.00044 pp. Advanced education alone changed it by +0.00225 and +0.00089 pp
  on the same masks. No robust short-horizon gain from the economic block. Removing
  anomalous Australian industry data changed the C3 full-context score by <0.004 pp
  in all four comparisons. Missingness is not equivalent to an economic zero.
- C1 projection and C3 enforced coherence have zero violations above 0.002 pp. That is
  a construction property, not an accuracy gain. Only a handful of dates are available.
  The synchronized temporal block intervals are descriptive; no confirmatory significance,
  non-inferiority or causality claim. Seeds and overlapping dates are not independent.

## Evidence

[Scores](Results/scores.csv) · [country results](Results/countries.csv) ·
[paired effects](Results/contrasts.csv) · [paired references](Results/references.csv) ·
[full-context learning curves](Results/curves.svg) · [observed tokens](Timing/coverage.csv).
Read [macro](MACRO.md) and [labour](LABOUR.md) for attribution and limitations.
Vacancies cover too few countries; no comparable policy rate was verified. No artificial
vacancies, interpolated annual education or future economic values were used.

## Reproduce locally

Keep both pilot folders as siblings. Use the first pilot's Python 3.14.10 environment
(NumPy 2.5.5, CPU PyTorch 2.15.0). From this directory with PY set to its absolute path,
use a fresh copy without Results for a full replay; training refuses existing output folders.

    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
    "$PY" -B macro.py --check
    "$PY" -B labour.py | cmp - labour.csv
    "$PY" -B run.py probe FreshTiming
    for model in GRU Transformer; do
      for h in 1 4; do
        "$PY" -B run.py train "Results/$model-$h" --model "$model" --horizon "$h"
      done
    done
    "$PY" -B comparison.py
    "$PY" -B -m unittest discover -v

Four isolated shards contain compressed forecasts and histories, run hashes and runtimes.
14 conditions × 2 architectures × 2 horizons × 3 trained arms × 5 seeds = 840 fits;
C1 is projected from C0. Total 138,320 forecast rows including C1. A separate seed-801
replay matched all forecasts and histories for the full and masks-only context in all
four shards. The output audit also checks all matched baseline values against pilot one.
