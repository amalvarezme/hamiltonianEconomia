"""Frozen synthetic action-measurement stress test; see measurement-stress/DESIGN.md."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import numpy as np
import compatibility as c
import pilot as base

COSTS=np.linspace(.15,.65,51)
ACTIONS=np.linspace(0,1,49)
MODES=("reference","noise","coverage","missing","late","reconciled","joint")
ARMS=("hamiltonian","inverse_dp")


def solutions(u,s):
    m=base.transition(u,s,ACTIONS)[2]
    e=base.transition(m[:,None],s,ACTIONS[None,:])[2]
    # Bellman: solve last action conditional on every first action and cost.
    stage=e[None,:,:]**2+COSTS[:,None,None]*ACTIONS[None,None,:]**2
    last=np.argmin(stage,axis=2)
    first=np.argmin(stage.min(axis=2)+m[None,:]**2+COSTS[:,None]*ACTIONS[None,:]**2,axis=1)
    return np.column_stack((ACTIONS[first],ACTIONS[last[np.arange(len(COSTS)),first]]))


def observe(acts,z,keep,delay,mode):
    if mode not in MODES:
        raise ValueError("unknown scenario")
    sd=.05 if mode in ("noise","joint") else .012
    coverage=.6 if mode in ("coverage","joint") else 1.
    observed=np.clip(coverage*acts+sd*z,0,1)
    if mode in ("missing","joint"):
        observed[keep<.30]=np.nan
    if mode in ("late","joint"):
        observed[delay<.5,1]=np.nan
    return observed,np.isfinite(observed).all(axis=1)


def profiles(states,obs,keep,dp):
    if keep.sum()<2:
        return dict.fromkeys(ARMS)
    paths=np.column_stack((states[keep],obs[keep]))
    z,b=c.terms(paths,"hamiltonian")
    h=np.abs(base.residual(z,COSTS[:,None]*z-b)).max(axis=1)
    d=np.abs(dp[keep]-obs[keep,None,:]).max(axis=(0,2))
    return dict(hamiltonian=h,inverse_dp=d)


def label(profile,tau):
    if profile is None:
        return "insufficient"
    allowed=COSTS[profile<=tau]
    if len(allowed)==0:
        return "rejected"
    return "wide" if allowed[-1]-allowed[0]>.25+1e-12 else "narrow"


def family(rng,calibration):
    rho=rng.uniform(.18,.58)
    states=rng.uniform([.08,.02],[.26,.065],(4,2))
    acts=np.array([base.decisions(u,s,rho,"optimal","") for u,s in states])
    policies={"optimal":acts}
    if not calibration:
        policies.update(swapped=acts[:,::-1],feedback=np.repeat(np.where(states[:,1]>.0425,.42,.025)[:,None],2,axis=1))
    dp=np.array([solutions(u,s) for u,s in states])
    z,keep,delay=rng.normal(size=(4,2)),rng.random((4,2)),rng.random(4)
    for policy,actions in policies.items():
        for mode in MODES:
            observations,mask=observe(actions,z,keep,delay,mode)
            yield policy,mode,int(mask.sum()),profiles(states,observations,mask,dp)


def calibrate():
    rng=np.random.default_rng(330161)
    samples={m:{a:[] for a in ARMS} for m in MODES}
    for _ in range(160):
        for _,m,_,scores in family(rng,True):
            for a,p in scores.items():
                if p is not None:
                    samples[m][a].append(float(p.min()))
    thresholds={}
    for m,by_arm in samples.items():
        thresholds[m]={}
        for a,S in by_arm.items():
            rank=math.ceil(.95*(len(S)+1))
            if rank>len(S):
                raise ValueError("insufficient calibration support")
            thresholds[m][a]=dict(n=len(S),rank=rank,tau=sorted(S)[rank-1])
    return thresholds


def summarize(rows):
    summary=[]; reference={}
    for f,m,r,a,k,reg,v in rows:
        if m=="reference" and reg=="reference" and r=="optimal":
            reference[f,a]=v
    for mode in MODES:
        for arm in ARMS:
            for reg in ("reference","adapted"):
                ms=[x for x in rows if x[1]==mode and x[3]==arm and x[5]==reg]
                pos=[x for x in ms if x[2]=="optimal"]
                eligible=sum(x[-1]!="insufficient" for x in pos)
                result=dict(mode=mode,arm=arm,threshold=reg,n=len(pos),eligible=eligible)
                for policy in ("optimal","swapped","feedback"):
                    s=[x[-1] for x in ms if x[2]==policy]
                    for lab in ("rejected","insufficient","wide","narrow"):
                        result[policy+"_"+lab]=s.count(lab)
                result["new_false_rejections"]=sum(x[-1]=="rejected" and reference[x[0],arm]!="rejected" for x in pos)
                result["recovered_false_rejections"]=sum(x[-1] in ("narrow","wide") and reference[x[0],arm]=="rejected" for x in pos)
                summary.append(result)
    return summary


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    lock=calibrate()
    here=Path(__file__).parent
    receipt={"thresholds":lock,"hashes":{p:hashlib.sha256((here/p).read_bytes()).hexdigest() for p in
             ("measurement_stress.py","measurement-stress/DESIGN.md","compatibility.py","pilot.py")}}
    c.dump(out/"pretest-lock.json",receipt)
    rng=np.random.default_rng(330241); rows=[]
    for f in range(240):
        for policy,m,k,scores in family(rng,False):
            for arm,p in scores.items():
                for reg,key in (("reference","reference"),("adapted",m)):
                    rows.append((f,m,policy,arm,k,reg,label(p,lock[key][arm]["tau"])))
    with (out/"paired.csv").open("w") as stream:
        w=csv.writer(stream);w.writerow(["family","view","policy","arm","complete_paths","calibration","decision"]);w.writerows(rows)
    summary=summarize(rows)
    joint=next(x for x in summary if (x["mode"],x["arm"],x["threshold"])==("joint","hamiltonian","adapted"))
    ok=joint["eligible"]>=.7*240 and joint["optimal_rejected"]<=.1*joint["eligible"] and min(joint["swapped_rejected"],joint["feedback_rejected"])>=.7*240
    c.dump(out/"summary.json",dict(joint_transfer_pass=ok,conditions=summary))
    return ok


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output",type=Path,required=True,help="fresh output directory")
    print("Joint measurement transfer:",run(cli.parse_args().output))
