import math
import unittest
from itertools import product

import europe
import matrices as mx


def example(values, flags=None):
    flags = flags or {}
    return [dict(country='TST', provider='example', frequency='Q', adjustment='NSA',
                 age='15-74', period='2025-Q4', unit='thousands', origin=i,
                 destination=j, value=v, flag=flags.get(i+j,''), source_ref=str(n))
            for n, ((i,j),v) in enumerate(zip(product('EUI',repeat=2),values,strict=True))]


class Matrices(unittest.TestCase):
    def test_matches_reported_example_and_preserves_direction(self):
        rows=[r for r in europe.records() if r['country']=='SRB' and r['period']=='2025-Q4']
        [m] = mx.assemble(rows)
        self.assertEqual(m['EU'],70)
        self.assertEqual(m['UE'],39)
        self.assertAlmostEqual(m['p_EU'],70/2856)
        self.assertAlmostEqual(m['kappa_max'],0.10876595085490778)
        alt=example([2704,75,77,34,136,87,70,66,1742])
        [other] = mx.assemble(alt)
        for fields in ('EE EU EI','UE UU UI','IE IU II','EE UE IE','EU UU IU','EI UI II'):
            self.assertEqual(sum(m[k] for k in fields.split()),sum(other[k] for k in fields.split()))
        self.assertAlmostEqual(other['kappa_max'],0.2146125347469426)

    def test_no_missing_to_zero_or_normalizing_partial_tables(self):
        for rows in [example([1]*8+[None]),example([1]*9)[:8],example([1]*9, {'EU':'u'}),
                     example([0]*3+[1]*6)]:
            [m] = mx.assemble(rows)
            self.assertFalse(m['eligible'])
            self.assertIsNone(m['p_EE'])
            self.assertIsNone(m['kappa_max'])
        [m]=mx.assemble(example([0,1,1]+[1]*6))
        self.assertTrue(m['eligible'])
        self.assertEqual(m['p_EE'],0)
        [m]=mx.assemble(example([1,0,0,0,1,0,0,0,1]))
        self.assertIsNone(m['kappa_max'])

    def test_bad_input(self):
        x=example([1]*9)
        for bad in [x+x[:1],example([1]*8+[-1]),example([math.nan]+[1]*8)]:
            with self.assertRaises(ValueError):
                mx.assemble(bad)
