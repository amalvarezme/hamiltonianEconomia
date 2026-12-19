import unittest
import numpy as np
import measurement_stress as m


class StressTests(unittest.TestCase):
    def test_measurement_mask_and_aligned_delays(self):
        acts=np.tile([.2,.3],(4,1)); noise=np.zeros_like(acts)
        missing=np.ones_like(acts); late=np.array([.1,.9,.1,.9])
        for mode,n in [('reference',4),('late',2),('reconciled',4),('joint',2)]:
            obs,mask=m.observe(acts,noise,missing,late,mode)
            self.assertEqual(mask.sum(),n)
            np.testing.assert_array_equal(obs[mask],(acts*(.6 if mode=='joint' else 1))[mask])
        obs,mask=m.observe(acts,noise,missing,late,'reconciled')
        np.testing.assert_array_equal(obs,acts)

    def test_no_data_is_not_model_rejection(self):
        self.assertEqual(m.label(None,.01),'insufficient')
        self.assertEqual(m.label(np.ones(len(m.COSTS)),.1),'rejected')
        self.assertEqual(m.label(np.zeros(len(m.COSTS)),.1),'wide')

    def test_dp_agrees_with_exhaustive_for_individual_cost(self):
        pred=m.solutions(.15,.04)
        for j in (0,25,50):
            a=m.ACTIONS
            middle=m.base.transition(.15,.04,a[:,None])[2]
            end=m.base.transition(middle,.04,a[None,:])[2]
            loss=middle**2+end**2+m.COSTS[j]*(a[:,None]**2+a[None,:]**2)
            k,l=np.unravel_index(np.argmin(loss),loss.shape)
            np.testing.assert_allclose(pred[j],[a[k],a[l]])
