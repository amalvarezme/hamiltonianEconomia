"""Release-masked H2 research pilot. All shares are fractions of a unit labor force."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np

A = 2.
RHO = .32  # analyst's fixed working cost, never read from generator truth
SEEDS = {"train": 77129, "dev": 88147, "test": 99173}
ARMS = ("accounting", "generic", "pmp")
GRID = np.linspace(0., 1., 65)


def transition(u, s, v):
    i = s*(1-u)
    o = -u*np.expm1(-A*v)
    return i, o, u+i-o


def gradient(u, v, p):
    return RHO*v-p*A*u*np.exp(-A*v)


def residual(v, g):
    return v-np.clip(v-g, 0., 1.)


def decisions(u, s, rho, regime, mechanism):
    if regime == "feedback":
        v = .42 if mechanism == "separations" else .025
        return v, v
    # Independent brute-force finite-horizon optimizer, no PMP residual.
    u1 = transition(u,s,GRID[:,None])[2]
    u2 = transition(u1,s,GRID[None,:])[2]
    cost = rho*(GRID[:,None]**2+GRID[None,:]**2) + u1**2 + u2**2
    j,k = np.unravel_index(cost.argmin(), cost.shape)
    return GRID[j], GRID[k]


def make(split, families):
    rng = np.random.default_rng(SEEDS[split])
    rows = []
    for n in range(families):
        before = rng.uniform(.10,.20)
        rise = rng.uniform(.003,.012)
        level = before + rise
        rho = rng.uniform(.18,.58)
        proxy_noise = rng.normal(0,.035,3)
        for mech, quit_hazard in (("separations",.056),("hiring",.026)):
            inflow = quit_hazard*(1-before)
            outflow = inflow-rise
            effort = -np.log1p(-outflow/before)/A
            for regime in ("optimal","feedback"):
                u, previous = level, before
                last_i, last_o, last_v = inflow, outflow, effort
                for block in range(3):
                    origin = 2+2*block
                    s = quit_hazard
                    v1,v2 = decisions(u,s,rho,regime,mech)
                    _,_,mid = transition(u,s,v1)
                    i,o,end = transition(mid,s,v2)
                    for view in ("rate_only","lagged_flows","noisy_vacancies"):
                        flow = view == "lagged_flows"
                        vacancy = view == "noisy_vacancies"
                        # At t, rates through t-1 and past flows/proxy ending t-1
                        # have been released. y is the rate at t+1, released at t+2.
                        x = [u, previous, last_i if flow else 0., last_o if flow else 0.,
                             np.clip(last_v+proxy_noise[block],0,1) if vacancy else 0.,
                             float(flow),float(vacancy)]
                        rows.append(dict(family=f"{split}-{n}", mechanism=mech, regime=regime,
                                         view=view, origin=origin, target_time=origin+1,
                                         release=[origin,origin-1], x=x, y=end, future_flows=[i,o]))
                    previous,u,last_i,last_o,last_v = mid,end,i,o,v2
    return rows


def decode(z,u):
    q = 1/(1+np.exp(-np.clip(z,-30,30)))
    s,v,t,w = (q*np.array([.12,1.,.12,1.])).T
    _,_,m = transition(u,s,v)
    i,o,end = transition(m,t,w)
    # Eliminate co-states exactly via terminal and backward adjoint equations.
    p1 = m + end*(np.exp(-A*w)-t)
    h = residual(v,gradient(u,v,p1))**2 + residual(w,gradient(m,w,end))**2
    generic = (v-w)**2 + (s-t)**2
    return np.column_stack((end,i,o)), generic, h


class Net:
    """Shared fixed random tanh layer, learned four-head readout."""
    def __init__(self, training, seed):
        x = np.array([r["x"] for r in training])
        self.mu,self.sd = x.mean(0), np.maximum(x.std(0),.001)
        rng = np.random.default_rng(seed)
        self.hidden = rng.normal(0,.5,(x.shape[1],12))
        self.weights = rng.normal(0,.03,(13,4))
        self.weights[-1] = [-.8,-1.8,-.8,-1.8]

    def design(self, rows):
        x = np.array([r["x"] for r in rows])
        h = np.tanh(((x-self.mu)/self.sd) @ self.hidden)
        return np.column_stack((h,np.ones(len(x)))),x[:,0]

    def predict(self, rows):
        h,u = self.design(rows)
        return decode(h@self.weights,u)[0]

    def fit(self, rows, arm, strength):
        h,u = self.design(rows)
        y = np.array([r["y"] for r in rows])
        z = h@self.weights
        _,g,p = decode(z,u)
        initial_mse = np.mean((decode(z,u)[0][:,0]-y)**2)
        norm = max({"pmp":p.mean(),"generic":g.mean(),"accounting":1}[arm],1e-10)
        weight = strength*initial_mse/norm
        def loss(z):
            out,g,p = decode(z,u)
            return (out[:,0]-y)**2 + weight*({"pmp":p,"generic":g,"accounting":0}[arm])
        first,second = 0.,0.
        for step in range(1,101):
            z = h@self.weights
            ds = np.eye(4)*1e-4
            jac = np.column_stack([(loss(z+d)-loss(z-d))/2e-4 for d in ds])
            grad = h.T@jac/len(y)
            first = .9*first+.1*grad
            second = .999*second+.001*grad**2
            self.weights -= .025*(first/(1-.9**step))/(np.sqrt(second/(1-.999**step))+1e-8)
        return self


def flow_reference(train, rows):
    visible = [r["x"] for r in train if r["view"] == "lagged_flows"]
    rates = np.mean([(x[2]/(1-x[1]),x[3]/x[1]) for x in visible],axis=0)
    forecasts = []
    for row in rows:
        u,prev,i,o,_,mask,_ = row["x"]
        s,f = (i/(1-prev),o/prev) if mask else rates
        for _ in range(2):
            i,o = s*(1-u), f*u
            u += i-o
        forecasts.append([u,i,o])
    return np.array(forecasts)


def run(outdir):
    train,dev = make("train",48),make("dev",16)
    models = {}
    selected = {}
    for arm in ARMS:
        ensemble = []
        for seed in (31,47,59):
            best = None
            # Same number of trials; accounting has no penalty knob.
            for strength in (.1,1.):
                net = Net(train,seed).fit(train,arm,strength)
                err = np.mean(np.abs(net.predict(dev)[:,0]-[r["y"] for r in dev]))
                if best is None or err < best[0]:
                    best = (err,strength,net)
            ensemble.append(best[2])
            selected[f"{arm}-{seed}"] = best[1]
        models[arm] = ensemble
    test = make("test",32)
    predictions = {a: np.mean([net.predict(test) for net in nets],axis=0)
                   for a,nets in models.items()}
    predictions["flow"] = flow_reference(train,test)
    truth = np.array([[r["y"],*r["future_flows"]] for r in test])
    ae = {a:100*np.abs(v-truth) for a,v in predictions.items()}
    summary = {}
    for name,keep in [("all",np.ones(len(test),dtype=bool))]+[
            (f"{k}:{v}",np.array([r[k]==v for r in test]))
            for k in ("regime","view","mechanism") for v in sorted({r[k] for r in test})]:
        summary[name] = {a:e[keep].mean(0).tolist() for a,e in ae.items()}
    differences = {}
    for arm in ("generic","accounting","flow"):
        d = (ae["pmp"][:,0]-ae[arm][:,0]).reshape(32,-1).mean(1)
        rng = np.random.default_rng(321)
        interval = np.quantile(rng.choice(d,(5000,32)).mean(1),[.025,.975])
        differences[arm] = [float(d.mean()),*interval.tolist()]
    result = dict(measures=["unemployment_MAE_pp","inflow_MAE_pp","outflow_MAE_pp"],
                  mae=summary, pmp_minus_reference_pp=differences, selected=selected,
                  support=all(differences[a][2]<0 for a in ("generic","accounting")))
    outdir.mkdir(parents=True,exist_ok=True)
    with (outdir/"predictions.csv").open("x") as f:
        writer = csv.writer(f)
        writer.writerow(["family","origin","regime","mechanism","view","arm","target_u","target_i","target_o","u","i","o"])
        for j,r in enumerate(test):
            for a,values in predictions.items():
                writer.writerow([*[r[k] for k in ("family","origin","regime","mechanism","view")],a,*truth[j],*values[j]])
    (outdir/"scores.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",required=True,type=Path,help="fresh results directory")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output directory already exists")
    print(json.dumps(run(args.output)["pmp_minus_reference_pp"]))
