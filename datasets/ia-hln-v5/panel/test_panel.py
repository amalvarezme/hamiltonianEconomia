import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.append(str(Path(__file__).resolve().parents[1]))

from Unemployment_Forecast import bottleneck, releases
from Unemployment_Forecast_Full import linked

from diagnostic import compare, learn
from disclosure import choose, replay
from test_disclosure import fixture

import panel


class PanelChecks(unittest.TestCase):
    def test_panel_is_disjoint_from_the_cohort(self):
        clean, _ = releases.load()
        keys = panel.panel_keys(clean)
        self.assertTrue(keys)
        self.assertFalse({c for c, _ in keys} & releases.PEERS)
        first, end = releases.SPLITS['train'][0], releases.SPLITS['later'][1]
        for c, q in keys:
            self.assertTrue(first <= q < end)
            self.assertTrue(all((c, lag) in clean for lag in range(q - 4, q + 1)))
        ctx = linked.setup()
        used = {k for name in ('train', 'val', 'primary', 'later', 'natural') for k in ctx['keys'][name]}
        self.assertFalse(set(keys) & used)

    def test_grid_reproduces_the_frozen_selector(self):
        shown, box, _ = fixture()
        variant = shown.copy()
        variant[0, 0, 0] = np.nan
        for table in (shown, variant):
            for points in (9, 17):
                score, _ = panel.grid(table, box, points)
                expected = choose(table, box, points)
                got = np.where(score.max(1) > 0, score.argmax(1), -1)
                self.assertEqual(got.tolist(), expected.tolist())

    def test_restriction_never_requests_a_suppressed_cell(self):
        shown, box, _ = fixture()
        free = np.ones((1, 9), dtype=bool)
        self.assertEqual(panel.restricted(shown, box, free).tolist(), choose(shown, box).tolist())
        blocked = free.copy()
        blocked[0, 1] = False
        self.assertEqual(panel.restricted(shown, box, blocked).tolist(), [8])
        blocked[0, 8] = False
        self.assertEqual(panel.restricted(shown, box, blocked).tolist(), [-1])

    def test_suppression_history_is_strictly_earlier(self):
        hidden = np.full((3, 3), 5.)
        early, late = hidden.copy(), hidden.copy()
        early[0, 1] = np.nan
        late[2, 0] = np.nan
        partial = {('XXX', 10): early, ('XXX', 12): late, ('YYY', 5): late}
        mask = panel.suppressed(partial, 'XXX', 12)
        self.assertEqual(np.flatnonzero(mask).tolist(), [1])
        self.assertFalse(panel.suppressed(partial, 'ZZZ', 99).any())

    def test_cost_aware_requests_only_above_the_price(self):
        shown, box, _ = fixture()
        selected = choose(shown, box)
        self.assertEqual(panel.cost_aware(shown, box, 1.).tolist(), [-1])
        cheap = panel.cost_aware(shown, box, 0.)
        self.assertTrue(np.all((cheap == selected) | (cheap == -1)))
        _, fraction = panel.grid(shown, box, 17)
        self.assertTrue(0. < fraction[0, selected[0]] <= 1.)

    def test_outcome_agrees_with_the_correctness_comparator(self):
        shown, box, actual = fixture()
        prefs = learn(shown, box, actual)
        for table in (actual, np.where(np.arange(9).reshape(1, 3, 3) == 1, 30., actual)):
            truth = bottleneck.current(table)
            report = compare(shown, box, table, replay(shown, box, table), truth, prefs)
            for name, choice in (('policy', choose(shown, box)),
                                 ('training', panel.historical(shown, box, prefs))):
                out = panel.outcome(shown, box, table, truth, choice)
                self.assertEqual(int(out['correct'].sum()), report[name]['correct'])
                self.assertEqual(int(out['incompatible'].sum()), report[name]['incompatible'])
        out = panel.outcome(shown, box, actual, bottleneck.current(actual), np.array([-1]))
        self.assertEqual((int(out['requested'].sum()), int(out['correct'].sum())), (0, 0))

    def test_cluster_interval_is_deterministic(self):
        gain, rows = np.array([2., 0., 1., 3.]), np.array([10., 10., 10., 10.])
        first = panel.cluster_interval(gain, rows, reps=500)
        self.assertEqual(first, panel.cluster_interval(gain, rows, reps=500))
        self.assertLessEqual(first[0], first[1])
        self.assertEqual(panel.cluster_interval(np.ones(4), rows, reps=50), (.1, .1))
        self.assertEqual(panel.verdict((.01, .02)), 'replicates')
        self.assertEqual(panel.verdict((-.02, -.01)), 'reverses')
        self.assertEqual(panel.verdict((-.01, .02)), 'inconclusive')

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(FileExistsError):
                panel.run(Path(folder))
            self.assertEqual(list(Path(folder).iterdir()), [])


if __name__ == '__main__':
    unittest.main()
