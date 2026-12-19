"""Synthetic gate driven by forecast discrepancies after release of the hiring flow."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
import pilot as base
from cost_uncertainty import correct

SEEDS = dict(train=614101, fit=614107, validation=614111, test=614117, challenge_fixture=700151)
ARMS = ("interval","smooth","placebo","constant")
STEPS = (.25,.75,1.)
OFF = dict(feature=-1, below=True, cut=0., step=0.)


def episodes(split,count):
    rng = np.random.default_rng(SEEDS[split])
    rows = []
    for n in range(count):
        start,rise,cost = rng.uniform(.1,.2),rng.uniform(.003,.012),rng.uniform(.18,.58)
        errors = rng.normal(size=(6,3))
        for mechanism,s in (("separations",.056),("hiring",.026)):
            regimes = ["constant","heterogeneous","feedback"]
            if split in ("test","challenge_fixture"):
                regimes.append("reversal")
            for regime in regimes:
                eid = f"{split}-{rng.integers(2**62):x}"
                old,u = start,start+rise
                last_i = s*(1-old)
                last_o = last_i-rise
                last_v = -np.log1p(-last_o/old)/base.A
                for block,(ei,eo,ev) in enumerate(errors):
                    if regime=="reversal":
                        v,w = (.42,.025) if mechanism=="separations" else (.025,.42)
                    else:
                        v,w = base.decisions(u,s,.32 if regime=="constant" else cost,regime,mechanism)
                    mid = base.transition(u,s,v)[2]
                    i,o,end = base.transition(mid,s,w)
                    for view in ("rate_only","lagged_flows","noisy_vacancies"):
                        f,k = view=="lagged_flows",view=="noisy_vacancies"
                        x = [u,old,np.clip(last_i+.003*ei,0,1-old)*f,np.clip(last_o+.003*eo,0,old)*f,
                             np.clip(last_v+.035*ev,0,1)*k,int(f),int(k)]
                        rows.append(dict(episode=eid,family=n,origin=2+2*block,view=view,
                                         regime=regime,mechanism=mechanism,x=x,y=end))
                    old,u,last_i,last_o,last_v = mid,end,i,o,w
    return rows


def history(rows,shadow):
    keys = [(r["episode"],r["view"],r["origin"]) for r in rows]
    archive = dict(zip(keys,shadow,strict=True))
    if len(archive)!=len(keys):
        raise ValueError("duplicate episode/view/origin")
    features = np.full((len(rows),3),np.nan)
    for j,((episode,view,t),r) in enumerate(zip(keys,rows)):
        previous = archive.get((episode,view,t-2))
        if previous is not None and r["x"][5]:
            features[j] = np.abs(previous-r["x"][3])
    return features


def active(features,rule):
    eligible = np.isfinite(features).all(axis=1)
    if not rule["step"]:
        return np.zeros(len(features),dtype=bool)
    j = rule["feature"]
    if j<0:
        return eligible
    return eligible & ((features[:,j]<=rule["cut"]) if rule["below"] else (features[:,j]>rule["cut"]))


def forecasts(rows,nets):
    raw = np.mean([m.predict(rows) for m in nets],axis=0)
    alternatives = {}
    for arm in ("interval","smooth","placebo"):
        for step in STEPS:
            alternatives[arm,step] = np.mean([correct(m,rows,arm,step)[0] for m in nets],axis=0)
    shadow = np.column_stack([raw[:,2], alternatives["interval",1.][:,2], alternatives["smooth",1.][:,2]])
    return history(rows,shadow),raw,alternatives


def apply(data,arm,rule):
    features,raw,alt = data
    mask = active(features,rule)
    p = raw.copy()
    if rule["step"]:
        p[mask] = alt["interval" if arm=="constant" else arm,rule["step"]][mask]
    return p[:,0],mask


def tune(rows,data,arm):
    f = data[0]
    finite = f[np.isfinite(f).all(axis=1)]
    y = np.array([r['y'] for r in rows])
    rules = [OFF]
    for step in STEPS:
        rules.append(dict(OFF,step=step))
        if arm!="constant":
            for j in range(f.shape[1]):
                for cut in np.quantile(finite[:,j],[.25,.5,.75]):
                    for below in (True,False):
                        rules.append(dict(feature=j,below=below,cut=float(cut),step=step))
    return min(rules,key=lambda rule:np.abs(apply(data,arm,rule)[0]-y).mean())


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    train,fit,val = (episodes(s,n) for s,n in [("train",48),("fit",32),("validation",24)])
    nets = [base.Net(train,seed).fit(train,"accounting",0.) for seed in (31,47,59)]
    fd,vd = forecasts(fit,nets),forecasts(val,nets)
    vy = np.array([r["y"] for r in val])
    baseline = np.abs(vd[1][:,0]-vy).mean()
    rules = {}
    fits = {}
    for arm in ARMS:
        proposed = tune(fit,fd,arm)
        val_loss = np.abs(apply(vd,arm,proposed)[0]-vy).mean()
        rules[arm] = proposed if val_loss<baseline else OFF
        fits[arm] = dict(proposed=proposed,validation_delta_pp=100*(val_loss-baseline))
    here = Path(__file__).parent
    receipt = dict(fitted=fits,deployed=rules,seeds=SEEDS,
                   hashes={k:hashlib.sha256((here/k).read_bytes()).hexdigest() for k in
                           ("flow_gate.py","FLOW_GATE_DESIGN.md","cost_uncertainty.py","pilot.py")})
    (out/"frozen-rules.json").write_text(json.dumps(receipt,indent=2)+"\n")
    test = episodes("test",72)
    td = forecasts(test,nets)
    y = np.array([r["y"] for r in test])
    pred = {"accounting": td[1][:,0]}
    masks = {}
    for arm in ARMS:
        pred[arm],masks[arm] = apply(td,arm,rules[arm])
    err = {a:100*np.abs(p-y) for a,p in pred.items()}
    eligible = np.isfinite(td[0]).all(axis=1)
    groups = {"all": np.ones(len(y),dtype=bool),"eligible":eligible}
    for r in ("constant","heterogeneous","feedback","reversal"):
        groups[r] = np.array([x["regime"]==r for x in test])
    summary = {}
    for g,m in groups.items():
        a = masks["interval"]&m
        d = err["interval"]-err["accounting"]
        summary[g] = dict(n=int(m.sum()),eligible=int((eligible&m).sum()),activated=int(a.sum()),
                          harmful=int((a&(d>1e-12)).sum()),helpful=int((a&(d< -1e-12)).sum()),
                          activated_delta_pp=float(d[a].mean()) if a.any() else None,
                          mae_pp={k:float(e[m].mean()) for k,e in err.items()})
    families = np.array([r["family"] for r in test])
    ids = np.unique(families)
    draws = np.random.default_rng(614131).integers(0,len(ids),(5000,len(ids)))
    contrasts = {}
    for a in ("accounting","smooth","placebo","constant"):
        d = err["interval"]-err[a]
        by = np.array([d[families==n].mean() for n in ids])
        contrasts[a] = [float(by.mean()),*np.quantile(by[draws].mean(1),[.025,.975]).tolist()]
    support = 0<masks["interval"].sum()<eligible.sum() and all(k[2]<0 for k in contrasts.values())
    result = dict(families=len(ids),groups=summary,interval_minus_control=contrasts,support=bool(support))
    (out/"scores.json").write_text(json.dumps(result,indent=2)+"\n")
    with (out/"predictions.csv").open("w") as f:
        w = csv.writer(f)
        fields = ["family","episode","view","origin","regime","mechanism","y"]
        w.writerow([*fields,"eligible",*pred,*[f"{a}_on" for a in ARMS]])
        for j,r in enumerate(test):
            w.writerow([*[r[k] for k in fields],int(eligible[j]),*[p[j] for p in pred.values()],
                        *[int(masks[a][j]) for a in ARMS]])
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",required=True,type=Path,help="fresh results directory")
    print(json.dumps(run(parser.parse_args().output)["groups"]["all"]))
