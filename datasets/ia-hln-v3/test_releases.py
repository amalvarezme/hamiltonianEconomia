"""Cross-check the local release adapter against the frozen predecessor."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

import numpy as np

import releases


class ReleasesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.clean, cls.partial = releases.load()
        cls.parts = releases.windows(cls.clean, cls.partial)

    def test_complete_tables_and_panel_keys_match_frozen_predecessor(self):
        # These historical modules prepend siblings to sys.path. Isolate them.
        old = subprocess.run([sys.executable, '-B', '-c', """
import json
import later
train, val, test = later.panels()
tables = later.load_tables()
stress = later.build_part(tables, later.peers(test), [2026], later.ols_coefficients(train))
print(json.dumps([[[c, q, f] for (c, q), f in tables.items()],
                  [p['keys'] for p in (train, val, test, stress)]]))
"""], check=True, capture_output=True, text=True,
            cwd=Path(__file__).resolve().parents[1] / 'two-cell-forecast')
        tables, panels = json.loads(old.stdout)
        self.assertEqual(len(self.clean), 1842)
        self.assertEqual(self.clean.keys(), {(c, q) for c, q, _ in tables})
        for c, q, flat in tables:
            table = self.clean[c, q]
            self.assertEqual(table.dtype, np.float64)
            np.testing.assert_array_equal(table, np.array(flat).reshape(3, 3))
        for name, expected, count in zip(
                ('train', 'val', 'test', 'later'), panels, (393, 65, 240, 59), strict=True):
            self.assertEqual(self.parts[name], [tuple(key) for key in expected])
            self.assertEqual(len(self.parts[name]), count)
            self.assertEqual(self.parts[name], sorted(self.parts[name]))
        self.assertEqual(len({c for c, q in self.parts['test']}), 20)

    def test_partial_absence_is_not_zero_or_a_flagged_observation(self):
        self.assertTrue(self.clean.keys().isdisjoint(self.partial))
        self.assertEqual(len(self.partial), 190)
        self.assertEqual(sum(np.isnan(table).sum() for table in self.partial.values()), 384)
        for table in self.partial.values():
            self.assertEqual(table.shape, (3, 3))
            self.assertEqual(table.dtype, np.float64)
            self.assertTrue(1 <= np.isfinite(table).sum() <= 8)
        self.assertEqual(self.partial['MKD', 2016 * 4][2, 0], 0.0)  # I -> E
        for country, quarter in [('ROU', 2015 * 4), ('ISL', 2021 * 4), ('MNE', 2019 * 4)]:
            self.assertNotIn((country, quarter), self.partial)
            self.assertNotIn((country, quarter), self.clean)

    def test_natural_panel_requires_only_the_immediate_previous_table_partial(self):
        expected = [('EST', 2025 * 4 + 2), ('HRV', 2023 * 4 + 2), ('HRV', 2025 * 4 + 3),
                    ('LVA', 2023 * 4 + 3), ('MKD', 2023 * 4 + 2)]
        self.assertEqual(self.parts['natural'], expected)
        for c, q in expected:
            self.assertIn((c, q), self.clean)
            self.assertIn((c, q - 1), self.partial)
            missing = [cell for cell, value in zip(releases.CELL_ORDER,
                       self.partial[c, q - 1].flat, strict=True) if np.isnan(value)]
            self.assertEqual(missing, ['IU' if c == 'LVA' else 'EU'])
            for lag in (2, 3, 4):
                self.assertIn((c, q - lag), self.clean)
        c, q = expected[0]
        self.assertNotIn((c, q), releases.windows(self.clean, {})['natural'])
        trimmed = {k: t for k, t in self.clean.items() if k != (c, q - 3)}
        self.assertNotIn((c, q), releases.windows(trimmed, self.partial)['natural'])

    def test_future_availability_does_not_change_an_earlier_window(self):
        withheld_final_target = ('AUT', 2025 * 4 + 3)
        altered = self.clean.copy()
        altered.pop(withheld_final_target)
        reselected = releases.windows(altered, self.partial)
        self.assertNotIn(withheld_final_target, reselected['test'])
        self.assertEqual(reselected['train'], self.parts['train'])
        self.assertEqual(reselected['val'], self.parts['val'])
        self.assertEqual(reselected['test'], [k for k in self.parts['test']
                                             if k != withheld_final_target])
