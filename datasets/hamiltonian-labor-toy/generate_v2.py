"""Build a new blinded cohort fixture without touching the original H3 pilot."""

import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

from generate import HORIZON, REGIMES, flows, policy, write_csv

MESH = (240, 120)
SEPARATIONS = (0.025, 0.045, 0.075)
INITIAL_BANDS = ((0.08, 0.17), (0.30, 0.45))
EXECUTION_NOISE_SD = 0.025


def identifier(rng):
    return f"{rng.getrandbits(96):024x}"


def trajectory(rng, regime, rho, u, s, flavor):
    nominal = policy(MESH, s, rho) if rho is not None else None
    for step in range(HORIZON):
        if nominal is not None:
            v = nominal[step][round(MESH[0] * u)]
            if regime == "noisy":
                v += rng.gauss(0, EXECUTION_NOISE_SD)
        elif regime == "flat":
            v = 0.0
        elif flavor == 0:
            v = 0.08 + 0.25 * u
        else:
            v = 0.17 + 0.45 * u if step % 4 < 2 else 0.025 + 0.2 * u
        v = min(1.0, max(0.0, v))
        entering, leaving = flows(u, v, s)
        following = u + entering - leaving
        yield dict(step=step, unemployment=u, separation_probability=s,
                   vacancy_effort=v, unemployment_inflow=entering,
                   unemployment_outflow=leaving, next_unemployment=following)
        u = following


def make_bundle(seed, n):
    rng = random.Random(seed)
    fifth = n // 5
    splits = ("train",) * (3 * fifth) + ("validation",) * fifth + ("test",) * fifth
    data = {split: [] for split in dict.fromkeys(splits)}
    costs = [i / 1000 for i in range(114, 637) if 14 <= i % 50 <= 36]
    rng.shuffle(costs)
    truth = []
    for regime in REGIMES:
        assignment = list(splits)
        rng.shuffle(assignment)
        for index, split in enumerate(assignment):
            cohort = identifier(rng)
            rho = costs.pop() if regime in {"specified", "noisy"} else None
            truth.append(dict(cohort_id=cohort, split=split, regime=regime, relative_vacancy_cost=rho))
            cohort_rows = []
            for s in SEPARATIONS:
                for low, high in INITIAL_BANDS:
                    uid = identifier(rng)
                    u = 0.0 if regime == "flat" else rng.uniform(low, high)
                    actual_s = 0.0 if regime == "flat" else s
                    cohort_rows.extend(dict(cohort_id=cohort, trajectory_id=uid, **row)
                                       for row in trajectory(rng, regime, rho, u, actual_s, index % 2))
            data[split].append(cohort_rows)
    for cohorts in data.values():
        rng.shuffle(cohorts)  # Do not expose generation order (and therefore regime).
    return {split: [row for group in cohorts for row in group] for split, cohorts in data.items()}, truth


def validate(data, truth, n):
    seen_cohorts, seen_paths, stats = set(), set(), {}
    index = {r["cohort_id"]: r for r in truth}
    costs = [r["relative_vacancy_cost"] for r in truth if r["relative_vacancy_cost"] is not None]
    if len(index) != len(truth) or len(costs) != len(set(costs)):
        raise ValueError("duplicate cohort or planted cost")
    for split, rows in data.items():
        cohorts = Counter(r["cohort_id"] for r in rows)
        paths = Counter(r["trajectory_id"] for r in rows)
        per_regime = Counter(index[i]["regime"] for i in cohorts)
        required = (3 if split == "train" else 1) * (n // 5)
        if (seen_cohorts.intersection(cohorts) or seen_paths.intersection(paths)
                or set(paths.values()) != {HORIZON} or set(cohorts.values()) != {6 * HORIZON}
                or set(per_regime) != set(REGIMES) or set(per_regime.values()) != {required}
                or any(index[i]["split"] != split for i in cohorts)):
            raise ValueError("partial cohort, overlapping split, or inconsistent strata")
        seen_cohorts.update(cohorts)
        seen_paths.update(paths)
        for row in rows:
            u, v, s, entering, leaving, following = (row[k] for k in (
                "unemployment", "vacancy_effort", "separation_probability",
                "unemployment_inflow", "unemployment_outflow", "next_unemployment"))
            i, o = flows(u, v, s)
            if not all(0 <= x <= 1 for x in (u, v, s, following)) or max(
                    abs(entering-i), abs(leaving-o), abs(following-u-i+o)) > 1e-12:
                raise ValueError("r02 transition or bound violated")
            if index[row["cohort_id"]]["regime"] == "flat" and v != 0:
                raise ValueError("flat negative control is not flat")
        stats[split] = dict(cohorts=len(cohorts), trajectories=len(paths), rows=len(rows))
    if seen_cohorts != set(index):
        raise ValueError("cohort and truth keys disagree")
    return stats


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seed", type=int, default=20261211)
    cli.add_argument("--cohorts-per-regime", type=int, default=40)
    cli.add_argument("--output", type=Path, default=Path(__file__).parent / "generated-v2")
    a = cli.parse_args()
    if not 5 <= a.cohorts_per_regime <= 80 or a.cohorts_per_regime % 5:
        cli.error("cohorts per regime must be a multiple of five, between 5 and 80")
    if a.output.exists() or a.output.is_symlink():
        cli.error("output already exists; use a fresh directory")
    data, truth = make_bundle(a.seed, a.cohorts_per_regime)
    splits = validate(data, truth, a.cohorts_per_regime)
    a.output.mkdir(parents=True, exist_ok=False)
    for name, rows in data.items():
        write_csv(a.output / f"{name}.csv", rows)
    write_csv(a.output / "scoring-truth.csv", truth)
    report = dict(passed=True, version=2, proposal="r02", seed=a.seed, splits=splits,
                  horizon=HORIZON, trajectories_per_cohort=6, policy_mesh=MESH,
                  execution_noise_sd=EXECUTION_NOISE_SD,
                  files={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in sorted(a.output.glob("*.csv"))})
    (a.output / "validation.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(splits))


if __name__ == "__main__":
    main()
