import csv
import unittest
from itertools import product

import bounds


class TransportBounds(unittest.TestCase):
    def test_sharp_bounds_against_exhaustive_small_tables(self):
        for r, c in [([2, 1, 1], [1, 2, 1]), ([0, 2, 2], [1, 0, 3])]:
            with self.subTest(r=r, c=c):
                flows = [
                    f for f in product(*(range(min(ri, cj) + 1) for ri in r for cj in c))
                    if [sum(f[i:i+3]) for i in (0, 3, 6)] == r
                    and [sum(f[j::3]) for j in range(3)] == c
                ]
                interval = lambda xs: [min(xs), max(xs)]
                limits = bounds.transport_bounds(r, c)
                self.assertEqual(list(zip(limits["cell_lower"], limits["cell_upper"])),
                                 [tuple(interval(x)) for x in zip(*flows)])
                self.assertEqual(limits["mobility"],
                                 interval([4 - f[0] - f[4] - f[8] for f in flows]))
                self.assertEqual(limits["circulation"],
                                 interval([f[1] + f[5] + f[6] - f[2] - f[3] - f[7] for f in flows]))

    def test_break_and_gap_are_not_adjacent_steps(self):
        periods = [("2022Q1", 0), ("2022Q2", 1), ("2022Q3", 0), ("2023Q1", 0)]
        rows = [("COL", q, "test", b, 0, 0, 0, 9, 6, 4, 2, 3, 0) for q, b in periods]
        self.assertEqual(list(bounds.stock_steps(rows)),
                         [("COL", "2022Q2", "2022Q3", [36, 18, 27], [36, 18, 27])])


class Evidence(unittest.TestCase):
    def test_independent_serbia_penalty_equal_margins_and_falsifiability(self):
        with bounds.FLOW_PATH.open(newline="", encoding="utf-8") as stream:
            matrices = list(bounds.eligible_quarter_counts(csv.DictReader(stream)))
        info = bounds.serbia_diagnostic(matrices)
        self.assertEqual(info["calibration_n"], 20)
        self.assertAlmostEqual(info["calibration_max_kappa"], 0.11475136925868576)
        self.assertEqual(info["heldout_violations"], ["2020-Q2", "2022-Q1", "2024-Q3"])
        observed, perturbed = info["observed"], info["perturbed"]
        self.assertEqual(bounds.margins(observed["flows"]), bounds.margins(perturbed["flows"]))
        self.assertEqual(observed["flows"][1], 70)
        self.assertEqual(perturbed["flows"][1], 75)
        self.assertEqual(observed["penalty"], 0)
        self.assertAlmostEqual(perturbed["penalty"], 0.009972252372673022)

    def test_all_pilot_stocks_and_published_quarterly_count_tables(self):
        summary, examples = bounds.build_report()
        self.assertEqual(len(summary["stock_countries"]), 19)
        self.assertTrue(all(row["steps"] > 0 for row in summary["stock_countries"].values()))
        self.assertEqual(summary["linked_quarterly_count_audit"],
                         {"Eurostat": {"countries": 34, "tables": 1842, "outside": 0}})
        col = examples["colombia"]
        self.assertEqual([col["origin"], col["destination"]], ["2025Q3", "2025Q4"])
        a, b = (col[key]["flows"] for key in ("independent", "cycle_shifted"))
        self.assertEqual(bounds.margins(a), (col["origin_margin"], col["destination_margin"]))
        self.assertEqual(bounds.margins(a), bounds.margins(b))
        self.assertTrue(min(a + b) >= 0)
        self.assertNotEqual(a, b)
        for objective in ("mobility", "circulation"):
            lo, hi = col["bounds"][objective]
            for scenario in ("independent", "cycle_shifted"):
                self.assertLessEqual(lo, col[scenario][objective])
                self.assertLessEqual(col[scenario][objective], hi)
        self.assertEqual(col["independent"]["mobility"], col["cycle_shifted"]["mobility"])
        self.assertGreater(col["independent"]["circulation"], 0)
        self.assertLess(col["cycle_shifted"]["circulation"], 0)


if __name__ == "__main__":
    unittest.main()
