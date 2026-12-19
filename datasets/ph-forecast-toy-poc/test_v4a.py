"""Deterministic r07 analytical audit. No fitted models or panel data."""
from itertools import permutations
import unittest

import numpy as np

from evaluate import exact_shapley

TOL = 1e-10
SIGN = 1e-8
GRID = ((1, 1), (6, 2), (12, 4))
A = np.array([[-1., 1.], [0., -1.]])
I = np.eye(2)
K = np.array([[0., -1.], [1., 0.]])
LINEAR = np.array([[1., 1.], [1., 0.], [0., -1.], [-1., 2.]])
NONLINEAR = np.array([[1., 0.], [0., 1.], [1., -1.], [0., 0.]])
Y, J, NEG_R, G, STATE, DECODER = range(6)


def close(actual, expected):
    np.testing.assert_allclose(actual, expected, atol=TOL, rtol=0)


def flags(left, right):
    opposite = (np.minimum(left, right) < -SIGN) & (np.maximum(left, right) > SIGN)
    wide = np.abs(left - right) > SIGN
    return opposite, wide & ~opposite


def advance(x, force, dt, nonlinear):
    """Closed midpoint step. In the second system x1 determines the gain on port row 2."""
    if not nonlinear:
        return np.linalg.solve(I - dt*A/2, (I + dt*A/2) @ x + dt*force)
    mid = (x + dt*force/2) / (1 + dt/2)
    mid[1] += dt * force[1] * np.tanh(mid[0]) / (4 + 2*dt)
    return 2*mid - x


def output(x, nonlinear):
    return x.sum() + (x[0]**3 / 10 if nonlinear else 0.)


def balance(x, xp, force, dt, parameter, nonlinear, midpoint_only=False):
    """Eq. 7: evaluate the fields, not just their sum, at the actual midpoint."""
    z, dx = (x + xp)/2, xp - x
    if nonlinear:
        metric = I
        b = parameter / (1 + z @ z)
        cross = np.outer(K @ z, z)
        skew = b * (z @ z) * K
        resistance = I + b * (cross + cross.T)
        port = force * [1., 1 + .5*np.tanh(z[0])]
    else:
        metric = np.diag([1., parameter])
        field = A @ np.linalg.inv(metric)
        skew = (field - field.T) / 2
        resistance = -(field + field.T) / 2
        port = force
    if np.linalg.eigvalsh(resistance)[0] <= 0:
        raise AssertionError("Nonpositive resistance")
    grad = metric @ z
    fields = np.array([skew @ grad, -resistance @ grad, port])
    residual = dx - dt * fields.sum(axis=0)
    dy = output(xp, nonlinear) - output(x, nonlinear)
    q = np.ones(2)
    if nonlinear:
        q[0] += .3 * z[0]**2
        if not midpoint_only and dx @ dx > 0:
            q += ((dy - q @ dx) / (dx @ dx)) * dx
    terms = np.array([dy, *(dt * (fields @ q)), q @ residual, dy - q @ dx])
    energy_change = (xp @ metric @ xp - x @ metric @ x) / 2
    energy_defect = energy_change - dt * (grad @ port - grad @ resistance @ grad)
    return terms, residual, energy_defect


def individual_responses(h, steps, m):
    """Independent scalar superposition oracle: no coalitions or matrix factorization."""
    dt = 1 / steps
    rows = []
    for u, v in LINEAR:
        x = y = j = r = 0.
        for _ in range(h * steps):
            mid_y = (y + dt*v/2) / (1 + dt/2)
            mid_x = (x + dt*(mid_y + u)/2) / (1 + dt/2)
            j += dt * (mid_y/2 - mid_x/(2*m))
            r += dt * (-mid_x - mid_y/2 + mid_x/(2*m))
            x, y = 2*mid_x - x, 2*mid_y - y
        rows.append([x+y, j, r, h*(u+v)])
    return np.array(rows)


def order_average(values):
    """Independent Eq. 8 reference, using insertion orders rather than subset weights."""
    total = np.zeros((4, values.shape[1]))
    for order in permutations(range(4)):
        mask = 0
        for k in order:
            new = mask | (1 << k)
            total[k] += values[new] - values[mask]
            mask = new
    return total / 24


