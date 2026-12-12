#!/usr/bin/env python3
"""Toy set v2: nonlinear and non-stationary ground truth, still strictly dissipative port-Hamiltonian.

Grid: nonlinearity {mild (= v1), strong} x non-stationarity {off, on} gives four port-Hamiltonian
scenarios (`mild_off` reproduces v1 `ph` exactly), plus `neg_on`, the v1 negative control driven by
the non-stationary drivers. Same seed, same bytes. Reuses the v1 helpers in generate.py.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

import generate as g

D, K, BURN, SUBSTEPS, EPS = g.D, g.K, g.BURN, g.SUBSTEPS, g.EPS
SCENARIOS = {  # name -> (family, strong, nonstationary)
    "mild_off": ("ph", False, False), "mild_on": ("ph", False, True),
    "strong_off": ("ph", True, False), "strong_on": ("ph", True, True),
    "neg_on": ("neg", False, True)}
STRONG = dict(B2=0.5, C2=1.2, Lscale=1.6, Rdrop=0.55, Rslope=3.0, Gamp=0.6, Gfreq=1.5, Aro=2.2, Kro=1.5)
NS = dict(mean_break=0.58, vol_break=0.72, mean_shift=[1.2, -0.8, 0.6, 0.8], garch_alpha=0.12,
          garch_beta=0.80, vol_mult=1.8, rec_prob=0.012, rec_shock=[3.0, 2.0, -1.5, 1.0],
          drift_port=2, drift_amp=0.8)


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def drivers(rng, L, ns):
    """Centred AR(1) drivers. Off: identical draw order to v1. On: mean break, GARCH volatility with a
    volatility break, and recession-type shocks (all after/around the 50% training cut)."""
    n = L + BURN
    phi = np.array(g.PHI)
    w = np.zeros((n, K))
    w[0] = rng.standard_normal(K)
    meta = {}
    if not ns:
        for t in range(1, n):
            w[t] = phi * w[t - 1] + np.sqrt(1 - phi ** 2) * rng.standard_normal(K)
        return w, meta
    a, b = NS["garch_alpha"], NS["garch_beta"]
    om = 1.0 - a - b
    h = np.ones(K)
    t_mean = BURN + int(NS["mean_break"] * L)
    t_vol = BURN + int(NS["vol_break"] * L)
    t_rec = BURN + int(rng.uniform(0.68, 0.90) * L)
    shock = np.array(NS["rec_shock"])
    ar = np.zeros((n, K))
    ar[0] = w[0]
    recs = []
    for t in range(1, n):
        z = rng.standard_normal(K)
        e = np.sqrt(h) * z
        h = om + a * e ** 2 + b * h
        scale = NS["vol_mult"] if t >= t_vol else 1.0
        inn = scale * e
        if rng.random() < NS["rec_prob"] or t == t_rec:
            inn = inn + rng.uniform(1.0, 1.6) * shock
            recs.append(t - BURN)
        ar[t] = phi * ar[t - 1] + np.sqrt(1 - phi ** 2) * inn
    w = ar.copy()
    w[t_mean:] += np.array(NS["mean_shift"])
    meta = dict(mean_break_month=t_mean - BURN, vol_break_month=t_vol - BURN, recession_months=recs)
    return w, meta


class Truth:
    """Ground-truth port-Hamiltonian vector field for one country (strong or mild)."""

    def __init__(self, p, strong, drift, L):
        self.p, self.strong, self.drift, self.L = p, strong, drift, L

    def gradH(self, x):
        p = self.p
        gr = p["M"] @ x + g.PSI_COEF * x / np.sqrt(1.0 + x * x)
        if self.strong:
            gr = gr.copy()
            gr[0] += 4.0 * p["B2"] * x[0] * (x[0] ** 2 - p["C2"] ** 2)
        return gr

    def H(self, x):
        p = self.p
        h = 0.5 * x @ p["M"] @ x + g.PSI_COEF * float(np.sum(np.sqrt(1.0 + x * x) - 1.0))
        if self.strong:
            h += p["B2"] * (x[0] ** 2 - p["C2"] ** 2) ** 2 - p["B2"] * p["C2"] ** 4 * 0.0
        return h

    def RG(self, x, t):
        p = self.p
        if self.strong:
            s = 1.0 - STRONG["Rdrop"] * sigmoid(STRONG["Rslope"] * x[0])
            Lx = p["L"] * STRONG["Lscale"] * s
            R = Lx @ Lx.T + EPS * np.eye(D)
            G = p["G"] * (1.0 + STRONG["Gamp"] * np.tanh(STRONG["Gfreq"] * x[1]))
        else:
            R, G = p["R"], p["G"]
        if self.drift:
            tau = min(max(t / self.L, 0.0), 1.0)
            G = G.copy()
            G[:, NS["drift_port"] - 1] *= 1.0 + NS["drift_amp"] * tau
        return R, G

    def f(self, x, w, t):
        R, G = self.RG(x, t)
        return (self.p["J"] - R) @ self.gradH(x) + G @ w

    def energy_terms(self, x, w, t):
        gr = self.gradH(x)
        R, G = self.RG(x, t)
        diss = gr @ R @ gr
        port = (gr @ G) * w
        return gr, diss, port


def simulate(rng, p, L, strong, ns):
    w, meta = drivers(rng, L, ns)
    tr = Truth(p, strong, ns, L)
    n = L + BURN
    x = np.zeros(D)
    xs = np.zeros((n, D))
    closure, slack = 0.0, np.inf
    hdt = 1.0 / SUBSTEPS
    for t in range(n):
        xs[t] = x
        tt = t - BURN
        pred, h0 = 0.0, tr.H(x)
        for _ in range(SUBSTEPS):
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
        gr, _, port = tr.energy_terms(xs[t], w[t], t)
        power[t] = np.abs(port)
    meta.update(energy_closure_max=float(closure), min_dissipation_slack=float(slack))
    return xs, w, power, meta


def simulate_neg(rng, p, L):
    """v1 negative control (non-Hamiltonian) with non-stationary drivers."""
    w, meta = drivers(rng, L, True)
    n = L + BURN
    t_switch = BURN + int(rng.uniform(0.4, 0.7) * L)
    G = p["G"]
    st = {"om": g.NEG["omega"], "cp": g.NEG["couple"]}

    def f(x, wt):
        x1c = 3.0 * np.tanh(x[0] / 3.0)
        dx1 = x[1] - g.NEG["leak"] * x[0]
        dx2 = -st["om"] ** 2 * x[0] + g.NEG["mu"] * (1.0 - x1c ** 2) * x[1]
        dx3 = -g.NEG["decay3"] * x[2] + st["cp"] * np.tanh(x[0] * x[1])
        return np.array([dx1, dx2, dx3]) + G @ wt

    x = np.array([0.5, 0.0, 0.0])
    xs = np.zeros((n, D))
    for t in range(n):
        if t == t_switch:
            st["om"] = g.NEG["omega"] * g.NEG["switch_omega"]
            st["cp"] = -g.NEG["couple"]
        xs[t] = x
        for _ in range(SUBSTEPS):
            x = g.rk4(f, x, w[t], 1.0 / SUBSTEPS)
    meta["regime_switch_month"] = int(t_switch - BURN)
    return xs[BURN:], w[BURN:], meta


def country_p(rng, strong):
    p = g.country_params(rng)
    p["B2"] = STRONG["B2"] * (1 + g.PERTURB * rng.standard_normal())
    p["C2"] = STRONG["C2"] * (1 + g.PERTURB * rng.standard_normal())
    return p


def readout(p, xs, strong, family):
    if family == "neg":
        return g.readout(p, xs, g.NEG["state_scale"])
    if not strong:
        return g.readout(p, xs)
    z = xs @ p["c"]
    k = STRONG["Kro"]
    return p["u0"] + STRONG["Aro"] * (np.log1p(np.exp(k * z)) / k - 1.0)


def build(seed):
    out, truth = {}, {}
    for si, (name, (family, strong, ns)) in enumerate(SCENARIOS.items()):
        out[name], truth[name] = [], {}
        for ci, (cn, L) in enumerate(zip(g.NAMES, g.LENGTHS)):
            sid = 0 if name == "mild_off" else 100 + si
            r_par = np.random.default_rng(np.random.SeedSequence([seed, 0, ci]).spawn(3)[0])
            r_dyn = np.random.default_rng(np.random.SeedSequence([seed, sid, ci]).spawn(3)[1])
            r_obs = np.random.default_rng(np.random.SeedSequence([seed, sid, ci]).spawn(3)[2])
            p = country_p(r_par, strong)
            if family == "ph":
                xs, w, power, meta = simulate(r_dyn, p, L, strong, ns)
                meta["mean_abs_port_power"] = power.mean(0).tolist()
                meta["mean_abs_port_power_test"] = power[int(0.65 * L):].mean(0).tolist()
                if strong:
                    meta["frac_time_x1_positive"] = float((xs[:, 0] > 0).mean())
                    meta["x1_sign_changes"] = int((np.diff(np.sign(xs[:, 0])) != 0).sum())
            else:
                xs, w, meta = simulate_neg(r_dyn, p, L)
            tr_end = int(g.TRAIN_FRAC * L) if hasattr(g, "TRAIN_FRAC") else int(0.5 * L)
            meta["driver_mean_train"] = w[:tr_end].mean(0).tolist()
            meta["driver_mean_last35"] = w[int(0.65 * L):].mean(0).tolist()
            meta["driver_sd_train"] = w[:tr_end].std(0).tolist()
            meta["driver_sd_last35"] = w[int(0.65 * L):].std(0).tolist()
            y_true = readout(p, xs, strong, family)
            y_obs, cls = g.observe(r_obs, cn, y_true, L)
            out[name].append((cn, L, xs, w, y_true, y_obs, cls))
            truth[name][cn] = dict(length=L, u0=p["u0"], **meta)
    return out, truth


def toy_md(seed, truth):
    lines = [
        "# Port-Hamiltonian toy set v2 (generated; do not edit)", "",
        f"Seed `{seed}`. Same seed, same bytes. v1 (`TOY.md`) is unchanged; `mild_off` reproduces v1 scenario `ph`.",
        "Debugging set with known ground truth; not evidence for H1-H3.", "",
        "## Grid",
        "- `mild_off`: v1 `ph`. `mild_on`: v1 dynamics with non-stationary drivers and port drift.",
        "- `strong_off`: strong nonlinearity, stationary drivers. `strong_on`: strong nonlinearity and non-stationarity.",
        "- `neg_on`: v1 non-Hamiltonian negative control driven by the non-stationary drivers (no port drift).", "",
        "## Common structure (as v1, see TOY.md)",
        f"- Panel: countries {g.NAMES}, lengths {g.LENGTHS}; first-release country {g.FIRST_RELEASE}; interpolated {g.INTERPOLATED}; "
        f"noise sd native {g.SIGMA_NATIVE}, first release {g.SIGMA_FIRST_RELEASE} pp. d = {D}, K = {K}, dt = 1, RK4 with {SUBSTEPS} substeps/month.",
        f"- Port strengths ||g_k|| = {g.PORT_NORMS} (driver 4 exactly irrelevant, g_4 = 0 in every state and at every time).",
        f"- Base M = {g.M0.tolist()}, A = {g.A0.tolist()}, L = {g.L0.tolist()}, eps = {EPS}; per-country perturbation sd {g.PERTURB}.", "",
        "## Strong nonlinearity (`strong_*`)",
        f"- Energy H(x) = 1/2 x'Mx + {g.PSI_COEF} sum(sqrt(1+x_i^2)-1) + B2 (x1^2 - C2^2)^2 >= 0 (double well along x1; B2 = {STRONG['B2']}, C2 = {STRONG['C2']}, each perturbed per country; wells near x1 = +-1 and a barrier at x1 = 0).",
        f"- State-dependent dissipation R(x) = L(x)L(x)' + eps I with L(x) = {STRONG['Lscale']} L (1 - {STRONG['Rdrop']} sigmoid({STRONG['Rslope']} x1)): dissipation falls by up to {int(100 * STRONG['Rdrop'])}% at high unemployment (slow recovery); eps > 0 is kept, so dH/dt <= -eps ||grad H||^2 + port power.",
        f"- State-dependent ports G(x) = G (1 + {STRONG['Gamp']} tanh({STRONG['Gfreq']} x2)) (saturating); the zero column stays zero.",
        f"- Asymmetric readout y = u0 + {STRONG['Aro']} (softplus({STRONG['Kro']} c'x)/{STRONG['Kro']} - 1): convex, so excursions up are larger and faster than declines.", "",
        "## Non-stationarity (`*_on`)",
        f"- Driver mean break at {int(100 * NS['mean_break'])}% of each series by {NS['mean_shift']} (sd units) after the 50% training cut, so the training mean used for centring no longer holds.",
        f"- GARCH(1,1) innovation volatility (alpha {NS['garch_alpha']}, beta {NS['garch_beta']}) with a volatility break (x{NS['vol_mult']}) at {int(100 * NS['vol_break'])}%.",
        f"- Recession shocks: probability {NS['rec_prob']} per month plus one guaranteed shock in 68-90% of each series, innovation add-on {NS['rec_shock']} times U(1, 1.6).",
        f"- Port drift: ||g_{NS['drift_port']}|| multiplied by 1 + {NS['drift_amp']} t/L (ph scenarios only).", "",
        "## Realized ground-truth port ranking (mean |grad H' g_k w_k|, pooled over countries; test = last 35%)"]
    for name, (fam, _, _) in SCENARIOS.items():
        if fam != "ph":
            lines.append(f"- `{name}`: not defined (non-Hamiltonian).")
            continue
        pp = np.array([truth[name][n]["mean_abs_port_power"] for n in g.NAMES]).mean(0)
        pt = np.array([truth[name][n]["mean_abs_port_power_test"] for n in g.NAMES]).mean(0)
        lines.append(f"- `{name}`: all months {[round(float(v), 4) for v in pp]} ranking {(np.argsort(-pp) + 1).tolist()}; "
                     f"test months {[round(float(v), 4) for v in pt]} ranking {(np.argsort(-pt) + 1).tolist()}.")
    lines += ["", "## Realized diagnostics"]
    for name in SCENARIOS:
        T = truth[name]
        sh = np.array([np.array(T[n]["driver_mean_last35"]) - np.array(T[n]["driver_mean_train"]) for n in g.NAMES]).mean(0)
        sd = np.array([np.array(T[n]["driver_sd_last35"]) / np.array(T[n]["driver_sd_train"]) for n in g.NAMES]).mean(0)
        s = f"- `{name}`: mean driver shift (last 35% minus train) {[round(float(v), 3) for v in sh]}; sd ratio {[round(float(v), 3) for v in sd]}"
        if "energy_closure_max" in T[g.NAMES[0]]:
            s += f"; max energy-balance closure error {max(T[n]['energy_closure_max'] for n in g.NAMES):.2e}; min (D - eps|gradH|^2) {min(T[n]['min_dissipation_slack'] for n in g.NAMES):.2e}"
        if "x1_sign_changes" in T[g.NAMES[0]]:
            s += f"; x1 sign changes per country {[T[n]['x1_sign_changes'] for n in g.NAMES]}; share of time x1>0 {[round(T[n]['frac_time_x1_positive'], 2) for n in g.NAMES]}"
        if "recession_months" in T[g.NAMES[0]]:
            s += f"; recession months {[T[n]['recession_months'] for n in g.NAMES]}"
        lines.append(s)
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=20261211)
    ap.add_argument("--output", type=Path, default=Path(__file__).with_name("generated_v2"))
    args = ap.parse_args()
    out, truth = build(args.seed)
    args.output.mkdir(parents=True, exist_ok=True)
    header = ["scenario", "country", "t", "class", "y_obs", "y_true"] + [f"w{k + 1}" for k in range(K)]
    for scen, data in out.items():
        rows, lat = [], []
        for name, L, xs, w, y_true, y_obs, cls in data:
            for t in range(L):
                rows.append([scen, name, t, cls[t], g.fmt(y_obs[t]), g.fmt(y_true[t])] + [g.fmt(v) for v in w[t]])
                lat.append([scen, name, t] + [g.fmt(v) for v in xs[t]])
        g.write_csv(args.output / f"{scen}_panel.csv", rows, header)
        g.write_csv(args.output / f"{scen}_latent.csv", lat, ["scenario", "country", "t", "x1", "x2", "x3"])
    (args.output / "manifest.json").write_text(json.dumps(dict(seed=args.seed, truth=truth), indent=1, sort_keys=True) + "\n")
    (args.output / "TOY_v2.md").write_text(toy_md(args.seed, truth))
    h = hashlib.sha256()
    for q in sorted(args.output.iterdir()):
        h.update(q.read_bytes())
    print(f"wrote {len(list(args.output.iterdir()))} files to {args.output}; sha256 {h.hexdigest()}")


if __name__ == "__main__":
    main()
