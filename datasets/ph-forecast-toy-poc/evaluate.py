#!/usr/bin/env python3
"""Train, forecast and evaluate every arm on both toy scenarios (S3).

Usage: .venv/bin/python evaluate.py --seed 20261211 [--epochs N] [--members E] [--output results]
"""
import argparse
import concurrent.futures as cf
import copy
import csv
import json
import math
import multiprocessing as mp
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch

import models as mo

HERE = Path(__file__).resolve().parent
CLS = {"native": 0, "first_release": 1, "interpolated": 2}
T = 12                      # forecast horizon
ORIGIN_STEP = 2
TRAIN_FRAC, TEST_FRAC = 0.50, 0.65
ARMS = {  # name -> (kind, single_var)
    "ph_class": ("ph", False), "ph_single": ("ph", True),
    "a_class": ("a", False), "b_class": ("b", False)}
GAMMA, WINDOW = 0.05, 60
ALPHAS = (0.2, 0.05)
TRUE_STRENGTH = np.array([0.30, 0.16, 0.06, 0.0])


# =============================================================== generic utilities
def exact_shapley(v, n):
    """Exact Shapley values for an n-player game. v(mask) -> array; returns n x len(v) array."""
    f = math.factorial
    first = np.asarray(v(0), dtype=float)
    phi = np.zeros((n,) + first.shape)
    for k in range(n):
        for m in range(1 << n):
            if m & (1 << k):
                continue
            s = bin(m).count("1")
            wgt = f(s) * f(n - s - 1) / f(n)
            phi[k] += wgt * (np.asarray(v(m | (1 << k)), dtype=float) - np.asarray(v(m), dtype=float))
    return phi


def aci_run(items, alpha_star, gamma=GAMMA, window=WINDOW):
    """Unclipped adaptive conformal inference (Ec. 5) on normalized scores for ONE horizon stream.

    items: issue (key at which the interval is issued), resolve (key at which the outcome is known,
    resolution precedes issuance at equal keys), y, mu, sig. Returns arrays q (half-width in sigma
    units), kind in {finite, inf_alpha, inf_memory, empty}, miss, score."""
    issue, resolve = np.asarray(items["issue"], float), np.asarray(items["resolve"], float)
    y, mu, sig = (np.asarray(items[k], float) for k in ("y", "mu", "sig"))
    n = len(y)
    ev = [(resolve[i], 0, i) for i in range(n)] + [(issue[i], 1, i) for i in range(n)]
    ev.sort(key=lambda e: (e[0], e[1], e[2]))
    alpha, mem = alpha_star, []
    q = np.full(n, np.nan)
    kind = np.full(n, "", dtype=object)
    miss = np.zeros(n)
    score = np.abs(y - mu) / sig
    alpha_at = np.zeros(n)
    for _, typ, i in ev:
        if typ == 1:
            alpha_at[i] = alpha
            m = len(mem)
            if alpha <= 0:
                kind[i], q[i] = "inf_alpha", np.inf
            elif alpha >= 1:
                kind[i], q[i] = "empty", np.nan
            else:
                k = math.ceil((m + 1) * (1.0 - alpha))
                if m == 0 or k > m:
                    kind[i], q[i] = "inf_memory", np.inf
                else:
                    kind[i], q[i] = "finite", sorted(mem)[k - 1]
        else:
            k_ = kind[i]
            miss[i] = 1.0 if (k_ == "empty" or (k_ == "finite" and score[i] > q[i])) else 0.0
            alpha += gamma * (alpha_star - miss[i])
            mem.append(score[i])
            mem = mem[-window:]
    return dict(q=q, kind=kind, miss=miss, score=score, alpha=alpha_at)


def gaussian_crps(y, mu, sig):
    z = (torch.as_tensor(y) - torch.as_tensor(mu)) / torch.as_tensor(sig)
    pdf = torch.exp(-0.5 * z * z) / math.sqrt(2 * math.pi)
    cdf = 0.5 * (1 + torch.erf(z / math.sqrt(2)))
    return (torch.as_tensor(sig) * (z * (2 * cdf - 1) + 2 * pdf - 1 / math.sqrt(math.pi))).numpy()


