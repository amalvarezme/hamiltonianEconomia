"""Invariants of the flow model: ranges, law of motion, accounting identity, no look-ahead, known answer."""
import numpy as np
import pytest

import data
import flow
import toy

RNG = np.random.default_rng(0)


def tables(n):
    return RNG.dirichlet((1., 1., 1.), size=(n, 3)) * RNG.uniform(10, 5000, (n, 3, 1))


def test_rates_in_range():
    for t in tables(500):
        F, S = flow.exit_probability(t), flow.entry_probability(t)
        assert 0 < F < 1 and 0 < S < 1
        assert 0 < flow.hazard(F) < np.inf and 0 < flow.hazard(S) < np.inf
        # Direct exits to a job are a lower bound and total exits an upper bound of the two-state exit.
        p = t / t.sum(1, keepdims=True)
        assert p[1, 0] <= F <= p[1, 0] + p[1, 2]


def test_two_state_table_needs_no_reduction():
    t = np.array([[95., 5., 0.], [30., 70., 0.], [1., 1., 98.]])
    assert flow.exit_probability(t) == pytest.approx(.3)
    assert flow.entry_probability(t) == pytest.approx(.05)


def test_inactivity_reduction_by_hand():
    """U: 20% to a job, 10% to inactivity; of the exits from inactivity 3 in 4 are to a job: F = .2 + .1 * .75."""
    t = np.array([[94., 2., 4.], [20., 70., 10.], [6., 2., 92.]])
    assert flow.exit_probability(t) == pytest.approx(.275)
    assert flow.entry_probability(t) == pytest.approx(.02 + .04 * .25)
    assert flow.hazard(.275) == pytest.approx(-np.log(.725))


def test_law_of_motion_limit_and_bounds():
    for _ in range(300):
        s, f, u0 = 10 ** RNG.uniform(-4, 1), 10 ** RNG.uniform(-3, 1), RNG.uniform(0, 1)
        path = [u0]
        for _ in range(4):
            path.append(flow.step(path[-1], s, f))
        assert all(0 <= u <= 1 for u in path)
        star = s / (s + f)
        assert flow.step(u0, s * 1e5, f * 1e5) == pytest.approx(star, abs=1e-9)      # limit of a long step
        assert abs(path[1] - star) < abs(u0 - star)                                  # every step closes the gap
    u = .3
    for _ in range(2000):
        u = flow.step(u, .02, .2)
    assert u == pytest.approx(.02 / .22, abs=1e-12)                                  # limit of many steps


def test_continuous_time_composition():
    """Two half periods equal one period: eq. (2) solves eq. (1), it is not a discrete approximation."""
    assert flow.step(flow.step(.1, .01, .1), .01, .1) == pytest.approx(flow.step(.1, .02, .2), abs=1e-14)


def test_inflow_solves_the_accounting_identity():
    for _ in range(300):
        s, f, u0 = 10 ** RNG.uniform(-3, -.5), 10 ** RNG.uniform(-2, .3), RNG.uniform(.02, .4)
        assert flow.inflow(f, u0, flow.step(u0, s, f)) == pytest.approx(s, rel=1e-7)
    assert np.isnan(flow.inflow(.1, .10, .10 * np.exp(-.1) - 1e-6))                  # faster fall than exits allow


def test_forecast_uses_nothing_after_the_origin():
    rates, flows = toy.economy(seed=1, n=60, noise=.05)
    o = toy.START + 44
    for inflow in flow.INFLOW:
        base = flow.forecast(rates, flows, toy.NAME, o, inflow)
        assert np.isfinite(base).all()
        cut = lambda d: {k: v for k, v in d.items() if k[1] <= o}
        assert np.array_equal(base, flow.forecast(cut(rates), cut(flows), toy.NAME, o, inflow))
        wild = {k: ((v[0] * 3, 1) if k[1] > o else v) for k, v in rates.items()}
        wildf = {k: (v[::-1] if k[1] > o else v) for k, v in flows.items()}
        assert np.array_equal(base, flow.forecast(wild, wildf, toy.NAME, o, inflow))
        touched = dict(rates) | {(toy.NAME, o): (rates[toy.NAME, o][0] * 1.1, 0)}    # red is reachable
        assert not np.array_equal(base, flow.forecast(touched, flows, toy.NAME, o, inflow))


def test_forecast_uses_a_ten_year_window():
    rates, flows = toy.economy(seed=2, n=80, noise=.05)
    o = toy.START + 70
    base = flow.forecast(rates, flows, toy.NAME, o)
    drop = lambda d, first: {k: v for k, v in d.items() if k[1] >= first}
    # 40 rows ending at o; the first row needs its lag, whose inflow and rate change need the quarter before.
    first = o - 39 - 2
    assert np.array_equal(base, flow.forecast(drop(rates, first), drop(flows, first), toy.NAME, o))
    assert not np.array_equal(base, flow.forecast(drop(rates, first + 1), drop(flows, first + 1), toy.NAME, o))


def test_noise_free_flows_are_forecast_exactly():
    rates, flows = toy.economy(seed=3, n=60, noise=0.)
    for o in range(toy.START + 30, toy.START + 50):
        truth = [rates[toy.NAME, o + h][0] for h in data.H]
        for inflow in flow.INFLOW:
            assert flow.forecast(rates, flows, toy.NAME, o, inflow) == pytest.approx(truth, abs=1e-5)


def test_a_break_masks_the_transition_into_it():
    rates, flows = toy.economy(seed=4, n=60, noise=.05)
    o = toy.START + 44
    rates[toy.NAME, o] = rates[toy.NAME, o][0], 1
    assert np.isnan(flow.forecast(rates, flows, toy.NAME, o)).all()


def test_missing_origin_table_gives_no_forecast():
    rates, flows = toy.economy(seed=5, n=60, noise=.05)
    o = toy.START + 44
    flows.pop((toy.NAME, o))
    assert np.isnan(flow.forecast(rates, flows, toy.NAME, o)).all()
