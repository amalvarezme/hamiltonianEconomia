"""End-to-end checks against the frozen public observations, not a live API."""
import csv
import gzip
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
BLOCKS = {"Latin America": {"CHL", "COL", "DOM", "URY"}, "Balkans": {"MKD", "MNE", "SRB"}}


def read(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


class Panel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.out = Path(tmp.name)
        subprocess.run([sys.executable, "-B", str(ROOT / "build.py"), str(cls.out)], check=True)
        cls.core = read(cls.out / "countries.csv")

    def test_peers_and_calendar(self):
        expected = {(b, c, f"{y}-Q{q}") for b, group in BLOCKS.items() for c in group
                    for y in range(2015, 2026) for q in range(1, 5)}
        self.assertCountEqual([(r["region"], r["country"], r["period"]) for r in self.core], expected)
        summary = read(self.out / "contrast.csv")
        self.assertEqual(len(summary), 44)
        for row in summary:
            for name in ["participation_pct", "employment_pct", "unemployment_pct"]:
                averages = [mean(float(r[name]) for r in self.core if r["period"] == row["period"]
                                 and r["region"] == b) for b in BLOCKS]
                self.assertAlmostEqual(float(row[name + "_gap_pp"]), averages[0] - averages[1], 5)

    def test_rates_come_from_one_survey(self):
        for key, code in [("participation_pct", "EAP_DWAP"), ("employment_pct", "EMP_DWAP"),
                          ("unemployment_pct", "UNE_DEAP")]:
            with gzip.open(ROOT / "raw" / (code + "_SEX_AGE_RT_Q.csv.gz"), "rt") as f:
                direct = {(r["ref_area"], r["source"], r["time"]): r["obs_value"]
                          for r in csv.DictReader(f) if r["sex"] == "SEX_T"
                          and r["classif1"] == "AGE_YTHADULT_YGE15"}
            for row in self.core:
                source = row["country"], row["survey"], row["period"].replace("-", "")
                self.assertEqual(float(row[key]), float(direct[source]))
                self.assertTrue(0 <= float(row[key]) <= 100)
        for row in self.core:
            gap = float(row["employment_pct"]) - float(row["participation_pct"]) * (
                1 - float(row["unemployment_pct"]) / 100)
            self.assertAlmostEqual(float(row["identity_gap_pp"]), gap, 6)

    def test_optional_data_do_not_change_the_sample(self):
        self.assertEqual(sum(bool(r["advanced_lf25_pct"]) for r in self.core), 296)
        youth = read(self.out / "strata.csv")
        self.assertEqual(len(youth), 308 * 8)
        cell = next(r for r in youth if (r["country"], r["period"], r["age"], r["sex"])
                    == ("MNE", "2025-Q3", "15-24", "F"))
        self.assertEqual(cell["unemployment_pct"], "")
        self.assertIn("U", cell["flags"])
        self.assertTrue(any(r["break_flag"] == "1" for r in self.core))

    def test_reproducible(self):
        for name, digest in json.loads((self.out / "audit.json").read_text())["sha256"].items():
            self.assertEqual(hashlib.sha256((self.out / name).read_bytes()).hexdigest(), digest)
            self.assertEqual((self.out / name).read_bytes(), (ROOT / name).read_bytes())

    def test_anonymous_snapshot_replay(self):
        # Use the exact source bytes to exercise the collector without a live API in the tests.
        import io
        from unittest.mock import patch
        import fetch_snapshot

        inputs = json.loads((ROOT / "raw/manifest.json").read_text())
        sources = {item["url"]: ROOT / "raw" / item["file"] for item in inputs}
        def response(request, timeout):
            return io.BytesIO(gzip.decompress(sources[request.full_url].read_bytes()))
        target = self.out / "replay"
        with patch.object(fetch_snapshot, "urlopen", side_effect=response):
            fetch_snapshot.main(target)
            with self.assertRaises(FileExistsError):
                fetch_snapshot.main(target)
        copy = json.loads((target / "manifest.json").read_text())
        self.assertEqual([(r["rows"], r["sha256"]) for r in inputs],
                         [(r["rows"], r["sha256"]) for r in copy])

    def test_stocks_and_scope(self):
        for row in self.core:
            pop, lf, e, u, i = (float(row[key + "_k"]) for key in
                                ["population", "labour_force", "employed", "unemployed", "inactive"])
            self.assertLessEqual(abs(pop - lf - i), .00101)
            self.assertLessEqual(abs(lf - e - u), .00101)
            for col, ratio in zip(["participation_pct", "employment_pct", "unemployment_pct"],
                                  [lf / pop, e / pop, u / lf]):
                self.assertLess(abs(float(row[col]) - 100 * ratio), .001)
        extra = read(self.out / "eurostat.csv")
        self.assertEqual({r["country"] for r in extra if r["measure"] == "JOBVAC"}, {"MKD"})
        self.assertEqual({r["country"] for r in extra if r["measure"] == "EMP_UNE"},
                         BLOCKS["Balkans"])
