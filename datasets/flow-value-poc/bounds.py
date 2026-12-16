"""Offline exact transportation bounds; sample validation and Serbia diagnostic."""
import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import lcm
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
PANEL = ROOT.parent / "peer-coherence-pilot"
FLOW_PATH = ROOT.parent / "international-labour-flows" / "matrices.csv"
sys.path[:0] = [str(PANEL), str(FLOW_PATH.parent)]
import panel
from matrices import CELLS, imbalance

EDGES = tuple((i, 3 + j) for i in range(3) for j in range(3))
CYCLE = (0, 1, -1, -1, 0, 1, 1, -1, 0)


def tree_bases():
    """Order the five edges of each spanning tree by leaf removal."""
    for basis in combinations(range(9), 5):
        remaining = list(basis)
        operations = []
        while remaining:
            degree = Counter(node for k in remaining for node in EDGES[k])
            leaf = next((node for node, n in degree.items() if n == 1), None)
            if leaf is None:
                break  # The support contains a cycle: not an independent basis.
            k = next(k for k in remaining if leaf in EDGES[k])
            i, j = EDGES[k]
            operations.append((k, leaf, j if leaf == i else i))
            remaining.remove(k)
        if not remaining:
            yield operations


BASES = tuple(tree_bases())


def margins(table):
    return [sum(table[i:i+3]) for i in range(0, 9, 3)], [sum(table[j::3]) for j in range(3)]


def mobility(table):
    return sum(table) - table[0] - table[4] - table[8]


def circulation(table):
    return sum(x * y for x, y in zip(table, CYCLE, strict=True))


def transport_bounds(r, c):
    """Sharp joint-statistic and individual-cell extrema, in the margin units."""
    mass = sum(r)
    if mass <= 0 or sum(c) != mass or len(r) != 3 or len(c) != 3 or min(*r, *c) < 0:
        raise ValueError(f"Invalid common-cohort margins: {r}, {c}")
    mobile, cycle = [], []
    for basis in BASES:
        residual = [*r, *c]
        table = [0] * 9
        for k, leaf, other in basis:
            value = residual[leaf]
            if value < 0:
                break
            table[k] = value
            residual[other] -= value
        else:
            mobile.append(mobility(table))
            cycle.append(circulation(table))
    return {
        "cell_lower": [max(0, ri + cj - mass) for ri in r for cj in c],
        "cell_upper": [min(ri, cj) for ri in r for cj in c],
        "mobility": [min(mobile), max(mobile)],
        "circulation": [min(cycle), max(cycle)],
    }


def stock_steps(rows):
    """Read the locked panel format; preserve the stock decimals as exact ratios."""
    previous = {}
    for country, q, _, flag, _, _, _, _, _, e, u, i, _ in rows:
        t = int(q[:4]) * 4 + int(q[-1]) - 1
        shares = [Fraction(str(v)) for v in (e, u, i)]
        scale = lcm(*(share.denominator for share in shares))
        units = [int(share * scale) for share in shares]
        if country in previous:
            t0, q0, origin = previous[country]
            if t == t0 + 1 and not flag:
                yield country, q0, q, [x * sum(units) for x in origin],                     [y * sum(origin) for y in units]
        previous[country] = t, q, units


def scenario(table, **extra):
    return {"flows": table, "mobility": mobility(table), "circulation": circulation(table), **extra}


