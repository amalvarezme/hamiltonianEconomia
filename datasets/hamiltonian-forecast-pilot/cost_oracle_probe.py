"""Mechanism diagnostic only: exact synthetic hazards and noisy actions, independent of forecast test."""
import json
import numpy as np
from cost_uncertainty import base, consensus


def probe():
    rng = np.random.default_rng(917507)
    records = {}
    for _ in range(300):
        u,s,rho = rng.uniform(.08,.26),rng.uniform(.02,.065),rng.uniform(.18,.58)
        noise = rng.normal(0,.035,2)
        for regime in ("optimal","feedback"):
            mech = "hiring" if s<.0425 else "separations"
            v,w = base.decisions(u,s,rho,regime,mech)
            target = base.transition(base.transition(u,s,v)[2],s,w)[2]
            v0,w0 = np.clip(np.array([v,w])+noise,0,1)
            mid = base.transition(u,s,v0)[2]
            end = base.transition(mid,s,w0)[2]
            b1 = (mid+end*(np.exp(-base.A*w0)-s))*base.A*u*np.exp(-base.A*v0)
            b2 = end*base.A*mid*np.exp(-base.A*w0)
            for arm,bounds in (("unchanged",None),("fixed",(.32,.32)),("interval",(.15,.65)),("generator_cost_draw",(rho,rho))):
                v1,w1 = v0,w0
                if bounds:
                    v1,w1 = np.clip([v0-consensus(v0,b1,*bounds),w0-consensus(w0,b2,*bounds)],0,1)
                estimate = base.transition(base.transition(u,s,v1)[2],s,w1)[2]
                records.setdefault((regime,arm),[]).append(abs(estimate-target)*100)
    return {regime:{arm:float(np.mean(values)) for (r,arm),values in records.items() if r==regime}
            for regime in ("optimal","feedback")}


if __name__=="__main__":
    print(json.dumps(probe(),indent=2))
