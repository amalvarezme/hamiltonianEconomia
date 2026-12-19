"""Render public-data figure candidates without opening any survey microdata."""
import argparse
from collections import OrderedDict
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import sys
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DURATION = HERE.parent
KIT = ROOT / "skills/experimental-implementation/assets/kit"
sys.path.insert(0, str(KIT))
from ps_figures import apply_style, save_figure

CLOCK = DURATION / "colombia/spaced-months-2024/clock-gap.csv"
MATRIX = HERE / "CLAIM-EVIDENCE-MATRIX.md"
SCENARIOS = DURATION / "decision-poc/public-results/colombia-scenarios.csv"
CONTACTS = DURATION / "decision-poc/interaction-results/joint-frontier.csv"
MONTHS = ("January", "April", "July", "October")
BLUE, TEAL, OCHRE, DARK = "#235682", "#087e78", "#a95b2d", "#273646"
FIGURES = ("fig01-clock-and-boundary", "fig02-cutoff-compatibility", "fig03-retention-frontier")


class RangePair(NamedTuple):
    model: tuple[float, float]
    observed: tuple[float, float]


class Contacts(NamedTuple):
    original: tuple[float, float]
    equal: tuple[float, float]
    one_quarter: tuple[float, float]
    product: float


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def clock_inputs():
    gaps = {(r["period"],int(r["threshold_weeks"])):
            (float(r["lower_pp"]),float(r["upper_pp"])) for r in read(CLOCK)}
    profile = OrderedDict()
    for line in MATRIX.read_text().splitlines():
        cells = [item.strip() for item in line.strip("|").split("|")]
        if line.startswith("|") and cells[0] in MONTHS:
            profile[cells[0]] = tuple(float(s.removesuffix("%")) for s in cells[1:6])
    if tuple(profile)!=MONTHS or len(gaps)!=8:
        raise ValueError("expected four months and both duration thresholds")
    return gaps,profile


def april(row):
    return (row["origin"],row["target"],row["clock"],row["horizon_weeks"],row["scenario"]) == (
            "2024-04","2024-10","search","26","broad")


def scenario_inputs():
    index = {r["cutoff"]:r for r in read(SCENARIOS) if april(r)}
    def pair(r):
        return RangePair((float(r["lower"]),float(r["upper"])),
                         (float(r["observed_lower"]),float(r["observed_upper"])))
    a,b = pair(index["52"]),pair(index["53"])
    stress = RangePair(b.model,(b.observed[0],a.observed[1]))
    if not b.observed[1] < b.model[0] < stress.observed[1]:
        raise ValueError("frozen April–October scenario no longer matches the documented stress")
    return a,b,stress


def frontier_inputs():
    hits = [r for r in read(CONTACTS) if april(r) and r["cutoff"]=="53"
            and float(r["q1_floor"])==float(r["original_common_floor"])]
    (r,) = hits
    q1,q2 = 100*float(r["q1_floor"]),100*float(r["q2_floor_contact"])
    equal = math.sqrt(q1*q2)
    return Contacts((q1,q1),(equal,equal),(q1,q2),q1*q2)


