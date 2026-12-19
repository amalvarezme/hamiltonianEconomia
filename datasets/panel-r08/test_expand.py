"""Supplementary coverage checks. No estimation is authorized by these tests."""
import unittest
from collections import Counter

import expand as e


class Coverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = e.build()

    def test_integrity_and_independent_editions(self):
        rows = self.files['additional_series']
        self.assertEqual(Counter(r['frequency'] for r in rows), {'M':830, 'Q':340})
        self.assertTrue(all(r['release_date'] is None for r in rows))
        self.assertEqual(len(rows), len({(r['series'],r['period']) for r in rows}))
        self.assertEqual(len(self.files['fx_checks']), 2184)
        self.assertFalse(any(r['currency'] != 'EUR' and r['iso']=='MNE'
                             for r in self.files['fx_checks']))

    def test_history_and_cutoffs(self):
        checks = self.files['new_support']
        def counts(iso,f):
            return [r['core_windows'] for r in checks if r['iso']==iso and r['frequency']==f]
        self.assertEqual(counts('ALB','Q'), [14,13,12])
        self.assertEqual(counts('MEX','M'), [7,7,7])
        self.assertEqual(counts('MEX','Q'), [6,5,4])
        self.assertEqual(counts('SRB','Q'), [0,0,0])
        self.assertTrue(all(not r['supported'] for r in checks if r['frequency']=='M' and r['iso']!='COL'))
        self.assertFalse(any(o['target_end']>='2023-01' and o['iso']=='ALB' for o in self.files['new_windows']))

    def test_same_dates_more_countries_without_row_multiplication(self):
        rows = self.files['common_quarterly']
        self.assertEqual({r['iso'] for r in rows}, {'ALB','CHL','COL','MKD','PER'})
        self.assertEqual(Counter(o['horizon'] for o in rows), {2:50,3:45,4:40})
        self.assertEqual({r['provider'] for r in rows if r['iso']=='ALB'}, {'sotw'})
        self.assertTrue(all(r['target_end']<='2021-12-31' and r['core_complete'] for r in rows))
        self.assertEqual(len(self.files['quarterly_grid']), 140)
        self.assertEqual(len(self.files['common_quarterly']),
                         len({(x['iso'],x['origin'],x['horizon']) for x in rows}))

    def test_earlier_dates_are_only_a_separate_sensitivity(self):
        self.assertEqual(min(x['origin'] for x in self.files['common_quarterly']), '2019-Q1')
        rows = self.files['early_sensitivity']
        for name, expected in [('COL-M', [90,87,84]), ('four-Q',[27,26,25]), ('six-Q',[15,14,13])]:
            track = [r for r in rows if r['scenario']==name]
            self.assertEqual([len({r['origin'] for r in track if r['months']==h})
                              for h in [6,9,12]], expected)
            self.assertTrue(all(r['scenario_status']=='exploratory_only' for r in track))
        six = [r for r in rows if r['scenario']=='six-Q']
        self.assertEqual(len(set(x['series'] for x in six)),6)
        self.assertEqual(max(x['target_period'] for x in six),'2019-Q4')
