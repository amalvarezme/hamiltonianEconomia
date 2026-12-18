"""Architecture factorial: every arm runs, the highway arms ignore the ridge features, and the base arm
reproduces the current hybrid (seasonfix.py "init") on a development fold."""
import csv
import unittest
from pathlib import Path

import numpy as np
import torch as t

import arch
import mixed as m
import seasonal as sz


def batch(n=6, f=5, flat=9):
    return (t.randn(n, m.L, f), t.randn(n, flat), t.randint(1, 5, (n,)), t.randint(0, len(m.GROUPS), (n,)),
            t.randint(0, 4, (n,)))


class ArchTests(unittest.TestCase):
    def test_every_arm_gives_four_horizons(self):
        for arm, (core, linear) in arch.ARMS.items():
            t.manual_seed(0)
            net = arch.ArchNet(5, 9, np.zeros((9, len(m.H))), core, linear).eval()
            self.assertEqual(tuple(net.forward_all(*batch()).shape), (6, len(m.H)), arm)

    def test_highway_arm_ignores_ridge_features(self):
        t.manual_seed(0)
        net = arch.ArchNet(5, 9, np.ones((9, len(m.H))), "LSTNet", "highway").eval()
        z, flat, c, g_, s0 = batch()
        self.assertTrue(t.allclose(net.forward_all(z, flat, c, g_, s0), net.forward_all(z, 100 * flat, c, g_, s0)))

    def test_base_arm_reproduces_current_hybrid(self):
        ref = Path(m.HERE) / "Results/seasonfix/2013/predictions.csv"
        if not ref.exists():
            self.skipTest("seasonfix results absent")
        want = {(r["seed"], r["country"], r["origin"], r["h"]): float(r["pred"])
                for r in csv.DictReader(open(ref)) if r["model"] == "init"}
        got = arch.evaluate(sz.prepare(), 2013, arms=("attention + ridge",))
        self.assertEqual(len(got), len(want))
        diff = max(abs(r["pred"] - want[(str(r["seed"]), r["country"], str(r["origin"]), str(r["h"]))]) for r in got)
        self.assertLess(diff, 1e-3)


if __name__ == "__main__":
    unittest.main()
