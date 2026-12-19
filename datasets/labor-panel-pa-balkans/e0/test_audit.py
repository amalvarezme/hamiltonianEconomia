"""Evidence checks for the r08 E0 source audit."""
import unittest

import audit


class AuditTests(unittest.TestCase):
    def test_reference_period_is_not_the_release_month(self):
        self.assertEqual(audit.window("2024-02"), ("2024-02-01", "2024-02-29"))
        self.assertEqual(audit.window("2023-Q4"), ("2023-10-01", "2023-12-31"))
        with self.assertRaises(ValueError):
            audit.window("2023-Q5")

    def test_independent_observations_remain_separate(self):
        observations, inventory, exclusions, origins = audit.build()
        self.assertEqual(len(inventory), 9*5)
        self.assertEqual(len(exclusions), 9*5*2*2*3)
        self.assertEqual(len({(x['iso'], x['variable'], x['track'], x['frequency'], x['horizon'])
                              for x in exclusions}), len(exclusions))
        self.assertTrue(all(r['reason'] for r in exclusions))
        self.assertEqual(origins['admitted'], [])
        mx = [r for r in observations if r['iso']=='MEX' and r['variable']=='unemployment']
        self.assertEqual(len(mx), 33)
        self.assertEqual(len({x['period'] for x in mx}), 33)
        self.assertEqual([x['period'] for x in mx if x['comparison']=='DIFFERENT_AT_PRECISION'],
                         ['2024-02','2025-01'])
        self.assertEqual(mx[0]['release_date'], '2024-03-27')
        self.assertEqual(mx[0]['panel_values'], '2.4280')
        self.assertEqual(mx[0]['value'], '2.5')
        self.assertTrue(all(x['comparison']=='DIFFERENT_WINDOW' for x in observations
                            if x['frequency']=='Q'))
        self.assertFalse(any(x['admitted'] for x in observations))
        self.assertEqual(next(x['nonempty'] for x in inventory if x['iso']=='PER' and
                              x['variable']=='production'), 0)

    def test_contiguous_history_cannot_bridge_a_gap(self):
        self.assertEqual(audit.longest(['2020-01','2020-02','2020-04','2020-05']),2)
        self.assertEqual(audit.longest(['2019-Q4','2020-Q1','2020-Q2']),3)
        self.assertEqual(audit.longest([]),0)