def strip_axis(ax, grid="x"):
    for side in ("top","right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=2.5, color="#77848c")
    ax.set_axisbelow(True)
    ax.grid(axis=grid, color="#d9e0e5", linewidth=.55)


def segment(ax, y, bounds, color, marker, *, name=None):
    lo,hi = bounds
    ax.plot([lo,hi],[y,y],color=color,marker=marker,ms=3.4,lw=1.5,
            solid_capstyle="butt",label=name)


def clocks(plt):
    gaps,week = clock_inputs()
    fig,(a,b) = plt.subplots(1,2,layout="constrained",figsize=(4.77,2.37),
                              gridspec_kw=dict(width_ratios=(1.,1.)))
    periods=sorted({p for p,_ in gaps})
    for ax, letter in ((a,"a"),(b,"b")):
        ax.text(.025,.965,letter,transform=ax.transAxes,fontweight="bold",va="top",color=DARK)
    for i,p in enumerate(periods):
        segment(a,i-.13,gaps[p,52],BLUE,"o",name="≥52 weeks" if i==0 else None)
        segment(a,i+.13,gaps[p,53],OCHRE,"s",name=">52 weeks" if i==0 else None)
    a.set(xlim=(-.02,2.65),ylim=(3.42,-.53),yticks=range(4),yticklabels=[m[:3] for m in week],
          xticks=(0,1,2),xlabel="Classification gap (pp)")
    strip_axis(a)
    a.legend(loc="upper left",bbox_to_anchor=(-.20,-.28),ncol=2,frameon=False,
             handlelength=1.05,columnspacing=.75,borderaxespad=0,borderpad=.18)
    offsets=(-.26,-.086,.086,.26)
    for (month,pct),color,off,hatch in zip(week.items(),(BLUE,TEAL,OCHRE,"#586e7b"),offsets,("","//","",".."),strict=True):
        b.bar([j+off for j in range(50,55)],pct,width=.16,color=color,hatch=hatch,
              edgecolor=color,linewidth=.3,label=month[:3])
    b.set(xticks=range(50,55),ylim=(0,4.45),yticks=(0,1,2,3,4),
          xlabel="Reported search (weeks)",ylabel="Weighted share (percent)")
    strip_axis(b,grid="y")
    b.legend(loc="upper left",bbox_to_anchor=(.0,-.28),ncol=2,frameon=False,
             handlelength=.75,columnspacing=.9,borderaxespad=0,borderpad=.18)
    return fig


def scenarios(plt):
    fig,ax = plt.subplots(layout="constrained",figsize=(4.77,2.34))
    for y,pair in enumerate(scenario_inputs()):
        segment(ax,y-.11,pair.model,BLUE,"o",name="Conditional scenario" if y==0 else None)
        segment(ax,y+.11,pair.observed,OCHRE,"s",name="GEIH logical range" if y==0 else None)
    ax.set(xlim=(0,24),ylim=(2.43,-.54),yticks=(0,1,2),
           yticklabels=("≥52 weeks",">52 weeks",">52 weeks\nReporting stress"),
           xticks=(0,5,10,15,20),xlabel="Long-search people per 100 unemployed at origin")
    ax.axhline(.52,color="#e1e6ea",lw=.6)
    ax.axhline(1.52,color="#e1e6ea",lw=.6)
    strip_axis(ax)
    ax.legend(loc="upper center",bbox_to_anchor=(.5,-.25),ncol=2,frameon=False,borderaxespad=0,borderpad=.18)
    return fig


def frontier(plt):
    c = frontier_inputs()
    fig,ax = plt.subplots(layout="constrained",figsize=(4.77,2.82))
    x=[44+i/10 for i in range(221)]
    y=[c.product/v for v in x]
    ax.fill_between(x,42,y,where=[v>=42 for v in y],color="#e2eeeb",interpolate=True)
    ax.plot(x,y,color=TEAL,lw=1.6,label="First contact with GEIH")
    ax.plot(*c.original,marker="X",ms=7,color=OCHRE,ls="none",label="Original floors")
    ax.plot(*c.equal,marker="o",ms=5,mec=BLUE,mfc="white",ls="none",label="Equal-floor contact")
    ax.plot(*c.one_quarter,marker="s",ms=4.5,mec=DARK,mfc="white",ls="none",label="Only Q2 floor relaxed")
    ax.set(xlim=(44,66),ylim=(42,65),xticks=(45,50,55,60,65),yticks=(45,50,55,60,65),
           xlabel="Quarter 1 retention floor (percent)",ylabel="Quarter 2 retention floor (percent)")
    strip_axis(ax,grid="both")
    ax.legend(loc="upper right",frameon=False,borderaxespad=.75)
    ax.text(.035,.065,"Lower bound permits overlap",transform=ax.transAxes,color="#285a51")
    return fig


def run(out):
    os.environ.setdefault("SOURCE_DATE_EPOCH","0")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out.mkdir(parents=True,exist_ok=False)
    apply_style(body_pt=10,printed_width_fraction=1)
    for name,builder in zip(FIGURES,(clocks,scenarios,frontier),strict=True):
        fig=builder(plt)
        save_figure(fig,out/(name+".pdf"),png_preview=True)
        plt.close(fig)
    paths=(CLOCK,MATRIX,SCENARIOS,CONTACTS,Path(__file__).resolve(),KIT/"ps_figures.py")
    sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    manifest=dict(body_pt=10,printed_width_fraction=1,text_width_tex_pt=345,matplotlib=matplotlib.__version__,
                  sources={str(p.relative_to(ROOT)):sha(p) for p in paths},
                  rendered={p.name:sha(p) for p in sorted(out.iterdir())})
    (out/"provenance.json").write_text(json.dumps(manifest,indent=2)+"\n")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output",type=Path,required=True,help="New directory for figure PDFs, previews and provenance")
    run(cli.parse_args().output)
