import tempfile
import unittest
from pathlib import Path

import numpy as np
from Unemployment_Forecast_Full import linked

import pilot


class ReplayChecks(unittest.TestCase):
    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(FileExistsError):
                pilot.run(Path(folder))
            self.assertEqual(list(Path(folder).iterdir()), [])

    def test_frozen_panel_and_missing_truth(self):
        ctx = linked.setup()
        real = linked.v4(ctx, "natural")
        rows = pilot.requests(real)
        self.assertEqual(len(rows), 5)
        self.assertEqual(sum(r["state"] == "zero" for r in rows), 4)
        self.assertEqual(sum(r["request"] is not None for r in rows), 1)
        self.assertTrue(all("truth" not in r for r in rows))
        d = linked.v4(ctx, "primary")
        r, metrics = pilot.evaluate(d, 17)
        self.assertEqual(metrics["eligible"]["n"], 6660)
        self.assertEqual(metrics["eligible"]["before"]["resolved"], 4288)
        self.assertEqual(metrics["compatible"]["wrong_after"], 0)
        self.assertEqual(metrics["eligible"]["queries"], 2372)
        self.assertTrue(np.all((r.choice >= 0) == (r.before.label == "?")))
        self.assertLessEqual(metrics["choice"]["selected"]["resolved"], metrics["choice"]["oracle"]["resolved"])

    def test_training_policy_and_correctness_adjusted_outcomes(self):
        from diagnostic import learn, compare
        from test_disclosure import fixture
        from disclosure import replay
        from Unemployment_Forecast import bottleneck

        shown, box, actual = fixture()
        pref = learn(shown, box, actual)
        trial = replay(shown, box, actual)
        rows = compare(shown, box, actual, trial, bottleneck.current(actual), pref)
        self.assertEqual(rows["training"]["correct"], 1)
        self.assertEqual(rows["policy"]["correct"], 1)
        self.assertEqual(rows["uniform"]["correct"], .5)
        self.assertEqual(rows["oracle"]["correct"], 1)
        other = actual.copy()
        other[0, 0, 1] = 30.
        changed = compare(shown, box, other, replay(shown, box, other),
                          bottleneck.current(other), pref)
        self.assertEqual(changed["training"]["incompatible"], 1)
        self.assertEqual(changed["policy"]["correct"], 0)
