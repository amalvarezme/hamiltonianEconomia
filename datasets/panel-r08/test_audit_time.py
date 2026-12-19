"""Checks on frozen-origin eligibility and forward-interval overlap."""
import unittest

import audit_time as a


class TemporalSupport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scenarios, cls.windows, cls.summary = a.analyze()

    def test_replay_and_price_clock(self):
        for name, counts in [('COL-M', (90,87,84)), ('four-Q', (27,26,25)), ('six-Q', (15,14,13))]:
            series = self.summary[name, 'original']
            self.assertEqual(tuple(series[k] for k in a.COUNT_KEYS), counts)
        self.assertEqual(self.summary['four-Q','price_check']['common'], 17)
        self.assertEqual(self.summary['six-Q','price_check']['common'], 9)
        self.assertEqual(self.summary['four-Q','price_check']['first'], '2016-Q4')
        self.assertEqual(self.summary['five-Q','price_check']['common'], 8)

    def test_fixed_target_date_and_no_future_inputs(self):
        rows=[r for r in self.windows if r['scenario']=='four-Q' and r['months']==12
              and r['origin']=='2018-Q2' and r['iso']=='PER']
        self.assertEqual({r['target'] for r in rows}, {'2019-Q2'})
        self.assertEqual({r['cutoff'] for r in rows}, {'2018-Q2','2018-Q1','2017-Q4'})
        for r in rows:
            if r['variant']!='original':
                self.assertGreaterEqual(r['start'],'2013-Q1')
                self.assertEqual(r['price_column'],'ilo_inflation_yoy_pct')
            self.assertLessEqual(r['cutoff'],r['origin'])

    def test_no_overlapping_future_periods_in_spaced_subset(self):
        self.assertEqual(a.spaced([0,1,4,7,8],4), [0,4,8])
        self.assertEqual(a.spaced([],4), [])
        self.assertEqual(self.summary['COL-M','price_check']['spaced'], 7)
        self.assertEqual(self.summary['four-Q','price_check']['spaced'], 5)
        self.assertEqual(self.summary['six-Q','price_check']['spaced'], 3)
        for r in self.windows:
            if r['variant']=='pre2020':
                self.assertLess(r['target'],'2020')

    def test_exclusion_does_not_drop_a_country_inside_a_scenario(self):
        for key, stats in self.summary.items():
            subjects = {r['iso'] for r in self.windows if (r['scenario'],r['variant'])==key}
            self.assertEqual(subjects, set(self.scenarios[key[0]]) if stats['common'] else set())
