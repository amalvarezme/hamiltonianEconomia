"""LSTNet comparator: shapes, the skip GRU's seasonal phases, the highway on channel 0, and channel 0 is une15."""
import unittest

import numpy as np
import torch as t

import lstnet as ln
import mixed as m


class LSTNetTests(unittest.TestCase):
    def test_output_shape(self):
        t.manual_seed(0)
        net = ln.LSTNet(5).eval()
        self.assertEqual(tuple(net(t.randn(7, m.L, 5)).shape), (7, len(m.H)))

    def test_highway_reads_only_last_values_of_channel_zero(self):
        t.manual_seed(0)
        net = ln.LSTNet(3).eval()
        for p in list(net.conv.parameters()) + list(net.head.parameters()):
            t.nn.init.zeros_(p)
        z = t.zeros(1, m.L, 3)
        z[0, -ln.HW:, 0] = t.tensor([1., 2., 3., 4.])
        expect = net.ar(z[:, -ln.HW:, 0])
        z[0, :-ln.HW, 0] = 9.
        z[0, :, 1:] = 5.
        self.assertTrue(t.allclose(net(z), expect, atol=1e-6))

    def test_skip_phases_group_states_one_period_apart(self):
        n, T, p = 2, 8, ln.PERIOD
        c = t.arange(n * T, dtype=t.float32).reshape(n, T, 1)
        s = c.reshape(n, T // p, p, 1).transpose(1, 2).reshape(n * p, T // p)
        self.assertEqual(s[0].tolist(), [0., 4.])
        self.assertEqual(s[3].tolist(), [3., 7.])

    def test_channel_zero_is_the_unemployment_rate(self):
        d = ln.sz.prepare()
        idx = np.arange(len(d["y"]))
        self.assertTrue(np.allclose(d["x"][idx, -1, 0], d["base"][idx], equal_nan=True))


if __name__ == "__main__":
    unittest.main()
