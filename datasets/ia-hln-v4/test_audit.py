import unittest
import numpy as np
import torch as t

import joint as j
from check_release import direction, stocks, refinements, edge_sign, certified


class Audit(unittest.TestCase):
    def test_stocks_only_vs_exhaustive(self):
        from itertools import combinations_with_replacement
        from collections import defaultdict
        groups = defaultdict(list)
        for sample in combinations_with_replacement(range(9), 5):
            f = np.bincount(sample, minlength=9).reshape(3,3)
            groups[tuple(f.sum(1)),tuple(f.sum(0))].append(f)
        for (r,c), options in groups.items():
            observed = j.bottleneck.current(np.array(options))
            np.testing.assert_allclose(stocks(r,c), [observed.min(), observed.max()])

    def test_revealing_truth_never_flips_certified_sign_inside(self):
        t.set_num_threads(1)
        t.set_default_dtype(t.float64)
        a,p = j.releases.load()
        d = j.data(a,p,j.releases.windows(a,p)['test'][:24],'partial',j.calibrate(a))
        outcomes = refinements(d)
        self.assertTrue(len(outcomes['idx'])>0)
        np.testing.assert_array_less(d['lo'].numpy()[outcomes['idx']]-1e-9,outcomes['lo'])
        np.testing.assert_array_less(outcomes['hi'],d['hi'].numpy()[outcomes['idx']]+1e-9)
        exact = certified(d)
        ok = d['inside'].numpy() & np.isfinite(exact)
        np.testing.assert_allclose(exact[ok],direction(d['truth'].numpy())[ok])
        signs = edge_sign(d)
        both = np.isfinite(signs)
        np.testing.assert_allclose(exact[both], signs[both])
