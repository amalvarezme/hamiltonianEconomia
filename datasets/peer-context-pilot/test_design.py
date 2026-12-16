import unittest
import numpy as np
import design


class DesignTest(unittest.TestCase):
    def test_coverage_requires_both_training_horizons(self):
        # Two origins with all tokens for one country must not act like two countries.
        keys = [('CHL', 1), ('CHL', 2), ('COL', 1)]
        raw = np.zeros((3, 8, 27))
        raw[:,:,-2:] = 1
        raw[2,:,-1] = 0
        v = design.coverage(keys, raw, ['a','b'])
        self.assertEqual([r['economies'] for r in v],[2,1])
        self.assertEqual(v[1]['tokens'],16)
        full = dict(economies=16, share=0.8, indicator='a')
        sparse = dict(economies=9, share=0.45, indicator='a')
        self.assertEqual(design.admit([full]*2,['a']),['a'])
        self.assertEqual(design.admit([full,sparse],['a']),[])

    def test_data_order_and_sparse_values(self):
        with self.assertRaises(ValueError):
            design.load_table([dict(country='COL',period='2001Q1',x='1')]*2)
        entry = design.load_table([dict(country='COL',period='2001Q1',x='',y='0')])
        self.assertEqual(entry[('COL',8004)],{'x':None,'y':0.0})
