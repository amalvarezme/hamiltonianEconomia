import unittest
import numpy as np
import pilot
import panel


class Integration(unittest.TestCase):
    def test_one_step_paired_arms(self):
        import torch
        torch.set_num_threads(1)
        predictions, epochs, times = pilot.forecast(panel.read(), 1, [801], 1)
        self.assertEqual(len(predictions), 152 * 13)
        self.assertEqual((len(epochs), sum(r['selected'] for r in epochs)), (6, 6))
        self.assertTrue(all(r["seconds"] > 0 for r in times))
        self.assertEqual({r['target'] for r in predictions}, {panel.quarter(t) for t in range(8096,8104)})
        for row in predictions:
            if row['arm'] in ['C1','C3']:
                self.assertLess(row['gap'],1e-9)
            self.assertTrue(np.isfinite(row['u_hat']))
        rows, countries, pairs = pilot.score(predictions, 1)
        self.assertEqual((len(rows),len(countries)),(13,13*19))
        self.assertGreater(len(pairs),0)

    def test_margin_and_pairing(self):
        diff = pilot.compare(np.ones(8), np.ones(8), 1)
        self.assertAlmostEqual(diff["margin_adjusted_upper95_pp"],-.05)
        self.assertEqual(diff['inference'],'exploratory')
        with self.assertRaises(ValueError):
            pilot.compare(np.ones(8),np.ones(5),1)

    def test_release_is_paired_and_reproducible(self):
        import csv
        import json
        from hashlib import sha256
        from pathlib import Path
        from xml.etree import ElementTree
        import report

        root = Path(__file__).parent
        out = root/'Results'
        run = json.loads((out/'run.json').read_text())
        for name, digest in run['source_sha256'].items():
            self.assertEqual(sha256((root/name).read_bytes()).hexdigest(), digest)
        with (out/'forecasts.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 247 * 45)
        grid = {(r['h'],r['country'],r['target'],r['model'],r['arm'],r['seed']):r for r in rows}
        self.assertEqual(len(grid), len(rows))
        panel_data = panel.read()
        for h in [1,4]:
            for c,t in panel.windows(panel_data,h)[2]:
                for model in ('GRU','Transformer'):
                    for seed in map(str,range(801,806)):
                        key = str(h), c, panel.quarter(t), model
                        free = grid[(*key,'C0',seed)]
                        for arm in ('C0','C1','C2','C3'):
                            row = grid[(*key,arm,seed)]
                            self.assertEqual(row['origin'], panel.quarter(t-h))
                            self.assertEqual(float(row['u']),panel_data[c][t][0][2])
                            if arm in ('C1','C3'):
                                self.assertAlmostEqual(float(row['e_hat']),
                                    float(row['p_hat'])*(1-float(row['u_hat'])/100),places=10)
                        self.assertEqual(free['target'],panel.quarter(t))
        with (out/'history.csv').open() as f:
            history = list(csv.DictReader(f))
        self.assertEqual(len(history),2400)
        self.assertEqual(sum(r['selected']=='True' for r in history),60)
        svg = report.curves(history)
        self.assertEqual(svg,(out/'curves.svg').read_text())
        self.assertEqual(len(ElementTree.fromstring(svg).findall('.//{http://www.w3.org/2000/svg}polyline')),24)
