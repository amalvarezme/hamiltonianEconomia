import unittest
import random
import shift as s


class Tests(unittest.TestCase):
    def test_score_penalizes_width_and_misses(self):
        self.assertEqual(s.score(1,3,2),2)
        self.assertEqual(s.score(1,3,4),22)
        self.assertEqual(s.score(1,3,-1),42)

    def test_partial_clock_cannot_exceed_observed_duration(self):
        self.assertEqual(s.col_interval('COL_min',70,23,0),(0,23))
        self.assertEqual(s.col_interval('COL_min',70,23,1),(0,70))
        self.assertEqual(s.col_interval('COL_search',70,23,1),(70,70))

    def test_paired_masks_and_support(self):
        tr,views,counts=s.family(random.Random(1))
        for v in s.VIEWS:
            self.assertEqual(counts['uniform',v],counts['selective',v])
            for m in s.MODES:
                x=views[m,v]
                self.assertEqual(sum(n for _,_,n in x),3*s.N)
                (lo,hi)=s.base.predict(x,v)[0]['reach']
                self.assertLessEqual(lo,tr[v]);self.assertGreaterEqual(hi,tr[v])
