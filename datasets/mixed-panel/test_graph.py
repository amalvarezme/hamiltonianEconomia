import unittest

import numpy as np
import torch as t

import graph


def batch(n_slots=2, n=6, L=8, F=5):
    t.manual_seed(0)
    country = t.tensor([1, 2, 3, 1, 2, 3])[:n]
    slot = t.tensor([0, 0, 0, 1, 1, 1])[:n]
    return [t.randn(n, L, F), t.randn(n, 7), country, t.zeros(n, dtype=t.long), t.zeros(n, dtype=t.long), slot, n_slots]


class GraphTests(unittest.TestCase):
    def net(self, mode):
        t.manual_seed(1)
        net = graph.GraphNet(5, 7, "attention", np.zeros((7, 4)), mode=mode)
        with t.no_grad():
            net.out.weight.normal_()
            net.W.normal_() if mode.endswith("Hamiltonian graph") else net.B.normal_()
        return net.eval()

    def test_cayley_step_is_passive(self):
        net = self.net("+ port-Hamiltonian graph")
        net.forward_all(*batch())
        J, S = net.last["J"][0], net.last["S"][0]
        R = t.diag(S.sum(-1) + t.nn.functional.softplus(net.r)) - S
        A = J - R
        T = t.linalg.solve(t.eye(len(A)) - A / 2, t.eye(len(A)) + A / 2)
        self.assertLessEqual(t.linalg.matrix_norm(T, 2).item(), 1 + 1e-5)
        self.assertTrue(t.allclose(J, -J.T))

    def test_no_interaction_across_origins(self):
        for mode in graph.ARMS[1:]:
            net, b = self.net(mode), batch()
            p0 = net.forward_all(*b)
            b[0] = b[0].clone()
            b[0][3:] += 5.                       # change every window at the second origin
            p1 = net.forward_all(*b)
            self.assertTrue(t.allclose(p0[:3], p1[:3], atol=1e-6), mode)
            self.assertFalse(t.allclose(p0[3:], p1[3:]), mode)

    def test_neighbours_matter_and_self_is_excluded(self):
        net, b = self.net("+ attention graph"), batch()
        net.forward_all(*b)
        a = net.last["attention"][0]
        self.assertTrue(t.allclose(t.diagonal(a), t.zeros(len(a))))
        p0 = net.forward_all(*b)
        b[0] = b[0].clone()
        b[0][1] += 5.                            # change country 2 at origin 0
        p1 = net.forward_all(*b)
        self.assertFalse(t.allclose(p0[0], p1[0]))


if __name__ == "__main__":
    unittest.main()
