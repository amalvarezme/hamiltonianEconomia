import unittest
import numpy as np
from disclosure import choose, support, replay


def fixture():
    shown = np.array([[[10., np.nan, 10.], [10., 8., 12.], [12., 10., np.nan]]])
    box = (np.array([[29., 30., 31.]]), np.array([[31., 30., 33.]]), np.array([[90., 94.]]))
    complete = np.nan_to_num(shown, nan=11.)
    return shown, box, complete


class TestDisclosure(unittest.TestCase):
    def test_projection_respects_total_and_same_row_slack(self):
        shown, (low, high, total), _ = fixture()
        shown[0, 2, 2] = 10.
        total[:] = [92., 92.]
        ix = np.array([0])
        self.assertEqual(tuple(x.item() for x in support(shown, (low, high, total), ix, ix)), (10., 10.))
        shown[0, 0, 0] = np.nan
        self.assertEqual(tuple(x.item() for x in support(shown, (low, high, total), ix, ix)), (0., 20.))

    def test_visible_only_choice_and_paired_value(self):
        shown, box, truth = fixture()
        saved = shown.copy()
        result = replay(shown, box, truth)
        self.assertEqual(result.choice.tolist(), [1])
        self.assertEqual(result.after.label.tolist(), ['+'])
        self.assertEqual(result.uniform.tolist(), [.5])
        self.assertEqual(result.oracle.tolist(), [1.])
        truth[0, 0, 1] = 9.
        altered = replay(shown, box, truth)
        self.assertEqual(altered.choice.tolist(), [1])
        self.assertEqual(altered.after.label.tolist(), ['zero'])
        np.testing.assert_equal(saved, shown)

    def test_tie_and_stop(self):
        shown, box, _ = fixture()
        shown[0, 0, 0] = np.nan
        shown[0, 2, 2] = 10.
        box[0][0, 0] = box[1][0, 0] = 30.
        self.assertEqual(choose(shown, box).tolist(), [0])
        shown[0, 0, 1] = 9.
        self.assertEqual(choose(shown, box).tolist(), [-1])
        shown[0, 0, 1] = 50.
        self.assertEqual(choose(shown, box).tolist(), [-1])

    def test_unavailable_truth_and_incompatible_reveal(self):
        shown, box, truth = fixture()
        with self.assertRaises(ValueError):
            replay(shown, box, shown)
        truth[0, 0, 1] = 30.
        r = replay(shown, box, truth)
        self.assertFalse(r.after.valid[0])
        self.assertEqual(r.after.label[0], 'invalid')
        self.assertEqual(r.uniform.tolist(), [0.])

    def test_off_diagonal_control_avoids_uninformative_diagonal(self):
        shown, box, actual = fixture()
        r = replay(shown, box, actual)
        self.assertEqual(r.uniform_signed[0], .5)
        self.assertEqual(r.off_diagonal[0], 1.)
        self.assertEqual(r.off_diagonal_signed[0], 1.)
        self.assertEqual(r.first[0], 1.)
