#!/usr/bin/env python3
"""v2 dose-response evaluation (S3 with the REPORT recommendations applied equally to all arms).

One process per scenario (`--scenario NAME`), or all five in parallel (`--all`, default entry used for the
reported run). Reuses the v1 functions in evaluate.py; v1 results are not touched.
"""
import argparse
import concurrent.futures as cf
import json
import math
import multiprocessing as mp
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch

import evaluate as ev
import models as mo

HERE = Path(__file__).resolve().parent
SCENARIOS = ["mild_off", "mild_on", "strong_off", "strong_on", "neg_on"]
ARMS2 = {"ph_class": ("ph", {"nu": 0.5}), "a_class": ("a", {}),
         "b_learned": ("b", {"learn_kappa": True}), "b_fixed": ("b", {})}
T = ev.T


def mase_country(yhat, O, P):
    """Per-country MASE by horizon on native test months: (n_countries, T)."""
    rows = []
    for ci, n in enumerate(P.names):
        m = (O["ci"] == ci) & O["test"]
        e = np.where(O["cl"][m] == 0, np.abs(yhat[m] - O["y"][m]), np.nan)
        with np.errstate(all="ignore"):
            rows.append(np.nanmean(e, axis=0) / P.C[n]["scale"])
    return np.array(rows)


def band(m):  # macro mean over countries then h=6..12
    with np.errstate(all="ignore"):
        return float(np.nanmean(np.nanmean(m, axis=0)[5:]))


def interval_items(yhat, sig, O, P, mode, a):
    kind = np.full(yhat.shape, "", dtype=object)
    q = np.full(yhat.shape, np.nan)
    miss = np.zeros(yhat.shape)
    for j in range(T):
        ok = O["cl"][:, j] <= 1
        groups = ([np.where(ok & (O["ci"] == ci))[0] for ci in range(len(P.names))] if mode == "per_country"
                  else [np.where(ok)[0]])
        for ix in groups:
            if len(ix) == 0:
                continue
            Lc = np.array([P.C[P.names[c]]["L"] for c in O["ci"][ix]], float)
            if mode == "per_country":
                iss, res = O["o"][ix].astype(float), O["o"][ix] + (j + 1.0)
            else:
                iss, res = O["o"][ix] / Lc, (O["o"][ix] + j + 1.0) / Lc
            out = ev.aci_run(dict(issue=iss, resolve=res, y=O["y"][ix, j], mu=yhat[ix, j], sig=sig[ix, j]), a)
            kind[ix, j], q[ix, j], miss[ix, j] = out["kind"], out["q"], out["miss"]
    return kind, q, miss


def interval_summary(store, O, mode_key, a):
    """store: arm -> dict(kind,q,miss,yhat,sig) for (mode, alpha). Declared infinite-interval rule:
    infinite counted as covered in `coverage_incl_infinite`, excluded in `coverage_finite_only`; the
    interval score and coverage on the COMMON finite set (finite for every arm) compare arms fairly."""
    scored = (O["cl"] <= 1) & O["test"][:, None]
    arms = list(store)
    common = scored.copy()
    for k in arms:
        common &= (store[k]["kind"] == "finite")
    out = {}
    for k in arms:
        s = store[k]
        kd = s["kind"]
        n = max(int(scored.sum()), 1)
        fin = scored & (kd == "finite")
        half = np.where(fin, s["q"] * s["sig"], 0.0)
        lo, hi, y = s["yhat"] - half, s["yhat"] + half, O["y"]
        is_ = (hi - lo) + 2 / a * np.maximum(lo - y, 0) + 2 / a * np.maximum(y - hi, 0)
        out[k] = dict(
            nominal=1 - a, n_scored=int(scored.sum()),
            coverage_incl_infinite=float(1 - s["miss"][scored].mean()),
            coverage_finite_only=float(1 - s["miss"][fin].mean()) if fin.any() else None,
            frac_infinite=float(np.isin(kd[scored], ["inf_alpha", "inf_memory"]).mean()),
            frac_inf_memory=float((kd[scored] == "inf_memory").mean()),
            frac_inf_alpha=float((kd[scored] == "inf_alpha").mean()),
            frac_empty=float((kd[scored] == "empty").mean()),
            n_common_finite=int(common.sum()),
            interval_score_common_finite=float(is_[common].mean()) if common.any() else None,
            coverage_common_finite=float(1 - s["miss"][common].mean()) if common.any() else None,
            interval_score_own_finite=float(is_[fin].mean()) if fin.any() else None)
    return out


