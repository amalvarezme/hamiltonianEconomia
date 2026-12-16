import unittest

import numpy as np
import torch

from forecast import panels, fit, readout, policies, gauge, reweight, ranges


class Forecast(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.set_default_dtype(torch.float64)

    def test_antileakage(self):
        train, val, test = panels()
        self.assertEqual([len(p['x']) for p in (train, val, test)], [393, 65, 240])
        self.assertTrue(all(t < 2023*4 for _, t in val['keys']))
        for encoder in ('gru', 'attention'):
            net, _ = fit(train, val, encoder, 'certified', 801, epochs=2)
            blind = dict(x=test['x'], anchor=test['anchor'], m=test['m'])
            with torch.no_grad():
                b, w = readout(net, blind)
            self.assertTrue(w.abs().sum() > 0)
            self.assertTrue(torch.isfinite(b).all())
            choices, diam = policies(blind['m'], w.numpy())
            lo, hi = ranges(test, w.numpy())
            self.assertTrue(np.all(hi-lo <= diam+1e-8))
            self.assertTrue(np.allclose(diam[np.arange(len(w)), choices['optimal']], diam.min(1)))
            self.assertTrue(np.allclose(test['m'][:, 3:5],
                (test['x'][:, -1, :1].numpy()*10+60)/100 *
                np.column_stack((1-(test['x'][:, -1, 2].numpy()*10+10)/100,
                                 (test['x'][:, -1, 2].numpy()*10+10)/100))))

    def test_accounting_contrast(self):
        p = panels()[2]
        m, f = p['m'], p['f']
        r, c = m[:, :3], m[:, 3:]
        y = np.einsum('ni,nij->nj', c/r, f.reshape(-1,3,3))
        eps = 1e-6
        rate = lambda z: 100*z[:, 1]/z[:, :2].sum(1)
        slope = (rate(c+eps*(y-c))-rate(c-eps*(y-c)))/(2*eps)
        correction = (reweight(m)*p['centered'].numpy()).sum(1)
        np.testing.assert_allclose(correction, slope, atol=1e-7)
        np.testing.assert_allclose(gauge(reweight(m)), reweight(m), atol=1e-10)
