import unittest
import margin


class Guarantees(unittest.TestCase):
    def test_midpoint_and_edge(self):
        b=margin.radius([5,7,6])
        self.assertEqual(b,(6,1))
        self.assertEqual(margin.radius([1,1]),(1,0))
        for pred in [0,2,5,6,7,8,100]:
            self.assertGreaterEqual(max(abs(pred-5),abs(pred-7)),b[1])

    def test_released_data(self):
        rows=margin.audit()
        self.assertEqual(len(rows),80)
        for r in rows:
            self.assertLessEqual(r['feasible'],r['dates'])
            self.assertGreaterEqual(r['mean_minimax_radius_pp'],r['B2_B3_mean_gap_pp']/2-1e-10)
