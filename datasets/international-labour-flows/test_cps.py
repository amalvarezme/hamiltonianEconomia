import gzip
import hashlib
import json
from collections import defaultdict
from itertools import product
from pathlib import Path
import unittest

from cps import records

ROOT = Path(__file__).parent
CELLS = set(product("EUI", repeat=2))
FIELDS = {
    "country", "provider", "period", "frequency", "adjustment", "unit",
    "age", "origin", "destination", "value", "flag", "source_ref",
}


class CpsTest(unittest.TestCase):
    def test_nine_nsa_status_flows_and_published_exceptions(self):
        by_period = defaultdict(dict)
        for record in records():
            self.assertEqual(set(record), FIELDS)
            self.assertEqual(
                tuple(record[key] for key in (
                    "country", "provider", "frequency", "adjustment", "unit", "age",
                )),
                ("USA", "BLS_CPS", "M", "NSA", "thousands", "16+"),
            )
            period = record["period"]
            cell = (record["origin"], record["destination"])
            self.assertNotIn(cell, by_period[period])
            by_period[period][cell] = record
            if period in {"2025-10", "2025-11"}:
                self.assertIsNone(record["value"])
                self.assertEqual(record["flag"], "missing")
            else:
                self.assertIsInstance(record["value"], float)
                self.assertGreaterEqual(record["value"], 0)
                self.assertEqual(
                    record["flag"], "modeled" if period == "1994-01" else "",
                )
        self.assertEqual(set(by_period), {
            f"{year:04d}-{month:02d}"
            for year in range(1990, 2027)
            for month in range(1, 13)
        } - {"1990-01", "2026-12"})
        self.assertTrue(all(set(month) == CELLS for month in by_period.values()))
        # Independent cross-check: BLS November 2026 current-month table.
        november = tuple(
            by_period["2026-11"][cell]["value"] for cell in product("EUI", repeat=2)
        )
        self.assertEqual(november, (
            158850, 997, 4293, 1238, 3970, 1513, 3867, 1454, 99232,
        ))
        self.assertEqual(
            by_period["2026-11"]["U", "I"]["source_ref"],
            "cps_raw/fred_cps_nsa_2026-12-16.csv.gz#LNU07900000/2026-11-01",
        )

    def test_frozen_download_integrity_and_extraction_counts(self):
        manifest = json.loads((ROOT / "cps_raw/manifest.json").read_text(encoding="utf-8"))
        raw_file = ROOT / manifest["path"]
        payload = raw_file.read_bytes()
        self.assertEqual(hashlib.sha256(payload).hexdigest(), manifest["archive_sha256"])
        self.assertEqual(
            hashlib.sha256(gzip.decompress(payload)).hexdigest(), manifest["response_sha256"],
        )
        rows = list(records())
        checks = manifest["extraction_checks"]
        self.assertEqual(checks["records"], len(rows))
        self.assertEqual(checks["numeric_cells"], sum(row["value"] is not None for row in rows))
        self.assertEqual(checks["missing_cells"], sum(row["value"] is None for row in rows))
        self.assertEqual(checks["modeled_cells"], sum(row["flag"] == "modeled" for row in rows))
        self.assertEqual(checks["month_slots"], len({row["period"] for row in rows}))
