import unittest
import numpy as np
from pathlib import Path
import tempfile
import run
import design
import panel


class ExperimentTest(unittest.TestCase):
    def test_scope_and_sensitivity(self):
        data, names, context, audit = design.prepare()
        self.assertEqual(names,['cpi_yoy','fx_yoy','industry_yoy','advanced_pct'])
        self.assertEqual(len(audit),30)
        self.assertEqual(len(run.variants(names)),14)
        keys = panel.windows(data,1)[0]
        x = run.tokens(data,keys,1,context,names,'QIE')
        y = run.tokens(data,keys,1,context,names,'QIE_no_AUS_industry')
        others = [i for i,(c,_) in enumerate(keys) if c!='AUS']
        np.testing.assert_array_equal(x[others],y[others])
        self.assertGreater(np.count_nonzero(x-y),0)
        self.assertEqual(np.flatnonzero(np.any(x!=y,axis=(0,1))).tolist(),[25,29])

    def test_pairing(self):
        run.configure()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/'run'
            run.train(out,'GRU',1,variants=['base','Q'],seeds=[801],epochs=1)
            with self.assertRaises(FileExistsError):
                run.train(out,'GRU',1,variants=['base','Q'],seeds=[801],epochs=1)
            rows = run.load(out/'forecasts.csv.gz')
            self.assertEqual(len(rows),2*152*4)
            self.assertEqual(len(run.load(out/'history.csv.gz')),6)
            self.assertEqual(len({(r['country'],r['target']) for r in rows}),152)
            for r in rows:
                if r['arm'] in ('C1','C3'):
                    self.assertLess(float(r['gap']),1e-8)
