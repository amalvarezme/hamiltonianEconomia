import unittest
import numpy as np
import neural as n

class TestNeural(unittest.TestCase):
    def test_gradients(self):
        rng=np.random.default_rng(4)
        z=rng.normal(0,.5,(6,3)); y=np.column_stack((np.linspace(-1.7,.8,6),np.linspace(-1.4,1.0,6)))
        b=np.tile([-.15,.15],(6,1))
        for arm in ['none','generic','H','placebo']:
            g=n.loss(z,y,b,arm,.3)[1]
            for j in range(3):
                dz=np.eye(3)[j]*1e-5
                num=(n.loss(z+dz,y,b,arm,.3)[0]-n.loss(z-dz,y,b,arm,.3)[0])/2e-5
                np.testing.assert_allclose(g[:,j],num,atol=1e-6)

    def test_twin_rates_and_public_features(self):
        d=n.sim(15,8)
        x,y,true,b=n.prepare(d,0,'B')
        np.testing.assert_allclose(d['features'][::2,:,0,0],d['features'][1::2,:,0,0])
        self.assertGreater(np.max(np.abs(x[0]-x[1])),0)
        self.assertTrue((y[:,:,0]<=true+1e-8).all() and (y[:,:,1]>=true-1e-8).all())
        d['truth'][:]=999
        np.testing.assert_array_equal(n.prepare(d,0,'B')[0],x)

    def test_quantiles_ordered(self):
        r=n.head(np.array([[1.,-40.,2.],[-2.,4.,-10.]]))
        self.assertTrue((r[:,0]<=r[:,1]).all() and (r[:,1]<=r[:,2]).all())
