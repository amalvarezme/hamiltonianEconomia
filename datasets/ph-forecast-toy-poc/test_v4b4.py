"""Controls for fixed-energy hulls, energy shear and selective reporting."""
import unittest

import numpy as np

import evaluate_v4b4 as v


class PartialIdentification(unittest.TestCase):
    def test_continuous_extrema_include_interior_and_degenerate_cases(self):
        # t²/(1-t²) has an interior minimum; endpoint checking alone fails.
        coef = np.array([[0., 0., 1.], [1., 0., -1.], [0., 1., 0.],
                         [0., 0., 0.], [0., -.4, 1.]])
        bounds = v.shear_bounds(coef)
        np.testing.assert_allclose(bounds[:4], [[0, 4/21], [1, 1], [-10/21, 10/21], [0, 0]])
        t = np.linspace(-.4, .4, 40001)
        y = (t*t-.4*t)/(1-t*t)
        np.testing.assert_allclose(bounds[-1], [y.min(), y.max()], atol=1e-9)

    def test_fixed_hull_corners_and_source_game(self):
        system = v.prev.System(1234)
        (_, w, _), (x, order) = v.prev.generate(system, 5678, 8)
        exact = v.references(system, x, w, order)
        model = v.envelopes([system], x, w, order)
        for name in ('S', 'D', 'L', 'U'):
            np.testing.assert_allclose(model[name], exact[name], atol=1e-8, rtol=0)
        null = ~v.src.active_cells(order)
        np.testing.assert_allclose(exact['expanded'][null], 0, atol=1e-8)
        self.assertTrue((model['U'][..., 0] <= model['S'][..., 0]).all())
        self.assertTrue((model['U'][..., 1] >= model['S'][..., 1]).all())

    def test_matched_counts_and_denominators(self):
        single = np.array([[.2,.5],[.3,.9],[-1.,-.2],[.01,.5],[-.5,-.12]])
        union = np.array([[.1,.6],[-.1,.9],[-1.,-.1],[.01,.6],[-.6,.2]])
        truth = np.array([[.2,.5],[-.2,.8],[.1,.2],[-.01,.02],[.01,.2]])
        decisions = v.decisions({'S': single, 'U': union})
        np.testing.assert_array_equal(decisions['matched'], [1,1,0,0,0])
        counts = v.counts(truth, decisions['S'], single)
        self.assertEqual((counts['ambiguous_out'], counts['correct'], counts['wrong'],
                          counts['unresolved_out']), (1,1,1,1))
        self.assertEqual(v.rates(counts)['unsupported'], .75)
        zero = v.decisions({'S': single, 'U': np.zeros_like(union)})
        self.assertFalse(zero['matched'].any())
        self.assertIsNone(v.rates(v.counts(truth, zero['U'], union))['unsupported'])
