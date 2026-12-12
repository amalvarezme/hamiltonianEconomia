#!/usr/bin/env python3
"""v3 evaluation: ONE UNIT = (scenario, panel seed), written to one JSON file; CPU or CUDA.

    python evaluate_v3.py --scenario short --seed 3 --epochs 250 --members 3 --out results_v3 [--device cuda]

Arms as v2 (pH, control a, control b with learned kappa, AR(6), naive), every model fed K+1 = 5 drivers (the 5th is
the placebo, whose port power Pi is the null reference). pH and b use adaptive substeps (S from --S, ladder 2/4/8/16).
The scenario data are regenerated in-process from (scenario, seed) by generate_v3.py (pure function, no files).
Reuses the v1/v2 helpers (ACI, CRPS, Shapley, MASE) from evaluate.py / evaluate_v2.py; PREREG_v3.md defines the contrasts.
"""
import argparse
import concurrent.futures as cf
import json
import math
import multiprocessing as mp
import time
import warnings
from pathlib import Path

import numpy as np
import torch

import evaluate as ev
import evaluate_v2 as ev2
import generate_v3 as g3
import models as mo

warnings.filterwarnings("ignore", message="Mean of empty slice")  # countries without native scored months
HERE = Path(__file__).resolve().parent
KD = g3.N_DRIVERS
ARMS = {"ph": ("ph", {"nu": 0.5, "adaptive": True}), "a": ("a", {}),
        "b_learned": ("b", {"learn_kappa": True, "adaptive": True})}


def pick_device(name):
    if name == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return torch.device(name)


# ================================================================= data
class PrepV3(ev.Prep):
    """ev.Prep with a configurable horizon H and an optional extra observed channel in the encoder history."""

    def __init__(self, panel, H, extra):
        super().__init__(panel)
        self.H, self.extra = H, extra
        if extra:
            tr = np.concatenate([self.C[n]["z2"][:self.C[n]["ltr"]] - self.C[n]["z2"][:self.C[n]["ltr"]].mean() for n in self.names])
            zsd = float(tr.std())
            for n in self.names:
                c = self.C[n]
                c["zt"] = (c["z2"] - c["z2"][:c["ltr"]].mean()) / zsd

    def _hw(self, c, o):
        hw = c["wt"][o - mo.HIST:o]
        return np.concatenate([hw, c["zt"][o - mo.HIST:o, None]], 1) if self.extra else hw

    def train_windows(self):
        H = self.H
        hy, hw, ws, ys, cl = [], [], [], [], []
        for n in self.names:
            c = self.C[n]
            for o in range(mo.HIST, c["ltr"] - H + 1):
                hy.append(c["ys"][o - mo.HIST:o])
                hw.append(self._hw(c, o))
                ws.append(c["wt"][o - 1:o - 1 + H])
                ys.append(c["ys"][o - 1:o + H])
                cl.append(c["cls"][o - 1:o + H])
        return dict(hy=np.array(hy), hw=np.array(hw), ws=np.array(ws), ys=np.array(ys), cl=np.array(cl))

    def origins(self):
        H = self.H
        rows = dict(ci=[], o=[], test=[], hy=[], hw=[], wl=[], y=[], yt=[], cl=[], ymu=[], last=[], hist=[])
        for ci, n in enumerate(self.names):
            c = self.C[n]
            for o in range(c["ltr"], c["L"] - H + 1, ev.ORIGIN_STEP):
                rows["ci"].append(ci)
                rows["o"].append(o)
                rows["test"].append(o >= c["lte"])
                rows["hy"].append(c["ys"][o - mo.HIST:o])
                rows["hw"].append(self._hw(c, o))
                rows["wl"].append(c["wt"][o - 1])
                rows["y"].append(c["y_obs"][o:o + H])
                rows["yt"].append(c["y_true"][o:o + H])
                rows["cl"].append(c["cls"][o:o + H])
                rows["ymu"].append(c["ymu"])
                rows["last"].append(c["y_obs"][o - 1])
                rows["hist"].append(c["y_obs"][o - 6:o])
        return {k: np.array(v) for k, v in rows.items()}


