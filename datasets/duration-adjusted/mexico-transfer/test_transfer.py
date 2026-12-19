import unittest
from datetime import date
import transfer as t


class TestTransfer(unittest.TestCase):
    def test_outcome_does_not_use_future_denominator(self):
        self.assertEqual(t.target(200,dict(gt12m=8,unknown=2,total=100)),(4,5))

    def test_distinguish_overlap_and_decision(self):
        self.assertEqual(t.grade((2,5),(1,4)),'partial')
        self.assertEqual(t.grade((1,2),(3,5)),'disjoint')
        self.assertEqual(t.grade((1,4),(1,3)),'full')
        self.assertEqual(t.alarm((2,5),2),'unresolved')
        self.assertEqual(t.score_range((2,5),(1,4)),(3,23))

    def test_calibration_target_must_already_be_public(self):
        end=date(2025,8,25)
        self.assertFalse(t.available(end,end))
        self.assertTrue(t.available(end,date(2025,9,1)))
