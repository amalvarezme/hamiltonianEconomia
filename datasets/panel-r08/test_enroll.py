"""Tests for the v01 enrollment check. Offline; no forecasting."""
import unittest

import enroll


class EnrollmentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.checks, cls.keys, cls.ledger = enroll.run()

    def test_tracks_match_protocol_calendar(self):
        for track, spec in enroll.TRACKS.items():
            origins = sorted({k['origin'] for k in self.keys if k['scenario'] == track})
            self.assertEqual(len(origins), spec['origins'], track)
            self.assertEqual((origins[0], origins[-1]), (spec['first'], spec['last']), track)
            countries = {k['iso'] for k in self.keys if k['scenario'] == track}
            self.assertEqual(countries, set(spec['countries']), track)

    def test_key_list_is_full_intersection_of_horizons(self):
        for track, spec in enroll.TRACKS.items():
            rows = [k for k in self.keys if k['scenario'] == track]
            expected = spec['origins'] * len(spec['countries']) * 3
            self.assertEqual(len(rows), expected, track)
            self.assertEqual(len({(k['iso'], k['origin'], k['horizon_months']) for k in rows}), expected)

    def test_every_check_has_a_decision_and_evidence(self):
        self.assertTrue(self.checks)
        for c in self.checks:
            self.assertIn(c['status'], enroll.STATUSES, c)
            self.assertTrue(c['evidence'], c)

    def test_all_named_protocol_checks_are_run_for_every_track(self):
        for track in enroll.TRACKS:
            names = {c['check'] for c in self.checks if c['track'] == track}
            self.assertEqual(names, set(enroll.CHECKS), track)

    def test_ledger_lists_exactly_the_failed_checks(self):
        failed = {(c['track'], c['iso'], c['check']) for c in self.checks if c['status'] == 'fail'}
        logged = {(r['track'], r['iso'], r['check']) for r in self.ledger}
        self.assertEqual(failed, logged)

    def test_peru_uses_ilo_cpi_from_2013(self):
        rows = [c for c in self.checks if c['iso'] == 'PER' and c['check'] == 'cpi_definition']
        self.assertTrue(rows)
        for c in rows:
            self.assertEqual(c['status'], 'pass', c)
            self.assertIn('ilo_inflation_yoy_pct', c['evidence'])

    def test_detects_a_break_inside_a_window(self):
        flags = {0: False, 1: False, 2: True, 3: False}
        self.assertFalse(enroll.base.complete(flags, 0, 3))
        self.assertTrue(enroll.base.complete(flags, 2, 3))

    def test_detects_overlapping_target_windows(self):
        ok = [('2019-01-01', '2019-03-31'), ('2019-04-01', '2019-06-30')]
        bad = [('2019-01-01', '2019-03-31'), ('2019-02-01', '2019-04-30')]
        self.assertTrue(enroll.disjoint(ok))
        self.assertFalse(enroll.disjoint(bad))

    def test_rejects_adjusted_or_provisional_status(self):
        self.assertEqual(enroll.bad_status(['', 'B', '']), [])
        self.assertEqual(enroll.bad_status(['', 'P', 'A']), ['P', 'A'])


if __name__ == '__main__':
    unittest.main()
