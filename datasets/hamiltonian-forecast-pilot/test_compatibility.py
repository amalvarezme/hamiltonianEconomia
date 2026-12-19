import unittest
import numpy as np
import compatibility as c


class InversionTests(unittest.TestCase):
    def test_intersection_matches_direct_projected_inequality(self):
        rng=np.random.default_rng(101)
        for _ in range(100):
            z=np.r_[0.,1.,rng.uniform(0,1,2)]
            b=rng.uniform(-.1,.8,4)
            tau=rng.uniform(0,.45)
            rr=c.invert(z,b,tau)
            costs=np.linspace(.15,.65,501)
            direct=np.max(np.abs(z-np.clip(z-(costs[:,None]*z-b),0,1)),axis=1)<=tau
            interval=np.zeros_like(direct) if rr is None else ((rr[0]<=costs)&(costs<=rr[1]))
            np.testing.assert_array_equal(direct,interval)

    def test_boundary_and_uninformative_and_impossible(self):
        self.assertEqual(c.invert(np.array([0.]),np.array([0.]),0.),(.15,.65))
        self.assertIsNone(c.invert(np.array([0.]),np.array([.2]),.05))
        self.assertEqual(c.classify((.15,.65)),'inconclusive')
        self.assertEqual(c.classify(None),'incompatible')

    def test_no_objective_from_identical_behavior(self):
        views=c.family(np.random.default_rng(104),True)[0]
        np.testing.assert_array_equal(views['optimal'],views['replay'])
        for arm in c.ARMS:
            z,b=c.terms(views['flat'],arm)
            self.assertEqual(c.classify(c.invert(z,b,.01)),'inconclusive')
