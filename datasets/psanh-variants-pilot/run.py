"""Runs every missing (arm, fold) of the pilot: run.py OUTDIR FIRST LAST ARM [ARM ...]"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

here, out = Path(__file__).resolve().parent, Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
env = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")


def job(arm, year):
    f = out / f"{arm}-{year}.csv"
    if f.exists():
        return 0
    return subprocess.run([sys.executable, str(here / "variants.py"), str(f), "--fold", str(year), "--arm", arm], env=env).returncode


jobs = [(arm, y) for y in range(int(sys.argv[3]), int(sys.argv[2]) - 1, -1) for arm in sys.argv[4:]]
with ThreadPoolExecutor(18) as ex:
    codes = list(ex.map(lambda j: job(*j), jobs))
print("failed:", [j for j, c in zip(jobs, codes) if c] or "none")
