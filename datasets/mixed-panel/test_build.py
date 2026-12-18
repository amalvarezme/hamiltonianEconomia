import unittest
from collections import defaultdict

import build


class PanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = build.build()

    def test_one_source_per_country_quarter_and_switches_are_breaks(self):
        seen = defaultdict(dict)
        for r in self.rows:
            self.assertNotIn(r["quarter"], seen[r["country"]])
            seen[r["country"]][r["quarter"]] = r
        for c, by_q in seen.items():
            for q, r in by_q.items():
                if q - 1 in by_q and by_q[q - 1]["source"] != r["source"]:
                    self.assertEqual(r["brk"], 1, (c, r["period"]))

    def test_overlapping_sources_keep_the_longest(self):
        pol = {r["period"]: r for r in self.rows if r["country"] == "POL"}
        self.assertEqual(pol["2026Q2"]["source"], "BA:432")     # BA:2241 continues only in 2026Q3
        self.assertEqual((pol["2026Q3"]["source"], pol["2026Q3"]["brk"]), ("BA:2241", 1))
        per = {r["source"] for r in self.rows if r["country"] == "PER"}
        self.assertEqual(len(per), 3)              # consecutive surveys kept, each switch a break

    def test_every_country_and_shares_are_percentages(self):
        self.assertEqual({r["country"] for r in self.rows}, set(build.s.COUNTRIES))
        for r in self.rows:
            for f in ("share_adv", "share_int", "share_bas", "share_ltb", "ltu12"):
                if r[f] != "":
                    self.assertTrue(0 <= r[f] <= 100, (r["country"], r["period"], f, r[f]))


if __name__ == "__main__":
    unittest.main()
