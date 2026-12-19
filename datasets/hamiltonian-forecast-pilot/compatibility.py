"""Invert projected Hamiltonian restrictions without assuming an interior solution."""
import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pilot as base

ARMS = ("hamiltonian","myopic")
DOMAIN = (.15,.65)
LABELS = ("incompatible","inconclusive","not_rejected_informative")


def one_step(u,s,rho):
    after = base.transition(u,s,base.GRID)[2]
    return base.GRID[np.argmin(rho*base.GRID**2 + after**2)]


def family(rng,all_regimes):
    rho = rng.uniform(.18,.58)
    regimes = ["optimal","replay","flat","feedback","swapped","myopic"] if all_regimes else ["optimal"]
    paths = {r:[] for r in regimes}
    for _ in range(4):
        u,s = rng.uniform(.08,.26),rng.uniform(.02,.065)
        v,w = base.decisions(u,s,rho,"optimal","")
        noise = rng.normal(0,.012,2)
        choices = {"optimal":(v,w)}
        if all_regimes:
            v0 = one_step(u,s,rho)
            fixed = .42 if s>.0425 else .025
            choices.update(replay=(v,w),flat=(0,0),feedback=(fixed,fixed),
                           swapped=(w,v),myopic=(v0,one_step(base.transition(u,s,v0)[2],s,rho)))
        for r,(x,y) in choices.items():
            paths[r].append([0.,0.,0.,0.] if r=="flat" else [u,s,*np.clip([x+noise[0],y+noise[1]],0,1)])
    return {r:np.array(rows) for r,rows in paths.items()}, rho


def terms(paths,arm):
    if arm not in ARMS:
        raise ValueError("unknown diagnostic")
    u,s,v,w = np.asarray(paths).T
    m = base.transition(u,s,v)[2]
    end = base.transition(m,s,w)[2]
    p1 = m if arm=="myopic" else m+end*(np.exp(-base.A*w)-s)
    return np.r_[v,w],np.r_[p1*base.A*u*np.exp(-base.A*v),end*base.A*m*np.exp(-base.A*w)]


def invert(z,b,tau):
    lo,hi = DOMAIN
    for action,benefit in zip(z,b,strict=True):
        # Lower bound on gradient if the upper projection endpoint is out of reach.
        if action < 1-tau:
            if action==0:
                if benefit>tau:
                    return None
            else:
                lo = max(lo,(benefit-tau)/action)
        if action>tau:
            hi = min(hi,(benefit+tau)/action)
        if lo>hi:
            return None
    return float(lo),float(hi)


def classify(bounds):
    if bounds is None:
        return LABELS[0]
    return LABELS[1] if bounds[1]-bounds[0]>.25 else LABELS[2]


def calibrate():
    rng = np.random.default_rng(850021)
    scores = {a:[] for a in ARMS}
    for _ in range(120):
        paths,rho = family(rng,False)
        for a in ARMS:
            z,b = terms(paths["optimal"],a)
            scores[a].append(float(np.max(np.abs(base.residual(z,rho*z-b)))))
    rank = math.ceil(.95*121)
    return {a:sorted(values)[rank-1] for a,values in scores.items()}


def diagnose(observations,thresholds):
    result = {}
    for key,paths in observations.items():
        result[key] = {arm:invert(*terms(paths,arm),thresholds[arm]) for arm in ARMS}
    return result


def dump(path,payload):
    path.write_text(json.dumps(payload,sort_keys=True,indent=2,allow_nan=False)+"\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    here = Path(__file__).parent
    thresholds = calibrate()
    dump(out/"frozen-calibration.json",dict(thresholds=thresholds,rank=115,n=120,
         sha256={p:digest(here/p) for p in ("COMPATIBILITY_DESIGN.md","compatibility.py","pilot.py")}))
    rng = np.random.default_rng(850027)
    codes = np.random.default_rng(850029).permutation(1200)
    observations,truth = {},{}
    for i in range(200):
        variants,rho = family(rng,True)
        for r,paths in variants.items():
            key = str(int(codes[len(truth)]))
            observations[key] = paths
            truth[key] = (i,r,rho if r=="optimal" else None)
    # No regime, cost or family metadata enters the diagnostic.
    estimates = diagnose(observations,thresholds)
    dump(out/"blinded-intervals.json",estimates)
    lock = digest(out/"blinded-intervals.json")
    dump(out/"scoring-lock.json",dict(intervals_sha256=lock,calibration_sha256=digest(out/"frozen-calibration.json")))
    batched = json.loads((out/"blinded-intervals.json").read_text())
    groups, paired, replay = {},{},{}
    with (out/"scored.csv").open("w") as stream:
        writer = csv.writer(stream)
        writer.writerow(["id","family","regime","arm","label","lower","upper","planted_cost_if_optimal"])
        for key,arms in batched.items():
            i,r,rho = truth[key]
            if r in ("replay","optimal"):
                replay[i,r] = arms
            for a,interval in arms.items():
                label = classify(interval)
                row = groups.setdefault(r,{}).setdefault(a,Counter(dict.fromkeys(LABELS,0)))
                row[label]+=1
                if rho is not None:
                    row["planted_cost_in_set"]+=int(interval is not None and interval[0]<=rho<=interval[1])
                paired[i,r,a] = int(interval is None)
                writer.writerow([key,i,r,a,label,*(interval or ["",""]),rho])
    identical = all(replay[i,"replay"]==replay[i,"optimal"] for i in range(200))
    draws = np.random.default_rng(850037).integers(0,200,(5000,200))
    contrasts = {}
    for r in groups:
        d = np.array([paired[i,r,ARMS[0]]-paired[i,r,ARMS[1]] for i in range(200)])
        contrasts[r] = [d.mean(),*np.quantile(d[draws].mean(1),[.025,.975])]
    result = dict(n_families=200,groups=groups,identical_replays=identical,
                  rejection_difference_hamiltonian_minus_myopic=contrasts,
                  screen_pass=bool(groups["optimal"][ARMS[0]][LABELS[0]]<=20 and
                                   groups["feedback"][ARMS[0]][LABELS[0]]>=140 and identical and
                                   groups["flat"][ARMS[0]][LABELS[1]]==200))
    dump(out/"scores.json",result)
    return result


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output",required=True,type=Path,help="new directory, never overwritten")
    print(json.dumps(run(cli.parse_args().output)["groups"]))