def hscale(yhat, sig, O, P):
    """Horizon-dependent spread rescaling s_h estimated on calibration origins only (outcomes resolved
    before the test start)."""
    lte = np.array([P.C[P.names[c]]["lte"] for c in O["ci"]])
    s = np.ones(T)
    for j in range(T):
        m = (~O["test"]) & (O["cl"][:, j] <= 1) & (O["o"] + j < lte)
        if m.sum() >= 5:
            z = (O["y"][m, j] - yhat[m, j]) / sig[m, j]
            s[j] = math.sqrt(float(np.mean(z ** 2)))
    return s


def run(scen, args, log):
    data_dir = HERE / "generated_v2"
    P = ev.Prep(ev.load_panel(data_dir / f"{scen}_panel.csv"))
    W = P.train_windows()
    O = P.origins()
    sf = P.sigma_fr_pct / P.ysd
    m_arms = mo.build_matched_arms(ph_hidden=args.width)
    widths = {"ph": args.width, "a": m_arms["a"].core.net[0].out_features,
              "b": (m_arms["b"].core.f_layers[0].out_features,) * 2}
    jobs = []
    for ai, (arm, (kind, kw)) in enumerate(ARMS2.items()):
        for e in range(args.members):
            jobs.append(dict(tag=(arm, e), kind=kind, width=widths[kind], single=False, sigma_fr_std=sf, S=args.S, kw=kw,
                             seed=args.seed + 1000 * ai + 17 * e + 31 * SCENARIOS.index(scen),
                             windows=W, epochs=args.epochs, batch=128, lr=4e-3, train_tol=1e-7))
    counts = {arm: ev.build_model(k, widths[k], False, sf, args.S, **kw).n_params() for arm, (k, kw) in ARMS2.items()}
    ref = counts["ph_class"]
    assert all(abs(v - ref) / ref <= 0.05 for v in counts.values()), counts
    log(f"[{scen}] {len(O['o'])} origins ({int(O['test'].sum())} test), {W['hy'].shape[0]} windows, params {counts}; "
        f"training {len(jobs)} members, S={args.S}, epochs={args.epochs}")
    t0 = time.time()
    with cf.ProcessPoolExecutor(max_workers=min(args.workers, len(jobs)), mp_context=mp.get_context("spawn")) as ex:
        res = list(ex.map(ev.train_member, jobs))
    train_wall = time.time() - t0
    log(f"[{scen}] training done in {train_wall:.0f}s wall")
    by_arm = {}
    for j, r in zip(jobs, res):
        by_arm.setdefault(j["tag"][0], []).append((j, r))
    torch.set_num_threads(2)
    out = dict(param_counts=counts, widths={k: list(v) if isinstance(v, tuple) else v for k, v in widths.items()},
               n_origins=int(len(O["o"])), n_test_origins=int(O["test"].sum()), train_seconds_wall=train_wall,
               sigma_fr_pct=P.sigma_fr_pct, ysd_pct=P.ysd, arms={})
    nets_by, preds, store = {}, {}, {}
    per_country = {}
    for arm, lst in by_arm.items():
        nets = [ev.load_member(j, r["state"]) for j, r in lst]
        for n in nets:
            if hasattr(n.core, "tol"):
                n.core.tol, n.core.max_iter = 1e-10, 60
        yh_std, _, _ = ev.forecast(nets, O["hy"], O["hw"], O["wl"])
        yh_pct = yh_std.numpy() * P.ysd + O["ymu"][None, :, None]
        yhat, var_ens = yh_pct.mean(0), yh_pct.var(0)
        sig_cls = np.mean([n.sigmas().detach().numpy() for n in nets], 0) * P.ysd
        sig, dens = ev.point_and_density(yhat, var_ens, sig_cls, O, P)
        s_h = hscale(yhat, sig, O, P)
        _, dens_h = ev.point_and_density(yhat, var_ens * 0 + (sig ** 2 * s_h[None, :] ** 2 - sig_cls[O["cl"]] ** 2).clip(min=0) * 0, sig_cls * 0 + 0, O, P) if False else (None, None)
        sig_h = sig * s_h[None, :]
        ok = (O["cl"] <= 1) & O["test"][:, None]
        crps_h = ev.gaussian_crps(O["y"], yhat, sig_h)
        z = np.abs(O["y"] - yhat) / sig_h
        pc = mase_country(yhat, O, P)
        members_mase = [band(mase_country(yh_pct[e], O, P)) for e in range(len(nets))]
        d = dict(mase_by_h=np.nanmean(pc, 0).tolist(), mase_h6_12=band(pc), mase_h1_12=float(np.nanmean(np.nanmean(pc, 0))),
                 mase_h6_12_by_member=members_mase, mase_h6_12_by_country=np.nanmean(pc[:, 5:], 1).tolist(),
                 sigma_class_pct=dict(native=float(sig_cls[0]), first_release=float(sig_cls[1]), interpolated=float(sig_cls[2])),
                 horizon_scale=s_h.tolist(), crps_hscaled=float(crps_h[ok].mean()),
                 gaussian_cov80_hscaled=float((z[ok] <= 1.2816).mean()), gaussian_cov95_hscaled=float((z[ok] <= 1.96).mean()),
                 **dens)
        d["training"] = dict(final_loss=[r["log"]["loss"][-1] for _, r in lst], first_loss=[r["log"]["loss"][0] for _, r in lst],
                             nonfinite_steps=[r["log"]["nonfinite"] for _, r in lst],
                             max_grad_norm=[r["log"]["max_grad"] for _, r in lst], seconds=[r["log"]["seconds"] for _, r in lst])
        if arm.startswith("b_"):
            d["kappa"] = [float(n.core.kappa()) for n in nets]
        out["arms"][arm] = d
        per_country[arm] = pc
        nets_by[arm] = nets
        preds[arm] = (yhat, sig)
        for mode in ("per_country", "pooled"):
            for a in ev.ALPHAS:
                kd, q, ms = interval_items(yhat, sig, O, P, mode, a)
                store.setdefault((mode, a), {})[arm] = dict(kind=kd, q=q, miss=ms, yhat=yhat, sig=sig)
        log(f"[{scen}] {arm}: MASE6-12={d['mase_h6_12']:.3f} (members {np.round(members_mase, 3).tolist()}) CRPS={d['crps_mean']:.3f}")
    out["intervals"] = {f"{mode}_alpha_{a}": interval_summary(st, O, mode, a) for (mode, a), st in store.items()}
    # non-ML baselines (mandatory)
    tr = [P.C[n]["y_obs"][:P.C[n]["ltr"]] for n in P.names]
    coef = mo.fit_ar(tr, 6)
    for nm, f in (("naive", mo.naive_forecast(O["last"], T)), ("ar6", mo.ar_forecast(O["hist"], O["ymu"], coef, T))):
        pc = mase_country(f, O, P)
        out["arms"][nm] = dict(mase_by_h=np.nanmean(pc, 0).tolist(), mase_h6_12=band(pc),
                               mase_h1_12=float(np.nanmean(np.nanmean(pc, 0))), mase_h6_12_by_country=np.nanmean(pc[:, 5:], 1).tolist())
        per_country[nm] = pc
    # paired differences over countries (pH minus comparator), h=6-12
    ph_c = np.nanmean(per_country["ph_class"][:, 5:], 1)
    out["paired_vs_ph"] = {}
    for k, pc in per_country.items():
        if k == "ph_class":
            continue
        dlt = ph_c - np.nanmean(pc[:, 5:], 1)
        out["paired_vs_ph"][k] = dict(mean_diff=float(np.nanmean(dlt)), se=float(np.nanstd(dlt, ddof=1) / math.sqrt(np.isfinite(dlt).sum())),
                                      n_countries_ph_better=int((dlt < 0).sum()))
    # port analysis, solver diagnostics
    nets = nets_by["ph_class"]
    pa = ev.ph_analysis(nets, O, P, log)
    truth = None
    if scen != "neg_on":
        man = json.load(open(data_dir / "manifest.json"))["truth"][scen]
        truth = dict(all_months=np.mean([man[n]["mean_abs_port_power"] for n in P.names], 0),
                     test_months=np.mean([man[n]["mean_abs_port_power_test"] for n in P.names], 0))
        pi, sh = np.array(pa["pooled_mean_Pi_by_driver"]), np.array(pa["pooled_mean_abs_shapley"])
        pa["truth_realized_power_all"] = truth["all_months"].tolist()
        pa["truth_realized_power_test"] = truth["test_months"].tolist()
        pa["truth_realized_rank_test"] = (np.argsort(-truth["test_months"]) + 1).tolist()
        pa["spearman_Pi_vs_realized_test"] = ev.spearman(pi, truth["test_months"])
        pa["spearman_shapley_vs_realized_test"] = ev.spearman(sh, truth["test_months"])
        pa["Pi_top_matches_realized_top"] = bool(np.argmax(pi) == np.argmax(truth["test_months"]))
        pa["shapley_top_matches_realized_top"] = bool(np.argmax(sh) == np.argmax(truth["test_months"]))
    pi = np.array(pa["pooled_mean_Pi_by_driver"])
    pa["Pi_over_null_driver4"] = (pi / max(pi[3], 1e-12)).tolist()
    out["ph_analysis"] = pa
    tst = np.where(O["test"])[0]
    _, _, dg = ev.forecast(nets, O["hy"][tst], O["hw"][tst], O["wl"][tst], collect=True)
    allg = [x for per in dg for x in per]
    ratios = [x["ratio"] for x in allg if x["ratio"] == x["ratio"]]
    sv = dict(S=nets[0].S, max_residual=max(x["res"] for x in allg), min_converged_frac=min(x["conv"] for x in allg),
              max_iters=max(x["iters"] for x in allg), max_contraction_ratio=max(ratios) if ratios else None,
              fallback_freq=sum(x["fb"] for x in allg) / sum(x["n"] for x in allg), max_balance_err=max(x["bal"] for x in allg))
    sv["gate_pass"] = bool(sv["min_converged_frac"] == 1.0 and sv["max_residual"] < 1e-8 and (sv["max_contraction_ratio"] or 0) < 0.5)
    out["solver_trained_S"] = sv
    out["solver_study"] = ev.solver_study(nets, O, P)
    out["bounds_check_member0"] = nets[0].core.bounds(3.0)
    return out


