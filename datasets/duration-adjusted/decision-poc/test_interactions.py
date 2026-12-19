import unittest

from interactions import allocation, frontier, q2_contact


class InteractionTests(unittest.TestCase):
    def test_shares_add_to_width_with_a_fixed_group(self):
        low, high = (20., .55, .55, 0., 0.), (20., .85, .85, 5., 5.)
        width, parts = allocation(low, high, .5)
        self.assertAlmostEqual(sum(parts.values()), width)
        self.assertAlmostEqual(parts["initial_stock"], 0)
        self.assertAlmostEqual(parts["entrants"], 8.5)
        self.assertAlmostEqual(parts["retention"], 9.15)

    def test_frontier_preserves_forward_touch_and_leaves_other_inputs_fixed(self):
        self.assertAlmostEqual(q2_contact(20., .5, 1., 2., 9.7), .7)
        self.assertIsNone(q2_contact(20., .5, 1., 2., 19.))
        row = dict(lower="5.445", observed_upper="4.973", x_low="18", q_low=".55")
        answer = frontier(row, (.5,.55,.6))
        self.assertEqual(len(answer), 3)
        self.assertAlmostEqual(answer[1]["q2_floor_contact"], 4.973/(18*.55))
        self.assertEqual(frontier({**row, "lower": "4.972"}, (.55,)), [])
