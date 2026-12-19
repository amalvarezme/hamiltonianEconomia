import unittest
import numpy as np
from band import penalty, tune


class BandTests(unittest.TestCase):
    def test_only_protruding_endpoints_penalized(self):
        intervals=np.array([[1.,5.],[3.,4.]])
        env=np.array([[2.,4.],[2.,5.]])
        value,grad=penalty(intervals,env,'H')
        np.testing.assert_array_equal(value,[2.,0.])
        np.testing.assert_array_equal(grad,[[-2.,2.],[0.,0.]])

    def test_generically_narrower_is_not_the_same_as_inside_support(self):
        intervals=np.array([[1.,2.],[3.,4.]])
        env=np.broadcast_to([2.5,5.], intervals.shape)
        np.testing.assert_array_equal(penalty(intervals,env,'generic')[0],[1.,1.])
        self.assertGreater(penalty(intervals,env,'H')[0][0],0.)
        self.assertEqual(tune([(1.,.6),(1.,0.)])[1],0.)