def make_panel(data):
    panel = {}
    for c in data:
        d = dict(y_obs=c["y_obs"], y_true=c["y_true"], cls=np.array([ev.CLS[x] for x in c["cls"]]), w=c["w"])
        if c["z2"] is not None:
            d["z2"] = c["z2"]
        panel[c["name"]] = d
    return panel


# ================================================================= training
def train_member(job):
    """Train one ensemble member on `job['device']`; returns CPU numpy state + log (picklable)."""
    dev = torch.device(job["device"])
    torch.set_num_threads(job.get("threads", 1))
    torch.manual_seed(job["seed"])
    np.random.seed(job["seed"])
    net = ev.build_model(job["kind"], job["width"], job["single"], job["sigma_fr_std"], job["S"], **job["kw"]).to(dev)
    if hasattr(net.core, "tol"):
        net.core.tol, net.core.max_iter = job["train_tol"], 40
    W = {k: torch.as_tensor(v, device=dev) for k, v in job["windows"].items()}
    n = W["hy"].shape[0]
    opt = torch.optim.Adam(net.parameters(), lr=job["lr"])
    steps_per = max(1, math.ceil(n / job["batch"]))
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, job["epochs"] * steps_per, eta_min=job["lr"] * 0.05)
    log = dict(loss=[], nonfinite=0, max_grad=0.0, seconds=0.0, s_used_mean=[])
    t0 = time.time()
    gen = torch.Generator().manual_seed(job["seed"])
    for ep in range(job["epochs"]):
        perm = torch.randperm(n, generator=gen).to(dev)
        tot, cnt, s_sum, s_n = 0.0, 0, 0, 0
        for i in range(steps_per):
            ix = perm[i * job["batch"]:(i + 1) * job["batch"]]
            x0 = net.encode(W["hy"][ix], W["hw"][ix])
            states, _ = net.rollout(x0, W["ws"][ix])
            s_sum, s_n = s_sum + sum(net.s_used), s_n + len(net.s_used)
            yh = net.observe(torch.cat([x0[:, None], states], 1))
            loss = net.nll(W["ys"][ix], W["cl"][ix], torch.ones_like(W["ys"][ix]), yh)
            if not torch.isfinite(loss):
                log["nonfinite"] += 1
                continue
            opt.zero_grad()
            loss.backward()
            log["max_grad"] = max(log["max_grad"], torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0).item())
            opt.step()
            sched.step()
            tot += loss.item() * len(ix)
            cnt += len(ix)
        log["loss"].append(tot / max(cnt, 1))
        log["s_used_mean"].append(s_sum / max(s_n, 1))
    log["seconds"] = time.time() - t0
    return dict(tag=job["tag"], state={k: v.detach().cpu().numpy() for k, v in net.state_dict().items()}, log=log)


def load_member(job, state, dev):
    net = ev.build_model(job["kind"], job["width"], job["single"], job["sigma_fr_std"], job["S"], **job["kw"])
    net.load_state_dict({k: torch.as_tensor(v) for k, v in state.items()})
    net.to(dev).eval()
    if hasattr(net.core, "tol"):
        net.core.tol, net.core.max_iter = 1e-10, 60
    return net


@torch.no_grad()
def forecast(nets, O_hy, O_hw, O_wl, H, dev, mask=None, collect=False):
    """Ensemble forecast (E,B,H) in standardized units on CPU; optional Pi (E,B,H,KD) and solver diagnostics."""
    hy, hw, wl = (torch.as_tensor(a, dtype=torch.float64, device=dev) for a in (O_hy, O_hw, O_wl))
    if mask is not None:
        wl = wl * torch.as_tensor(mask, dtype=wl.dtype, device=dev)
    ws = wl[:, None, :].expand(-1, H, -1)
    outs, pis, diags = [], [], []
    for net in nets:
        x0 = net.encode(hy, hw)
        if collect:
            states, pi, diag = net.rollout(x0, ws, collect=True)
            pis.append(pi.cpu())
            diags.append(diag)
        else:
            states, _ = net.rollout(x0, ws)
        outs.append(net.observe(states).cpu())
    return torch.stack(outs), pis, diags