def kendall_w(rows):
    """rows: m raters x n items of scores (higher = more important). Kendall's W without tie correction."""
    rows = np.asarray(rows)
    m, n = rows.shape
    ranks = np.argsort(np.argsort(-rows, axis=1), axis=1) + 1.0
    s = ((ranks.sum(0) - ranks.sum(0).mean()) ** 2).sum()
    return float(12 * s / (m ** 2 * (n ** 3 - n)))


def spearman(a, b):
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])


# ===================================================================== data prep
def load_panel(path):
    data = {}
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            d = data.setdefault(r["country"], dict(y_obs=[], y_true=[], cls=[], w=[]))
            d["y_obs"].append(float(r["y_obs"]))
            d["y_true"].append(float(r["y_true"]))
            d["cls"].append(CLS[r["class"]])
            d["w"].append([float(r[f"w{k + 1}"]) for k in range(mo.K)])
    return {c: {k: np.array(v) for k, v in d.items()} for c, d in data.items()}


class Prep:
    def __init__(self, panel):
        self.names = list(panel)
        self.C = {}
        diffs = []
        for n in self.names:
            d = panel[n]
            L = len(d["y_obs"])
            ltr, lte = int(TRAIN_FRAC * L), int(TEST_FRAC * L)
            ymu = d["y_obs"][:ltr].mean()
            wmu = d["w"][:ltr].mean(0)
            diffs.append(d["y_obs"][:ltr] - ymu)
            nat = d["cls"][:ltr] == 0
            both = nat[1:] & nat[:-1]
            if both.any():
                scale = np.abs(np.diff(d["y_obs"][:ltr]))[both].mean()
            else:  # quarterly-observed country: native pairs are 3 months apart, random-walk scaling by sqrt(3)
                yn = d["y_obs"][:ltr][nat]
                scale = np.abs(np.diff(yn)).mean() / math.sqrt(3.0)
            self.C[n] = dict(L=L, ltr=ltr, lte=lte, ymu=ymu, wmu=wmu, scale=scale, **d)
        self.ysd = float(np.concatenate(diffs).std())
        # sigma_fr: revision spread known only for the first half of the first-release span
        # (the final value of the latest months is not yet known at the origin).
        sf = []
        for n in self.names:
            c = self.C[n]
            idx = np.where(c["cls"] == 1)[0]
            if len(idx):
                sf.append(c["y_obs"][idx[: len(idx) // 2]] - c["y_true"][idx[: len(idx) // 2]])
        self.sigma_fr_pct = float(np.concatenate(sf).std()) if sf else 0.5 * self.ysd
        for n in self.names:
            c = self.C[n]
            c["ys"] = (c["y_obs"] - c["ymu"]) / self.ysd
            c["wt"] = c["w"] - c["wmu"]

    def train_windows(self):
        hy, hw, ws, ys, cl = [], [], [], [], []
        for n in self.names:
            c = self.C[n]
            for o in range(mo.HIST, c["ltr"] - T + 1):
                hy.append(c["ys"][o - mo.HIST:o])
                hw.append(c["wt"][o - mo.HIST:o])
                ws.append(c["wt"][o - 1:o - 1 + T])
                ys.append(c["ys"][o - 1:o + T])
                cl.append(c["cls"][o - 1:o + T])
        return dict(hy=np.array(hy), hw=np.array(hw), ws=np.array(ws), ys=np.array(ys), cl=np.array(cl))

    def origins(self):
        rows = dict(ci=[], o=[], test=[], hy=[], hw=[], wl=[], y=[], yt=[], cl=[], ymu=[], last=[], hist=[])
        for ci, n in enumerate(self.names):
            c = self.C[n]
            for o in range(c["ltr"], c["L"] - T + 1, ORIGIN_STEP):
                rows["ci"].append(ci)
                rows["o"].append(o)
                rows["test"].append(o >= c["lte"])
                rows["hy"].append(c["ys"][o - mo.HIST:o])
                rows["hw"].append(c["wt"][o - mo.HIST:o])
                rows["wl"].append(c["wt"][o - 1])
                rows["y"].append(c["y_obs"][o:o + T])
                rows["yt"].append(c["y_true"][o:o + T])
                rows["cl"].append(c["cls"][o:o + T])
                rows["ymu"].append(c["ymu"])
                rows["last"].append(c["y_obs"][o - 1])
                rows["hist"].append(c["y_obs"][o - 6:o])
        return {k: np.array(v) for k, v in rows.items()}


# ===================================================================== training
def build_model(kind, width, single, sigma_fr_std, S, **kw):
    return mo.Forecaster(kind, width, S=S, single_var=single, sigma_fr_std=sigma_fr_std, **kw)


def train_member(job):
    torch.set_num_threads(1)
    torch.manual_seed(job["seed"])
    np.random.seed(job["seed"])
    net = build_model(job["kind"], job["width"], job["single"], job["sigma_fr_std"], job["S"], **job.get("kw", {}))
    if hasattr(net.core, "tol"):
        net.core.tol, net.core.max_iter = job["train_tol"], 40
    W = {k: torch.as_tensor(v) for k, v in job["windows"].items()}
    n = W["hy"].shape[0]
    opt = torch.optim.Adam(net.parameters(), lr=job["lr"])
    steps_per = max(1, math.ceil(n / job["batch"]))
    total = job["epochs"] * steps_per
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, total, eta_min=job["lr"] * 0.05)
    log = dict(loss=[], nonfinite=0, max_grad=0.0, seconds=0.0)
    t0 = time.time()
    g = torch.Generator().manual_seed(job["seed"])
    for ep in range(job["epochs"]):
        perm = torch.randperm(n, generator=g)
        tot, cnt = 0.0, 0
        for i in range(steps_per):
            ix = perm[i * job["batch"]:(i + 1) * job["batch"]]
            x0 = net.encode(W["hy"][ix], W["hw"][ix])
            states, _ = net.rollout(x0, W["ws"][ix])
            yh = net.observe(torch.cat([x0[:, None], states], 1))
            loss = net.nll(W["ys"][ix], W["cl"][ix], torch.ones_like(W["ys"][ix]), yh)
            if not torch.isfinite(loss):
                log["nonfinite"] += 1
                continue
            opt.zero_grad()
            loss.backward()
            gn = torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0).item()
            log["max_grad"] = max(log["max_grad"], gn)
            opt.step()
            sched.step()
            tot += loss.item() * len(ix)
            cnt += len(ix)
        log["loss"].append(tot / max(cnt, 1))
    log["seconds"] = time.time() - t0
    sd = {k: v.numpy() for k, v in net.state_dict().items()}
    return dict(job=job["tag"], state=sd, log=log)


def load_member(job, state):
    net = build_model(job["kind"], job["width"], job["single"], job["sigma_fr_std"], job["S"], **job.get("kw", {}))
    net.load_state_dict({k: torch.as_tensor(v) for k, v in state.items()})
    net.eval()
    return net


# =================================================================== forecasting
@torch.no_grad()
def forecast(nets, hy, hw, wl, mask=None, collect=False):
    """Ensemble forecast in standardized units. Returns (E,B,T) means, optional Pi (E,B,T,K), diag."""
    hy, hw, wl = (torch.as_tensor(a) for a in (hy, hw, wl))
    if mask is not None:
        wl = wl * torch.as_tensor(mask, dtype=wl.dtype)
    ws = wl[:, None, :].expand(-1, T, -1)
    outs, pis, diags = [], [], []
    for net in nets:
        x0 = net.encode(hy, hw)
        states, pi, *rest = net.rollout(x0, ws, collect=collect)[:3] if collect else (*net.rollout(x0, ws), None)
        outs.append(net.observe(states))
        pis.append(pi)
        diags.append(rest[0] if collect else None)
    return torch.stack(outs), pis, diags


def coalition_values(nets, hy, hw, wl):
    """value[mask] = horizon-mean ensemble forecast (standardized units) with drivers outside `mask`
    replaced by their training mean (zero after centring), as an array over origins."""
    vals = {}
    for m in range(1 << mo.K):
        mask = np.array([(m >> k) & 1 for k in range(mo.K)], dtype=float)
        yh, _, _ = forecast(nets, hy, hw, wl, mask=mask)
        vals[m] = yh.mean(0).mean(-1).numpy()
    return vals


# ================================================================== metrics
def to_pct(yh_std, P, ymu):
    return yh_std * P.ysd + ymu[None, :, None]


def mase_table(yhat, O, P, sel=None):
    """yhat: B x T percent. Native test months only. Returns per-h macro-averaged MASE (len T)."""
    out = np.full(T, np.nan)
    test = O["test"] if sel is None else sel
    per_c = []
    for ci, n in enumerate(P.names):
        m = (O["ci"] == ci) & test
        if not m.any():
            per_c.append(np.full(T, np.nan))
            continue
        err = np.abs(yhat[m] - O["y"][m])
        ok = O["cl"][m] == 0
        e = np.where(ok, err, np.nan)
        with np.errstate(all="ignore"):
            per_c.append(np.nanmean(e, axis=0) / P.C[n]["scale"])
    arr = np.array(per_c)
    with np.errstate(all="ignore"):
        out = np.nanmean(arr, axis=0)
    return out


def interval_report(yhat, sig, O, P, mode):
    """ACI at both alpha*, per horizon streams; pooled over test items. sig: B x T percent."""
    rep = {}
    for a in ALPHAS:
        tot = dict(n=0, cover=0.0, fin=0, finc=0, inf_alpha=0, inf_memory=0, empty=0, IS=0.0)
        per_h_cov = []
        for j in range(T):
            ok = O["cl"][:, j] <= 1
            if mode == "per_country":
                groups = [np.where(ok & (O["ci"] == ci))[0] for ci in range(len(P.names))]
            else:
                groups = [np.where(ok)[0]]
            hc, hn = 0.0, 0
            for ix in groups:
                if len(ix) == 0:
                    continue
                Lc = np.array([P.C[P.names[c]]["L"] for c in O["ci"][ix]], float)
                if mode == "per_country":
                    iss, res = O["o"][ix].astype(float), O["o"][ix] + (j + 1.0)
                else:
                    iss, res = O["o"][ix] / Lc, (O["o"][ix] + j + 1.0) / Lc
                out = aci_run(dict(issue=iss, resolve=res, y=O["y"][ix, j], mu=yhat[ix, j], sig=sig[ix, j]), a)
                tst = O["test"][ix]
                for i_loc in np.where(tst)[0]:
                    k, q = out["kind"][i_loc], out["q"][i_loc]
                    tot["n"] += 1
                    hn += 1
                    cov = 0.0 if out["miss"][i_loc] else 1.0
                    tot["cover"] += cov
                    hc += cov
                    if k == "finite":
                        tot["fin"] += 1
                        tot["finc"] += cov
                        half = q * sig[ix[i_loc], j]
                        lo, hi, y = yhat[ix[i_loc], j] - half, yhat[ix[i_loc], j] + half, O["y"][ix[i_loc], j]
                        tot["IS"] += (hi - lo) + 2 / a * max(lo - y, 0) + 2 / a * max(y - hi, 0)
                    else:
                        tot[k] += 1
            per_h_cov.append(hc / hn if hn else float("nan"))
        n = max(tot["n"], 1)
        rep[f"alpha_{a}"] = dict(
            nominal=1 - a, n_scored=tot["n"], coverage_incl_infinite=tot["cover"] / n,
            coverage_finite_only=(tot["finc"] / tot["fin"]) if tot["fin"] else float("nan"),
            frac_finite=tot["fin"] / n, frac_inf_alpha=tot["inf_alpha"] / n,
            frac_inf_memory=tot["inf_memory"] / n, frac_empty=tot["empty"] / n,
            interval_score_finite=(tot["IS"] / tot["fin"]) if tot["fin"] else float("nan"),
            coverage_by_horizon=per_h_cov)
    return rep


def point_and_density(yhat, var_ens, sig_cls_pct, O, P):
    """Gaussian CRPS with N(yhat, var_ens + sigma_class^2) over scored (native+first-release) test months,
    plus uncalibrated Gaussian coverage."""
    sig = np.sqrt(var_ens + sig_cls_pct[O["cl"]] ** 2)
    ok = (O["cl"] <= 1) & O["test"][:, None]
    crps = gaussian_crps(O["y"], yhat, sig)
    fr = (O["cl"] == 1) & O["test"][:, None]
    crps_fr_truth = gaussian_crps(O["yt"], yhat, sig)
    z = np.abs(O["y"] - yhat) / sig
    return sig, dict(
        crps_mean=float(crps[ok].mean()), crps_native=float(crps[ok & (O["cl"] == 0)].mean()),
        crps_first_release_vs_released=float(crps[fr].mean()) if fr.any() else None,
        crps_first_release_vs_truth=float(crps_fr_truth[fr].mean()) if fr.any() else None,
        gaussian_cov80=float((z[ok] <= 1.2816).mean()), gaussian_cov95=float((z[ok] <= 1.96).mean()),
        mean_sigma_hat_pct=float(sig[ok].mean()))


# ================================================================ pH analysis
def ph_analysis(nets, O, P, log):
    tst = np.where(O["test"])[0]
    hy, hw, wl = O["hy"][tst], O["hw"][tst], O["wl"][tst]
    sub = {k: (v[tst] if isinstance(v, np.ndarray) and len(v) == len(O["o"]) else v) for k, v in O.items()}
    ymu = sub["ymu"]
    base, pis, diags = forecast(nets, hy, hw, wl, collect=True)
    ens = to_pct(base, P, ymu).mean(0).numpy() if False else (base.mean(0).numpy() * P.ysd + ymu[:, None])
    Pi_m = np.stack([p.sum(1).numpy() for p in pis])           # E x B x K  (sum over horizon, Ec. 6)
    Pi = Pi_m.mean(0)
    res = {}
    pooled_m = Pi_m.mean(1)                                     # E x K
    pooled = pooled_m.mean(0)
    res["pooled_mean_Pi_by_driver"] = pooled.tolist()
    res["pooled_mean_Pi_by_member"] = pooled_m.tolist()
    res["Pi_rank_best_first"] = (np.argsort(-pooled) + 1).tolist()
    res["spearman_Pi_vs_true_strength"] = spearman(pooled, TRUE_STRENGTH)
    res["top_driver_recovered_ensemble"] = bool(np.argmax(pooled) == 0)
    res["irrelevant_driver_ranked_last_ensemble"] = bool(np.argmin(pooled) == 3)
    res["top_driver_recovered_by_member"] = [bool(np.argmax(r) == 0) for r in pooled_m]
    res["irrelevant_driver_last_by_member"] = [bool(np.argmin(r) == 3) for r in pooled_m]
    res["frac_origins_top_Pi_is_driver1"] = float((Pi.argmax(1) == 0).mean())
    res["frac_origins_min_Pi_is_driver4"] = float((Pi.argmin(1) == 3).mean())
    res["kendall_W_members_pooled"] = kendall_w(pooled_m)
    res["kendall_W_members_per_origin_mean"] = float(np.mean([kendall_w(Pi_m[:, b, :]) for b in range(Pi_m.shape[1])]))
    res["gmax_observed"] = float(max(d["gmax"] for ds in diags for d in ds))
    # Shapley on the same ensemble
    vals = coalition_values(nets, hy, hw, wl)
    phi = exact_shapley(lambda m: vals[m], mo.K)                # K x B (standardized units)
    res["shapley_efficiency_max_abs_err"] = float(np.abs(phi.sum(0) - (vals[15] - vals[0])).max())
    shap_mean = np.abs(phi).mean(1)
    res["pooled_mean_abs_shapley"] = shap_mean.tolist()
    res["shapley_rank_best_first"] = (np.argsort(-shap_mean) + 1).tolist()
    res["top_driver_recovered_by_shapley"] = bool(np.argmax(shap_mean) == 0)
    res["irrelevant_driver_last_by_shapley"] = bool(np.argmin(shap_mean) == 3)
    res["frac_origins_top_shap_is_driver1"] = float((np.abs(phi).argmax(0) == 0).mean())
    # Deletion over the horizon
    dele = []
    for k in range(mo.K):
        m = np.ones(mo.K)
        m[k] = 0.0
        yk, _, _ = forecast(nets, hy, hw, wl, mask=m)
        dele.append(yk.mean(0).numpy() * P.ysd + ymu[:, None])
    dele = np.stack(dele)                                       # K x B x T
    faith = np.abs(dele - ens[None]).mean(-1)                   # K x B  (delta^faith, percent points)
    OT = {k: (v[tst] if isinstance(v, np.ndarray) and len(v) == len(O["o"]) else v) for k, v in O.items()}
    OT["test"] = np.ones(len(tst), bool)
    base_mase = mase_table(ens, OT, P)

    def mase_with(sel):
        yh = np.stack([dele[sel[b], b] for b in range(len(tst))])
        return mase_table(yh, OT, P)

    sel_pi, sel_shap = Pi.argmax(1), np.abs(phi).argmax(0)
    rng = np.random.default_rng(0)
    def eff(sel):
        mm = mase_with(sel)
        return dict(faith=float(faith[sel, np.arange(len(tst))].mean()),
                    dMASE_6_12=float(np.nanmean(mm[5:] - base_mase[5:])),
                    dMASE_1_12=float(np.nanmean(mm - base_mase)))
    out = {"top_Pi": eff(sel_pi), "top_shap": eff(sel_shap)}
    per = [eff(np.full(len(tst), k)) for k in range(mo.K)]
    out["fixed_driver"] = {f"driver{k + 1}": per[k] for k in range(mo.K)}
    out["random_expectation"] = {key: float(np.mean([p[key] for p in per])) for key in per[0]}
    out["base_mase_6_12"] = float(np.nanmean(base_mase[5:]))
    res["deletion"] = out
    return res


def solver_study(nets, O, P):
    """Substep and convergence study on test origins with the first ph member (S sweep, stress, float32)."""
    tst = np.where(O["test"])[0]
    hy, hw, wl = O["hy"][tst], O["hw"][tst], O["wl"][tst]
    res = {}
    ref, _, _ = forecast(nets[:1], hy, hw, wl)
    for scale in (1.0, 4.0):
        for S in (1, 2, 4, 8):
            net = copy.deepcopy(nets[0])
            net.S = S
            for mi in (60, 8):
                net.core.max_iter = mi
                with torch.no_grad():
                    yh, _, dg = forecast([net], hy, hw, wl * scale, collect=True)
                    ref_s, _, _ = forecast([nets[0]], hy, hw, wl * scale)
                d = dg[0]
                res[f"S{S}_wscale{scale:g}_maxiter{mi}"] = dict(
                    max_residual=max(x["res"] for x in d), min_converged_frac=min(x["conv"] for x in d),
                    max_iters=max(x["iters"] for x in d),
                    max_contraction_ratio=float(np.nanmax([x["ratio"] for x in d])),
                    fallback_freq=sum(x["fb"] for x in d) / sum(x["n"] for x in d),
                    max_balance_err=max(x["bal"] for x in d),
                    finite=bool(torch.isfinite(yh).all()),
                    mean_abs_forecast_diff_vs_trained_S_pct=float((yh - ref_s).abs().mean() * P.ysd))
    # float32 probe of the discrete-gradient correction term
    core = nets[0].core
    core32 = copy.deepcopy(core).float()
    torch.manual_seed(0)
    x = torch.randn(256, mo.D)
    probe = {}
    torch.set_default_dtype(torch.float32)
    for scale in (1e-1, 1e-2, 1e-3, 1e-4, 1e-5):
        dx = scale * torch.randn(256, mo.D)
        xp = x + dx
        with torch.no_grad():
            g64, _ = core.dgrad(x, xp)
            g32, _ = core32.dgrad(x.float(), xp.float())
        probe[f"dx_scale_{scale:g}"] = float(((g64 - g32.double()).norm(dim=-1) / g64.norm(dim=-1)).max())
    torch.set_default_dtype(torch.float64)
    res["float32_dgrad_max_relative_error"] = probe
    return res


# ========================================================================= main
def run_scenario(scen, args, pool, log):
    P = Prep(load_panel(HERE / "generated" / f"{scen}_panel.csv"))
    W = P.train_windows()
    O = P.origins()
    sf = P.sigma_fr_pct / P.ysd
    arms_mod = mo.build_matched_arms(ph_hidden=args.width)
    widths = {"ph": args.width, "a": arms_mod["a"].core.net[0].out_features,
              "b": (arms_mod["b"].core.f_layers[0].out_features, arms_mod["b"].core.f_layers[0].out_features)}
    counts = {k: v.n_params() for k, v in arms_mod.items()}
    jobs = []
    for arm, (kind, single) in ARMS.items():
        for e in range(args.members):
            jobs.append(dict(tag=(arm, e), kind=kind, width=widths[kind], single=single, sigma_fr_std=sf, S=args.S,
                             seed=args.seed + 1000 * list(ARMS).index(arm) + 17 * e + (0 if scen == "ph" else 5000),
                             windows=W, epochs=args.epochs, batch=128, lr=4e-3, train_tol=1e-7))
    log(f"[{scen}] {len(O['o'])} origins ({int(O['test'].sum())} test), {W['hy'].shape[0]} train windows, "
        f"sigma_fr={P.sigma_fr_pct:.3f} pp, ysd={P.ysd:.3f}; training {len(jobs)} members")
    return P, O, jobs, counts, widths


def evaluate_scenario(scen, P, O, jobs, results, counts, widths, args, log, tr_secs):
    by_arm = {}
    for j, r in zip(jobs, results):
        by_arm.setdefault(j["tag"][0], []).append((j, r))
    out = dict(param_counts=counts, widths={k: (list(v) if isinstance(v, tuple) else v) for k, v in widths.items()},
               n_origins=int(len(O["o"])), n_test_origins=int(O["test"].sum()),
               sigma_fr_pct=P.sigma_fr_pct, ysd_pct=P.ysd, train_seconds_wall=tr_secs, arms={})
    pred_cache = {}
    for arm, lst in by_arm.items():
        nets = [load_member(j, r["state"]) for j, r in lst]
        for n in nets:
            if hasattr(n.core, "tol"):
                n.core.tol, n.core.max_iter = 1e-10, 60
        yh_std, _, _ = forecast(nets, O["hy"], O["hw"], O["wl"])
        yh_pct = yh_std.numpy() * P.ysd + O["ymu"][None, :, None]
        yhat = yh_pct.mean(0)
        var_ens = yh_pct.var(0, ddof=0)
        sig_cls = np.mean([n.sigmas().detach().numpy() for n in nets], 0) * P.ysd
        sig, dens = point_and_density(yhat, var_ens, sig_cls, O, P)
        mase = mase_table(yhat, O, P)
        d = dict(mase_by_h=mase.tolist(), mase_h6_12=float(np.nanmean(mase[5:])), mase_h1_12=float(np.nanmean(mase)),
                 sigma_class_pct=dict(native=float(sig_cls[0]), first_release=float(sig_cls[1]), interpolated=float(sig_cls[2])),
                 mean_ens_sd_pct=float(np.sqrt(var_ens[O["test"]]).mean()), **dens)
        d["aci_per_country"] = interval_report(yhat, sig, O, P, "per_country")
        d["aci_pooled_countries"] = interval_report(yhat, sig, O, P, "pooled")
        d["training"] = dict(
            final_loss=[r["log"]["loss"][-1] for _, r in lst], first_loss=[r["log"]["loss"][0] for _, r in lst],
            nonfinite_steps=[r["log"]["nonfinite"] for _, r in lst], max_grad_norm=[r["log"]["max_grad"] for _, r in lst],
            seconds=[r["log"]["seconds"] for _, r in lst])
        if arm == "b_class":
            d["kappa"] = float(nets[0].core.kappa())
            d["kappa_learned"] = False
        out["arms"][arm] = d
        pred_cache[arm] = nets
        log(f"[{scen}] {arm}: MASE6-12={d['mase_h6_12']:.3f} CRPS={d['crps_mean']:.3f} "
            f"cov95(incl inf)={d['aci_per_country']['alpha_0.05']['coverage_incl_infinite']:.3f}")
    # non-ML baselines
    tr = [P.C[n]["y_obs"][:P.C[n]["ltr"]] for n in P.names]
    coef = mo.fit_ar(tr, 6)
    nv = mo.naive_forecast(O["last"], T)
    ar = mo.ar_forecast(O["hist"], O["ymu"], coef, T)
    for nm, f in (("naive", nv), ("ar6", ar)):
        m = mase_table(f, O, P)
        out["arms"][nm] = dict(mase_by_h=m.tolist(), mase_h6_12=float(np.nanmean(m[5:])), mase_h1_12=float(np.nanmean(m)))
    out["ar6_coefficients"] = coef.tolist()
    # pH analysis, solver study
    nets = pred_cache["ph_class"]
    out["ph_analysis"] = ph_analysis(nets, O, P, log)
    out["ph_single_analysis_Pi_rank"] = None
    out["solver_study"] = solver_study(nets, O, P)
    tst = np.where(O["test"])[0]
    _, _, dg = forecast(nets, O["hy"][tst], O["hw"][tst], O["wl"][tst], collect=True)
    allg = [x for per in dg for x in per]
    out["solver_trained_S"] = dict(
        S=nets[0].S, max_residual=max(x["res"] for x in allg), min_converged_frac=min(x["conv"] for x in allg),
        max_iters=max(x["iters"] for x in allg), fallback_freq=sum(x["fb"] for x in allg) / sum(x["n"] for x in allg),
        max_balance_err=max(x["bal"] for x in allg))
    out["bounds_check_member0"] = nets[0].core.bounds(3.0)
    return out


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, (np.floating, float)):
        v = float(o)
        return None if (math.isnan(v) or math.isinf(v)) else float(f"{v:.6g}")
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=20261211)
    ap.add_argument("--epochs", type=int, default=300)
    ap.add_argument("--members", type=int, default=3)
    ap.add_argument("--width", type=int, default=16)
    ap.add_argument("--S", type=int, default=2)
    ap.add_argument("--workers", type=int, default=24)
    ap.add_argument("--output", type=Path, default=HERE / "results")
    ap.add_argument("--no-generate", action="store_true")
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    logf = open(args.output / "run_log.txt", "w")
    t_start = time.time()

    def log(msg):
        line = f"[{time.time() - t_start:7.1f}s] {msg}"
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    if not args.no_generate:
        subprocess.run([sys.executable, "-B", str(HERE / "generate.py"), "--seed", str(args.seed)], check=True,
                       stdout=subprocess.DEVNULL)
    torch.set_num_threads(4)
    log(f"torch {torch.__version__}, numpy {np.__version__}; seed {args.seed}, epochs {args.epochs}, "
        f"members {args.members}, S {args.S}")
    plan = {s: run_scenario(s, args, None, log) for s in ("ph", "neg")}
    all_jobs = [j for s in plan for j in plan[s][2]]
    for s in plan:
        for j in plan[s][2]:
            j["tag"] = (j["tag"][0], j["tag"][1])
    t0 = time.time()
    with cf.ProcessPoolExecutor(max_workers=min(args.workers, len(all_jobs)), mp_context=mp.get_context("spawn")) as ex:
        res = list(ex.map(train_member, all_jobs))
    train_wall = time.time() - t0
    log(f"training done in {train_wall:.1f}s wall ({sum(r['log']['seconds'] for r in res):.0f}s cpu-sum)")
    results, k = {}, 0
    for s in plan:
        P, O, jobs, counts, widths = plan[s]
        rs = res[k:k + len(jobs)]
        k += len(jobs)
        results[s] = evaluate_scenario(s, P, O, jobs, rs, counts, widths, args, log, train_wall)
    results["meta"] = dict(seed=args.seed, epochs=args.epochs, members=args.members, S=args.S, width=args.width,
                           T=T, origin_step=ORIGIN_STEP, train_frac=TRAIN_FRAC, test_start_frac=TEST_FRAC,
                           aci_gamma=GAMMA, aci_window=WINDOW, alphas=list(ALPHAS), torch=torch.__version__,
                           numpy=np.__version__, wall_seconds=time.time() - t_start,
                           train_wall_seconds=train_wall)
    (args.output / "results.json").write_text(json.dumps(jsonable(results), indent=1, sort_keys=True) + "\n")
    log(f"total wall {time.time() - t_start:.1f}s; wrote {args.output / 'results.json'}")


if __name__ == "__main__":
    main()
