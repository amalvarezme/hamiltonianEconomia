import unittest
from collections import Counter

import numpy as np
import torch as t

from forecast import old, panels
from later import build_part, load_tables, ols_coefficients, peers


class LaterPanel(unittest.TestCase):
    def setUp(self):
        t.set_num_threads(1)
        t.set_default_dtype(t.float64)
        self.train, _, self.reference = panels()
        self.tables = load_tables()
        self.cohort = peers(self.reference)
        self.beta = ols_coefficients(self.train)

    def test_matches_frozen_historical_panel(self):
        result = build_part(self.tables, self.cohort, range(2023, 2026), self.beta)
        self.assertEqual(result['keys'], self.reference['keys'])
        for field in ('x', 'y', 'm', 'f', 'anchor'):
            np.testing.assert_allclose(result[field], self.reference[field], atol=1e-12, rtol=0)

    def test_stress_cohort_and_origin_data(self):
        result = build_part(self.tables, self.cohort, [2026], self.beta)
        self.assertEqual(len(result['keys']), 59)
        self.assertEqual({c for c, _ in result['keys']}, set(self.cohort))
        self.assertEqual(Counter(q % 4 for _, q in result['keys']), {0: 20, 1: 20, 2: 19})
        self.assertNotIn(('TUR', 2026*4+2), result['keys'])
        i = result['keys'].index(('AUT', 2026*4))
        origin_table = self.tables['AUT', 2026*4-1]
        np.testing.assert_allclose(result['f'][i], np.array(origin_table)/sum(origin_table))
        # A different target table changes the label, never the current forecast inputs.
        self.tables['AUT', 2026*4] = [1] * 9
        changed = build_part(self.tables, self.cohort, [2026], self.beta)
        for field in ('x', 'anchor', 'f', 'm'):
            np.testing.assert_array_equal(result[field][i], changed[field][i])
        self.assertNotEqual(result['y'][i, 2].item(), changed['y'][i, 2].item())
        np.testing.assert_array_equal(changed['y'][i], old.composition([1] * 9))
