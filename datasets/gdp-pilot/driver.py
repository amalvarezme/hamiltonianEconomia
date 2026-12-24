"""Run every (arm, fold) job, at most 8 processes of one thread; finished folders are kept.

Usage: <venv python> driver.py
"""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")


def job(arm_year):
    arm, year = arm_year
    out = HERE / f"Results/{arm}/{year}"
    if (out / "run.json").exists():
        return 0
    return subprocess.run([sys.executable, "-B", "-W", "ignore", str(HERE / "run.py"), str(out), arm, str(year)],
                          env=ENV).returncode


if __name__ == "__main__":
    start = time.time()
    jobs = [(a, y) for y in range(2022, 2011, -1) for a in "ABCD"]
    with ThreadPoolExecutor(8) as pool:
        codes = list(pool.map(job, jobs))
    failed = [j for j, c in zip(jobs, codes) if c]
    (HERE / "Results/driver.json").write_text(json.dumps(dict(jobs=len(jobs), workers=8, failed=failed,
                                                             wall_seconds=round(time.time() - start, 1))) + "\n")
    print("failed", failed, f"wall {time.time() - start:.0f}s")
    sys.exit(bool(failed))