def band_of(pc, lo, hi):
    """pc: countries x H per-country MASE by horizon; macro mean over countries, then mean over h in [lo, hi]."""
    with np.errstate(all="ignore"):
        return float(np.nanmean(np.nanmean(pc, axis=0)[lo - 1:hi]))


# ================================================================= pH analysis (H3)
def ph_analysis(nets, O, P, H, band, dev, truth_test):
    tst = np.where(O["test"])[0]
    hy, hw, wl, ymu = O["hy"][tst], O["hw"][tst], O["wl"][tst], O["ymu"][tst]
    base, pis, diags = forecast(nets, hy, hw, wl, H, dev, collect=True)
    ens = base.mean(0).numpy() * P.ysd + ymu[:, None]
    Pi_m = np.stack([p.sum(1).numpy() for p in pis])             # E x B x KD (sum over horizon)
    pooled_m = Pi_m.mean(1)                                      # E x KD
    pooled = pooled_m.mean(0)
    res = dict(pooled_mean_Pi_by_driver=pooled.tolist(), pooled_mean_Pi_by_member=pooled_m.tolist(),
               Pi_rank_best_first=(np.argsort(-pooled) + 1).tolist(),
               Pi_over_placebo=(pooled / max(pooled[-1], 1e-12)).tolist(),
               Pi_gt_placebo=[bool(pooled[k] > pooled[-1]) for k in range(KD - 1)],
               Pi_gt_placebo_by_member=[[bool(r[k] > r[-1]) for k in range(KD - 1)] for r in pooled_m],
               top_driver_over_all5=int(np.argmax(pooled)) + 1,
               kendall_W_members_pooled=ev.kendall_w(pooled_m))
    allg = [d for per in diags for d in per]
    ratios = [d["ratio"] for d in allg if d["ratio"] == d["ratio"]]
    sv = dict(S_min=nets[0].S, mean_S=float(np.mean([d["S"] for d in allg])), max_S=max(d["S"] for d in allg),
              frac_months_at_cap=float(np.mean([d["S"] == mo.ADAPTIVE_LADDER[-1] for d in allg])),
              max_residual=max(d["res"] for d in allg), min_converged_frac=min(d["conv"] for d in allg),
              max_contraction_ratio=max(ratios) if ratios else None,
              fallback_freq=sum(d["fb"] for d in allg) / sum(d["n"] for d in allg), max_balance_err=max(d["bal"] for d in allg))
    sv["gate_pass"] = bool(sv["min_converged_frac"] == 1.0 and sv["max_residual"] < 1e-8 and (sv["max_contraction_ratio"] or 0) < 0.5)
    res["solver"] = sv
    # exact Shapley (2^KD coalitions, training-mean baseline) on the same ensemble
    vals = {}
    for m in range(1 << KD):
        mask = np.array([(m >> k) & 1 for k in range(KD)], dtype=float)
        vals[m] = forecast(nets, hy, hw, wl, H, dev, mask=mask)[0].mean(0).mean(-1).numpy()
    phi = ev.exact_shapley(lambda m: vals[m], KD)
    shap = np.abs(phi).mean(1)
    res["shapley_efficiency_max_abs_err"] = float(np.abs(phi.sum(0) - (vals[(1 << KD) - 1] - vals[0])).max())
    res["pooled_mean_abs_shapley"] = shap.tolist()
    res["shapley_top_over_all5"] = int(np.argmax(shap)) + 1
    res["spearman_Pi_vs_shapley_all5"] = ev.spearman(pooled, shap)
    res["spearman_Pi_vs_shapley_drivers1_4"] = ev.spearman(pooled[:4], shap[:4])
    # deletion: drop driver k at the forecast origin (mean-baseline), effect on forecast and band MASE
    OT = {k: (v[tst] if isinstance(v, np.ndarray) and len(v) == len(O["o"]) else v) for k, v in O.items()}
    OT["test"] = np.ones(len(tst), bool)
    base_band = band_of(ev2.mase_country(ens, OT, P), *band)
    dele = []
    for k in range(KD):
        m = np.ones(KD)
        m[k] = 0.0
        yk = forecast(nets, hy, hw, wl, H, dev, mask=m)[0].mean(0).numpy() * P.ysd + ymu[:, None]
        dele.append(dict(faith_pp=float(np.abs(yk - ens).mean()), dMASE_band=band_of(ev2.mase_country(yk, OT, P), *band) - base_band))
    res["deletion_by_driver"] = dele
    if truth_test is not None:
        tt = np.asarray(truth_test)
        res["truth_realized_power_test"] = tt.tolist()
        res["truth_realized_rank_test"] = (np.argsort(-tt) + 1).tolist()
        res["Pi_top_over_all5_is_realized_top"] = bool(np.argmax(pooled) == np.argmax(tt))
        res["shapley_top_over_all5_is_realized_top"] = bool(np.argmax(shap) == np.argmax(tt))
        res["spearman_Pi_vs_realized_drivers1_4"] = ev.spearman(pooled[:4], tt)
        res["spearman_shapley_vs_realized_drivers1_4"] = ev.spearman(shap[:4], tt)
    return res


