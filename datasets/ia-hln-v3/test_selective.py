import unittest

from selective import compare


class Policies(unittest.TestCase):
    def test_equal_count_and_score_not_future_label(self):
        # midpoint, interval width, actual conditional shift, issued, sign error
        rows = [(1., .1, .95, True, False), (-2., 5., .3, False, False),
                (-.01, .03, .003, False, False)]
        a = compare(rows)
        self.assertEqual(a['issued'], 1)
        self.assertEqual(a['v3_wrong'], 0)
        self.assertEqual(a['largest_wrong'], 1)
        self.assertEqual(a['narrowest_wrong'], 1)
        self.assertEqual(a['eligible'], 3)
