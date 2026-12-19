"""Generate adjoint and fragility cards from frozen public scenario inputs."""
import argparse
import csv
from decimal import Decimal
import json
import math
from pathlib import Path
import random

from decision import HERE, call, forward, save_json, span, write_csv
from public import compatibility, normalized
from reach import sha

GROUPS = {"initial_stock": (0,), "retention": (1, 2), "entrants": (3, 4)}
COMPONENTS = ("initial_stock", "quarter_1_entrants", "quarter_2_entrants")
PARAMETERS = ("eligible_initial_stock", "retention_q1", "retention_q2", "entrants_q1", "entrants_q2")
SOURCE_NAMES = ("scenario-lock.json", "colombia-scenarios.csv", "colombia-stocks.csv")
CALL_LABEL = {-1: "at or below", 0: "indeterminate", 1: "above"}


def contributions(z):
    x, q1, q2, e1, e2 = z
    return x * (q1*q2), e1*q2, e2


def adjoint(z):
    x, q1, q2, e1, _ = z
    return q1*q2, x*q2, q1*x+e1, q2, 1.


def solve(z):
    x, q1, q2, e1, e2 = z
    return forward((x,x), ((q1,q2),)*2, ((e1,e2),)*2)[0]


def finite_difference(z):
    base = solve(z)
    eps = 1e-5
    values = []
    for i in range(len(z)):
        direction = -1 if i in GROUPS["retention"] and z[i]+eps>1 else 1
        n = list(z)
        n[i] += direction*eps
        values.append((solve(n)-base)/(direction*eps))
    return tuple(values)


def width_reductions(low, high):
    width = solve(high)-solve(low)
    out = {}
    for k, ix in GROUPS.items():
        a,b = list(low),list(high)
        for i in ix:
            a[i] = b[i] = (low[i]+high[i])/2
        out[k] = max(0., width- (solve(b)-solve(a)))
    return out


def critical_rate(stock, entry, target):
    """Common quarterly q at which an endpoint touches target; None if no unique physical root."""
    def fn(q):
        return solve((stock,q,q,entry,entry))

    a,b = 0.,1.
    lo,hi = fn(a),fn(b)
    if hi==lo or not lo<=target<=hi:
        return None
    if target==lo or target==hi:
        return a if target==lo else b
    for _ in range(54):
        q = (a+b)/2
        if fn(q)<target:
            a=q
        else:
            b=q
    root = (a+b)/2
    backward = span((stock,stock), ((root,root),)*2, ((entry,entry),)*2)[0]
    if not math.isclose(backward,target,rel_tol=1e-12,abs_tol=1e-12):
        raise AssertionError("breakpoint failed the independent backward check")
    return root


def csv_rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def verify(z):
    err = abs(sum(contributions(z))-solve(z))
    out = max(abs(a-b) for a,b in zip(adjoint(z),finite_difference(z),strict=True))
    if err>1e-10 or out>1e-6:
        raise AssertionError("attribution failed the independent cohort check")
    return out


def cards(source):
    config = json.loads((source/SOURCE_NAMES[0]).read_text())
    settings = {k:(qlo,qhi,e) for k,qlo,qhi,e in config["scenarios"]}
    stocks = {(r["period"],r["clock"],r["cutoff"],r["horizon_weeks"]):r
              for r in csv_rows(source/SOURCE_NAMES[2])}
    results, max_error = [], 0.
    for r in csv_rows(source/SOURCE_NAMES[1]):
        p,c,h,lag = (r[k] for k in ("origin","clock","cutoff","horizon_weeks"))
        b = stocks[p,c,h,lag]
        a = stocks[r["target"],c,h,"0"]
        denom = Decimal(b["denominator"])
        bands = lambda g: normalized(tuple(Decimal(g[k]) for k in ("eligible_low","eligible_high")),denom)
        xlo,xhi = bands(b)
        qlo,qhi,ehi = settings[r["scenario"]]
        q = ((qlo,qlo),(qhi,qhi))
        e = ((0.,0.),(ehi,ehi))
        low, high = (xlo,qlo,qlo,*e[0]), (xhi,qhi,qhi,*e[1])
        computed = span((xlo,xhi),q,e)
        frozen = tuple(float(r[k]) for k in ("lower","upper"))
        observed = bands(a)
        assert all(math.isclose(v,w,rel_tol=1e-12,abs_tol=1e-12) for v,w in
                   zip((*computed,*observed),
                       (*frozen,float(r["observed_lower"]),float(r["observed_upper"])),strict=True))
        assert compatibility(frozen,observed)==r["compatibility"]
        assert call(frozen,24)==int(r["decision_24"])
        max_error = max(max_error,verify(low),verify(high))
        row = dict(r,x_low=xlo,x_high=xhi,q_low=qlo,q_high=qhi,entry_cap=ehi)
        for side,z in (("low",low),("high",high)):
            row.update({f"{side}_contribution_{k}":v for k,v in zip(COMPONENTS,contributions(z),strict=True)})
            row.update({f"{side}_sensitivity_{k}":v for k,v in zip(PARAMETERS,adjoint(z),strict=True)})
        widths = width_reductions(low,high)
        row.update({f"width_reduction_{k}":v for k,v in widths.items()})
        most = max(widths.values())
        row["dominant_width_group"] = ("none" if most<1e-10 else ", ".join(
            k for k,v in widths.items() if math.isclose(v,most,abs_tol=1e-10)))
        row.update(overlap_floor_touch=critical_rate(xlo,0.,observed[1]),
                   overlap_ceiling_touch=critical_rate(xhi,ehi,observed[0]))
        for t in config["thresholds"]:
            row[f"call_{t}"] = call(frozen,t)
            row[f"floor_touch_{t}"] = critical_rate(xlo,0.,t)
            row[f"ceiling_touch_{t}"] = critical_rate(xhi,ehi,t)
        results.append(row)
    return results,max_error