# ================================================================= unit
def run_unit(scenario, seed, args, log):
    dev = pick_device(args.device)
    t_unit = time.time()
    data, truth, prm = g3.build_unit(scenario, seed)
    H, band = prm["horizon"], prm["score_band"]
    ev.T = ev2.T = H                      # the reused v1/v2 helpers read the horizon from these module globals
    extra = bool(prm["obs2"])
    P = PrepV3(make_panel(data), H, extra)
    W, O = P.train_windows(), P.origins()
    sf = P.sigma_fr_pct / P.ysd
    base_kw = dict(n_drivers=KD, n_extra_obs=int(extra))
    m_arms = mo.build_matched_arms(ph_hidden=args.width, **base_kw)
    widths = {"ph": args.width, "a": m_arms["a"].core.net[0].out_features,
              "b": (m_arms["b"].core.f_layers[0].out_features,) * 2}
    sidx = g3.SCENARIOS.index(scenario)
    jobs = []
    arms = {a: (k, {**kw, "adaptive": a in args.adaptive_arms} if "adaptive" in kw or a in args.adaptive_arms else kw)
            for a, (k, kw) in ARMS.items() if a != "a"}
    arms["a"] = ARMS["a"]
    arms = {a: arms[a] for a in ARMS}
    for ai, (arm, (kind, kw)) in enumerate(arms.items()):
        for e in range(args.members):
            jobs.append(dict(tag=(arm, e), kind=kind, width=widths[kind], single=False, sigma_fr_std=sf, S=args.S,
                             kw={**base_kw, **kw}, seed=1_000_003 + 10_007 * seed + 101 * sidx + 1000 * ai + 17 * e,
                             windows=W, epochs=args.epochs, batch=128, lr=4e-3, train_tol=1e-7,
                             device=str(dev), threads=args.threads))
    counts = {arm: ev.build_model(k, widths[k], False, sf, args.S, **base_kw, **kw).n_params() for arm, (k, kw) in arms.items()}
    ref = counts["ph"]
    assert all(abs(v - ref) / ref <= 0.05 for v in counts.values()), counts
    n_test = int(O["test"].sum())
    log(f"[{scenario} seed {seed}] H={H} band h{band[0]}-{band[1]}, {len(O['o'])} origins ({n_test} test), "
        f"{W['hy'].shape[0]} train windows, params {counts}, device {dev}, {len(jobs)} members, epochs {args.epochs}")
    t0 = time.time()
    if args.workers > 1 and dev.type == "cpu":
        with cf.ProcessPoolExecutor(max_workers=min(args.workers, len(jobs)), mp_context=mp.get_context("spawn")) as ex:
            res = list(ex.map(train_member, jobs))
    else:
        res = [train_member(j) for j in jobs]
    train_wall = time.time() - t0
    log(f"[{scenario} seed {seed}] training {train_wall:.0f}s wall")
    by_arm = {}
    for j, r in zip(jobs, res):
        by_arm.setdefault(j["tag"][0], []).append((j, r))
    out = dict(scenario=scenario, seed=seed, params={k: (list(v) if isinstance(v, tuple) else v) for k, v in prm.items()},
               settings=dict(adaptive_arms=list(args.adaptive_arms), epochs=args.epochs, members=args.members, width=args.width, S_min=args.S, device=str(dev),
                             torch=torch.__version__, numpy=np.__version__, batch=128, lr=4e-3),
               param_counts=counts, widths={k: list(v) if isinstance(v, tuple) else v for k, v in widths.items()},
               n_origins=int(len(O["o"])), n_test_origins=n_test, train_seconds_wall=train_wall,
               sigma_fr_pct=P.sigma_fr_pct, ysd_pct=P.ysd, score_band=list(band), arms={})
    nets_by, store, per_country = {}, {}, {}
    for arm, lst in by_arm.items():
        nets = [load_member(j, r["state"], dev) for j, r in lst]
        yh_std = forecast(nets, O["hy"], O["hw"], O["wl"], H, dev)[0]
        yh_pct = yh_std.numpy() * P.ysd + O["ymu"][None, :, None]
        yhat, var_ens = yh_pct.mean(0), yh_pct.var(0)
        sig_cls = np.mean([n.sigmas().detach().cpu().numpy() for n in nets], 0) * P.ysd
        sig, dens = ev.point_and_density(yhat, var_ens, sig_cls, O, P)
        s_h = ev2.hscale(yhat, sig, O, P)
        sig_h = sig * s_h[None, :]
        ok = (O["cl"] <= 1) & O["test"][:, None]
        pc = ev2.mase_country(yhat, O, P)
        members = [band_of(ev2.mase_country(yh_pct[e], O, P), *band) for e in range(len(nets))]
        d = dict(mase_by_h=np.nanmean(pc, 0).tolist(), mase_band=band_of(pc, *band), mase_h1_H=float(np.nanmean(np.nanmean(pc, 0))),
                 mase_band_by_member=members, mase_band_by_country=np.nanmean(pc[:, band[0] - 1:band[1]], 1).tolist(),
                 sigma_class_pct=dict(native=float(sig_cls[0]), first_release=float(sig_cls[1]), interpolated=float(sig_cls[2])),
                 horizon_scale=s_h.tolist(), crps_hscaled=float(gaussian_crps_mean(O, yhat, sig_h, ok)), **dens)
        d["training"] = dict(final_loss=[r["log"]["loss"][-1] for _, r in lst], first_loss=[r["log"]["loss"][0] for _, r in lst],
                             nonfinite_steps=[r["log"]["nonfinite"] for _, r in lst], max_grad_norm=[r["log"]["max_grad"] for _, r in lst],
                             seconds=[r["log"]["seconds"] for _, r in lst], mean_S_used_last_epoch=[r["log"]["s_used_mean"][-1] for _, r in lst])
        if arm.startswith("b_"):
            d["kappa"] = [float(n.core.kappa().detach()) for n in nets]
        out["arms"][arm] = d
        per_country[arm] = pc
        nets_by[arm] = nets
        for mode in ("per_country", "pooled"):
            for a in ev.ALPHAS:
                kd, q, ms = ev2.interval_items(yhat, sig, O, P, mode, a)
                store.setdefault((mode, a), {})[arm] = dict(kind=kd, q=q, miss=ms, yhat=yhat, sig=sig)
        log(f"[{scenario} seed {seed}] {arm}: MASE h{band[0]}-{band[1]} = {d['mase_band']:.3f} (members {np.round(members, 3).tolist()})")
    out["intervals"] = {f"{mode}_alpha_{a}": ev2.interval_summary(st, O, mode, a) for (mode, a), st in store.items()}
    tr = [P.C[n]["y_obs"][:P.C[n]["ltr"]] for n in P.names]
    coef = mo.fit_ar(tr, 6)
    for nm, f in (("naive", mo.naive_forecast(O["last"], H)), ("ar6", mo.ar_forecast(O["hist"], O["ymu"], coef, H))):
        pc = ev2.mase_country(f, O, P)
        out["arms"][nm] = dict(mase_by_h=np.nanmean(pc, 0).tolist(), mase_band=band_of(pc, *band),
                               mase_h1_H=float(np.nanmean(np.nanmean(pc, 0))), mase_band_by_country=np.nanmean(pc[:, band[0] - 1:band[1]], 1).tolist())
        per_country[nm] = pc
    ph_c = np.nanmean(per_country["ph"][:, band[0] - 1:band[1]], 1)
    out["paired_vs_ph_countries"] = {}
    for k, pc in per_country.items():
        if k != "ph":
            dlt = ph_c - np.nanmean(pc[:, band[0] - 1:band[1]], 1)
            out["paired_vs_ph_countries"][k] = dict(mean_diff=float(np.nanmean(dlt)), n_countries_ph_better=int((dlt < 0).sum()))
    tt = None
    if scenario in g3.TRUE_PH:
        tt = np.mean([truth[n]["mean_abs_port_power_test"] for n in P.names], 0)
    out["ph_analysis"] = ph_analysis(nets_by["ph"], O, P, H, band, dev, tt)
    out["bounds_check_member0"] = nets_by["ph"][0].core.bounds(3.0)
    out["unit_seconds"] = time.time() - t_unit
    return out


