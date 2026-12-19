import unittest
import numpy as np
import cost_uncertainty as c


class TestCorrection(unittest.TestCase):
    def test_consensus_only_and_singleton(self):
        x=np.array([.2,.2,.2])
        b=np.array([.01,.08,.2])
        np.testing.assert_allclose(c.consensus(x,b,.15,.65),[.02,0,-.07])
        np.testing.assert_allclose(c.consensus(x,b,.32,.32),.32*x-b)

    def test_zero_step_is_identity_and_no_truth_input(self):
        rows=c.simulate("dev",1)
        model=c.base.Net(rows,31)
        for arm in c.CORRECTIONS:
            out,_=c.correct(model,rows,arm,0.)
            np.testing.assert_allclose(out,model.predict(rows))
        one,_=c.correct(model,rows,"interval",.75)
        for r in rows:
            r.update(y=999.,regime="hidden",future_flows=[99,99])
        np.testing.assert_array_equal(one,c.correct(model,rows,"interval",.75)[0])

    def test_families_and_indistinguishable_first_origin(self):
        rows=c.simulate("dev",2)
        self.assertEqual(len(rows),2*54)
        starts=[r for r in rows if r["family"]=="dev-0" and r["origin"]==2 and r["view"]=="rate_only"]
        self.assertEqual(len(set(tuple(r["x"]) for r in starts)),1)
        self.assertGreater(len({r['y'] for r in starts}),1)
