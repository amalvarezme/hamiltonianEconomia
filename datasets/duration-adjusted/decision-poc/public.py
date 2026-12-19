"""Descriptive public checks and retrospective scenarios; no transition estimation."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from io import BytesIO, TextIOWrapper
from pathlib import Path, PurePosixPath
import sys
from zipfile import ZipFile

from decision import CLOCKS, HERE, THRESHOLDS, call, span, write_csv, save_json

sys.path.insert(0, str(HERE.parent / "colombia"))
import geih_batch as batch
import marco2018 as schema

MONTHS = ("2024-01","2024-04","2024-07","2024-10")


def age_interval(search, last, clock):
    s = (0,float("inf")) if search is None else (search,search)
    if clock=="search" or last is None:
        return (0,s[1]) if clock=="minimum" else s
    return tuple(min(a,b) for a,b in zip(s,last))


def read_members(archive, period):
    general, nonemployed = batch.member_names(archive)
    options = dict(encoding="latin-1",newline="")
    with (archive.open(general) as a, archive.open(nonemployed) as b):
        x,y=(batch.vintage(csv.DictReader(TextIOWrapper(f,**options),delimiter=";"),period)
             for f in (a,b))
        return aggregate(x,y,period)


def read_month(path, period):
    with ZipFile(path) as archive:
        nested=[i for i in archive.infolist()
                if not i.is_dir() and PurePosixPath(i.filename).name.casefold()=="csv.zip"]
        if not nested:
            return read_members(archive,period)
        if len(nested)!=1 or nested[0].file_size>batch.MAX_MEMBER_BYTES:
            raise ValueError("Expected one bounded inner CSV.zip")
        with ZipFile(BytesIO(archive.read(nested[0]))) as inner:
            return read_members(inner,period)


def aggregate(general, nonemployed, period):
    mon=int(period[-2:])
    ages={schema.row_key(r,mon):int(r["P6040"]) for r in general}
    total=all_ages=D(0)
    grid=defaultdict(Counter)
    for r in nonemployed:
        if r["DSI"]!="1":
            continue
        weight=D(r["FEX_C18"])
        if not weight.is_finite() or weight<=0:
            raise ValueError("invalid survey weight")
        all_ages+=weight
        if r["P7430"]!="1" or not 15<=ages[schema.row_key(r,mon)]<=74:
            continue
        total+=weight
        raw=r["P7250"].strip()
        search=None if raw in ("998","999") else schema.weeks(raw)
        last=schema.last_weeks(r["P7440S1"],r["P7440S2"])
        for c in CLOCKS:
            a,b=age_interval(search,last,c)
            for h in (52,53):
                for lag in (0,25,26,27):
                    g=grid[c,h,lag]
                    cut=h-lag
                    label=("long" if a>=h else "near" if a>=cut and b<h else "short" if b<cut else "ambiguous")
                    g[label]+=weight
                    if a>=cut:
                        g["eligible_low"]+=weight
                    if b>=cut:
                        g["eligible_high"]+=weight
    for g in grid.values():
        assert sum(g[k] for k in ("long","near","short","ambiguous"))==total
    return total,all_ages,grid


def normalized(values, denominator):
    return tuple(float(D(100)*v/denominator) for v in values)


def compatibility(model, observed):
    if model[1]<observed[0] or observed[1]<model[0]:
        return "disjoint"
    return "full" if model[0]<=observed[0]<=observed[1]<=model[1] else "partial"


def external():
    out=[]
    for code,folder in (("MEX","mexico"),("CHL","chile")):
        groups=defaultdict(dict)
        with (HERE.parent/"pacific"/folder/"observed.csv").open() as f:
            for r in csv.DictReader(f):
                groups[r["period"],r["clock"]][r["bin"]]=D(r["value"])
        for (period,clock),g in sorted(groups.items()):
            for cutoff in (("gt12m",) if code=="MEX" else ("gt12m","ge12m")):
                lower=g["gt12m"]+(g["exactly12m"] if cutoff=="ge12m" else D(0))
                a,b=normalized((lower,lower+g["unknown"]),g["total"])
                out.append(dict(country=code,period=period,clock=clock,threshold=cutoff,lower=a,upper=b,width=b-a))
    return out


def run(out, files):
    if set(files)!=set(MONTHS):
        raise ValueError("Exactly January, April, July and October 2024 are needed")
    out.mkdir(parents=True,exist_ok=False)
    scenarios=(("broad",.55,.85,4.4),("zero_carry",.55,.85,0.),("half_carry",.55,.85,2.2),
               ("low_retention",.55,.70,4.4),("high_retention",.70,.85,4.4))
    save_json(out/"scenario-lock.json",dict(scenarios=scenarios,horizons=(25,26,27),thresholds=THRESHOLDS,
                                            clocks=CLOCKS,age_limit=(15,74)))
    rows=[]
    by={m:read_month(files[m],m) for m in MONTHS}
    with (HERE.parent/"colombia/spaced-months-2024/clock-gap.csv").open() as f:
        baseline={r["period"]:r for r in csv.DictReader(f)}
    for period,(w,all_,grid) in by.items():
        assert (w,all_)==(D(baseline[period]["denominator"]),D(baseline[period]["weighted_dsi_all_ages"]))
        for (c,h,lag),groups in sorted(grid.items()):
            rows.append(dict(period=period,clock=c,cutoff=h,horizon_weeks=lag,denominator=w,
                         **{k:groups[k] for k in ("short","near","long","ambiguous","eligible_low","eligible_high")}))
    write_csv(out/"colombia-stocks.csv",rows)
    verdict=[]
    for t,z in ((MONTHS[0],MONTHS[2]),(MONTHS[1],MONTHS[3])):
        w, _, src=by[t]
        _, _, tgt=by[z]
        for name,qlo,qhi,e in scenarios:
            for c in CLOCKS:
                for h in (52,53):
                    y=normalized(tuple(tgt[c,h,0][k] for k in ("eligible_low","eligible_high")),w)
                    for step in (25,26,27):
                        x=normalized(tuple(src[c,h,step][k] for k in ("eligible_low","eligible_high")),w)
                        band=span(x,((qlo,qlo),(qhi,qhi)),((0.,0.),(e,e)))
                        verdict.append(dict(origin=t,target=z,clock=c,cutoff=h,horizon_weeks=step,
                            scenario=name,lower=band[0],upper=band[1],observed_lower=y[0],observed_upper=y[1],
                            compatibility=compatibility(band,y),decision_24=call(band,24)))
    write_csv(out/"colombia-scenarios.csv",verdict)
    write_csv(out/"transfer-measurement.csv",external())


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--month",nargs=2,action="append",required=True,metavar=("YYYY-MM","ZIP"))
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    if len(args.month)!=len(MONTHS):
        p.error("pass each of the four months exactly once")
    run(args.output,{k:Path(v) for k,v in args.month})
