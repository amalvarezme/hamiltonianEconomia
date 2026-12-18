import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import explore  # noqa: E402

TABLES = {(c, q): 1 for c in ("AUT", "SWE", "USA") for q in range(2010 * 4, 2026 * 4)}


class ScopeTests(unittest.TestCase):
    def test_test_targets_are_never_built(self):
        ks = explore.keys(TABLES)
        self.assertTrue(ks)
        self.assertTrue(all(q < explore.CUTOFF for _, q in ks))
        self.assertTrue(all(c in explore.releases.PEERS for c, _ in ks))
        with self.assertRaises(ValueError):
            explore.keys(TABLES, before=explore.CUTOFF + 1)

    def test_rolling_origin_trains_only_on_the_past(self):
        train, test = explore.split(explore.keys(TABLES), 2019)
        self.assertTrue(train and test)
        self.assertLess(max(q for _, q in train), min(q for _, q in test))
        self.assertEqual({q // 4 for _, q in test}, {2019})

    def test_left_out_country_contributes_no_training_target(self):
        train, test = explore.split(explore.keys(TABLES), 2019, held="SWE")
        self.assertNotIn("SWE", {c for c, _ in train})
        self.assertEqual({c for c, _ in test}, {"SWE"})


if __name__ == "__main__":
    unittest.main()
