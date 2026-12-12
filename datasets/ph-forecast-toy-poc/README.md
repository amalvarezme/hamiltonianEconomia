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
