import unittest

import numpy as np

import mixed


def row(u, brk=0):
    return {f: np.nan for f in mixed.RATES + mixed.STRUCTURE} | {"une15": u, "brk": brk}


class SampleTests(unittest.TestCase):
    def setUp(self):
        self.panel = {("COL", q): row(10. + q % 3) for q in range(2020 * 4, 2024 * 4)}
        self.panel["COL", 2021 * 4 + 2] = row(11., brk=1)

    def test_no_target_from_2023(self):
        d = mixed.samples(self.panel, mixed.RATES)
        for i, (_, o) in enumerate(d["keys"]):
            for j, h in enumerate(mixed.H):
                if o + h >= mixed.CUTOFF:
                    self.assertTrue(np.isnan(d["y"][i, j]))
        self.assertTrue(all(o < mixed.CUTOFF for _, o in d["keys"]))

    def test_targets_across_a_break_are_dropped(self):
        d = mixed.samples(self.panel, mixed.RATES)
        brk = 2021 * 4 + 2
        for i, (_, o) in enumerate(d["keys"]):
            for j, h in enumerate(mixed.H):
                if o < brk <= o + h:
                    self.assertTrue(np.isnan(d["y"][i, j]), (o, h))
                elif o + h < mixed.CUTOFF and o >= brk:
                    self.assertFalse(np.isnan(d["y"][i, j]), (o, h))

    def test_window_is_the_past_only(self):
        d = mixed.samples(self.panel, mixed.RATES)
        i = d["keys"].index(("COL", 2021 * 4))
        self.assertEqual(d["x"][i, -1, 0], self.panel["COL", 2021 * 4]["une15"])


if __name__ == "__main__":
    unittest.main()
