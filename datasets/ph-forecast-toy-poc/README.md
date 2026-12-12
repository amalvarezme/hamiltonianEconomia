# Port-Hamiltonian toy proof of concept

Debugging harness for the r06 model (Ec. 1-6) on a seeded synthetic panel with known ground truth.
Toy results are debugging evidence, not evidence for H1-H3. Findings: `REPORT.md`. Generating
parameters: `generated/TOY.md`.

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
