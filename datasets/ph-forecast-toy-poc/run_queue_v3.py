"""Run a queue of v3 evaluation units (scenario x panel seed) with a fixed number of parallel processes.

Resumable: a unit whose result JSON already exists is skipped, so a restarted session continues where the
previous one stopped. Writes a manifest (code hashes, settings, host) and an append-only progress log next to
the results, so the run can be audited after download.

Usage:
    python run_queue_v3.py --out results_v3 --seeds 0-9 --parallel 8 --epochs 250 --members 3
"""
import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCENARIOS = ["base", "short", "lownoise", "highnoise", "longh", "extrap", "obs2", "misspec", "neg"]
CODE = ["generate.py", "generate_v2.py", "generate_v3.py", "models.py", "evaluate.py", "evaluate_v2.py",
        "evaluate_v3.py", "aggregate_v3.py", "run_queue_v3.py", "PREREG_v3.md"]


def parse_seeds(text):
    seeds = []
    for part in text.split(","):
        if "-" in part:
            lo, hi = part.split("-")
            seeds.extend(range(int(lo), int(hi) + 1))
        else:
            seeds.append(int(part))
    return seeds


def unit_path(out, scen, seed):
    return out / f"{scen}__seed{seed:03d}.json"


def log(out, msg):
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {msg}"
    print(line, flush=True)
    with open(out / "progress.log", "a") as f:
        f.write(line + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results_v3")
    ap.add_argument("--seeds", default="0-9")
    ap.add_argument("--scenarios", default=",".join(SCENARIOS))
    ap.add_argument("--parallel", type=int, default=8)
    ap.add_argument("--epochs", type=int, default=250)
    ap.add_argument("--members", type=int, default=3)
    ap.add_argument("--adaptive-arms", default="ph b_learned")
    args = ap.parse_args()

    out = (HERE / args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    units = [(s, k) for k in parse_seeds(args.seeds) for s in args.scenarios.split(",")]
    manifest = dict(
        settings=vars(args), units=len(units), started=time.strftime("%Y-%m-%dT%H:%M:%S"),
        host=dict(node=platform.node(), python=platform.python_version(), cpus=os.cpu_count()),
        code_sha256={f: hashlib.sha256((HERE / f).read_bytes()).hexdigest() for f in CODE if (HERE / f).exists()},
    )
    try:
        import numpy, torch
        manifest["host"].update(numpy=numpy.__version__, torch=torch.__version__)
    except ImportError:
        pass
    (out / f"manifest_{int(time.time())}.json").write_text(json.dumps(manifest, indent=2))

    pending = [u for u in units if not unit_path(out, *u).exists()]
    log(out, f"start units={len(units)} pending={len(pending)} parallel={args.parallel}")
    running = {}
    failed = 0
    while pending or running:
        while pending and len(running) < args.parallel:
            scen, seed = pending.pop(0)
            cmd = [sys.executable, str(HERE / "evaluate_v3.py"), "--scenario", scen, "--seed", str(seed),
                   "--epochs", str(args.epochs), "--members", str(args.members), "--device", "cpu",
                   "--threads", "1", "--workers", "1", "--out", str(out),
                   "--adaptive-arms", *args.adaptive_arms.split()]
            errf = open(out / f"{scen}__seed{seed:03d}.stdout", "w")
            running[(scen, seed)] = (subprocess.Popen(cmd, cwd=HERE, stdout=errf, stderr=subprocess.STDOUT),
                                     time.time(), errf)
            log(out, f"launch {scen} seed={seed}")
        time.sleep(5)
        for key, (proc, t0, errf) in list(running.items()):
            if proc.poll() is None:
                continue
            errf.close()
            del running[key]
            ok = proc.returncode == 0 and unit_path(out, *key).exists()
            failed += 0 if ok else 1
            log(out, f"{'done' if ok else 'FAILED'} {key[0]} seed={key[1]} rc={proc.returncode} "
                     f"sec={time.time() - t0:.0f}")
    done = sum(unit_path(out, *u).exists() for u in units)
    log(out, f"finish done={done}/{len(units)} failed={failed}")


if __name__ == "__main__":
    main()
