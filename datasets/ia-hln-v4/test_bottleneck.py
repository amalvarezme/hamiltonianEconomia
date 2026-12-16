"""Sharp-bound tests with independent arrangement-vertex enumeration."""

from itertools import combinations
import unittest

import numpy as np

from bottleneck import current, interval

NAN = float("nan")
# Eurostat Q/NSA/thousands/15-74, 2024-Q1, from international-labour-flows.
GERMANY = [[40621, 406, 1473], [392, 632, 327], [1082, 459, 17187]]
ITALY = [[22898, 238, 600], [264, 905, 769], [409, 831, 17122]]
POLAND = [[16958, 98, 240], [93, 310, 143], [105, 151, 9691]]


def vertex_oracle(visible, lower, upper, totals):
    """Enumerate the completion polytope cut at net zero and pairwise ties."""
    hidden = np.isnan(visible)
    fixed = np.where(hidden, 0, visible)
    basis = np.eye(9).reshape(9, 3, 3)[hidden.ravel()]
    dimension = len(basis)
    rows, mass = basis.sum(axis=2).T, basis.sum(axis=(1, 2))

    def net(table):
        return np.array([table[0, 1] - table[1, 0], table[1, 2] - table[2, 1],
                         table[2, 0] - table[0, 2]])

    base_net = net(fixed)
    gradients = np.array([net(cell) for cell in basis]).reshape(dimension, 3).T
    fixed_rows, fixed_total = fixed.sum(axis=1), fixed.sum()
    a = np.vstack((-np.eye(dimension), -rows, rows, -mass, mass))
    b = np.r_[np.zeros(dimension), fixed_rows - lower, upper - fixed_rows,
              fixed_total - totals[0], totals[1] - fixed_total]
    planes = np.vstack((a, gradients, gradients[[0, 0, 1]] - gradients[[1, 2, 2]]))
    rhs = np.r_[b, -base_net, base_net[[1, 2, 2]] - base_net[[0, 0, 1]]]
    values = []
    for indices in combinations(range(len(rhs)), dimension):
        ids = list(indices)
        try:
            x = np.linalg.solve(planes[ids], rhs[ids])
        except np.linalg.LinAlgError:
            continue
        if np.all(a @ x <= b + 1e-8):
            delta = base_net + gradients @ x
            numerator = min(delta) if min(delta) > 0 else min(0, max(delta))
            values.append(100 * numerator / (fixed_total + mass @ x))
    return (min(values), max(values), True) if values else (0, 0, False)


def bounded_release(full, cells):
    full = np.array(full, dtype=float)
    visible = full.copy()
    for row, col in cells:
        visible[row, col] = NAN
    rows = full.sum(axis=1)
    return visible, rows - 150, rows + 200, [full.sum() - 120, full.sum() + 180]


class BottleneckTests(unittest.TestCase):
    def test_fully_observed_and_infeasible_release_boundary(self):
        table = np.array([[0.1, 2.0, 0.0], [0.0, 0.2, 3.0], [4.0, 0.0, 0.3]])
        rows = table.sum(axis=1)
        mass = table.sum()
        infeasible_rows = np.stack([rows, rows + 1, rows, rows])
        caps = np.stack([rows, rows + 2, rows, rows])
        totals = [[mass, mass], [mass, mass + 15], [mass + 1, mass + 2], [0, mass]]
        lo, hi, valid = interval(np.repeat(table[None], 4, axis=0), infeasible_rows,
                                 caps, totals)
        self.assertEqual(valid.tolist(), [True, False, False, False])
        self.assertAlmostEqual(current(table[None])[0], 200 / mass)
        for endpoint in (lo, hi):
            np.testing.assert_allclose(endpoint, [200 / mass, 0, 0, 0])

    def test_interior_total_attains_both_sign_extrema(self):
        # EU=x, UI=4, IE=8; min(x,4)/(x+12) peaks at x=4.
        table = np.array([[0, NAN, 0], [0, 0, 4], [8, 0, 0]], dtype=float)
        order = [0, 2, 1]
        reverse = table[order][:, order]
        lower, upper = np.array([1, 4, 8]), np.array([8, 4, 8])
        totals = [[13, 20], [13, 20]]
        lo, hi, valid = interval([table, reverse], [lower, lower[order]],
                                 [upper, upper[order]], totals)
        self.assertEqual(valid.tolist(), [True, True])
        np.testing.assert_allclose(lo, [100 / 13, -25])
        np.testing.assert_allclose(hi, [25, -100 / 13])
        for fixed_total in (13, 20):
            _, endpoint_hi, _ = interval([table], [lower], [upper], [[fixed_total] * 2])
            self.assertLess(endpoint_hi[0], hi[0])

    def test_joint_budget_is_tighter_than_edgewise_bounds(self):
        # Each edge alone could use the entire budget; a cycle must spend it three times.
        visible = np.zeros((2, 3, 3))
        visible[0, [0, 1, 2], [1, 2, 0]] = NAN
        visible[1] = NAN
        lo, hi, valid = interval(visible, [[0] * 3] * 2, [[9] * 3] * 2, [[9, 9]] * 2)
        self.assertEqual(valid.tolist(), [True, True])
        np.testing.assert_allclose(lo, [0, -100 / 3])
        np.testing.assert_allclose(hi, [100 / 3, 100 / 3])

    def test_observed_tables_match_vertices_and_nest_after_widening(self):
        data = [GERMANY, ITALY, POLAND]
        masks = [[(0, 1), (0, 2), (1, 2), (2, 0)], [(0, 1), (1, 2), (2, 0)],
                 [(0, 0), (0, 1), (0, 2)]]
        cases = [bounded_release(full, cells) for full, cells in zip(data, masks)]
        lo, hi, valid = interval(*zip(*cases))
        expected = [vertex_oracle(*args) for args in cases]
        np.testing.assert_allclose(lo, [v[0] for v in expected], atol=1e-10)
        np.testing.assert_allclose(hi, [v[1] for v in expected], atol=1e-10)
        self.assertEqual(valid.tolist(), [v[2] for v in expected])
        value = current(data)
        self.assertTrue(np.all(lo <= value) and np.all(value <= hi))
        wider = [(v, l - 25, u + 25, [t[0] - 25, t[1] + 25]) for v, l, u, t in cases]
        wider_lo, wider_hi, wider_valid = interval(*zip(*wider))
        self.assertTrue(np.all(wider_valid))
        self.assertTrue(np.all(wider_lo <= lo + 1e-10) and np.all(wider_hi >= hi - 1e-10))

    def test_seeded_small_polytopes_match_independent_vertices(self):
        rng = np.random.default_rng(1907)
        cases = []
        for _ in range(32):
            full = rng.integers(1, 9, size=(3, 3)).astype(float)
            visible = full.copy()
            visible.ravel()[rng.choice(9, 3, replace=False)] = NAN
            rows = full.sum(axis=1)
            cases.append((visible, rows - rng.integers(0, 7, 3),
                          rows + rng.integers(0, 7, 3), full.sum() + [-5, 6]))
        lo, hi, valid = interval(*zip(*cases))
        expected = [vertex_oracle(*args) for args in cases]
        np.testing.assert_allclose(lo, [v[0] for v in expected], atol=1e-10)
        np.testing.assert_allclose(hi, [v[1] for v in expected], atol=1e-10)
        self.assertEqual(valid.tolist(), [v[2] for v in expected])


if __name__ == "__main__":
    unittest.main()
