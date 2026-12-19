import csv
import json
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path


SCRIPT = Path(__file__).with_name("generate.py")


class ToysetTest(unittest.TestCase):
    def run_generator(self, dest, seed=20261210, success=True):
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--output", str(dest), "--seed", str(seed)],
            capture_output=True,
            text=True,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def test_seeded_bundle_has_disjoint_whole_trajectories_and_separate_truth(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = (Path(tmp) / part for part in ("a", "b"))
            self.run_generator(a)
            self.run_generator(b)
            for p in a.iterdir():
                self.assertEqual(p.read_bytes(), (b / p.name).read_bytes(), p.name)
            seen = set()
            for split, expected in (("train", 48), ("validation", 16), ("test", 16)):
                with (a / f"{split}.csv").open(newline="") as stream:
                    table = csv.DictReader(stream)
                    self.assertNotIn("rho", table.fieldnames)
                    self.assertNotIn("relative_vacancy_cost", table.fieldnames)
                    rows = list(table)
                counts = Counter(row["trajectory_id"] for row in rows)
                self.assertEqual(len(counts), expected)
                self.assertTrue(all(n == 12 for n in counts.values()))
                self.assertFalse(seen.intersection(counts))
                seen.update(counts)
                regimes = Counter(row["regime"] for row in rows if row["step"] == "0")
                self.assertEqual(len(regimes), 4)
                self.assertTrue(all(n == expected // 4 for n in regimes.values()))
                for row in rows:
                    u, a_t, s, nxt, inflow, outflow = (
                        float(row[key]) for key in (
                            "unemployment", "vacancy_effort", "separation_probability",
                            "next_unemployment", "unemployment_inflow", "unemployment_outflow",
                        )
                    )
                    self.assertTrue(all(0 <= v <= 1 for v in (u, a_t, s, nxt)))
                    self.assertAlmostEqual(nxt, u + inflow - outflow, places=12)
            with (a / "scoring-truth.csv").open(newline="") as stream:
                truth = {row["trajectory_id"]: row for row in csv.DictReader(stream)}
            self.assertEqual(set(truth), seen)
            self.assertTrue(all(row["relative_vacancy_cost"] == "" for row in truth.values()
                                if row["regime"] == "misspecified"))

    def test_flat_control_is_inconclusive_and_output_cannot_be_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "toy"
            self.run_generator(out)
            report = json.loads((out / "validation.json").read_text())
            self.assertTrue(report["passed"])
            self.assertEqual(report["checks"]["flat_control"]["point_status"], "inconclusive")
            self.assertEqual(report["checks"]["flat_control"]["near_minimum_count"], 12)
            self.assertEqual(report["checks"]["specified_probe_0.20"]["estimate"], 0.20)
            self.assertIsNone(report["checks"]["specified_probe_0.45"]["estimate"])
            self.assertEqual(report["rules"]["relative_recovery_tolerance"], 0.10)
            self.assertEqual(report["rules"]["action_rmse_gap"], 0.01)
            validation = (out / "validation.json").read_bytes()
            self.assertNotEqual(self.run_generator(out, seed=9, success=False).returncode, 0)
            self.assertEqual((out / "validation.json").read_bytes(), validation)


if __name__ == "__main__":
    unittest.main()