def gaussian_crps_mean(O, yhat, sig, ok):
    return ev.gaussian_crps(O["y"], yhat, sig)[ok].mean()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", required=True, choices=g3.SCENARIOS)
    ap.add_argument("--seed", type=int, required=True, help="panel seed (0..N-1)")
    ap.add_argument("--epochs", type=int, default=250)
    ap.add_argument("--members", type=int, default=3)
    ap.add_argument("--width", type=int, default=16)
    ap.add_argument("--S", type=int, default=2, help="minimum substeps per month (adaptive ladder 2/4/8/16)")
    ap.add_argument("--adaptive-arms", nargs="*", default=["ph", "b_learned"], help="arms using adaptive substeps (control b is the costly one)")
    ap.add_argument("--device", default="cpu", help="cpu | cuda | auto")
    ap.add_argument("--threads", type=int, default=2, help="torch threads per training process")
    ap.add_argument("--workers", type=int, default=1, help="parallel member trainings (CPU only)")
    ap.add_argument("--out", type=Path, default=HERE / "results_v3")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    stem = f"{args.scenario}__seed{args.seed:03d}"
    logf = open(args.out / f"{stem}.log", "w")
    t_start = time.time()

    def log(msg):
        line = f"[{time.time() - t_start:7.1f}s] {msg}"
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    torch.set_num_threads(args.threads)
    res = run_unit(args.scenario, args.seed, args, log)
    (args.out / f"{stem}.json").write_text(json.dumps(ev.jsonable(res), indent=1, sort_keys=True) + "\n")
    log(f"done in {time.time() - t_start:.1f}s")


if __name__ == "__main__":
    main()
