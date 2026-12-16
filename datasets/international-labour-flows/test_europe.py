import unittest
import csv
from pathlib import Path
from collections import Counter

import europe

class Europe(unittest.TestCase):
    def test_coverage_excludes_aggregates_and_keeps_flags(self):
        rows = list(europe.records())
        self.assertEqual(len(set(r['country'] for r in rows)),35)
        self.assertEqual(len(rows),35*94*9)
        self.assertEqual({r['provider'] for r in rows},{'Eurostat'})
        self.assertEqual({(r['age'],r['frequency'],r['adjustment']) for r in rows},
                         {('15-74','Q','NSA')})
        self.assertTrue(any(r['value'] is None for r in rows))
        self.assertIn('b',Counter(r['flag'] for r in rows))

    def test_prior_release_overlap(self):
        lookup = {(r['country'],r['period'],r['origin'],r['destination']):r for r in europe.records()}
        previous = Path(__file__).resolve().parents[1]/'latam-balkans-panel/eurostat.csv'
        codes = dict(EMP='E', UNE='U', INAC='I')
        with previous.open() as f:
            count = 0
            for old in csv.DictReader(f):
                if old['dataset']!='lfsi_long_q':
                    continue
                a,b = old['measure'].split('_')
                r = lookup[old['country'],old['period'],codes[a],codes[b]]
                self.assertEqual((r['value'],r['flag']),(float(old['value']),old['status']))
                count += 1
        self.assertEqual(count,989)