def colombia_example(q0, q, r, c, limits):
    mass = sum(r)
    independent = [ri * cj // mass for ri in r for cj in c]
    # Exact here: stock_steps places both rational margins over the product
    # of the two stock sums, which also denominates their outer product.
    shift = -(min(x for x, sign in zip(independent, CYCLE, strict=True) if sign == 1) // 2)
    alternative = [x + shift * sign for x, sign in zip(independent, CYCLE, strict=True)]
    return {
        "origin": q0, "destination": q, "share_denominator": mass,
        "origin_margin": r, "destination_margin": c, "bounds": limits,
        "independent": scenario(independent, p_UE=independent[3] / r[1]),
        "cycle_shifted": scenario(alternative, p_UE=alternative[3] / r[1]),
        "cycle_step": shift,
    }


def eligible_quarter_counts(rows):
    for row in rows:
        if (row["eligible"], row["frequency"], row["unit"]) == ("1", "Q", "thousands"):
            yield row, [int(row[key]) for key in CELLS]


def kappa(table):
    r, _ = margins(table)
    return imbalance({key: value / r[i // 3] for i, (key, value) in enumerate(zip(CELLS, table))})


def serbia_diagnostic(matrices):
    measured = {row["period"]: table for row, table in matrices
                if (row["country"], row["provider"], row["adjustment"], row["age"])
                == ("SRB", "Eurostat", "NSA", "15-74")}
    scores = {period: kappa(table) for period, table in measured.items()}
    calibration = [k for period, k in scores.items() if "2015" <= period[:4] <= "2019"]
    threshold = max(calibration)
    heldout = {q: k for q, k in sorted(scores.items()) if q[:4] >= "2020"}
    period = "2025-Q4"
    observed = measured[period]
    perturbation = [x + 5 * sign for x, sign in zip(observed, CYCLE, strict=True)]

    def penalized(table, score):
        return scenario(table, kappa_max=score, penalty=max(0, score - threshold) ** 2)

    return {
        "provider": "Eurostat", "unit": "thousands", "destination_period": period,
        "calibration_years": [2015, 2019], "calibration_n": len(calibration),
        "calibration_max_kappa": threshold, "heldout_n": len(heldout),
        "heldout_through": max(heldout),
        "heldout_violations": [q for q, k in heldout.items() if k > threshold],
        "heldout_violation_kappa": {q: k for q, k in heldout.items() if k > threshold},
        "matched_margins": margins(observed), "bounds": transport_bounds(*margins(observed)),
        "observed": penalized(observed, scores[period]),
        "perturbed": penalized(perturbation, kappa(perturbation)),
    }


def audit_matched(matrices):
    groups = defaultdict(list)
    for row, f in matrices:
        limits = transport_bounds(*margins(f))
        checks = [lo <= x <= hi
                  for lo, x, hi in zip(limits["cell_lower"], f, limits["cell_upper"], strict=True)]
        for key, value in (("mobility", mobility(f)), ("circulation", circulation(f))):
            lo, hi = limits[key]
            checks.append(lo <= value <= hi)
        groups[row["provider"]].append((row["country"], not all(checks)))
    return {source: {"countries": len({c for c, _ in rows}), "tables": len(rows),
                     "outside": sum(outside for _, outside in rows)}
            for source, rows in groups.items()}


def summarize_periods(records):
    return {
        "steps": len(records), "first_destination": records[0][0], "last_destination": records[-1][0],
        "median_mobility_bounds": [
            median(result["mobility"][end] / mass for _, mass, result in records) for end in (0, 1)
        ],
        "median_circulation_bounds": [
            median(result["circulation"][end] / mass for _, mass, result in records) for end in (0, 1)
        ],
        "median_cell_bound_width": [
            median((result["cell_upper"][i] - result["cell_lower"][i]) / mass
                   for _, mass, result in records) for i in range(9)
        ],
        "steps_allowing_both_circulation_signs": sum(
            result["circulation"][0] < 0 < result["circulation"][1] for _, _, result in records
        ),
    }


def build_report():
    groups = defaultdict(list)
    examples = {}
    for country, q0, q, r, c in stock_steps(panel.release()):
        result = transport_bounds(r, c)
        groups[country].append((q, sum(r), result))
        if (country, q) == ("COL", "2025Q4"):
            examples["colombia"] = colombia_example(q0, q, r, c, result)
    with FLOW_PATH.open(newline="", encoding="utf-8") as stream:
        matrices = list(eligible_quarter_counts(csv.DictReader(stream)))
    examples["serbia"] = serbia_diagnostic(matrices)
    summary = {
        "cell_order": CELLS,
        "stock_units": "share of hypothetical common cohort",
        "stock_countries": {key: summarize_periods(rows) for key, rows in sorted(groups.items())},
        "linked_quarterly_count_audit": audit_matched(matrices),
        "matrix_input_sha256": hashlib.sha256(FLOW_PATH.read_bytes()).hexdigest(),
    }
    return summary, examples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "BoundsResults",
                        help="Directory for generated summary.json and examples.json")
    args = parser.parse_args()
    summary, examples = build_report()
    args.output.mkdir(parents=True, exist_ok=True)
    for name, report in [("summary", summary), ("examples", examples)]:
        (args.output / f"{name}.json").write_text(
            json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()