def audit(h, steps, parameter, shift=None, errors=None):
    """One fixed-history game. shift=None is linear; shifts 0..3 are nonlinear."""
    nonlinear = shift is not None
    columns = np.roll(NONLINEAR, shift, axis=0) if nonlinear else LINEAR
    paths = np.zeros((16, h*steps + 1, 2))
    values = np.zeros((16, 6))

    def check(key, difference):
        peak = float(np.max(np.abs(difference)))
        if not np.isfinite(peak) or peak > TOL:
            raise AssertionError(f"{key}: {peak}")
        if errors is not None:
            errors[key] = max(peak, errors.get(key, 0.))

    for mask, path in enumerate(paths):
        force = np.array([(mask >> k) & 1 for k in range(4)]) @ columns
        for s in range(h*steps):
            x = path[s]
            path[s+1] = advance(x, force, 1/steps, nonlinear)
            terms, residual, defect = balance(x, path[s+1], force, 1/steps, parameter, nonlinear)
            check("state", residual)
            check("energy", defect)
            check("projected", terms[STATE])
            check("decoder", terms[DECODER])
            values[mask, 1:] += terms[1:]
        values[mask, Y] = output(path[-1], nonlinear)
    check("coalition", values[:, Y] - values[:, 1:].sum(axis=1))
    phi = exact_shapley(values.__getitem__, 4)
    check("order", phi - order_average(values))
    check("efficiency", phi.sum(axis=0) - (values[-1] - values[0]))
    check("driver", phi[:, Y] - phi[:, 1:].sum(axis=1))
    return paths, phi


class AnalyticalChecks(unittest.TestCase):
    def test_linear_recovery_and_unanchored_sign_reversal(self):
        for h, steps in GRID:
            paths, first = audit(h, steps, 1)
            other, second = audit(h, steps, 2)
            close(paths, other)
            for m, phi in [(1, first), (2, second)]:
                close(phi[:, :4], individual_responses(h, steps, m))
            close(first[:, [Y, G]], second[:, [Y, G]])
            close(first[:, J] + first[:, NEG_R], second[:, J] + second[:, NEG_R])
            self.assertTrue(flags(first[0, J], second[0, J])[0])
            if h == 1:
                close(first[0, :4], [14/9, -1/18, -7/18, 2])
                close(second[0, :4], [14/9, 1/18, -1/2, 2])

    def test_nonlinear_fixed_energy_and_relabeling(self):
        for h, steps in GRID:
            for shift in range(4):
                paths, first = audit(h, steps, .5, shift)
                other, second = audit(h, steps, -.5, shift)
                close(paths, other)
                close(first[:, [Y, G]], second[:, [Y, G]])
                close(first[:, J] + first[:, NEG_R], second[:, J] + second[:, NEG_R])
                close(first[(3 + shift) % 4], 0)
                close(second[(3 + shift) % 4], 0)
                if not shift:
                    reference = np.stack([first, second])
                close(np.stack([first, second]), np.roll(reference, shift, axis=1))
                self.assertTrue(flags(first[:, J], second[:, J])[0].any())

    def test_distinguish_solver_and_decoder_errors(self):
        start = np.zeros(2)
        force = NONLINEAR[0]
        end = advance(start, force, 1., True)
        for bad_solve, channel in [(True, STATE), (False, DECODER)]:
            stop = end + np.array([.01, 0.]) if bad_solve else end
            terms, _, _ = balance(start, stop, force, 1., .5, True, midpoint_only=not bad_solve)
            gap = terms[Y] - sum(terms[J:G+1])
            self.assertGreater(abs(gap), .001)
            close(gap, terms[channel])
            close(terms[Y], sum(terms[1:]))


def diagnostics():
    """Reproduce the report's paired counts; rotations are not independent samples."""
    errors = {}
    cases = [("linear", (1, 2), [None]), ("nonlinear", (.5, -.5), range(4))]
    for label, parameters, shifts in cases:
        counts = np.zeros((2, 4), dtype=int)
        for h, steps in GRID:
            for shift in shifts:
                a, b = [audit(h, steps, p, shift, errors)[1] for p in parameters]
                counts += np.array(flags(a[:, :4], b[:, :4])).sum(axis=1)
                if not shift:
                    print(label, h, "driver 1 [Y, J, -R, G]:", a[0, :4], b[0, :4])
        print("Sign conflicts / width only [Y, J, -R, G]:", counts)
    print("Maximum absolute errors:", errors)
    start = np.zeros(2)
    force = NONLINEAR[0]
    end = advance(start, force, 1., True)
    for bad_solve in (True, False):
        stop = end + [.01, 0.] if bad_solve else end
        terms, _, _ = balance(start, stop, force, 1., .5, True, midpoint_only=not bad_solve)
        print("Omitted residual gap:", terms[Y] - sum(terms[J:G+1]))


if __name__ == "__main__":
    diagnostics()
    unittest.main()
