#!/usr/bin/env python3
"""Seeded generator of the port-Hamiltonian toy panel (S1).

Ground truth (scenario "ph"): strictly dissipative port-Hamiltonian latent dynamics
    xdot = (J - R) grad H(x) + G w,   J = A - A^T,  R = L L^T + eps I,
    H(x) = 1/2 x^T M x + psi(x),  psi >= 0,
with d=3, K=4 centred AR(1) drivers and KNOWN, distinct port strengths. Negative
control (scenario "neg"): non-Hamiltonian dynamics (van der Pol type limit cycle with
energy injection near the origin plus a regime switch) with the same drivers, readout
and measurement pipeline. Same seed, same bytes.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np

D, K = 3, 4
NAMES = [f"T{i + 1}" for i in range(9)]
LENGTHS = [243, 220, 200, 180, 160, 140, 120, 100, 78]
FIRST_RELEASE = "T3"
FR_MONTHS = 24
INTERPOLATED = ["T5", "T7", "T9"]
SIGMA_NATIVE = 0.15      # percentage points
SIGMA_FIRST_RELEASE = 0.60
PHI = [0.90, 0.80, 0.85, 0.70]       # AR(1) coefficients of the drivers (unit stationary variance)
PORT_NORMS = [0.30, 0.16, 0.06, 0.0]  # ||g_k||: strong, moderate, moderate, exactly irrelevant
BURN = 60
SUBSTEPS = 20            # RK4 substeps per month for the ground truth
EPS = 0.04
PERTURB = 0.10           # relative sd of per-country parameter perturbation
READOUT_AMP = 2.0

M0 = np.array([[1.0, 0.1, 0.0], [0.1, 0.8, 0.1], [0.0, 0.1, 1.2]])
A0 = np.array([[0.0, 0.35, -0.10], [0.0, 0.0, 0.25], [0.0, 0.0, 0.0]])
L0 = np.array([[0.15, 0.0, 0.0], [0.05, 0.10, 0.0], [0.0, 0.03, 0.12]])
G_DIRS = np.array([[1.0, 0.0, 0.0], [0.2, 1.0, 0.1], [0.0, 0.3, 1.0], [0.5, 0.5, 0.5]]).T  # D x K
G_DIRS = G_DIRS / np.linalg.norm(G_DIRS, axis=0, keepdims=True)
C0 = np.array([1.0, 0.6, -0.4])
PSI_COEF = 0.05
NEG = dict(omega=0.30, mu=0.25, decay3=0.10, leak=0.05, couple=0.20, switch_omega=1.5, state_scale=0.7)


def perturb(rng, mat, rel=PERTURB):
    return mat * (1.0 + rel * rng.standard_normal(mat.shape))


def country_params(rng):
    M = perturb(rng, M0)
    M = 0.5 * (M + M.T)
    A = perturb(rng, A0)
    L = perturb(rng, L0)
    cols = perturb(rng, np.ones(K), 0.10)
    G = G_DIRS * (np.array(PORT_NORMS) * cols)[None, :]
    c = C0 * (1.0 + 0.05 * rng.standard_normal(D))
    u0 = float(rng.uniform(5.0, 12.0))
    J = A - A.T
    R = L @ L.T + EPS * np.eye(D)
    return dict(M=M, J=J, R=R, G=G, c=c, u0=u0, L=L, A=A)


def grad_H(M, x):
    return M @ x + PSI_COEF * x / np.sqrt(1.0 + x * x)


def H_val(M, x):
    return 0.5 * x @ M @ x + PSI_COEF * float(np.sum(np.sqrt(1.0 + x * x) - 1.0))


def rk4(f, x, w, h):
    k1 = f(x, w)
    k2 = f(x + 0.5 * h * k1, w)
    k3 = f(x + 0.5 * h * k2, w)
    k4 = f(x + h * k3, w)
    return x + h / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)


def simulate_ph(rng, p, L):
    n = L + BURN
    w = np.zeros((n, K))
    phi = np.array(PHI)
    w[0] = rng.standard_normal(K)
    for t in range(1, n):
        w[t] = phi * w[t - 1] + np.sqrt(1 - phi ** 2) * rng.standard_normal(K)
    JR = p["J"] - p["R"]

    def f(x, wt):
        return JR @ grad_H(p["M"], x) + p["G"] @ wt

    x = np.zeros(D)
    xs = np.zeros((n, D))
    for t in range(n):
        xs[t] = x
        for _ in range(SUBSTEPS):
            x = rk4(f, x, w[t], 1.0 / SUBSTEPS)
    xs, w = xs[BURN:], w[BURN:]
    power = np.zeros((L, K))
    for t in range(L):
        g = grad_H(p["M"], xs[t])
        power[t] = np.abs((g @ p["G"]) * w[t])
    return xs, w, power


def simulate_neg(rng, p, L):
    n = L + BURN
    w = np.zeros((n, K))
    phi = np.array(PHI)
    w[0] = rng.standard_normal(K)
    for t in range(1, n):
        w[t] = phi * w[t - 1] + np.sqrt(1 - phi ** 2) * rng.standard_normal(K)
    t_switch = BURN + int(rng.uniform(0.4, 0.7) * L)
    G = p["G"]
    state = {"om": NEG["omega"], "cp": NEG["couple"]}

    def f(x, wt):
        om, cp = state["om"], state["cp"]
        x1c = 3.0 * np.tanh(x[0] / 3.0)  # soft clip keeps the damping coefficient bounded
        dx1 = x[1] - NEG["leak"] * x[0]
        dx2 = -om ** 2 * x[0] + NEG["mu"] * (1.0 - x1c ** 2) * x[1]
        dx3 = -NEG["decay3"] * x[2] + cp * np.tanh(x[0] * x[1])
        return np.array([dx1, dx2, dx3]) + G @ wt

    x = np.array([0.5, 0.0, 0.0])
    xs = np.zeros((n, D))
    for t in range(n):
        if t == t_switch:
            state["om"] = NEG["omega"] * NEG["switch_omega"]
            state["cp"] = -NEG["couple"]
        xs[t] = x
        for _ in range(SUBSTEPS):
            x = rk4(f, x, w[t], 1.0 / SUBSTEPS)
    xs, w = xs[BURN:], w[BURN:]
    return xs, w, t_switch - BURN


def readout(p, xs, scale=1.0):
    return p["u0"] + READOUT_AMP * np.tanh((xs * scale) @ p["c"])


def observe(rng, name, y_true, L):
    """Apply the measurement pipeline; returns y_obs and class labels."""
    cls = np.array(["native"] * L, dtype=object)
    y_obs = y_true + SIGMA_NATIVE * rng.standard_normal(L)
    if name == FIRST_RELEASE:
        idx = np.arange(L - FR_MONTHS, L)
        y_obs[idx] = y_true[idx] + SIGMA_FIRST_RELEASE * rng.standard_normal(FR_MONTHS)
        cls[idx] = "first_release"
    if name in INTERPOLATED:
        obs_idx = np.array([t for t in range(L) if (L - 1 - t) % 3 == 0])
        q = y_true[obs_idx] + SIGMA_NATIVE * rng.standard_normal(len(obs_idx))
        y_obs = np.interp(np.arange(L), obs_idx, q)
        cls[:] = "interpolated"
        cls[obs_idx] = "native"
        # months before the first quarterly observation are extrapolated flat: mark interpolated
    return y_obs, cls


def fmt(v):
    return f"{v:.6f}"


def build(seed):
    out = {"ph": [], "neg": []}
    truth = {"ph": {}, "neg": {}}
    for sid, scen in enumerate(("ph", "neg")):
        for ci, (name, L) in enumerate(zip(NAMES, LENGTHS)):
            ss = np.random.SeedSequence([seed, sid, ci])
            r_par, r_dyn, r_obs = (np.random.default_rng(s) for s in ss.spawn(3))
            p = country_params(r_par)
            if scen == "ph":
                xs, w, power = simulate_ph(r_dyn, p, L)
                y_true = readout(p, xs)
                extra = {"mean_abs_port_power": power.mean(0).tolist()}
            else:
                xs, w, t_sw = simulate_neg(r_dyn, p, L)
                y_true = readout(p, xs, NEG["state_scale"])
                extra = {"regime_switch_month": int(t_sw)}
            y_obs, cls = observe(r_obs, name, y_true, L)
            out[scen].append((name, L, xs, w, y_true, y_obs, cls))
            truth[scen][name] = dict(length=L, u0=p["u0"], **extra)
    return out, truth


def write_csv(path, rows, header):
    with open(path, "w", newline="") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(header)
        wr.writerows(rows)


def toy_md(seed, truth):
    pp = np.array([truth["ph"][n]["mean_abs_port_power"] for n in NAMES])
    pooled = pp.mean(0)
    rank = (np.argsort(-pooled) + 1).tolist()
    sw = {n: truth["neg"][n]["regime_switch_month"] for n in NAMES}
    lines = [
        "# Port-Hamiltonian toy set (generated; do not edit)",
        "",
        f"Seed: `{seed}`. Same seed, same bytes. Everything below is produced by `generate.py`.",
        "This is a debugging set with known ground truth, not evidence for H1-H3.",
        "",
        "## Panel",
        f"- Countries: {', '.join(NAMES)} with lengths {LENGTHS} months (monthly steps, dt = 1).",
        f"- First-release country: {FIRST_RELEASE}, last {FR_MONTHS} months, noise sd {SIGMA_FIRST_RELEASE} pp "
        "(`y_true` keeps the underlying value, used as scoring truth).",
        f"- Interpolated countries: {', '.join(INTERPOLATED)}; observed every third month (the last month is observed), "
        "linear interpolation in between, class `interpolated`; months before the first quarterly observation are flat-extrapolated and also flagged.",
        f"- Native noise sd: {SIGMA_NATIVE} pp. Observation = unemployment rate in percent.",
        "- Columns of `*_panel.csv`: scenario, country, t, class, y_obs, y_true, w1..w4. "
        "`*_latent.csv` holds the latent state (debugging only, never a model input).",
        "",
        "## Scenario `ph` (ground-truth strictly dissipative port-Hamiltonian system)",
        "- `xdot = (J - R) grad H(x) + G w`, d = 3, K = 4; ground truth integrated by RK4 with "
        f"{SUBSTEPS} substeps per month and zero-order-hold drivers; {BURN} burn-in months discarded.",
        "- `H(x) = 1/2 x'Mx + psi(x)`, `psi(x) = %s * sum_i (sqrt(1 + x_i^2) - 1) >= 0`." % PSI_COEF,
        f"- Base `M` = {M0.tolist()}.",
        f"- Base `A` (J = A - A') = {A0.tolist()}.",
        f"- Base `L` (R = L L' + eps I) = {L0.tolist()}, eps = {EPS}.",
        f"- Port directions (unit columns of G) = {G_DIRS.T.round(6).tolist()} (one row per driver).",
        f"- Port strengths `||g_k||` = {PORT_NORMS}: driver 1 strong, drivers 2 and 3 moderate, driver 4 exactly irrelevant (`g_4 = 0`).",
        f"- Drivers: centred AR(1), phi = {PHI}, unit stationary variance, independent across drivers and countries.",
        f"- Readout: `y = u0 + {READOUT_AMP} tanh(c'x)`, base `c` = {C0.tolist()}, `u0 ~ U(5, 12)` per country.",
        f"- Per-country perturbation: entries of M, A, L, c multiplied by `1 + {PERTURB} z` (z standard normal); "
        "port strengths multiplied by `1 + 0.10 z` (the zero column stays exactly zero).",
        f"- Ground-truth port ranking by strength: {[1, 2, 3, 4]} (driver 1 top, driver 4 irrelevant).",
        f"- Realized mean absolute port power `|grad H' g_k w_k|` pooled over countries: {[round(float(v), 6) for v in pooled]}; ranking (best first): driver {rank}.",
        "",
        "## Scenario `neg` (negative control, no dissipative energy structure)",
        f"- `x1' = x2 - {NEG['leak']} x1`, `x2' = -omega^2 x1 + mu (1 - c(x1)^2) x2` with `c(x1) = 3 tanh(x1/3)`, `x3' = -{NEG['decay3']} x3 + c tanh(x1 x2)`, plus `G w` with the same G as above; "
        f"omega = {NEG['omega']}, mu = {NEG['mu']}, c = {NEG['couple']}.",
        f"- Regime switch per country at a month drawn in 40-70% of the length: omega multiplied by {NEG['switch_omega']} and c sign flipped. "
        f"Switch months: {sw}.",
        f"- Readout uses the state scaled by {NEG['state_scale']}; same measurement classes as `ph`.",
        "- Negative energy damping near the origin makes the unforced system inject energy (a limit cycle), so no `H` with `dH/dt <= 0` exists; "
        "the port ranking is not defined for this scenario (G is the same, so driver 1 is nominally the strongest actuator).",
        "",
    ]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=20261211)
    ap.add_argument("--output", type=Path, default=Path(__file__).with_name("generated"))
    args = ap.parse_args()
    out, truth = build(args.seed)
    args.output.mkdir(parents=True, exist_ok=True)
    header = ["scenario", "country", "t", "class", "y_obs", "y_true"] + [f"w{k + 1}" for k in range(K)]
    for scen, data in out.items():
        rows, lat = [], []
        for name, L, xs, w, y_true, y_obs, cls in data:
            for t in range(L):
                rows.append([scen, name, t, cls[t], fmt(y_obs[t]), fmt(y_true[t])] + [fmt(v) for v in w[t]])
                lat.append([scen, name, t] + [fmt(v) for v in xs[t]])
        write_csv(args.output / f"{scen}_panel.csv", rows, header)
        write_csv(args.output / f"{scen}_latent.csv", lat, ["scenario", "country", "t", "x1", "x2", "x3"])
    manifest = {"seed": args.seed, "lengths": dict(zip(NAMES, LENGTHS)), "port_norms": PORT_NORMS,
                "true_top_driver": 1, "irrelevant_driver": 4, "first_release_country": FIRST_RELEASE,
                "interpolated_countries": INTERPOLATED, "sigma_native": SIGMA_NATIVE,
                "sigma_first_release": SIGMA_FIRST_RELEASE, "truth": truth}
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    (args.output / "TOY.md").write_text(toy_md(args.seed, truth))
    h = hashlib.sha256()
    for p in sorted(args.output.iterdir()):
        h.update(p.read_bytes())
    print(f"wrote {len(list(args.output.iterdir()))} files to {args.output}; sha256 {h.hexdigest()}")


if __name__ == "__main__":
    main()
