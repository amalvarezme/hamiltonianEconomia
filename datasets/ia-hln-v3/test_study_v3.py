import unittest
import numpy as np
import torch as t
import releases
from study_v3 import build, groups, train, evaluate, assess
from model_v3 import bank, anchor


class Pilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        t.set_default_dtype(t.float64)
        t.set_num_threads(1)
        cls.a,cls.p = releases.load()
        cls.k = releases.windows(cls.a, cls.p)
        cls.b = bank(cls.p)

    def test_no_heldout_inputs(self):
        d = build(self.a,self.p,self.k['train'],self.b,'mixed')
        self.assertEqual(len(d['x']), 3*393)
        d['base'] = anchor(d, d['y'])
        val = build(self.a,self.p,self.k['val'],self.b,'mixed',d['beta'])
        net, epoch = train(d, val, 'gru','v3',801,2)
        self.assertIn(epoch,(1,2))
        cases = build(self.a,self.p,self.k['natural'],self.b,'natural',d['beta'])
        self.assertEqual(len(cases['keys']),5)
        self.assertEqual(cases['missing'].tolist(),[1]*5)
        first = evaluate(net, cases)
        self.assertTrue(np.isnan(first['inside']).all())
        cases['y'] *= 0
        cases['truth'][:] = 9999
        new = evaluate(net, cases)
        np.testing.assert_array_equal(new['forecast'],first['forecast'])

    def test_denominators(self):
        d = build(self.a,self.p,self.k['test'][:3],self.b,'partial')
        self.assertEqual(len(d['keys']),84)
        self.assertTrue((d['missing']>0).all())
        self.assertTrue((d['missing']<9).all())
        self.assertEqual(len(groups(d['keys'])),3)
        self.assertEqual(len(assess(self.k['test'],np.ones(240),np.ones(240))),2)

    def test_sign_only_scored_when_known_and_applied(self):
        train_set = build(self.a,self.p,self.k['train'],self.b,'mixed')
        train_set['base'] = anchor(train_set,train_set['y'])
        model, _ = train(train_set,train_set,'gru','v3',801,1)
        for split,mode in [('natural','natural'),('test','none'),('test','partial')]:
            d = build(self.a,self.p,self.k[split][:5],self.b,mode,train_set['beta'])
            result = evaluate(model,d)
            exact = result['truth_shift']
            applied = result['applied']
            scored = np.isfinite(result['wrong_sign'])
            np.testing.assert_array_equal(scored, np.isfinite(exact) & applied)
            if mode=='partial':
                self.assertTrue(scored.any())
                self.assertEqual(result['wrong_sign'][scored & (result['inside']==1)].sum(),0)
            else:
                self.assertFalse(scored.any())
