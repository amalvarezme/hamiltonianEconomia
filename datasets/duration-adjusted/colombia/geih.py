"""Compute national monthly aggregate duration counts from an authorized joined GEIH extract."""
import argparse
from collections import defaultdict
import csv
from decimal import Decimal
from pathlib import Path
import re


def weeks(s):
    if not s.strip():
        return None
    if not re.fullmatch(r"[0-9]{1,3}", s.strip()) or int(s) >= 999:
        raise ValueError("Unrecognized week value. Recode vintage-specific sentinel values to blank first.")
    return int(s)


def band(w):
    if w is None:
        return "unknown"
    for threshold, name in [(4,"lt4w"),(13,"4_to_12w"),(26,"13_to_25w"),(52,"26_to_51w")]:
        if w < threshold:
            return name
    return "eq52w" if w == 52 else "gt52w"


def aggregate(rows):
    totals = defaultdict(Decimal)
    seen = set()
    for r in rows:
        if not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", r["period"]):
            raise ValueError("Expected YYYY-MM period")
        key = (r["period"], r["person_key"].strip())
        if not key[1] or key in seen:
            raise ValueError("Duplicate or blank person key in reference period")
        seen.add(key)
        if r["unemployed"] not in {"0", "1"} or not r["age"].isdigit():
            raise ValueError("Expected documented binary status and nonmissing age")
        if not 15 <= int(r["age"]) <= 74 or r["unemployed"] == "0":
            continue
        weight = Decimal(r["weight"])
        if not weight.is_finite() or weight <= 0:
            raise ValueError("Expected positive finite expansion weight")
        search, last = weeks(r["P7250"]), weeks(r["P7320"])
        pop = {"1":"first_search","2":"worked_before","":"unknown_history"}.get(r["P7310"])
        if pop is None or (pop == "first_search" and last is not None):
            raise ValueError("Inconsistent prior-work status or missing-code normalization")
        minimum = ("not_applicable" if pop == "first_search" else
                   band(min(search,last) if pop == "worked_before" and None not in (search,last) else None))
        paired = pop == "worked_before" and search is not None and last is not None
        for clock, group in (("search_weeks",band(search)),("min_search_since_job_weeks",minimum)):
            totals[r["period"],clock,pop,group,paired] += weight
    return [dict(country="COL", period=p, frequency="M", clock=c, bin=b, unit="weighted_persons",
                 value=str(v), quality="local_weighted_aggregate_unrounded", source="DANE-GEIH-local-input",
                 population=g, paired_support=int(paired)) for (p,c,g,b,paired),v in sorted(totals.items())]


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path,help="Authorized de-identified prepared CSV in the schema in README")
    parser.add_argument("output",type=Path,help="Fresh aggregate-only CSV (outside this folder by default recommendation)")
    args=parser.parse_args()
    with args.input.open(encoding="utf-8-sig", newline="") as stream:
        result=aggregate(csv.DictReader(stream))
    if not result:
        raise ValueError("No eligible records; no output written")
    with args.output.open("x", newline="", encoding="utf-8") as stream:
        writer=csv.DictWriter(stream, fieldnames=list(result[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(result)
