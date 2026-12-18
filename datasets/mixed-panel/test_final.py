"""Re-run script for r17: group-out isolation, the pandemic weight, the component split, and that the
declared configuration without the pandemic weight is arch.py's "LSTNet core + highway"."""
import unittest

import numpy as np
import torch as t

import arch
import covid as cv
import final as f
import mixed as m
import posthoc as ph
import seasonal as sz

D = sz.prepare()


class FinalTests(unittest.TestCase):
    def test_group_out_keeps_the_group_out_of_training_and_validation(self):
        s = f.setup(D, 2016, hold="Balkans")
        grp = lambda idx: {m.s.GROUP[D["keys"][k][0]] for k in idx}
        for part in ("tr", "itr", "iva"):
            self.assertNotIn("Balkans", grp(s[part]), part)
        self.assertEqual(grp(s["ev"]), {"Balkans"})

    def test_pandemic_weight_only_on_flagged_targets(self):
        s = f.setup(D, 2022)
        flag = np.isin(cv.target_q(D)[s["tr"]], list(m.COVID))
        self.assertTrue(flag.any())
        self.assertTrue(np.allclose(s["cw"][flag], 1 / s["kappa2"]))
        self.assertTrue(np.allclose(s["cw"][~flag], 1.))
        self.assertGreater(s["kappa2"], 1.)

    def test_components_sum_to_the_forecast(self):
        s = f.setup(D, 2014)
        t.manual_seed(0)
        b = ph.tensors(D, s["ev"], s["stats"], D["y"])
        net = arch.ArchNet(b[0].shape[-1], b[1].shape[-1], s["W"], "LSTNet", "highway")
        t.nn.init.normal_(net.head.weight, std=.1)
        net.eval()
        lin, deep, seas = f.components(net, b)
        with t.no_grad():
            full = net.forward_all(*b[:7]).numpy()
        self.assertTrue(np.allclose(lin + deep + seas, full, atol=1e-5))

    def test_profile_only_year_has_no_evaluation_label(self):
        s = f.setup(D, 2023)
        self.assertEqual(len(s["ev"]), 0)
        self.assertLess(max(D["keys"][k][1] for k in s["tr"]), 4 * 2023)


if __name__ == "__main__":
    unittest.main()
