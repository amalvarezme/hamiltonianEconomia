import unittest
from decimal import Decimal as D
from audit import geih_gaps, bin_share


class ClockTests(unittest.TestCase):
    def rows(self):
        r=[]
        for clock,paired,counts in [('search_weeks',1,{'gt52w':4,'eq52w':2,'lt4w':3}),
                ('min_search_since_job_weeks',1,{'gt52w':1,'eq52w':1,'lt4w':7}),
                ('search_weeks',0,{'unknown':2,'gt52w':1,'lt4w':2}),
                ('min_search_since_job_weeks',0,{'unknown':5})]:
            for k,w in counts.items():
                r.append(dict(country='COL',frequency='M',period='2024-05',unit='weighted_persons',
                              clock=clock,population='worked_before',paired_support=str(paired),bin=k,value=str(w)))
        return r

    def test_same_denominator_and_both_thresholds(self):
        a,b=geih_gaps(self.rows())
        self.assertEqual((a['certain_mass'],a['possible_mass'],a['denominator']), (4,7,14))
        self.assertEqual((b['certain_mass'],b['possible_mass'],b['denominator']), (3,6,14))
        self.assertEqual(a['paired_mass'],9)

    def test_mismatched_clocks_fail(self):
        with self.assertRaises(ValueError):geih_gaps(self.rows()[1:])

    def test_no_previous_workers(self):
        r=self.rows()[0] | dict(population='first_search',paired_support='0',value='8')
        s=r|dict(clock='min_search_since_job_weeks',bin='not_applicable')
        self.assertIsNone(geih_gaps([r,s])[0]['upper_pp'])

    def test_share_bounds(self):
        self.assertEqual(bin_share(D(25),D(2),D(5)),(8,28))
        with self.assertRaises(ValueError):bin_share(D(2),D(2),D(1))
