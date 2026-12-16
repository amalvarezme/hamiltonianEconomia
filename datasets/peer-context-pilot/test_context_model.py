import unittest
import numpy as np
import torch
import context_model as cm
import networks
import panel


class MatchedInputs(unittest.TestCase):
    def test_factors_and_lag(self):
        ctx = {('COL', i): [i, None] for i in range(50)}
        grid = {'COL':{i:([61,55,10], i==12) for i in range(50)}}
        keys = [('COL',20)]
        # Eight tokens 12..19. At the end only the economic value for 18 is available.
        x = cm.encode(grid, keys, 1, ctx, ['cpi_yoy','advanced_pct'])
        a = x[0]
        self.assertEqual(a.shape, (8,27))
        self.assertEqual(list(a[-1,:4]),[1,0,0,0])
        self.assertEqual(a[-1,4+list(panel.SURVEYS).index('COL')],1)
        self.assertEqual(a[-1,4:23].sum(),1)
        self.assertEqual(list(a[0,23:]), [0,0,0,0])
        np.testing.assert_allclose(a[-1,23:],[1.8,0,1,0])
        ctx['COL',19]=[9999,9999]
        np.testing.assert_array_equal(x,cm.encode(grid,keys,1,ctx,['cpi_yoy','advanced_pct']))
        self.assertEqual(cm.activate(x, 'Q', ['cpi_yoy','advanced_pct'])[0,-1].sum(),1)
        self.assertEqual(cm.activate(x, 'I', ['cpi_yoy','advanced_pct'])[0,-1].sum(),1)
        self.assertEqual(cm.activate(x, 'QI_masks', ['cpi_yoy','advanced_pct'])[0,-1].sum(),3)
        np.testing.assert_array_equal(x,cm.activate(x,'QIE',['cpi_yoy','advanced_pct']))
        self.assertEqual(cm.activate(x,'base',['cpi_yoy','advanced_pct']).sum(),0)

    def test_zero_context_reproduces_first_pilot(self):
        torch.set_num_threads(1)
        z = panel.read()
        tr,v,te = panel.windows(z,1)
        arrays = [panel.arrays(z, keys,1) for keys in (tr,v,te)]
        aux = tuple(np.zeros((len(k),8,25)) for k in (tr,v,te))
        for kind in ('GRU','Transformer'):
            for arm in ('C0','C2','C3'):
                before = networks.fit_predict(kind,arm,801,*arrays[0],*arrays[1],arrays[2][0],3,1.)
                after = cm.fit(kind,arm,801,arrays[0],arrays[1],arrays[2][0],aux,3,1.)
                np.testing.assert_array_equal(before[0],after[0])
                self.assertEqual(before[1],after[1])
