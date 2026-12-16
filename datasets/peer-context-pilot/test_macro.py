"""Check the macro transformations and the panel-key contract."""
import csv
import io
import unittest

import macro


class MacroTests(unittest.TestCase):
    def test_quarter_mean_ratio_is_percent_not_fraction_or_monthly_rate_average(self):
        values = {
            **{(2023, i): v for i, v in enumerate((80, 100, 120), 1)},
            **{(2024, i): v for i, v in enumerate((90, 110, 130), 1)},
        }
        self.assertAlmostEqual(macro.yoy(values, 2024 * 4), 10.0)
        self.assertIsNone(macro.yoy(values, 2024 * 4 + 1))

    def test_both_quarters_need_three_positive_finite_observations(self):
        complete = {(y, m): 100 for y in (2023, 2024) for m in (10, 11, 12)}
        for key in ((2023, 11), (2024, 11)):
            for invalid in (None, 0, -1, float("inf"), float("nan")):
                with self.subTest(key=key, invalid=invalid):
                    self.assertIsNone(macro.yoy(complete | {key: invalid}, 2024 * 4 + 3))

    def test_csv_keeps_all_panel_keys_and_does_not_lag_values(self):
        q = 2024 * 4
        data = {"CAN": {q: None, q + 1: None}, "MNE": {q: None}}
        values = {(2023, m): 100 for m in (1, 2, 3)}
        values.update({(2024, m): 120 for m in (1, 2, 3)})
        out = io.StringIO()
        macro.write_csv(out, data, {"cpi_yoy": {"CAN": values}})
        reader = csv.DictReader(io.StringIO(out.getvalue()))
        rows = list(reader)
        self.assertEqual(reader.fieldnames, ["country", "period", "cpi_yoy", "fx_yoy", "industry_yoy"])
        self.assertEqual([(r["country"], r["period"]) for r in rows],
                         [("CAN", "2024Q1"), ("CAN", "2024Q2"), ("MNE", "2024Q1")])
        self.assertAlmostEqual(float(rows[0]["cpi_yoy"]), 20.0)
        self.assertEqual([r["cpi_yoy"] for r in rows[1:]], ["", ""])
        self.assertTrue(all(r["fx_yoy"] == r["industry_yoy"] == "" for r in rows))


if __name__ == "__main__":
    unittest.main()
