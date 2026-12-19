"""Synthetic-only test of uncertainty-aware Hamiltonian inclusion; see COST_UNCERTAINTY.md."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
import pilot as base

SEEDS = {"train":129101, "dev":129103, "test":129107}
CORRECTIONS = ("fixed", "smooth", "placebo", "interval")
STEPS = (0., .25, .75, 1.5)


def simulate(split, count):
    rng = np.random.default_rng(SEEDS[split])
    rows = []
    for n in range(count):
        start = rng.uniform(.10,.20)
        rise = rng.uniform(.003,.012)
        cost = rng.uniform(.18,.58)
        noise = rng.normal(0,.035,3)
        for mech,s in (("separations",.056),("hiring",.026)):
            for regime,rho in (("constant",.32),("heterogeneous",cost),("feedback",cost)):
                old,u = start,start+rise
                last_i = s*(1-old)
                last_o = last_i-rise
                last_v = -np.log1p(-last_o/old)/base.A
                for block in range(3):
                    v,w = base.decisions(u,s,rho,regime,mech)
                    m = base.transition(u,s,v)[2]
                    i,o,end = base.transition(m,s,w)
                    for view in ("rate_only","lagged_flows","noisy_vacancies"):
                        f = view=="lagged_flows"
                        k = view=="noisy_vacancies"
                        x = [u,old,last_i*f,last_o*f,np.clip(last_v+noise[block],0,1)*k,int(f),int(k)]
                        rows.append(dict(family=f"{split}-{n}",origin=2+2*block,view=view,
                                         mechanism=mech,regime=regime,x=x,y=end,future_flows=[i,o]))
                    old,u,last_i,last_o,last_v = m,end,i,o,w
    return rows


def consensus(action, benefit, low, high):
    """Nearest-to-zero gradient in the interval, exactly zero if it straddles zero."""
    return np.maximum(low*action-benefit,0) + np.minimum(high*action-benefit,0)


def correct(model, rows, arm, step):
    features,u = model.design(rows)
    q = 1/(1+np.exp(-np.clip(features@model.weights,-30,30)))
    s,v,t,w = (q*np.array([.12,1.,.12,1.])).T
    m = base.transition(u,s,v)[2]
    end = base.transition(m,t,w)[2]
    p1 = m+end*(np.exp(-base.A*w)-t)
    benefits = [p1*base.A*u*np.exp(-base.A*v), end*base.A*m*np.exp(-base.A*w)]
    if arm=="smooth":
        g,h = v-w,w-v
    else:
        if arm=="placebo":
            benefits.reverse()
        low,high = (base.RHO,base.RHO) if arm=="fixed" else (.15,.65)
        g,h = (consensus(a,b,low,high) for a,b in zip([v,w],benefits))
    m = base.transition(u,s,np.clip(v-step*g,0,1))[2]
    i,o,end = base.transition(m,t,np.clip(w-step*h,0,1))
    return np.column_stack((end,i,o)),np.mean(np.column_stack((g==0,h==0)))


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    train,dev = simulate("train",48),simulate("dev",24)
    dev_y = np.array([r["y"] for r in dev])
    def mae(x):
        return np.abs(x[:,0]-dev_y).mean()
    models = {a:[] for a in ("accounting","generic","pmp")}
    choices = {}
    for seed in (31,47,59):
        for arm,nets in models.items():
            strengths = (0.,) if arm=="accounting" else (.1,1.)
            candidates = [(base.Net(train,seed).fit(train,arm,s),s) for s in strengths]
            net,strength = min(candidates,key=lambda item:mae(item[0].predict(dev)))
            nets.append(net)
            choices[f"{arm}-{seed}"] = strength

    def corrected(rows, arm, step):
        batches = [correct(m,rows,arm,step) for m in models["accounting"]]
        return np.mean([p for p,_ in batches],axis=0), np.mean([z for _,z in batches])
    steps = {}
    dev_grid = {}
    for arm in CORRECTIONS:
        losses = [float(100*mae(corrected(dev,arm,step)[0])) for step in STEPS]
        dev_grid[arm] = losses
        steps[arm] = STEPS[int(np.argmin(losses))]
    here = Path(__file__).parent
    receipt = dict(seeds=SEEDS,steps=steps,dev_mae_pp=dev_grid,training_strengths=choices,
                   sha256={p:hashlib.sha256((here/p).read_bytes()).hexdigest()
                           for p in ("COST_UNCERTAINTY.md","cost_uncertainty.py","pilot.py")})
    (out/"frozen-development.json").write_text(json.dumps(receipt,indent=2)+"\n")

    test = simulate("test",48)
    preds = {a:np.mean([m.predict(test) for m in nets],axis=0) for a,nets in models.items()}
    gates = {}
    for a in CORRECTIONS:
        preds[a],gates[a] = corrected(test,a,steps[a])
        preds[a+"_unit"] = corrected(test,a,1.)[0]
    truth = np.array([[r["y"],*r["future_flows"]] for r in test])
    errors = {a:100*np.abs(p-truth) for a,p in preds.items()}
    summary = {}
    for key in ("all","regime","view"):
        for val in (["all"] if key=="all" else sorted({r[key] for r in test})):
            mask = np.array([key=="all" or r[key]==val for r in test])
            summary[val] = {a:e[mask].mean(0).tolist() for a,e in errors.items()}

    ids = np.array([r["family"] for r in test])
    families = sorted(set(ids))
    resample = np.random.default_rng(7401).integers(0,len(families),(5000,len(families)))
    diffs = {}
    for a in ("accounting","smooth","generic","placebo","fixed","pmp"):
        d = errors["interval"][:,0]-errors[a][:,0]
        family = np.array([d[ids==f].mean() for f in families])
        diffs[a] = [float(family.mean()),*np.quantile(family[resample].mean(1),[.025,.975]).tolist()]
    support = steps["interval"]>0 and all(diffs[a][2]<0 for a in ("accounting","smooth","generic","placebo"))
    result = dict(families=len(families),rows=len(test),metrics=["rate_mae_pp","inflow_mae_pp","outflow_mae_pp"],
                  mae=summary,interval_minus_control_pp=diffs,zero_gradient_fraction=gates,
                  inclusion_supported=support,improved_hamiltonian=support and all(diffs[a][2]<0 for a in ("fixed","pmp")))
    (out/"scores.json").write_text(json.dumps(result,indent=2)+"\n")
    with (out/"paired-errors.csv").open("w") as stream:
        w = csv.writer(stream)
        w.writerow(["family","origin","mechanism","regime","view",*errors])
        for j,r in enumerate(test):
            w.writerow([*[r[k] for k in ("family","origin","mechanism","regime","view")],
                        *[errors[a][j,0] for a in errors]])
    return result


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",required=True,type=Path,help="new output directory")
    args = parser.parse_args()
    print(json.dumps(run(args.output)["interval_minus_control_pp"]))
