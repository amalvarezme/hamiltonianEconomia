#!/usr/bin/env python3
"""Toy set v3: a regime map around the v2 `strong_on` port-Hamiltonian generator.

`base` is the v2 strong_on family (true strictly dissipative pH system, double-well energy, R(x), G(x),
non-stationary drivers; never the model's softplus-MLP psi form). Every other scenario changes ONE factor:
panel length, observation noise, horizon, driver extrapolation, number of observed channels; plus a
misspecified non-pH generator (`misspec`) and the v2 negative control (`neg`). A fifth, placebo driver
(independent AR(1), never part of the dynamics) is appended to every panel. Everything is a pure function
of (scenario, panel seed): same seed, same bytes. Scenario definitions are frozen in PREREG_v3.md.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

import generate as g
import generate_v2 as g2

D, K, BURN, EPS = g.D, g.K, g.BURN, g.EPS
PLACEBO_PHI = 0.8
N_DRIVERS = K + 1                                       # K generator drivers + 1 placebo
TRAIN_FRAC, TEST_FRAC = 0.50, 0.65
C2_BASE = np.array([-0.3, 1.0, 0.5])                    # second observed channel loading
EXTRAP_START = 0.62
MISSPEC = dict(theta=0.3, flip=0.04, c=(1.0, 0.4), gain=(1.0, 1.6), clip=5.0, gfreq=1.5, gamp=0.6)

BASE = dict(family="ph", lengths=tuple(g.LENGTHS), sigma_native=0.30, fr_mult=4.0, horizon=12,
            extrap_shift=None, obs2=False)
OVERRIDES = {
    "base": {},
    "short": dict(lengths=(60,) * 9),
    "lownoise": dict(sigma_native=0.10),
    "highnoise": dict(sigma_native=0.60),
    "longh": dict(horizon=24, lengths=tuple(L + 12 for L in g.LENGTHS)),
    "extrap": dict(extrap_shift=(2.5, -2.0, 1.5, 2.0)),
    "obs2": dict(obs2=True),
    "misspec": dict(family="misspec"),
    "neg": dict(family="neg"),
}
SCENARIOS = list(OVERRIDES)
FACTOR_KEYS = {s: set(o) for s, o in OVERRIDES.items()}
SID = {"ph": 0, "misspec": 1, "neg": 2}                 # dynamics stream; parameters/noise/placebo are shared (CRN)
TRUE_PH = [s for s in SCENARIOS if OVERRIDES[s].get("family", "ph") == "ph"]


def scenario_params(name):
    d = dict(BASE)
    d.update(OVERRIDES[name])
    d["sigma_first_release"] = d["fr_mult"] * d["sigma_native"]
    d["score_band"] = (6, 12) if d["horizon"] == 12 else (13, 24)
    return d


def _rng(*key):
    return np.random.default_rng(np.random.SeedSequence(list(key)))


# ----------------------------------------------------------------------------- dynamics
def simulate_ph(rng, p, L, extrap=None):
    """v2 `simulate(strong=True, ns=True)` with an optional extra driver shift outside the training range."""
    w, meta = g2.drivers(rng, L, True)
    if extrap is not None:
        w[BURN + int(EXTRAP_START * L):] += np.array(extrap)
        meta["extrap_start_month"] = int(EXTRAP_START * L)
    tr = g2.Truth(p, True, True, L)
    n = L + BURN
    x = np.zeros(D)
    xs = np.zeros((n, D))
    closure, slack = 0.0, np.inf
    hdt = 1.0 / g2.SUBSTEPS
    for t in range(n):
        xs[t] = x
        tt = t - BURN
        pred, h0 = 0.0, tr.H(x)
        for _ in range(g2.SUBSTEPS):
            gr, dis, port = tr.energy_terms(x, w[t], tt)
            r0 = -dis + port.sum()
            slack = min(slack, dis - EPS * float(gr @ gr))
            x = g.rk4(lambda xx, ww: tr.f(xx, ww, tt), x, w[t], hdt)
            gr, dis, port = tr.energy_terms(x, w[t], tt)
            pred += 0.5 * hdt * (r0 + (-dis + port.sum()))
        if t >= BURN:
            closure = max(closure, abs(tr.H(x) - h0 - pred))
    xs, w = xs[BURN:], w[BURN:]
    power = np.zeros((L, K))
    for t in range(L):
        _, _, port = tr.energy_terms(xs[t], w[t], t)
        power[t] = np.abs(port)
    meta.update(energy_closure_max=float(closure), min_dissipation_slack=float(slack))
    return xs, w, power, meta


def _taylor_exp(A, order=4):
    out, term = np.eye(len(A)), np.eye(len(A))
    for k in range(1, order + 1):
        term = term @ A / k
        out = out + term
    return out


def simulate_misspec(rng, p, L):
    """Stable non-pH generator: threshold / Markov-switching nonlinear VAR with the same drivers, ports and drift.
    x_{t+1} = c [ Phi_s x_t + gain_s G(x_t, t) w_t ], c = soft clip, regime s = 1 when x1 > theta (flipped with
    probability `flip` each month); Phi_s = exp(c_s (J - R) M) has spectral radius < 1 in both regimes."""
    cfg = MISSPEC
    w, meta = g2.drivers(rng, L, True)
    n = L + BURN
    flips = rng.random(n)
    A = (p["J"] - p["R"]) @ p["M"]
    Phi = [_taylor_exp(c * A) for c in cfg["c"]]
    meta["spectral_radius"] = [float(np.abs(np.linalg.eigvals(P)).max()) for P in Phi]
    x = np.zeros(D)
    xs = np.zeros((n, D))
    regimes = np.zeros(n, int)
    for t in range(n):
        xs[t] = x
        s = int(x[0] > cfg["theta"])
        if flips[t] < cfg["flip"]:
            s = 1 - s
        regimes[t] = s
        tau = min(max((t - BURN) / L, 0.0), 1.0)
        G = p["G"] * (1.0 + cfg["gamp"] * np.tanh(cfg["gfreq"] * x[1]))
        G = G.copy()
        G[:, g2.NS["drift_port"] - 1] *= 1.0 + g2.NS["drift_amp"] * tau
        z = Phi[s] @ x + cfg["gain"][s] * (G @ w[t])
        x = cfg["clip"] * np.tanh(z / cfg["clip"])
    meta["frac_time_regime2"] = float(regimes[BURN:].mean())
    meta["max_abs_state"] = float(np.abs(xs[BURN:]).max())
    return xs[BURN:], w[BURN:], meta


def observe(rng, name, y_true, L, sn, sfr):
    """Measurement pipeline of g.observe with explicit noise levels (same random-call order)."""
    cls = np.array(["native"] * L, dtype=object)
    y_obs = y_true + sn * rng.standard_normal(L)
    if name == g.FIRST_RELEASE:
        idx = np.arange(L - g.FR_MONTHS, L)
        y_obs[idx] = y_true[idx] + sfr * rng.standard_normal(g.FR_MONTHS)
        cls[idx] = "first_release"
    if name in g.INTERPOLATED:
        obs_idx = np.array([t for t in range(L) if (L - 1 - t) % 3 == 0])
        q = y_true[obs_idx] + sn * rng.standard_normal(len(obs_idx))
        y_obs = np.interp(np.arange(L), obs_idx, q)
        cls[:] = "interpolated"
        cls[obs_idx] = "native"
    return y_obs, cls


def placebo(rng, L):
    """Stationary centred AR(1) (unit variance), independent of the generator (own RNG stream)."""
    n = L + BURN
    w = np.zeros(n)
    w[0] = rng.standard_normal()
    for t in range(1, n):
        w[t] = PLACEBO_PHI * w[t - 1] + np.sqrt(1 - PLACEBO_PHI ** 2) * rng.standard_normal()
    return w[BURN:]


# ----------------------------------------------------------------------------- unit
def build_unit(scenario, seed, countries=None):
    """One (scenario, panel seed) unit. Returns (list of per-country dicts, truth manifest, params).
    `countries`: optional subset of country names (tests)."""
    prm = scenario_params(scenario)
    fam = prm["family"]
    out, truth = [], {}
    for ci, (cn, L) in enumerate(zip(g.NAMES, prm["lengths"])):
        if countries is not None and cn not in countries:
            continue
        r_par, r_dyn = _rng(seed, 0, ci, 0), _rng(seed, SID[fam], ci, 1)
        r_obs, r_aux, r_plc = _rng(seed, 0, ci, 2), _rng(seed, 0, ci, 3), _rng(seed, 0, ci, 4)
        p = g2.country_p(r_par, True)
        if fam == "ph":
            xs, w, power, meta = simulate_ph(r_dyn, p, L, prm["extrap_shift"])
            meta["mean_abs_port_power"] = power.mean(0).tolist()
            meta["mean_abs_port_power_test"] = power[int(TEST_FRAC * L):].mean(0).tolist()
            y_true = g2.readout(p, xs, True, "ph")
        elif fam == "misspec":
            xs, w, meta = simulate_misspec(r_dyn, p, L)
            y_true = g2.readout(p, xs, True, "ph")
        else:
            xs, w, meta = g2.simulate_neg(r_dyn, p, L)
            y_true = g2.readout(p, xs, True, "neg")
        y_obs, cls = observe(r_obs, cn, y_true, L, prm["sigma_native"], prm["sigma_first_release"])
        ltr = int(TRAIN_FRAC * L)
        lo, hi = w[:ltr].min(0), w[:ltr].max(0)
        meta["frac_test_drivers_outside_train_range"] = ((w[int(TEST_FRAC * L):] < lo) | (w[int(TEST_FRAC * L):] > hi)).mean(0).tolist()
        z2 = None
        if prm["obs2"]:
            c2 = C2_BASE * (1.0 + 0.05 * r_aux.standard_normal(D))
            z2 = xs @ c2 + prm["sigma_native"] * r_aux.standard_normal(L)
        w_full = np.column_stack([w, placebo(r_plc, L)])
        out.append(dict(name=cn, L=L, xs=xs, w=w_full, y_true=y_true, y_obs=y_obs, cls=cls, z2=z2))
        truth[cn] = dict(length=L, u0=p["u0"], y_true_sd=float(y_true.std()), **meta)
    return out, truth, prm


def realized_ranking(truth, key="mean_abs_port_power_test"):
    pp = np.array([t[key] for t in truth.values()]).mean(0)
    return pp, (np.argsort(-pp) + 1).tolist()


# ----------------------------------------------------------------------------- docs and CSV
def toy_md(seed, units):
    L = ["# Port-Hamiltonian toy set v3 (generated; do not edit)", "",
         f"Panel seed `{seed}`; same seed, same bytes. Written by `generate_v3.py`; scenario definitions are frozen in `PREREG_v3.md`. "
         "Debugging set with known ground truth; not evidence for H1-H3.", "",
         "## Base generator (v2 `strong_on` family, true pH, never the model's own psi form)",
         f"- d = {D}, K = {K} non-stationary centred AR(1) drivers (phi {g.PHI}, mean break at {round(100 * g2.NS['mean_break'])}%, "
         f"GARCH volatility with a x{g2.NS['vol_mult']} break at {round(100 * g2.NS['vol_break'])}%, recession shocks, driver-{g2.NS['drift_port']} port drift), "
         f"plus one PLACEBO driver w{N_DRIVERS}: stationary AR(1) phi {PLACEBO_PHI}, own RNG stream, not in the dynamics.",
         f"- Energy H = 1/2 x'Mx + {g.PSI_COEF} sum(sqrt(1+x_i^2)-1) + B2 (x1^2 - C2^2)^2 (double well, B2 {g2.STRONG['B2']}, C2 {g2.STRONG['C2']}); "
         f"state-dependent R(x) = L(x)L(x)' + {EPS} I and G(x); port strengths ||g_k|| = {g.PORT_NORMS} (driver 4 exactly zero); strong asymmetric readout (as v2).",
         f"- Panel: countries {g.NAMES}, base lengths {g.LENGTHS}, first release {g.FIRST_RELEASE}, interpolated {g.INTERPOLATED}; "
         f"base native noise {BASE['sigma_native']} pp, first release {BASE['fr_mult']}x. Train {int(100 * TRAIN_FRAC)}%, test from {int(100 * TEST_FRAC)}%.", "",
         "## Scenarios (one factor from base)", "",
         "| scenario | deviation | lengths | native sd | horizon / scored band | mean y_true sd / native sd |", "|---|---|---|---|---|---|"]
    desc = {"base": "-", "short": "all countries 60 months", "lownoise": "native sd 0.10", "highnoise": "native sd 0.60",
            "longh": "horizon 24, lengths +12", "extrap": f"drivers 1-4 shifted by {OVERRIDES['extrap']['extrap_shift']} from {int(100 * EXTRAP_START)}% of each series",
            "obs2": "second observed channel c2'x (extra input to every model)",
            "misspec": f"threshold / Markov-switching VAR: regime x1 > {MISSPEC['theta']}, flip prob {MISSPEC['flip']}, Phi_s = exp(c_s (J-R)M), c = {MISSPEC['c']}, gain {MISSPEC['gain']}, soft clip {MISSPEC['clip']}",
            "neg": "v2 non-Hamiltonian negative control"}
    for s in SCENARIOS:
        prm = scenario_params(s)
        sd = np.mean([t["y_true_sd"] for t in units[s][1].values()])
        L.append(f"| `{s}` | {desc[s]} | {list(prm['lengths'])} | {prm['sigma_native']} | {prm['horizon']} / h {prm['score_band'][0]}-{prm['score_band'][1]} | {sd / prm['sigma_native']:.2f} |")
    L += ["", f"## Realized ground-truth port ranking, seed {seed} (mean |grad H' g_k w_k|, pooled over countries; test = last 35%)"]
    for s in TRUE_PH:
        pp, rk = realized_ranking(units[s][1], "mean_abs_port_power")
        pt, rt = realized_ranking(units[s][1])
        L.append(f"- `{s}`: all months {[round(float(v), 4) for v in pp]} ranking {rk}; test months {[round(float(v), 4) for v in pt]} ranking {rt}; driver {N_DRIVERS} (placebo) has no port.")
    L.append("- `misspec`, `neg`: no port-Hamiltonian structure, ranking undefined.")
    L += ["", "## Diagnostics"]
    for s in SCENARIOS:
        T = units[s][1]
        ex = np.array([t["frac_test_drivers_outside_train_range"] for t in T.values()]).mean(0)
        line = f"- `{s}`: share of test-period driver values outside the training range, drivers 1-{K}: {[round(float(v), 3) for v in ex]}"
        first = next(iter(T.values()))
        if "energy_closure_max" in first:
            line += f"; max energy-balance closure error {max(t['energy_closure_max'] for t in T.values()):.2e}; min(D - eps|gradH|^2) {min(t['min_dissipation_slack'] for t in T.values()):.2e}"
        if "spectral_radius" in first:
            line += f"; regime spectral radii {[round(max(t['spectral_radius'][i] for t in T.values()), 3) for i in (0, 1)]}; share of time in regime 2 {[round(t['frac_time_regime2'], 2) for t in T.values()]}"
        L.append(line)
    return "\n".join(L) + "\n"


def write_unit_csv(out_dir, scenario, data):
    header = ["scenario", "country", "t", "class", "y_obs", "y_true"] + [f"w{k + 1}" for k in range(N_DRIVERS)]
    has_z = data[0]["z2"] is not None
    if has_z:
        header.append("z2")
    rows, lat = [], []
    for c in data:
        for t in range(c["L"]):
            row = [scenario, c["name"], t, c["cls"][t], g.fmt(c["y_obs"][t]), g.fmt(c["y_true"][t])] + [g.fmt(v) for v in c["w"][t]]
            if has_z:
                row.append(g.fmt(c["z2"][t]))
            rows.append(row)
            lat.append([scenario, c["name"], t] + [g.fmt(v) for v in c["xs"][t]])
    g.write_csv(out_dir / f"{scenario}_panel.csv", rows, header)
    g.write_csv(out_dir / f"{scenario}_latent.csv", lat, ["scenario", "country", "t", "x1", "x2", "x3"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--scenarios", nargs="*", default=SCENARIOS)
    ap.add_argument("--output", type=Path, default=Path(__file__).with_name("generated_v3"))
    args = ap.parse_args()
    units = {s: build_unit(s, args.seed) for s in args.scenarios}
    args.output.mkdir(parents=True, exist_ok=True)
    for s, (data, _, _) in units.items():
        write_unit_csv(args.output, s, data)
    (args.output / "manifest.json").write_text(json.dumps(dict(
        seed=args.seed, scenarios={s: {k: (list(v) if isinstance(v, tuple) else v) for k, v in u[2].items()} for s, u in units.items()},
        truth={s: u[1] for s, u in units.items()}), indent=1, sort_keys=True) + "\n")
    if set(units) == set(SCENARIOS):
        (args.output / "TOY_v3.md").write_text(toy_md(args.seed, units))
    h = hashlib.sha256()
    for q in sorted(args.output.iterdir()):
        h.update(q.read_bytes())
    print(f"wrote {len(list(args.output.iterdir()))} files to {args.output}; sha256 {h.hexdigest()}")


if __name__ == "__main__":
    main()
