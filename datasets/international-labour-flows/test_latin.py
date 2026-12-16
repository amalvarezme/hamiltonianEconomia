from collections import defaultdict
import hashlib
from itertools import product
import json
from pathlib import Path
import unittest

from latin import records

ROOT = Path(__file__).parent
CELLS = tuple(product("EUI", repeat=2))
FIELDS = {
    "country", "provider", "period", "frequency", "adjustment", "unit",
    "age", "origin", "destination", "value", "flag", "source_ref",
}


class LatinTest(unittest.TestCase):
    def test_uruguay_published_national_matrices(self):
        by_period = defaultdict(dict)
        for record in records():
            self.assertEqual(set(record), FIELDS)
            self.assertEqual(
                tuple(record[key] for key in (
                    "country", "provider", "frequency", "adjustment", "unit", "age",
                )),
                ("URY", "URY_INE_ECH", "M", "unspecified", "thousands", "14+"),
            )
            cell = record["origin"], record["destination"]
            period = record["period"]
            self.assertNotIn(cell, by_period[period])
            self.assertIsInstance(record["value"], float)
            self.assertGreaterEqual(record["value"], 0)
            self.assertEqual(record["flag"], "")
            by_period[period][cell] = record
        self.assertEqual(set(by_period), {
            f"{year}-{month:02d}"
            for year, last_month in ((2022, 12), (2023, 12), (2024, 12), (2025, 12), (2026, 10))
            for month in range(1, last_month + 1)
        } - {"2022-04", "2022-08"})
        self.assertTrue(all(set(matrix) == set(CELLS) for matrix in by_period.values()))
        # Cross-check the complete source tables, including directional asymmetry.
        earliest = by_period["2022-01"]
        self.assertEqual(tuple(earliest[cell]["value"] for cell in CELLS), (
            1615.6, 24.1, 32.5, 23.7, 75.9, 26.9, 25.3, 32.7, 1043.0,
        ))
        january = by_period["2025-01"]
        october = by_period["2026-10"]
        self.assertEqual(tuple(january[cell]["value"] for cell in CELLS), (
            1694.3, 32.6, 33.0, 24.3, 87.0, 29.9, 30.9, 33.9, 976.8,
        ))
        self.assertEqual(tuple(october[cell]["value"] for cell in CELLS), (
            1726.3, 16.5, 24.4, 23.4, 81.6, 30.0, 25.8, 25.6, 1013.0,
        ))
        self.assertEqual(october["U", "E"]["source_ref"],
                         "latin_raw/ury_ine_ech.csv#2026-10/6/U/E")

    def test_uruguay_snapshot_and_source_refs(self):
        manifest = json.loads((ROOT / "latin_raw/ury_manifest.json").read_text())
        snapshot = ROOT / manifest["path"]
        self.assertEqual(hashlib.sha256(snapshot.read_bytes()).hexdigest(),
                         manifest["snapshot_sha256"])
        sources = {entry["period"]: entry for entry in manifest["sources"]}
        rows = list(records())
        self.assertEqual(set(sources), {record["period"] for record in rows})
        self.assertEqual({entry["period"] for entry in manifest["missing_periods"]},
                         {"2022-04", "2022-08"})
        for record in rows:
            source = sources[record["period"]]
            self.assertTrue(source["url"].startswith("https://www5.ine.gub.uy/"))
            self.assertRegex(source["response_sha256"], "^[0-9a-f]{64}$")
            self.assertEqual(record["source_ref"], (
                f"{manifest['path']}#{record['period']}/{source['table']}/"
                f"{record['origin']}/{record['destination']}"
            ))
