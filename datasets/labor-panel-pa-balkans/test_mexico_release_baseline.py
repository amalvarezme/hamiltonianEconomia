import unittest
from decimal import Decimal

from mexico_release_baseline import predict, score


class ReleaseBaselineTest(unittest.TestCase):
    def test_predict_does_not_use_later_release(self):
        records = {
            "2024-02": ("2024-03-28", Decimal("2.5")),
            "2024-11": ("2025-01-03", Decimal("2.6")),
            "2024-12": ("2025-01-29", Decimal("2.4")),
            "2025-02": ("2025-03-28", Decimal("2.7")),
        }
        pred = predict(records, "2025-01-15")
        self.assertEqual(pred["target_month"], "2025-02")
        self.assertEqual(pred["persistence_month"], "2024-11")
        self.assertEqual(pred["seasonal_naive_month"], "2024-02")
        summary = score(records, [pred])
        self.assertEqual(summary["mae_pp"], {"persistence": "0.1", "seasonal_naive": "0.2"})

    def test_missing_seasonal_release_does_not_create_imputation(self):
        records = {
            "2024-02": ("2025-01-20", Decimal("2.5")),
            "2024-11": ("2025-01-03", Decimal("2.6")),
        }
        with self.assertRaisesRegex(ValueError, "seasonal"):
            predict(records, "2025-01-15")
