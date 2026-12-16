import unittest
import numpy as np
import torch
import transformer as net


def sample(seed, n, periods):
    rng=np.random.default_rng(seed)
    return dict(x=rng.dirichlet([1.,1.,1.],(n,periods,3)),
                y=rng.dirichlet([1.,1.,1.],(n,3)),weights=np.full(n,1/n),
                keys=[('XX', f'2019-Q{i%4+1}' if periods==4 else f'2019-{1+i%12:02}') for i in range(n)])


def control(p,r,k,a):
    return a*p+(1-a)*r


class TransformerTests(unittest.TestCase):
    def setUp(self):
        net.configure()

    def test_common_initialization_and_causal_reference(self):
        for period in [4,12]:
            split=sample(45,6,period)
            inputs=net.inputs(split)
            self.assertEqual(inputs[0].dtype,torch.float64)
            model=net.create(802,period)
            base,ref=model(*inputs)
            self.assertTrue((base>0).all())
            np.testing.assert_allclose(ref.detach().numpy(),net.smooth(inputs[0].mean(1)).numpy())
            self.assertTrue(torch.equal(base,net.create(802,period)(*inputs)[0]))
            self.assertFalse(torch.equal(base,net.create(803,period)(*inputs)[0]))
            changed=net.inputs(dict(split, keys=[('ZZ',t) for c,t in split['keys']]))
            self.assertTrue(torch.equal(base,model(*changed)[0]))

    def test_matched_refit_and_frozen_interventions(self):
        train, val, test = (sample(i,12,4) for i in [1,2,3])
        kwargs=dict(train=train,val=val,test={'x':test['x'],'keys':test['keys']},
                    seed=801,kind='markov',alpha=1.,epochs=4,transition=control)
        forecasts,log=net.fit(**kwargs)
        self.assertEqual(set(forecasts),{0.,.5,1.})
        np.testing.assert_allclose(forecasts[.5],(forecasts[0.]+forecasts[1.])/2)
        self.assertEqual([r['selected'] for r in log].count(True),1)
        best=min(log,key=lambda r:r['validation_mae_pp'])
        self.assertTrue(best['selected'])
        again,_=net.fit(**dict(kwargs,epochs=best['epoch']))
        np.testing.assert_array_equal(again[1.],forecasts[1.])
        partial,_=net.fit(**dict(kwargs,alpha=.5))
        self.assertEqual(set(partial),{.5})
