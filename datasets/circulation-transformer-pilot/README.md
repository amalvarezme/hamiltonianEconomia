# Third pilot: circulation and forecasts of labour transitions

**Primary finding:** the history-anchored port-Hamiltonian Transformer did not improve
the quarterly transition matrix forecast. The simple trailing-year mean was better than
any Transformer on that outcome. Keeping circulation helped the discrete Markov model
relative to its own reversible version; this is not a specifically Hamiltonian advantage.

[Locked design](DESIGN.md) · [Data and splits](DATA.md) · [Mathematical derivation](DYNAMICS.md) ·
[Settings](config.json) · [All scores](Results/summary.csv) · [Country scores](Results/countries.csv) ·
[Paired differences](Results/paired.csv) · [Learning curves](Results/curves.svg)

## Scope

One step ahead in the native frequency, no pooling of monthly and quarterly series.
The 90 fits are 2 frequencies × 3 transition maps × 3 strengths × 5 matched seeds.
Each uses the same encoder, training budget and nine supervised entries. Each full
fit is also evaluated at zero and half circulation without retraining. All 30,914
saved matrices include these interventions and seven deterministic controls; they
are not independent trials. Each source matrix has prior status on rows and current
status in columns, E/U/I. The release is retrospective; 2026 is unused.

## Results

Mean absolute errors in percentage points; first average equally over the nine cells
and seeds, then over dates within country and equally across countries. The primary
quarterly panel uses all 12 target quarters in 2023–25 (20 countries, 240 targets).
Monthly: Australia, Uruguay and the US (97 targets, unequal coverage). U refers to
the linked sample, not the published national rate: project the previous destination
shares through the estimated matrix, then divide unemployment by participation.

| Method | Quarterly matrix | Quarterly U | Monthly matrix | Monthly U |
|---|---:|---:|---:|---:|
| Trailing-year mean matrix | 1.439 | 0.363 | 0.892 | 0.224 |
| Same phase last year | 1.485 | 0.322 | 0.933 | 0.245 |
| Markov, full | 1.510 | 0.352 | 0.986 | 0.278 |
| CTMC, full | 1.543 | 0.450 | 1.007 | 0.332 |
| Anchored pH, full | 1.673 | 0.365 | 1.058 | 0.224 |

The primary full pH minus full Markov contrast was +0.163 pp (descriptive 95% block
interval +0.111 to +0.218); pH won in 4/20 countries and lost in the aggregate in
all five seed pairs. Against unanchored CTMC the difference was +0.130 pp. In all
27 eligible quarterly countries, the order remained mean (1.583), seasonal (1.634),
Markov (1.651), CTMC (1.679), anchored pH (1.799). The fixed reference is restrictive:
each pH step preserves the stationary vector of the smoothed trailing matrix, even
when the actual transition law changes. Its usefulness is testable, not guaranteed.

| Quarterly matrix MAE | Off | Half | Full |
|---|---:|---:|---:|
| Markov, separate fits | 1.590 | 1.524 | 1.510 |
| Markov, fixed full weights | 1.663 | 1.528 | 1.510 |
| CTMC, separate fits | 1.592 | 1.546 | 1.543 |
| Anchored pH, separate fits | 1.719 | 1.675 | 1.673 |
| Anchored pH, fixed full weights | 1.764 | 1.677 | 1.673 |

Full versus half pH differed by just −0.0015 pp (−0.0128 to +0.0134) after refitting.
The full Markov model's better matrix MAE relative to no circulation did **not**
improve linked unemployment MAE after refitting (0.352 vs 0.342). On monthly matrices
the anchored full model lost to the discrete one in all three countries; the derived
unemployment comparison went the other way. In Uruguay, absent from training and
validation, full pH gave 0.949 matrix MAE vs 0.884 for Markov, but U MAE 0.282 vs
0.348. The trailing mean gave 0.791 and 0.276. No evidence here for replacing it.

Intervals preserve dates across countries using circular blocks, not independent
seeds or country replicates. Only three annual cycles or fewer are present; the
intervals are exploratory and not multiplicity-adjusted. Do not use them as formal
significance tests. Correlated revisions, survey definitions and contemporaneous
cohort changes limit interpretation. No direct Colombia validation is available.

## Reproduce offline

Keep this folder next to [the frozen source](../international-labour-flows/README.md).
Use an isolated environment matching Results/Q/run.json (Python 3.14.10, PyTorch CPU
2.15.0+cpu and NumPy 2.5.5). With PY pointing to its Python executable, in a fresh
copy of the source without the output directories:

    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
    "$PY" -B runner.py probe Timing
    "$PY" -B runner.py Q Results/Q
    "$PY" -B runner.py M Results/M
    "$PY" -B scores.py
    "$PY" -B -m unittest discover -v

Each frequency directory stores compressed predictions and epochs, times by fit and
the code/input hashes. A second complete training run matched both compressed files
byte for byte at both frequencies. The scoring step checks the original hashes,
reference forecasts, target keys, MAE, nonnegativity, unit row sums and checkpoints.
The precision, invariant-distribution and reversibility tests are conformance checks,
not empirical evidence for a structural law.
