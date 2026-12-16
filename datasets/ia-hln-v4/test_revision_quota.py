import unittest

from revision import compare


class Comparison(unittest.TestCase):
    def test_quota_never_looks_at_future(self):
        a = [(.1,.2), (.3,-.1), (-.2,0.)]
        b = [(-.1,-.2), (.1,.3), (0.,.1)]
        scores = compare(a,b)
        self.assertEqual(scores['quota'],2)
        self.assertEqual(scores['old_flip'],1)
        self.assertEqual(scores['old_erased'],1)
        self.assertEqual(scores['new_flip'],0)
        self.assertEqual(scores['new_erased'],0)
        self.assertEqual(compare([(x,x) for x,y in a],b)['quota'],2)

    def test_joint_design_improves_on_independent_edges(self):
        import numpy as np
        import bottleneck
        from revision import outer
        # The three positive terms compete for one common total.
        x = np.zeros((1,3,3))
        for i in range(3):
            x[0,i,(i+1)%3] = np.nan
        box = (np.zeros((1,3)),np.full((1,3),9.),np.array([[9.,9.]]))
        low,high,valid = bottleneck.interval(x,*box)
        loose = outer(x,box)
        self.assertTrue(valid[0])
        self.assertAlmostEqual(high[0]-low[0],100/3)
        self.assertAlmostEqual(loose[0],100.)
