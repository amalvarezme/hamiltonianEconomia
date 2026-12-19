import unittest

import decision


class DecisionTests(unittest.TestCase):
    def test_threshold_equality_and_ambiguity(self):
        self.assertEqual(decision.call((24, 24), 24), -1)
        self.assertEqual(decision.call((24, 25), 24), 0)
        self.assertEqual(decision.call((24.1, 25), 24), 1)

    def test_backward_and_forward_match_and_oracle_changes_only_one_input(self):
        a, b = (28., 31.), (34., 42.)
        q, e = ((.6,.6),(.8,.8)), ((0.,0.),(4.,4.))
        self.assertEqual(decision.span(a, q, e), decision.forward(a, q, e))
        rows = decision.restrict(b, q, e, actual=39., rates=(.7,.6), arrivals=(1.,3.))
        self.assertEqual(rows["stock"], ((39.,39.), q, e))
        self.assertEqual(rows["rates"], (b, ((.7,.6),(.7,.6)), e))
        self.assertEqual(rows["entrants"], (b, q, ((1.,3.),(1.,3.))))

    def test_target_score_distinguishes_false_alarm_and_false_reassurance(self):
        counts = decision.evaluate_cases([(5.1, 6), (4, 5), (3, 6), (6, 8)], [4, 8, 8, 7], 5)
        self.assertEqual(counts, (1, 1, 1, 1))


if __name__ == "__main__":
    unittest.main()
