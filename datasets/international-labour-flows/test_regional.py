from pathlib import Path
import csv
import json
import tempfile
import unittest

import build
import matrices as mx
import regional


class Regional(unittest.TestCase):
    def test_colombian_grouping_preserves_both_margins(self):
        groups = list(regional.colombia())
        self.assertEqual(len(groups),9)
        self.assertEqual(len({g['stratum'] for g in groups}),9)
        total = next(g for g in groups if g['stratum']=='total')
        self.assertEqual([total[a] for a in mx.CELLS], [.456,.049,.046,.044,.015,.019,.057,.019,.296])
        for r in groups:
            self.assertAlmostEqual(sum(r[k] for k in mx.CELLS),1,delta=.002)
            self.assertEqual(r['frequency'],'annual_average')
            for i in mx.STATES:
                self.assertAlmostEqual(sum(r['p_'+i+j] for j in mx.STATES),1)
        self.assertAlmostEqual(total['p_UE'],.044/.078)

    def test_costa_rica_does_not_replace_reported_rounded_percentages(self):
        [row]=mx.assemble(regional.costa_rica())
        self.assertEqual(row['unit'],'row_percent')
        self.assertEqual(row['period'],'2015-Q3')
        self.assertEqual([row[k] for k in mx.CELLS],[89.3,3.5,7.2,35.7,42.2,22.2,10.5,3.7,85.8])
        self.assertAlmostEqual(row['p_UE'],35.7/100.1)

    def test_offline_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)
            build.release(target)
            with (target/'matrices.csv').open() as f:
                clean=list(csv.DictReader(f))
            self.assertNotIn('COL',{r['country'] for r in clean})
            self.assertNotIn('BIH',{r['country'] for r in clean})
            self.assertEqual(len(clean),1842+439+56+1+422)
            self.assertEqual(len({(r['provider'],r['country'],r['period']) for r in clean}),len(clean))
            self.assertTrue(all(r['flags']=='' and r['numeric_cells']=='9' for r in clean))
            for r in clean:
                for i in 'EUI':
                    self.assertAlmostEqual(sum(float(r['p_'+i+j]) for j in 'EUI'),1)
            self.assertEqual(len({r['country'] for r in clean}),38)
            for name in json.loads((target/'audit.json').read_text())['sha256']:
                self.assertEqual((target/name).read_bytes(),(build.ROOT/name).read_bytes())
