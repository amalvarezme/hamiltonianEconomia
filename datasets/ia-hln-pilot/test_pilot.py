import unittest

import torch as t

from pilot_ia import linked, national, train, evaluate


class Pilot(unittest.TestCase):
    def setUp(self):
        t.set_default_dtype(t.float64)
        t.set_num_threads(1)

    def test_countries_and_masks(self):
        a, v, b = national()
        self.assertEqual([len(p['keys']) for p in (a, v, b)], [1075, 118, 152])
        self.assertEqual(sum(c == 'COL' for c, _ in b['keys']), 8)
        self.assertIsNone(b['sign'])
        self.assertEqual(b['x'].size(1), 8)
        self.assertEqual(b['masked'][:, :, -4:].abs().max(), 0)
        self.assertTrue(b['x'][:, :, -4:].abs().max() > 0)
        from pilot_ia import erase
        for i in range(4):
            x = erase(b, i)
            self.assertEqual(float(x[:, :, -4+i].abs().max()), 0.)
            t.testing.assert_close(x[:, :, :-4], b["x"][:, :, :-4])
            for j in range(4):
                if i != j:
                    t.testing.assert_close(x[:, :, -4+j], b["x"][:, :, -4+j])

    def test_linked_dates_and_hidden_port(self):
        a, v, b = linked()
        self.assertLess(max(q for _, q in a['keys']), min(q for _, q in v['keys']))
        self.assertLess(max(q for _, q in v['keys']), min(q for _, q in b['keys']))
        self.assertEqual(len(b['keys']), 240)
        self.assertEqual(len(set(c for c, _ in b['keys'])), 20)
        model, _ = train(a, v, 'gru', 'ph', 801, epochs=2)
        blinded = dict(b, sign=None)
        rows = evaluate(model, blinded, 'ph')
        for name, pred, effect, width in rows:
            self.assertTrue(t.isfinite(pred).all())
            self.assertEqual(float(effect.abs().max()), 0.)
            self.assertTrue(t.allclose(pred[:, 1], pred[:, 0] * (1 - pred[:, 2]/100)))
        original = list(evaluate(model, b, 'ph'))
        self.assertEqual(len(original), 3)
        swapped = dict(b, sign=b['sign'].clone())
        swapped['sign'][:, -1] *= -1
        new = list(evaluate(model, swapped, 'ph'))
        t.testing.assert_close(original[1][1], new[1][1])
        t.testing.assert_close(original[2][1], new[2][1])
