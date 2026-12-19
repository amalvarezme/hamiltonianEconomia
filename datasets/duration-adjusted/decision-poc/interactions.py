"""Order-averaged width attribution and joint retention contacts."""
import argparse
from collections import Counter
from itertools import permutations
import math
from pathlib import Path

from decision import span
from explain import GROUPS, HERE, csv_rows, save_json, sha, solve, write_csv

ANCHORS = (.25, .5, .75)
Q1_GRID = (.45,.50,.525,.55,.575,.60,.65,.70)


def allocation(low, high, anchor):
    """Average marginal width reductions over all six groups' orders."""
    if not 0 <= anchor <= 1 or any(a>b for a,b in zip(low,high,strict=True)):
        raise ValueError("expected valid anchor and nested intervals")
    widths = {}

    def width(fixed):
        key = frozenset(fixed)
        if key not in widths:
            left,right = list(low),list(high)
            for group in fixed:
                for i in GROUPS[group]:
                    left[i] = right[i] = low[i] + anchor*(high[i]-low[i])
            y1,y2 = solve(left),solve(right)
            backward = span((left[0],right[0]),(left[1:3],right[1:3]),(left[3:],right[3:]))
            if not all(math.isclose(a,b,abs_tol=1e-10) for a,b in zip((y1,y2),backward,strict=True)):
                raise AssertionError("coalition bounds disagree")
            widths[key] = y2-y1
        return widths[key]

    original = width(())
    effects = Counter({k:0. for k in GROUPS})
    for order in permutations(GROUPS):
        prior = original
        for i, group in enumerate(order):
            remaining = width(order[:i+1])
            gain = prior-remaining
            if gain < -1e-10:
                raise AssertionError("conditioning widened a monotone box")
            effects[group] += max(0.,gain)/math.factorial(len(GROUPS))
            prior = remaining
    if not math.isclose(sum(effects.values()),original,abs_tol=1e-10) or len(widths)!=8:
        raise AssertionError("allocation must exhaust width over all coalitions")
    return original,dict(effects)


def q2_contact(x, q1, e1, e2, observed_upper):
    """Second quarterly floor at contact with the observed upper, fixed Q1."""
    before = q1*x+e1
    if before <= 0:
        return None
    q2 = (observed_upper-e2)/before
    if not 0<=q2<=1:
        return None
    if not math.isclose(solve((x,q1,q2,e1,e2)),observed_upper,abs_tol=1e-10):
        raise AssertionError("contact failed forward verification")
    return q2


def frontier(row, grid=Q1_GRID):
    if float(row["lower"])<=float(row["observed_upper"]):
        return []
    x,u = (float(row[k]) for k in ("x_low","observed_upper"))
    original = float(row["q_low"])
    return [dict(q1_floor=q1,q2_floor_contact=q2_contact(x,q1,0.,0.,u),
                 original_common_floor=original) for q1 in sorted({*grid,original})]


def lead(effects):
    top=max(effects.values())
    return ", ".join(k for k,v in effects.items() if math.isclose(v,top,abs_tol=1e-10))


def run(source, out):
    out.mkdir(parents=True,exist_ok=False)
    scores,contacts = [],[]
    rows = csv_rows(source)
    for row in rows:
        xlo,xhi,qlo,qhi,e = (float(row[k]) for k in ("x_low","x_high","q_low","q_high","entry_cap"))
        low,high = (xlo,qlo,qlo,0.,0.),(xhi,qhi,qhi,e,e)
        key = {k:row[k] for k in ("origin","target","clock","cutoff","horizon_weeks","scenario")}
        for a in ANCHORS:
            w,parts = allocation(low,high,a)
            scores.append(dict(**key,anchor=a,width=w,**parts,dominant_group=lead(parts),
                               one_at_a_time_midpoint=row["dominant_width_group"]))
        contacts.extend(dict(**key,**c) for c in frontier(row))
    write_csv(out/"width-allocation.csv",scores)
    if contacts:
        write_csv(out/"joint-frontier.csv",contacts)
    mids = [r for r in scores if r["anchor"]==.5]
    flips = sum(r["dominant_group"]!=r["one_at_a_time_midpoint"] for r in mids)
    across = sum(len({r["dominant_group"] for r in scores[i:i+len(ANCHORS)]})>1
                 for i in range(0,len(scores),len(ANCHORS)))
    stats = dict(scenarios=len(rows),allocations=len(scores),frontier_points=len(contacts),
                 midpoint_leaders=Counter(r["dominant_group"] for r in mids),
                 midpoint_leader_changes=flips,anchor_leader_changes=across,
                 sources={p.name:sha(p) for p in (source,Path(__file__),HERE/"explain.py",HERE/"decision.py")})
    save_json(out/"verification.json",stats)
    print(stats)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source",type=Path,default=HERE/"explanations/scenarios.csv",help="Frozen explanation table")
    cli.add_argument("--output",type=Path,required=True,help="New output directory")
    args=cli.parse_args()
    run(args.source,args.output)