def jsonable(o):
    return ev.jsonable(o)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=20261211)
    ap.add_argument("--epochs", type=int, default=250)
    ap.add_argument("--members", type=int, default=2)
    ap.add_argument("--width", type=int, default=16)
    ap.add_argument("--S", type=int, default=4)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--scenario", choices=SCENARIOS)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--output", type=Path, default=HERE / "results_v2")
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.all:
        t0 = time.time()
        subprocess.run([sys.executable, "-B", str(HERE / "generate_v2.py"), "--seed", str(args.seed)], check=True,
                       stdout=subprocess.DEVNULL)
        procs = [subprocess.Popen([sys.executable, str(Path(__file__)), "--scenario", s, "--seed", str(args.seed),
                                   "--epochs", str(args.epochs), "--members", str(args.members), "--width", str(args.width),
                                   "--S", str(args.S), "--workers", str(args.workers), "--output", str(args.output)])
                 for s in SCENARIOS]
        codes = [p.wait() for p in procs]
        merged = {s: json.load(open(args.output / f"{s}.json")) for s in SCENARIOS if (args.output / f"{s}.json").exists()}
        merged["meta"] = dict(seed=args.seed, epochs=args.epochs, members=args.members, S=args.S, width=args.width,
                              torch=torch.__version__, numpy=np.__version__, exit_codes=codes, wall_seconds=time.time() - t0,
                              aci_gamma=ev.GAMMA, aci_window=ev.WINDOW, origin_step=ev.ORIGIN_STEP)
        (args.output / "results_v2.json").write_text(json.dumps(merged, indent=1, sort_keys=True) + "\n")
        with open(args.output / "run_log_v2.txt", "w") as fh:
            for s in SCENARIOS:
                p = args.output / f"{s}.log"
                if p.exists():
                    fh.write(p.read_text())
            fh.write(f"total wall {time.time() - t0:.1f}s; exit codes {codes}\n")
        print(f"total wall {time.time() - t0:.1f}s; exit codes {codes}")
        return
    torch.set_num_threads(2)
    logf = open(args.output / f"{args.scenario}.log", "w")
    t_start = time.time()

    def log(msg):
        line = f"[{time.time() - t_start:7.1f}s] {msg}"
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    res = run(args.scenario, args, log)
    (args.output / f"{args.scenario}.json").write_text(json.dumps(jsonable(res), indent=1, sort_keys=True) + "\n")
    log(f"done in {time.time() - t_start:.1f}s")


if __name__ == "__main__":
    main()