def percent_rate(q):
    return "not reachable in [0, 1]" if q is None else f"{100*q:.2f}%"


def render(rows, output):
    parts = [
        "# Public scenario explanation cards",
        "All stocks are per 100 initially unemployed in the common GEIH population. "
        "No rates are estimated. One-input width sensitivity collapses each group at its midpoint "
        "with the others unchanged; reductions are not additive. Derivatives and finite-difference "
        "checks are with respect to the specified scenario, not causal effects.",
        "A touch is the common quarterly retention bound at which two endpoints meet; "
        "it does not guarantee compatibility with the opposite endpoint or identify a realized rate. "
        "Decision thresholds are illustrative. In the CSV, −1 means at/below, 0 indeterminate, "
        "and +1 above."
    ]
    for r in rows:
        sources = " vs ".join(" / ".join(f"{r[f'{s}_contribution_{k}']:.2f}" for k in COMPONENTS)
                              for s in ("low","high"))
        width_changes = "; ".join(f"{k.replace('_', ' ')} {r[f'width_reduction_{k}']:.2f}" for k in GROUPS)
        parts.append(
            f"## {r['origin']} → {r['target']} · {r['clock']} ≥{r['cutoff']} weeks · "
            f"{r['horizon_weeks']}-week aging · {r['scenario']}\n\n"
            f"- Scenario **{float(r['lower']):.2f}–{float(r['upper']):.2f}**; "
            f"later observed logical range **{float(r['observed_lower']):.2f}–{float(r['observed_upper']):.2f}** "
            f"({r['compatibility']}).\n"
            f"- Endpoint sources (initial stock / Q1 entrants / Q2 entrants): {sources}.\n"
            f"- Largest width sensitivity: **{r['dominant_width_group'].replace('_',' ')}** "
            f"({width_changes}).\n"
            f"- Observation contact: lower bound touches observed upper at retention floor "
            f"**{percent_rate(r['overlap_floor_touch'])}**; upper touches observed lower at ceiling "
            f"**{percent_rate(r['overlap_ceiling_touch'])}**.\n"
            f"- At reference 24: **{CALL_LABEL[int(r['decision_24'])]}**; "
            f"upper bound touches 24 at retention ceiling **{percent_rate(r['ceiling_touch_24'])}**."
        )
    output.write_text("\n\n".join(parts)+"\n")


def run(source, out):
    out.mkdir(parents=True,exist_ok=False)
    rows,err = cards(source)
    rng = random.Random(981109)
    checks = 512
    test_error = max(verify((rng.uniform(0,100),rng.random(),rng.random(),rng.uniform(0,8),rng.uniform(0,8)))
                     for _ in range(checks))
    write_csv(out/"scenarios.csv",rows)
    render(rows,out/"CARDS.md")
    save_json(out/"verification.json",dict(public_cards=len(rows),public_endpoint_checks=2*len(rows),
        synthetic_perturbation_cases=checks,public_gradient_max_error=err,synthetic_gradient_max_error=test_error,
        sources={p.name:sha(p) for p in (Path(__file__),HERE/"decision.py",HERE/"public.py",
                                          *(source/k for k in SOURCE_NAMES))}))


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,default=HERE/"public-results",help="Frozen public aggregates")
    parser.add_argument("--output",type=Path,required=True,help="New directory for explanation cards")
    args = parser.parse_args()
    run(args.source,args.output)
