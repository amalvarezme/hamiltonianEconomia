# E1 timing probe — protocol v01

See the [local implementation plan](../IMPLEMENTATION_PLAN.md) for the
checks required before these timings can guide a full run.

## Current control B — additive input, 13 December 2026

The [local timing record](additive_e1.json) uses the additive reading of
[r08, matched controls](../../../proposals/research-concept-hamiltonian-informed-neural-forecasting-of-unemployment-r08.md#L68):
`-1.5 x + f(x) + G w`. The learned 2 × 2 matrix starts at 0.1 times a
standard normal draw after the two spectrally normalized layers. It does
not depend on the state. Matching the full trainable count before fitting
selects width 57 (1,231 parameters vs 1,229 for pH and 1,215 for A).
The pH ports remain state dependent. This is a comparator change following
a numerical failure, not merely a faster implementation of the old field.
Disclose this difference when interpreting H1. No scores were compared.

All 18 cached timing fits finished at seed 0. Each cell below is training
seconds for 300 updates, with one thread, using the final Colombian origin
of COL-M or four-Q. These are separate runs, not uncertainty intervals.

| Cutoff | Frequency | pH | A | B |
| --- | --- | ---: | ---: | ---: |
| Primary | Monthly | 25.38 | 3.23 | 7.24 |
| Primary | Quarterly | 12.73 | 1.26 | 3.13 |
| lag1 | Monthly | 23.21 | 3.38 | 7.74 |
| lag1 | Quarterly | 32.42 | 1.51 | 3.74 |
| lag2 | Monthly | 30.86 | 3.55 | 8.31 |
| lag2 | Quarterly | 22.81 | 1.94 | 4.33 |

The six uncached primary fits also finished. For B, the cached and
uncached primary traces matched exactly on outputs, gradients, losses
and substep counts at both frequencies. The largest accepted primary
training ratios for B were 0.45713 monthly and 0.48748 quarterly.
These are empirical checks, not a proof on every origin or seed.

For the supplementary delay timings, use the same verified panel with
the matching `lag1` or `lag2` rows of `temporal/windows.csv`. Expand from
the first admissible start in each variant through its cutoff, standardize
that prefix and call `fit` with each native lead increased by the delay.
Keep origin and targets fixed. The record stores cutoffs, extended leads
and diagnostics. The standard CLI below only runs the primary fits; its
automatic delay projection reuses primary times. Use the separate
delay-specific estimates in the local timing record for planning.

### Local throughput

The short test repeats the six ten-update tasks 20 times in one queue.
The sustained test starts N simultaneous one-worker CLI runs in separate
directories. Each repeats all six primary 300-update fits. All 240 repeated
fits reproduced the serial solver diagnostics. They are not new seeds.

| N | Short test, s | Sustained fits | Sustained wall, s | Effective speedup |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 7.38 | 48 | 83.00 | 5.11× |
| 12 | 6.25 | 72 | 91.11 | 6.99× |
| 20 | 6.29 | 120 | 147.83 | 7.18× |

Effective speedup = N × 53.052 serial fit seconds / sustained wall seconds,
including startup in the denominator. Compare throughput, not raw duration,
because sustained work increases with N. Each setting was measured once.
The real campaign has different data lengths, seeds and scheduling overhead.

## Prior state-dependent B — superseded for E1

**13 December 2026.** [Earlier checked results](rehearsal_e1.json):
five of six fits finished. Monthly B stopped at update 147 in both runs:
ratio 0.531452 > 0.5 at 16 substeps, despite residual 1.97e-12. This is
a contraction-screen failure, not evidence of divergent iterates. Do not
change the ladder, tolerate the failure or replace the seed silently.

The cached and reference paths agreed exactly on the completed B traces
(146 monthly updates and 300 quarterly updates). An earlier cache sharing
autograd nodes drifted in the quarterly fit and was discarded. For a paired
timing check, run B quarterly alone in one process, uncached, cached, cached,
uncached, with seed 0 reset each time. Mean training time was 19.33 s without
and 15.32 s with the cache (20.7% less, two observations each). The concurrent
full-run timings are not that comparison. No monthly speedup is claimed.

| Processes | Same 120 ten-update tasks, CLI wall seconds |
| ---: | ---: |
| 8 | 8.23 |
| 12 | 6.85 |
| 20 | 7.01 |

These measurements predate the additive change. Never extrapolate failed fits.

## Reproduce the current primary rehearsal

From `datasets/panel-r08/timing/`, using the existing toy environment:

```sh
PY="$(cd ../../ph-forecast-toy-poc && pwd)/.venv/bin/python"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
"$PY" -B -m unittest test_probe_e1
OUT=$(mktemp -d)
"$PY" -B probe_e1.py --out "$OUT/additive" --workers 1
"$PY" -B probe_e1.py --out "$OUT/reference" --workers 1 --uncached
"$PY" -B compare_b.py
```

The full rehearsal attempts six fits at seed 0, not a campaign. Recheck
enrollment before training. All workers use float64 and one Torch thread.
Use separate output directories for distinct experiments. Only the parent
writes checkpoints, under an exclusive Linux directory lock. Resume by
repeating the same command. Completed and failed units are retained, not
retrained. Changes to the code, environment stamp, input manifest or design
require a fresh directory. Failures return nonzero and suppress projections.
The optional `--steps 10 --repeats 20` measures throughput on the same 120
short tasks; repetitions are not additional seeds. Compare `--workers 8`,
`12` and `20` in fresh directories.

The solver checks the returned state and records separate training and
prediction diagnostics. It rejects unresolved last attempts and invalid
energy balance. Control B caches the exact spectral weights only inside
gradient-free iterations of one rollout. Differentiable calls recompute
them to preserve gradient addition order. `compare_b.py` compares all
completed updates, forecasts, gradients, training losses and substep counts.
Its success means the two paths agree, not that either fit succeeded.

## Historical timing only — do not use for launch

The original command timed one fit per arm at the last origin of
COL-M (2020-12, monthly leads 6/9/12) and of four-Q Colombia (2020-Q4,
quarterly leads 2/3/4): full training budget, float64, one thread, seed 0,
adaptive substeps 2/4/8/16. It measures cost only; no score is computed or
kept. Output: [timing_e1.json](timing_e1.json).

Run on 2026-12-13, idle 24-core machine, torch 2.15.0+cpu. Matched widths:
pH 16 (1229 parameters), control A 13 (1215), control B 24 (1234).

| Fit | pH | A | B |
|---|---:|---:|---:|
| Monthly, seconds | 22.6 | 3.0 | 128.6 |
| Quarterly, seconds | 11.7 | 1.2 | 25.8 |
| Mean substeps, monthly / quarterly | 2.0 / 2.2 | 2.0 / 2.0 | 10.4 / 7.5 |

Control B drives the cost: in 40% of its monthly training months it needs
the top of the ladder (16 substeps). No final forecast reported an unresolved
month. The original probe reset the training flag before prediction, so that record cannot
certify training convergence. In the final forecast diagnostics, the pH
residual stayed below 7e-12 and the balance error below 1e-11 (limit 1e-8),
with no discrete-gradient fallback.

Projected single-thread CPU time for six seeds and three arms: primary
calendar 29.5 h (3708 fits), lag1 28.8 h, lag2 25.2 h, or about 1.5, 1.4
and 1.3 h of wall time with 20 parallel processes. The projection reuses the
last-origin fit time for every origin and the zero-delay time for the delay
audits; seed-to-seed variation was not measured. Every estimate exceeds the
20-minute local limit, so the campaign needs a separately approved execution
route.
