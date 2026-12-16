"""Regression checks for sharp three-state signed-current bounds."""
import unittest

import numpy as np

from current import near, rate, stationary
from orbit import SignedOrbit, tv_vertices


class SignedOrbitTest(unittest.TestCase):
    def setUp(self):
        self.p = np.array([[.75, .10, .15], [.25, .65, .10], [.20, .15, .65]])
        self.orbit = SignedOrbit(self.p)
        self.x = np.array([.59, .17, .24])

    def test_sharp_and_stationary_at_both_ends(self):
        o = self.orbit
        pi = stationary(self.p)
        w = pi[:, None] * self.p
        lo, hi = o.bounds(self.x)
        for a in (-o.cap, 0., o.cap):
            p = o.matrix(a)
            near(p.sum(axis=1), 1.)
            near(pi @ p, pi)
            near(pi[:, None] * p + (pi[:, None] * p).T, w + w.T)
            self.assertGreaterEqual(p.min(), -1e-12)
        for sign in (-1, 1):
            near(o.matrix(sign * o.cap).min(), 0.)
            with self.assertRaises(ValueError):
                o.matrix(sign * (o.cap + .001))
        near(sorted(rate(self.x @ o.matrix(a)) for a in (-o.cap, o.cap)), [lo, hi])
        for a in np.linspace(-o.cap, o.cap, 40):
            self.assertLessEqual(lo - 1e-12, rate(self.x @ o.matrix(a)))
            self.assertGreaterEqual(hi + 1e-12, rate(self.x @ o.matrix(a)))
        near(o.bounds(pi), [rate(pi), rate(pi)])

    def test_reversal_and_invalid_kernel(self):
        o = self.orbit
        near(o.matrix(o.a), self.p)
        near(o.matrix(-o.a), (o.pi[:, None] * self.p).T / o.pi[:, None])
        with self.assertRaisesRegex(ValueError, "strictly positive"):
            SignedOrbit(np.eye(3))

    def test_total_variation_vertices_and_joint_width(self):
        x = np.array([0., .005, .995])
        vertices = tv_vertices(x, .005)
        self.assertEqual(len(vertices), 4)
        near(sorted(tuple(np.round(v, 3)) for v in vertices),
             [(0., 0., 1.), (0., .010, .990), (.005, 0., .995), (.005, .005, .990)])
        lo, hi = self.orbit.bounds(x, .005)
        sample = [rate(np.mean([v, u], axis=0) @ self.orbit.matrix(a))
                  for v in vertices for u in vertices
                  for a in np.linspace(-self.orbit.cap, self.orbit.cap, 5)]
        near([min(sample), max(sample)], [lo, hi])
        self.assertLess(lo, self.orbit.bounds(x)[0])
        self.assertGreater(hi, self.orbit.bounds(x)[1])


if __name__ == "__main__":
    unittest.main()
