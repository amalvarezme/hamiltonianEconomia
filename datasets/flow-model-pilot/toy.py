"""Simulated economy with a known answer: seasonal two-state flows drive the rate through eq. (2).

ln f and ln s follow a VAR(1) with quarterly intercepts (a slow rotation, so the noise-free path never
collapses on its seasonal cycle), the rate follows the law of motion exactly, and each quarter's table has no
moves through inactivity from E or U, so the two-state reduction is exact. Usage: <venv python> toy.py
"""
import sys

import numpy as np

import data
import flow

NAME, START = "TOY", 2000 * 4
MEAN = np.log([.35, .03])                                              # quarterly outflow and inflow hazards
ANGLE, DECAY = .35, .97
SEASON = np.array([[-.10, .05, .15, -.10], [.20, -.10, -.15, .05]])


def rotation(decay):
    c, s = np.cos(ANGLE), np.sin(ANGLE)
    return decay * np.array([[c, -s], [s, c]])


def economy(seed, n, noise):
    rng = np.random.default_rng(seed)
    A = rotation(DECAY if noise else 1.)
    x, u = np.array([.12, -.08]), .08
    rates, flows = {}, {}
    for q in range(START, START + n):
        x = A @ x + noise * rng.standard_normal(2)
        f, s = np.exp(MEAN + SEASON[:, q % 4] + x)
        u = flow.step(u, s, f)
        rates[NAME, q] = 100 * u, 0
        F, S = 1 - np.exp(-f), 1 - np.exp(-s)
        flows[NAME, q] = 1000 * np.array([[1 - S, S, 0.], [F, 1 - F, 0.], [.03, .02, .95]])
    return rates, flows


def smoke():
    """MAE by horizon over simulated economies: the flow model, the true parameters and persistence."""
    noise, err = .05, {k: [] for k in ("flow model", "true parameters", "persistence")}
    A = rotation(DECAY)
    for seed in range(20):
        rates, flows = economy(100 + seed, 64, noise)
        for o in range(START + 40, START + 60):
            y = np.array([rates[NAME, o + h][0] for h in data.H])
            F = flow.exit_probability(flows[NAME, o]), flow.entry_probability(flows[NAME, o])
            x, u, oracle = np.log([flow.hazard(p) for p in F]) - MEAN - SEASON[:, o % 4], rates[NAME, o][0] / 100, []
            for h in data.H:
                x = A @ x
                f, s = np.exp(MEAN + SEASON[:, (o + h) % 4] + x)
                u = flow.step(u, s, f)
                oracle.append(100 * u)
            err["flow model"].append(abs(flow.forecast(rates, flows, NAME, o) - y))
            err["true parameters"].append(abs(np.array(oracle) - y))
            err["persistence"].append(abs(rates[NAME, o][0] - y))
    mae = {k: np.mean(v, 0) for k, v in err.items()}
    for k, v in mae.items():
        print(f"{k:16s} n={len(err[k])} " + " ".join(f"h{h}={e:.3f}" for h, e in zip(data.H, v)))
    ok = (mae["true parameters"] <= mae["flow model"]).all() and (mae["flow model"] < mae["persistence"]).all()
    print("smoke:", "PASS" if ok else "FAIL", "(true parameters <= flow model < persistence at every horizon)")
    return ok


if __name__ == "__main__":
    sys.exit(not smoke())
