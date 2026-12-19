"""Test threshold decisions, not predictive calibration of a Hamiltonian envelope."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import random
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "toy"))
import reach

THRESHOLDS = (18, 24, 30)
METHODS = ("H", "accounting", "rate_only", "survival")
REGIMES = ("no_carry", "uniform", "selective", "shift")
CLOCKS = ("search", "minimum")


def call(band, cap):
    lo, hi = band
    if not 0 <= lo <= hi:
        raise ValueError("expected ordered nonnegative endpoints")
    return 1 if lo > cap else -1 if hi <= cap else 0


def span(stock, rates, arrivals):
    """Backward support: terminal indicators are positive, so extremes are monotone."""
    return tuple((q1*q2)*x + q2*e1 + e2 for x, (q1, q2), (e1, e2) in zip(stock, rates, arrivals))


def forward(stock, rates, arrivals):
    out = []
    for x, rate, entry in zip(stock, rates, arrivals):
        for q, e in zip(rate, entry):
            x = q*x+e
        out.append(x)
    return tuple(out)


def restrict(stock, q, e, *, actual, rates, arrivals):
    return {"stock": ((actual, actual), q, e), "rates": (stock, (rates, rates), e),
            "entrants": (stock, q, (arrivals, arrivals))}


def evaluate_cases(bands, truth, cap):
    """Return correct, indeterminate, false high, false low counts."""
    counts = [0]*4
    for band, y in zip(bands, truth, strict=True):
        k = call(band, cap)
        counts[(1 if k == 0 else 0 if (k == 1) == (y > cap) else 2 if k == 1 else 3)] += 1
    return tuple(counts)


def simulate(seed, n):
    rng = random.Random(seed)
    for family in range(n):
        rate = rng.uniform(.05,.14)
        base = rng.uniform(.65,.78)
        margin = rng.uniform(.045,.095)
        l,h = max(.55,base-margin),min(.85,base+margin)
        e = rng.uniform(2.5, 6.)
        u = [rng.random() for _ in range(4)]
        z = sorted(rng.sample(range(100), rng.randrange(20, 46)))
        short = [rng.randrange(2,26) for _ in range(100)]
        for i in z:
            short[i] = rng.randrange(26,75)
        high = short.copy()
        for i in rng.sample([i for i,j in enumerate(short) if j<26], rng.randrange(14,31)):
            high[i] = rng.randrange(30,62)
        offsets = [rng.randrange(8,38) if rng.random() < .25 else 0 for _ in range(100)]
        missing = [rng.random() for _ in range(100)]
        for regime in REGIMES:
            s1,s2 = ((.93 + .04*u[0], .93 + .04*u[1]) if regime=="shift"
                     else (l+(h-l)*u[0],l+(h-l)*u[1]))
            for clock in CLOCKS:
                entry_cap = 0. if clock=="minimum" or regime=="no_carry" else e
                e1,e2 = tuple(entry_cap*(1.4+.5*v if regime=="shift" else v) for v in u[2:])
                for twin, last in enumerate((short,high)):
                    ages = [a+(b if regime!="no_carry" and clock=="search" else 0) for a,b in zip(last,offsets)]
                    obs = []
                    for a, m in zip(ages,missing):
                        cutoff = (.25 if a>=26 else .04) if regime=="selective" else .08
                        obs.append((0,312,1) if m < cutoff else (a,a,1))
                    a,b = reach.eligible(obs,52,2)
                    actual = sum(x>=26 for x in ages)
                    y = (s1*actual+e1)*s2+e2  # independently forward conditional mean
                    yield dict(family=family, twin=twin, regime=regime, clock=clock, rate=rate,
                               a=a,b=b,l=l,h=h,e=entry_cap,y=y,actual=actual,
                               q_actual=(s1,s2), e_actual=(e1,e2))


def midpoint(row):
    q = (row["l"]+row["h"])/2
    return q*q*(row["a"]+row["b"])/2 + row["e"]/2*(1+q)


def coefficients(rows):
    x = mean(r["rate"] for r in rows)
    y = mean(r["y"] for r in rows)
    slope = sum((r["rate"]-x)*(r["y"]-y) for r in rows)/sum((r["rate"]-x)**2 for r in rows)
    return y-slope*x, slope


def pool(seed, n):
    return [r for r in simulate(seed,n) if r["regime"]=="uniform" and r["clock"]=="search" and r["twin"]==0]


def margins(cal, models):
    return {k:sorted(abs(p(r)-r["y"]) for r in cal)[math.ceil(.95*(len(cal)+1))-1] for k,p in models.items()}


def infer(row, models, delta):
    stock = row["a"], row["b"]
    q = tuple((row[k],)*2 for k in ("l","h"))
    e = (0.,0.),(row["e"],)*2
    band = span(stock,q,e)
    assert max(abs(a-b) for a,b in zip(band,forward(stock,q,e))) < 1e-10
    arms = {"H":band, "accounting":span(stock,((0.,0.),(1.,1.)),e)}
    for k,p in models.items():
        mu = p(row)
        arms[k] = max(0,mu-delta[k]), max(0,mu+delta[k])
    return arms


def oracles(row):
    q = tuple((row[k],)*2 for k in ("l","h"))
    e = (0.,0.),(row["e"],)*2
    changed = restrict((row["a"],row["b"]),q,e,actual=row["actual"],
                       rates=row["q_actual"],arrivals=row["e_actual"])
    return {k:span(*v) for k,v in changed.items()}


def write_csv(path, rows):
    with path.open("x", newline="") as file:
        writer = csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def save_json(path, value):
    path.write_text(json.dumps(value,indent=2)+"\n")


def score(rows, bets):
    result=[]
    for regime in REGIMES:
        for clock in CLOCKS:
            ids=[i for i,r in enumerate(rows) if (r["regime"],r["clock"])==(regime,clock)]
            truth=[rows[i]["y"] for i in ids]
            for t in THRESHOLDS:
                for arm in bets[ids[0]]:
                    bands=[bets[i][arm] for i in ids]
                    correct, abstain, high, low = evaluate_cases(bands,truth,t)
                    result.append(dict(regime=regime,clock=clock,threshold=t,method=arm,n=len(ids),
                                       correct=correct,abstain=abstain,false_high=high,false_low=low,
                                       wrong_among_decisive=(high+low)/(len(ids)-abstain) if abstain<len(ids) else "",
                                       width=mean(b-a for a,b in bands),
                                       contained=sum(lo-1e-10<=y<=hi+1e-10 for (lo,hi),y in zip(bands,truth))))
    return result


def bootstrap(rows, bets):
    paired=[(r,b) for r,b in zip(rows,bets) if r["clock"]=="search" and r["regime"]=="uniform"]
    rng=random.Random(971127)
    n=len(paired)//2
    draws=[rng.choices(range(n),k=n) for _ in range(2000)]
    answer={}
    for arm in METHODS[1:]:
        records=[]
        for start in range(0,len(paired),2):
            family=paired[start:start+2]
            assert family[0][0]["family"]==family[1][0]["family"]
            true=[r["y"] for r,_ in family]
            h,ref=(evaluate_cases([b[k] for _,b in family],true,24) for k in ("H",arm))
            records.append(((h[0]-ref[0])/2,(sum(h[2:])-sum(ref[2:]))/2))
        out={}
        for k,name in enumerate(("correct_delta","wrong_delta")):
            values=[r[k] for r in records]
            sampled=sorted(mean(values[j] for j in draw) for draw in draws)
            out[name]=(mean(values),sampled[49],sampled[1949])
        out["pass"]=out["correct_delta"][1]>0 and out["wrong_delta"][2]<=0
        answer[arm]=out
    return answer


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    a,b=coefficients(pool(971101,160))
    models={"rate_only":lambda r:a+b*r["rate"],"survival":midpoint}
    delta=margins(pool(971103,160),models)
    save_json(out/"fit-lock.json",dict(rate=(a,b),widths=delta,source={p.name:reach.sha(p) for p in
                                   (Path(__file__),HERE/"DESIGN.md",Path(reach.__file__))}))
    rows=list(simulate(971109,320))
    bank=[infer(r,models,delta) for r in rows]
    lp_error=0.
    index={(r["family"],r["twin"],r["regime"],r["clock"]):i for i,r in enumerate(rows)}
    composition=[]
    for f in range(320):
        for twin in (0,1):
            ix,iy=(index[f,twin,"no_carry",c] for c in CLOCKS)
            assert rows[ix]["y"]==rows[iy]["y"] and bank[ix]["H"]==bank[iy]["H"]
            ix,iy=(index[f,twin,s,"search"] for s in ("uniform","shift"))
            assert all(rows[ix][k]==rows[iy][k] for k in ("a","b","l","h","e","rate"))
            if f<24 and twin==0:
                r=rows[ix]
                lp=reach.linear_program(*(r[k] for k in ("a","b","l","h","e")))
                lp_error=max(lp_error,max(abs(a-b) for a,b in zip(lp,bank[ix]["H"])))
        lo,hi=(rows[index[f,t,"uniform","search"]] for t in (0,1))
        assert lo["rate"]==hi["rate"] and hi["actual"]>=lo["actual"] and hi["y"]>=lo["y"]
        composition.append(hi["y"]-lo["y"])
    if lp_error>1e-4 or mean(composition)<=0:
        raise AssertionError("LP equivalence or twin composition failed")
    safe_keys=("family","twin","regime","clock","rate","a","b","l","h","e")
    write_csv(out/"origins.csv",[{k:r[k] for k in safe_keys} for r in rows])
    write_csv(out/"intervals.csv",[dict(case=i,method=k,lower=a,upper=b) for i,item in enumerate(bank) for k,(a,b) in item.items()])
    save_json(out/"prediction-lock.json",{k:reach.sha(out/k) for k in ("fit-lock.json","origins.csv","intervals.csv")})
    write_csv(out/"truth.csv",[dict(case=i,value=r["y"],eligible=r["actual"]) for i,r in enumerate(rows)])
    sensitivity = {i:oracles(r) for i,r in enumerate(rows) if r["regime"]!="shift"}
    write_csv(out/"oracle-sensitivity.csv",[dict(case=i,method=k,lower=a,upper=b)
              for i,items in sensitivity.items() for k,(a,b) in items.items()])
    for i, items in sensitivity.items():
        bank[i].update(items)
    results=score(rows,bank)
    assert all(r["contained"]==r["n"] for r in results if r["method"]=="H" and r["regime"]!="shift")
    write_csv(out/"summary.csv",results)
    comparisons=bootstrap(rows,bank)
    result=dict(lp_max_error=lp_error,mean_twin_target_difference=mean(composition),no_carry_clock_identity=True,
                primary_pass=all(r["pass"] for r in comparisons.values()),comparisons=comparisons)
    save_json(out/"verdict.json",result)
    print(json.dumps(result))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    run(parser.parse_args().output)
