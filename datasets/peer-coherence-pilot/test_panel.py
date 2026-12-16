import unittest
from collections import Counter

import numpy as np
import panel


class Windows(unittest.TestCase):
    def test_locked_eligibility(self):
        data = panel.read()
        self.assertEqual(len(data), 19)
        for h, sizes in [(1, (1075, 118, 152)), (4, (982, 67, 95))]:
            with self.subTest(h=h):
                splits = panel.windows(data, h)
                self.assertEqual(tuple(len(x) for x in splits), sizes)
                self.assertEqual({c for c in data} - {c for c,t in splits[1]}, {"COL", "URY"})
                self.assertEqual(len(set(t for c,t in splits[2])), sizes[-1] // 19)
                for keys in splits:
                    x, y, w = panel.arrays(data, keys, h)
                    self.assertEqual(x.shape, (len(keys), 8, 3))
                    self.assertTrue(np.isfinite(y).all())
                    counts = Counter(c for c, _ in keys)
                    for j, (c, t) in enumerate(keys):
                        self.assertAlmostEqual(w[j] * counts[c] * len(counts), 1)
                        self.assertTrue(np.array_equal(x[j,-1], data[c][t-h][0]))
                        self.assertTrue(np.array_equal(y[j], data[c][t][0]))
                        self.assertFalse(any(data[c][k][1] for k in range(t-h-6,t+1)))
                for earlier, later in zip(splits, splits[1:]):
                    self.assertLessEqual(max(t for c,t in earlier), min(t-h for c,t in later))

    def test_history_resets_and_hides_future(self):
        z = {i: ([i,1,2], i==6) for i in range(20) if i!=3}
        hist, starts = panel.history(z, 15)
        self.assertEqual(starts, [0,4,6])
        self.assertEqual(list(hist[-1][:,0]),list(range(6,16)))
        self.assertEqual(panel.windows({'sample':z},1)[0][0],('sample',14))
