import unittest
from empirical_gate import audit


class EmpiricalGateTests(unittest.TestCase):
    def test_redundancy_and_missing_rows_are_not_evidence_of_eligibility(self):
        rows = [dict(vacantes_nivel="8.20", flujo_contratacion_shimer_miles="10.00",
                     separaciones_nivel="3.00", flujo_separacion_shimer_miles="3.00")]
        rows.append(dict.fromkeys(rows[0], ""))
        result = audit(rows)
        self.assertEqual((result["rows"],result["vacancy_pairs"],result["separation_pairs"]), (2,1,1))
        self.assertTrue(result["vacancies_redundant"] and result["separations_redundant"])
        result = audit([dict(rows[0],vacantes_nivel="8.22")])
        self.assertFalse(result["vacancies_redundant"])
        self.assertFalse(result["real_h2_cleared"])
