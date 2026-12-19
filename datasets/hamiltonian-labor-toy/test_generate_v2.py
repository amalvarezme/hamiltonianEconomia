import csv
import json
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

SCRIPT = Path(__file__).with_name("generate_v2.py")


def rows(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


class CohortToysetTest(unittest.TestCase):
    def test_blind_cohorts_stratified_and_reproducible(self):
        with tempfile.TemporaryDirectory() as tmp:
            destinations = [Path(tmp) / name for name in ("a", "b")]
            for dest in destinations:
                subprocess.run(
                    [sys.executable, "-B", str(SCRIPT), "--cohorts-per-regime", "5",
                     "--seed", "867", "--output", str(dest)],
                    check=True, capture_output=True,
                )
            a, b = destinations
            self.assertEqual({p.name: p.read_bytes() for p in a.iterdir()},
                             {p.name: p.read_bytes() for p in b.iterdir()})
            seen = set()
            truth = {r["cohort_id"]: r for r in rows(a / "scoring-truth.csv")}
            costs = [float(r["relative_vacancy_cost"]) for r in truth.values()
                     if r["relative_vacancy_cost"]]
            self.assertEqual(len(costs), len(set(costs)))
            self.assertTrue(all(abs(r * 20 - round(r * 20)) >= .28 - 1e-8 for r in costs))
            for split, count in (("train", 3), ("validation", 1), ("test", 1)):
                data = rows(a / f"{split}.csv")
                self.assertFalse({"regime", "relative_vacancy_cost"} & data[0].keys())
                ids = Counter(row["cohort_id"] for row in data)
                self.assertTrue(set(ids.values()) == {72})
                self.assertFalse(seen & ids.keys())
                seen.update(ids)
                self.assertEqual(set(Counter(truth[i]["regime"] for i in ids).values()), {count})
                self.assertTrue(all(truth[i]["split"] == split for i in ids))
                for r in data:
                    u, i, o, u_next = (float(r[k]) for k in (
                        "unemployment", "unemployment_inflow", "unemployment_outflow",
                        "next_unemployment"))
                    self.assertTrue(0 <= u_next <= 1)
                    self.assertAlmostEqual(u + i - o, u_next, places=12)
                    if truth[r["cohort_id"]]["regime"] == "flat":
                        self.assertEqual(float(r["vacancy_effort"]), 0)
            self.assertEqual(seen, set(truth))
            self.assertTrue(all(not r["relative_vacancy_cost"] for r in truth.values()
                                if r["regime"] in {"misspecified", "flat"}))
            self.assertTrue(json.loads((a / "validation.json").read_text())["passed"])
