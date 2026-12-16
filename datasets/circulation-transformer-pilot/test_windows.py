"""Data contract checks against the frozen release, independent of window construction."""
import csv
from collections import Counter
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np

import windows


MATRICES = Path(__file__).resolve().parents[1] / "international-labour-flows" / "matrices.csv"
MATRIX_FIELDS = "EE EU EI UE UU UI IE IU II".split()
EXPECTED = {
    "M": (12, (669, 72, 97), (2, 2, 3)),
    "Q": (4, (896, 184, 280), (32, 31, 27)),
}


def shift(period, lag):
    """Look up dates by walking a calendar backwards, not adjacent CSV rows."""
    year, unit = period.split("-")
    year = int(year)
    quarter = unit.startswith("Q")
    unit = int(unit.lstrip("Q"))
    for _ in range(lag):
        unit -= 1
        if unit == 0:
            year -= 1
            unit = 4 if quarter else 12
    return f"{year}-Q{unit}" if quarter else f"{year}-{unit:02d}"


def raw_matrix(row):
    return np.array([float(row[k]) for k in MATRIX_FIELDS]).reshape(3, 3)


def probabilities(row):
    counts = raw_matrix(row)
    return counts / counts.sum(axis=1, keepdims=True)


def destination_share(row):
    counts = raw_matrix(row)
    return counts.sum(axis=0) / counts.sum()


class WindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with MATRICES.open(newline="", encoding="utf-8") as source:
            cls.rows = {
                (r["country"], r["period"]): r
                for r in csv.DictReader(source)
                if r["provider"] in {"Eurostat", "ABS_GM1", "BLS_CPS", "URY_INE_ECH"}
            }
        cls.splits = {freq: windows.load(freq) for freq in EXPECTED}

    def test_complete_calendar_coverage_and_country_balanced_splits(self):
        bounds = {"train": (0, 2019), "val": (2020, 2022), "test": (2023, 2025)}
        scope = ("provider", "frequency", "adjustment", "unit", "age")
        for freq, (length, counts, countries) in EXPECTED.items():
            self.assertEqual(set(self.splits[freq]), set(bounds))
            for (split, (start, end)), n, n_countries in zip(bounds.items(), counts, countries):
                with self.subTest(freq=freq, split=split):
                    expected = set()
                    for (country, period), row in self.rows.items():
                        if row["frequency"] != freq or not start <= int(period[:4]) <= end:
                            continue
                        identity = tuple(row[k] for k in scope)
                        for lag in range(1, length + 1):
                            older = self.rows.get((country, shift(period, lag)))
                            if older is None or tuple(older[k] for k in scope) != identity:
                                break
                        else:
                            expected.add((country, period))
                    data = self.splits[freq][split]
                    self.assertEqual(len(data["keys"]), n)
                    self.assertEqual(set(data["keys"]), expected)
                    units = Counter(country for country, _ in data["keys"])
                    self.assertEqual(len(units), n_countries)
                    self.assertAlmostEqual(data["weights"].sum(), 1.0)
                    for (country, _), weight in zip(data["keys"], data["weights"]):
                        self.assertAlmostEqual(weight, 1.0 / (n_countries * units[country]))

    def test_features_are_chronological_and_margin_orientation_is_destination(self):
        for freq, (length, _, _) in EXPECTED.items():
            for split, data in self.splits[freq].items():
                with self.subTest(freq=freq, split=split):
                    n = len(data["keys"])
                    self.assertEqual(data["x"].shape, (n, length, 3, 3))
                    self.assertEqual(data["y"].shape, (n, 3, 3))
                    self.assertEqual(data["prev"].shape, (n, 3))
                    self.assertEqual(data["current"].shape, (n, 3))
                    self.assertEqual(data["x"].dtype, np.float64)
                    history, targets, previous, current = [], [], [], []
                    for country, period in data["keys"]:
                        history.append([
                            probabilities(self.rows[country, shift(period, lag)])
                            for lag in range(length, 0, -1)
                        ])
                        row = self.rows[country, period]
                        targets.append(probabilities(row))
                        previous.append(destination_share(self.rows[country, shift(period, 1)]))
                        current.append(destination_share(row))
                    for name, values in zip(
                        ("x", "y", "prev", "current"), (history, targets, previous, current)
                    ):
                        np.testing.assert_allclose(data[name], values, atol=1e-14, rtol=0)
                        np.testing.assert_allclose(data[name].sum(axis=-1), 1.0, atol=1e-14)
                        self.assertTrue((data[name] >= 0).all())

    def test_uses_audited_bytes(self):
        read_bytes = Path.read_bytes

        def changed_bytes(path):
            result = read_bytes(path)
            return result + b"\n" if path == MATRICES else result

        with patch.object(Path, "read_bytes", changed_bytes):
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                windows.load("M")


class ControlTests(unittest.TestCase):
    def test_controls_keep_stationary_weights_and_scale_circulation(self):
        pi = np.array([0.2, 0.3, 0.5])
        symmetric_flow = np.full((3, 3), 0.025)
        np.fill_diagonal(symmetric_flow, pi - 0.05)
        direction = 0.015 * np.array([[0, 1, -1], [-1, 0, 1], [1, -1, 0]])
        season = (symmetric_flow + direction) / pi[:, None]
        last = (symmetric_flow - direction) / pi[:, None]
        middle = symmetric_flow / pi[:, None]
        x = np.array([[season, season, middle, last], [last, middle, last, season]])
        predictions = windows.controls(x)
        self.assertEqual(
            set(predictions),
            {"mean", "last_0", "last_50", "last_100", "seasonal_0", "seasonal_50", "seasonal_100"},
        )
        np.testing.assert_allclose(predictions["mean"], x.mean(axis=1))
        self.assertFalse(np.allclose(predictions["mean"], predictions["last_0"]))
        for name, anchor in (("last", x[:, -1]), ("seasonal", x[:, 0])):
            for label, strength in (("0", 0.0), ("50", 0.5), ("100", 1.0)):
                with self.subTest(name=name, label=label):
                    p = predictions[f"{name}_{label}"]
                    np.testing.assert_allclose(p, (1.0 - strength) * middle + strength * anchor)
                    np.testing.assert_allclose(pi @ p, np.tile(pi, (len(p), 1)))
                    np.testing.assert_allclose(p.sum(axis=-1), 1.0)
                    self.assertTrue((p >= 0).all())
