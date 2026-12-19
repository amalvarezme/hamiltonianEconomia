# Port-Hamiltonian toy proof of concept

Debugging harness for the r06 model (Ec. 1-6) on a seeded synthetic panel with known ground truth.
Toy results are debugging evidence, not evidence for H1-H3. Findings: `REPORT.md`. Generating
parameters: `generated/TOY.md`.

For the r07 analytical check of output Shapley accounting and identifiability,
see [v4a design](PREREG_v4a.md) and [findings](REPORT_v4a.md). Run
`.venv/bin/python -B test_v4a.py` here to print the diagnostics and run the
three analytical tests. No training, panel data or remote execution is needed.

For v4b, see the [design and pre-fit amendment](PREREG_v4b.md),
[three-arm report](REPORT_v4b.md) and [seed-level results](results_v4b.json).
From this directory, run `.venv/bin/python -B evaluate_v4b.py` to train on
synthetic states and emit JSON to stdout (progress goes to stderr).
Run `.venv/bin/python -B -m unittest test_v4b` for the oracle and scoring checks.

For v4b.2 (nonlinear, scalar observations only), see the [design](PREREG_v4b2.md),
[report](REPORT_v4b2.md) and [scores](results_v4b2.json). Run
`.venv/bin/python -B evaluate_v4b2.py` for JSON on stdout and progress on stderr,
or `.venv/bin/python -B -m unittest test_v4b2` for the targeted checks.

For v4b.3 (frozen transfer across systems and perturbation families), see the
[design](PREREG_v4b3.md), [report](REPORT_v4b3.md) and [results](results_v4b3.json).
Run `.venv/bin/python -B evaluate_v4b3.py` for JSON on stdout. It first
reconstructs the six source fits and verifies them against the v4b.2 record;
there is no target training. Run `.venv/bin/python -B -m unittest test_v4b3`
for the analytical, numerical and aggregation checks.

For v4b.4 (partial identification over multiple representation families),
see the [design](PREREG_v4b4.md), [report](REPORT_v4b4.md) and
[results](results_v4b4.json). Run `.venv/bin/python -B evaluate_v4b4.py`
to replay the frozen ensemble and print JSON, or
`.venv/bin/python -B -m unittest test_v4b4` for interval and reporting tests.

For v4b.5 (internal-sum fallback only where interaction signs were withheld),
see the [design](PREREG_v4b5.md), [report](REPORT_v4b5.md) and
[results](results_v4b5.json). Run `.venv/bin/python -B evaluate_v4b5.py`
here for JSON on stdout, or `.venv/bin/python -B -m unittest test_v4b5`
for the conditional reporting and oracle checks.

For v4b.7 (independent training blocks and calibration of abstention), see the
[design](PREREG_v4b7.md), [report and r08 discussion brief](REPORT_v4b7.md)
and [results](results_v4b7.json). Run `.venv/bin/python -B evaluate_v4b7.py`
for the five-block pilot (JSON on stdout, progress on stderr), or
`.venv/bin/python -B -m unittest test_v4b7` for the calibration checks.

For v4b.6 (neural readout, state-dependent input gains and paired port
controls), see the [design](PREREG_v4b6.md), [report](REPORT_v4b6.md) and
[results](results_v4b6.json). Run `.venv/bin/python -B evaluate_v4b6.py`
to fit 18 models and print JSON on stdout, or
`.venv/bin/python -B -m unittest test_v4b6` for the targeted checks.

Environment (isolated, CPU only; exact versions in `requirements.lock.txt`):

```bash
cd datasets/ph-forecast-toy-poc
uv venv --python 3.14 .venv
uv pip install --python .venv/bin/python numpy
uv pip install --python .venv/bin/python torch --index-url https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match
```

Reproduce:

```bash
.venv/bin/python -m unittest discover -s . -p 'test_*.py' -v      # S4 invariants (~5 s)
.venv/bin/python generate.py --seed 20261211                      # S1, writes generated/
.venv/bin/python evaluate.py --seed 20261211                      # S2-S3, ~8 min on 24 cores, writes results/
```

Files: `generate.py` (panel + negative control), `models.py` (pH model, controls a and b, naive, AR(p)),
`evaluate.py` (training, rolling origins, ACI, CRPS, port power, deletion, Shapley, Kendall W),
`test_ph_toy.py`, `results/results.json`, `results/run_log.txt`.

## v2 (nonlinear and non-stationary grid)

```bash
.venv/bin/python generate_v2.py --seed 20261211                   # generated_v2/ and TOY_v2.md
.venv/bin/python evaluate_v2.py --all --epochs 250                # 5 scenarios in parallel, ~11.5 min on 24 cores
```
Findings: `REPORT_v2.md`; results: `results_v2/results_v2.json`; tests: `test_generate_v2.py`.

## v3 (regime map, Colab-ready units)

Frozen design and predictions: `PREREG_v3.md` (written before any v3 result; append dated amendments only).
`generate_v3.py` (base = v2 `strong_on` true pH, one factor per scenario, placebo driver, misspecified and negative
controls; `generated_v3/TOY_v3.md` documents parameters and the realized port ranking for seed 0), `evaluate_v3.py`
(one unit = scenario x panel seed -> one JSON; CPU or `--device cuda`; adaptive substeps; placebo driver in every
model), `aggregate_v3.py` (pre-registered contrasts, Holm, dose table, H3 table), tests `test_generate_v3.py`,
`test_models_v3.py`. Model fixes in `models.py` keep v1/v2 defaults (device/dtype-agnostic tensors, `adaptive=True`
substeps 2/4/8/16, `n_drivers=K+1`, `n_extra_obs`).

```bash
.venv/bin/python generate_v3.py --seed 0                                            # generated_v3/ (~17 s)
.venv/bin/python evaluate_v3.py --scenario short --seed 3 --epochs 250 --members 3 \
    --workers 9 --out results_v3                                                    # one unit
for s in base short lownoise highnoise longh extrap obs2 misspec neg; do            # local smoke (~20 s, NOT evidence)
  .venv/bin/python evaluate_v3.py --scenario $s --seed 0 --epochs 3 --members 1 --out results_v3_smoke & done; wait
.venv/bin/python aggregate_v3.py results_v3_smoke
```
`results_v3_smoke/` holds a pipeline smoke only (3 epochs, 1 member, one seed): its numbers are not evidence.
The powered run (seeds 0..9 x 9 scenarios = 90 units) runs on Colab only after the operator authorizes the launch.
