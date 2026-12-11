import unittest
import numpy as np
import pilot as p


class PilotTests(unittest.TestCase):
    def test_same_rate_different_flows_not_visible_when_masked(self):
        rows = p.make("dev", 1)
        hidden = [r for r in rows if r["origin"] == 2 and r["view"] == "rate_only"]
        self.assertEqual(len(hidden), 4)
        self.assertEqual(len({tuple(r["x"]) for r in hidden}), 1)
        self.assertGreater(len({r["y"] for r in hidden}), 1)
        for r in rows:
            self.assertLessEqual(max(r["release"]), r["origin"])
            self.assertEqual(r["target_time"], r["origin"] + 1)
        self.assertFalse({r["family"] for r in rows} & {r["family"] for r in p.make("train", 1)})

    def test_transition_and_projected_optimality(self):
        u = np.array([.18])
        s = np.array([.03])
        v = np.array([.14])
        i, o, end = p.transition(u,s,v)
        np.testing.assert_allclose(u+i-o,end)
        eps = 1e-6
        def objective(a):
            return (.32*a*a + p.transition(u,s,a)[2]**2)/2
        deriv = (objective(v+eps)-objective(v-eps))/(2*eps)
        np.testing.assert_allclose(p.gradient(u,v,end),deriv,rtol=1e-6)
        self.assertEqual(p.residual(0., .2), 0.)
        self.assertEqual(p.residual(1., -.2), 0.)

    def test_heldout_scores_do_not_enter_model(self):
        rows = p.make("dev",1)
        net = p.Net(rows, 5)
        before = net.predict(rows)
        for r in rows:
            r.update(y=987., regime="changed", future_flows=[11,22])
        np.testing.assert_array_equal(before, net.predict(rows))

    def test_two_period_derivative_and_flow_balance(self):
        u,s,v,t,w = .19,.03,.14,.06,.21
        m = p.transition(u,s,v)[2]
        end = p.transition(m,t,w)[2]
        p1 = m + end*(np.exp(-p.A*w)-t)
        def loss(a):
            m = p.transition(u,s,a)[2]
            end = p.transition(m,t,w)[2]
            return (.32*a*a + m*m + end*end)/2
        eps = 1e-6
        self.assertAlmostEqual(p.gradient(u,v,p1),(loss(v+eps)-loss(v-eps))/(2*eps))
        rows = p.make("train",1)
        y = p.flow_reference(rows,rows)
        self.assertTrue(((y>=0)&(y<=1)).all())
