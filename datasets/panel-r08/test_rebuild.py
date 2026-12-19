"""Regression checks for the independent, retrospective r08 reconstruction."""
from collections import Counter
from decimal import Decimal
import unittest

import rebuild as r


class Reconstruction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel, cls.screen, cls.origins, cls.signals, cls.manifest = r.build()

    def test_sources_are_not_spliced(self):
        self.assertEqual({x['iso'] for x in self.panel}, set(r.COUNTRIES))
        self.assertEqual(len({(x['series'], x['period']) for x in self.panel}), len(self.panel))
        self.assertTrue(all(x['release_date'] is None for x in self.panel))
        self.assertFalse(self.manifest['dated_origins'])
        self.assertEqual(sum(x['provider']=='ilo' for x in self.panel), 1273)
        self.assertFalse(any(x['iso']=='PER' and x['scope']=='urban' and x['role']!='excluded'
                             for x in self.panel))
        self.assertTrue(all(x['role']=='diagnostic' for x in self.panel if x['provider']=='gem'))

    def test_chile_uses_disjoint_quarters_and_no_later_inputs(self):
        rows = [x for x in self.panel if x['provider']=='ine']
        self.assertEqual(len(rows), 64)
        self.assertEqual((rows[0]['period'], rows[-1]['period']), ('2010-Q1', '2025-Q4'))
        ond = next(x for x in rows if x['period']=='2024-Q4')
        self.assertAlmostEqual(float(ond['unemployment_pct']), 8.07973008)
        self.assertEqual(Counter(x['horizon'] for x in self.origins if x['provider']=='ine'),
                         {2: 24, 3: 24, 4: 24})
        self.assertTrue(all(x['reference_cutoff'] < x['target_start'] for x in self.origins))

    def test_monthly_changes_and_no_backfill(self):
        rows = [x for x in self.panel if x['provider']=='gem' and x['iso']=='COL']
        jan = next(x for x in rows if x['period']=='2005-01')
        levels = {x['period']: Decimal(x['value']) for x in r.read_rows('wb-gem')
                  if x['iso']=='COL' and x['indicator']=='CPTOTNSXN'}
        expected = 100*(levels['2005M01']/levels['2004M01']-1)
        self.assertAlmostEqual(float(jan['gem_inflation_yoy_pct']), float(expected))
        self.assertIsNone(rows[0]['gem_inflation_yoy_pct'])
        self.assertTrue(all(x['gem_fx_lcu_usd'] is None for x in self.panel if x['iso'] in ('MNE', 'SRB')))

    def test_no_gap_or_break_crossing(self):
        self.assertTrue(r.complete({1: False, 2: True, 3: False}, 2, 3))
        self.assertFalse(r.complete({1: False, 2: True, 3: False}, 1, 3))
        self.assertFalse(r.complete({1: False, 3: False}, 1, 3))
        for o in self.origins:
            self.assertFalse(o['iso']=='COL' and o['reference_cutoff'] < '2022-01' <= o['target_end'])
            self.assertNotIn(o['provider'], ['gem'])
            self.assertFalse(o['iso']=='CHL' and o['frequency']=='M')
        self.assertFalse(any(x['supported'] for x in self.screen if x['provider']=='monstat'))

    def test_national_metadata_overrides_neither_history_nor_other_sources(self):
        jan = next(x for x in self.signals if x['iso']=='CHL' and x['period']=='2024-01')
        self.assertEqual(jan['ine_inflation_yoy_pct'], '3.8')
        self.assertNotEqual(jan['ine_inflation_yoy_pct'], jan['gem_inflation_yoy_pct'])
        self.assertEqual([s['core_windows'] for s in self.screen
                          if s['iso']=='MKD' and s['provider']=='ilo'], [14,13,12])
        self.assertTrue(all(o['target_end']<'2023-01' for o in self.origins if o['iso']=='MKD'))
        self.assertEqual({s['iso'] for s in self.screen if s['supported'] and s['frequency']=='Q'},
                         {'CHL','COL','MKD','PER'})

    def test_common_quarterly_is_matched_by_date_not_row_number(self):
        common = r.common_quarters(self.screen, self.origins)
        self.assertEqual(len(common), 4*(10+9+8))
        groups = Counter((x['origin'],x['horizon']) for x in common)
        self.assertEqual(set(groups.values()), {4})
        self.assertEqual(max(x['target_period'] for x in common), '2021-Q4')
        self.assertTrue(all(x['core_complete'] for x in common))
        self.assertFalse(r.common_quarters(self.screen, [x for x in self.origins if x['iso']!='PER']))
