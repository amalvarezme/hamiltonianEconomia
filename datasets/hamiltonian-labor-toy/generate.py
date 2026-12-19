"""Local synthetic labor trajectories for the r02 proof-of-concept design."""

import argparse
import csv
import hashlib
import json
import math
import random
from collections import Counter
from functools import lru_cache
from pathlib import Path

HORIZON = 12
SENSITIVITY = 2.0
COARSE, FINE = (90, 40), (180, 80)
CANDIDATES = tuple(n / 100 for n in range(10, 66, 5))
PLANTED = (0.20, 0.45)
REGIMES = ("specified", "noisy", "misspecified", "flat")
SPLITS = ("train",) * 6 + ("validation",) * 2 + ("test",) * 2
RECOVERY_TOL, ACTION_GAP = 0.10, 0.01


def flows(u, v, separation):
    return separation * (1 - u), -math.expm1(-SENSITIVITY * v) * u


@lru_cache
def action_grid(mesh, separation):
    n, m = mesh
    actions = tuple(j / m for j in range(m + 1))
    transitions = []
    for i in range(n + 1):
        u = i / n
        row = []
        for v in actions:
            entering, leaving = flows(u, v, separation)
            point = n * (u + entering - leaving)
            lo = min(n - 1, int(point))
            row.append((lo, point - lo))
        transitions.append(row)
    return actions, transitions


@lru_cache
def policy(mesh, separation, rho):
    """Finite-horizon DP with linear interpolation of the next-state value."""
    n, m = mesh
    actions, transitions = action_grid(mesh, separation)
    vacancy_cost = tuple(0.5 * rho * v * v for v in actions)
    future = [0.5 * (i / n) ** 2 for i in range(n + 1)]
    backward = []
    for _ in range(HORIZON):
        values, decisions = [], []
        for i, row in enumerate(transitions):
            q = [cost + future[lo] * (1 - w) + future[lo + 1] * w
                 for cost, (lo, w) in zip(vacancy_cost, row)]
            j = min(range(m + 1), key=q.__getitem__)
            decisions.append(actions[j])
            values.append(0.5 * (i / n) ** 2 + q[j])
        future = values
        backward.append(decisions)
    return tuple(reversed(backward))


def trajectory(rng, regime, rho):
    u = 0.0 if regime == "flat" else rng.uniform(0.12, 0.40)
    s = 0.0 if regime == "flat" else 0.045
    optimal = policy(FINE, s, rho) if regime in ("specified", "noisy") else None
    for step in range(HORIZON):
        if optimal is not None:
            v = optimal[step][round(FINE[0] * u)]
            if regime == "noisy":
                v = min(1.0, max(0.0, v + rng.gauss(0, 0.025)))
        else:
            v = 0.0 if regime == "flat" else min(1.0, 0.08 + 0.25 * u)
        entering, leaving = flows(u, v, s)
        following = u + entering - leaving
        yield dict(step=step, unemployment=u, separation_probability=s, vacancy_effort=v,
                   unemployment_inflow=entering, unemployment_outflow=leaving,
                   next_unemployment=following)
        u = following


def assess_profile(errors):
    best = min(errors, key=errors.__getitem__)
    near = [rho for rho in sorted(errors) if errors[rho] <= errors[best] + ACTION_GAP + 1e-12]
    unresolved = any(abs(rho - best) > RECOVERY_TOL * best + 1e-12 for rho in near)
    return (None if unresolved else best), near


def match_actions(rows, mesh):
    """Equation 6 diagnostic only; it never receives planted prices."""
    s = rows[0]["separation_probability"]
    n = mesh[0]
    errors = {}
    for rho in CANDIDATES:
        table = policy(mesh, s, rho)
        errors[rho] = math.sqrt(math.fsum(
            (row["vacancy_effort"] - table[row["step"]][round(n * row["unemployment"])]) ** 2
            for row in rows
        ) / len(rows))
    return assess_profile(errors)


def make_bundle(seed):
    rng = random.Random(seed)
    data = {split: [] for split in dict.fromkeys(SPLITS)}
    truth = []
    for regime in REGIMES:
        for rho in PLANTED:
            assignment = list(SPLITS)
            rng.shuffle(assignment)
            for split in assignment:
                uid = f"{rng.getrandbits(96):024x}"
                data[split].extend(dict(trajectory_id=uid, regime=regime, **row)
                                   for row in trajectory(rng, regime, rho))
                truth.append(dict(trajectory_id=uid, regime=regime,
                                  relative_vacancy_cost=None if regime == "misspecified" else rho))
    return data, truth


def validate(data, truth):
    checks, seen = {}, set()
    split_counts = {}
    for split, rows in data.items():
        counts = Counter(row["trajectory_id"] for row in rows)
        split_counts[split] = len(counts)
        if seen.intersection(counts) or set(counts.values()) != {HORIZON}:
            raise ValueError("partial trajectory or split overlap")
        seen.update(counts)
        for row in rows:
            u, v, s, following = (row[key] for key in (
                "unemployment", "vacancy_effort", "separation_probability", "next_unemployment"))
            entering, leaving = flows(u, v, s)
            actual = (row["unemployment_inflow"], row["unemployment_outflow"], following)
            expected = (entering, leaving, u + entering - leaving)
            if (not all(0 <= value <= 1 for value in (u, v, s, following)) or
                    not all(math.isclose(a, b, rel_tol=0, abs_tol=1e-12)
                            for a, b in zip(actual, expected))):
                raise ValueError("r02 state or flow invariant violated")
    if len(seen) != len(truth) or seen != {row["trajectory_id"] for row in truth}:
        raise ValueError("scoring keys do not match observations")
    checks["split_trajectories"] = split_counts
    for regime, rho in (("specified", 0.20), ("specified", 0.45), ("flat", 0.20)):
        rows = list(trajectory(random.Random(123), regime, rho))
        coarse, _ = match_actions(rows, COARSE)
        fine, near = match_actions(rows, FINE)
        stable = coarse is not None and fine is not None and abs(coarse - fine) <= RECOVERY_TOL * fine
        key = "flat_control" if regime == "flat" else f"specified_probe_{rho:.2f}"
        checks[key] = dict(point_status="resolved" if stable else "inconclusive",
                           near_minimum_count=len(near),
                           estimate=fine if stable else None)
        if regime == "flat" and (stable or len(near) != len(CANDIDATES)):
            raise ValueError("flat control cannot identify a vacancy cost")
    return checks


def write_csv(path, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=20261210)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "generated")
    args = parser.parse_args()
    if args.output.exists() or args.output.is_symlink():
        parser.error("output already exists; choose an unused directory")
    data, truth = make_bundle(args.seed)
    checks = validate(data, truth)
    args.output.mkdir(parents=True, exist_ok=False)
    for split, rows in data.items():
        write_csv(args.output / f"{split}.csv", rows)
    write_csv(args.output / "scoring-truth.csv", truth)
    report = dict(passed=True, proposal="r02", seed=args.seed, horizon=HORIZON,
                  rules=dict(relative_recovery_tolerance=RECOVERY_TOL, action_rmse_gap=ACTION_GAP,
                             coarse_mesh=COARSE, fine_mesh=FINE, cost_grid=CANDIDATES),
                  checks=checks,
                  files={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in sorted(args.output.glob("*.csv"))})
    (args.output / "validation.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(dict(output=str(args.output), **checks)))


if __name__ == "__main__":
    main()
