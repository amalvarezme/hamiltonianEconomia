"""Local aggregate-only two-clock audit for the GEIH 2024 CSV modules."""
import argparse
from collections import Counter
import csv
from decimal import Decimal
from pathlib import Path
import re

from geih import weeks

KEY = ("DIRECTORIO", "SECUENCIA_P", "ORDEN")


def last_weeks(months, extra_weeks):
    """Outer bounds under the completed-month and residual-week convention."""
    m = weeks(months)
    w = weeks(extra_weeks)
    if w is not None and w > 5:
        raise ValueError("P7440S2 outside the documented range 0–5")
    if m is None or w is None:
        return None
    years, remainder = divmod(m, 12)
    # Month lengths vary. Complete years contribute 365–366 days.
    return ((365 * years + 28 * remainder) // 7 + w,
            (366 * years + 31 * remainder + 6) // 7 + w)


def row_key(row, month):
    if row["MES"] not in (str(month), f"{month:02d}"):
        raise ValueError("Module row does not match requested month")
    values = tuple(row[k] for k in KEY)
    if not all(re.fullmatch(r"[0-9]+", val) for val in values):
        raise ValueError("Invalid DANE household/person key")
    # Ignore leading padding; never write the key.
    return tuple(map(int, values))


def gaps(general, nonemployed, period):
    if not re.fullmatch(r"2024-(0[1-9]|1[0-2])", period):
        raise ValueError("This mapping supports the 2024 vintage only")
    month = int(period[-2:])
    ages = {}
    for row in general:
        key = row_key(row, month)
        if key in ages or not re.fullmatch(r"[0-9]{1,3}", row["P6040"]):
            raise ValueError("Duplicate key or invalid age in characteristics module")
        ages[key] = int(row["P6040"])
    seen = set()
    totals = Counter()
    low = Counter()
    high = Counter()
    for row in nonemployed:
        key = row_key(row, month)
        if key in seen:
            raise ValueError("Duplicate key in non-employed module")
        seen.add(key)
        if row["DSI"] not in ("", "0", "1"):
            raise ValueError("Unexpected DSI value")
        if row["DSI"] != "1":
            continue
        if key not in ages:
            raise ValueError("Unemployed record has no matching characteristics")
        weight = Decimal(row["FEX_C18"])
        if not weight.is_finite() or weight <= 0:
            raise ValueError("Expected a positive finite expansion weight")
        totals["weighted_dsi_all_ages"] += weight
        if not 15 <= ages[key] <= 74:
            continue
        totals["weighted_dsi_15_74"] += weight
        prior = row["P7430"]
        if prior != "1":
            if prior not in ("2", ""):
                raise ValueError("Unexpected P7430 code")
            totals["no_qualifying_work_excluded" if prior == "2" else "unknown_history_excluded"] += weight
            continue
        search = row["P7250"].strip()
        # Keep special responses in the denominator without assuming search time.
        s = None if search in ("998", "999") else weeks(search)
        last = last_weeks(row["P7440S1"], row["P7440S2"])
        totals["denominator"] += weight
        if s is not None and last is not None:
            totals["complete_answer_mass"] += weight
        for h in (52, 53):
            # Search clock differs from its minimum with last-job time iff S>=h>L.
            if s is not None and s >= h and last is not None and last[1] < h:
                low[h] += weight
            if (s is None or s >= h) and (last is None or last[0] < h):
                high[h] += weight
    if not totals["weighted_dsi_all_ages"]:
        raise ValueError("No unemployed records in input")
    w = totals["denominator"]
    totals["denominator"] = w
    totals["complete_answer_mass"] += 0
    totals["no_qualifying_work_excluded"] += 0
    totals["unknown_history_excluded"] += 0
    return [
        dict(period=period, threshold_weeks=h, **totals,
             certain_mass=low[h], possible_mass=high[h],
             lower_pp=100*low[h]/w if w else None,
             upper_pp=100*high[h]/w if w else None)
        for h in (52, 53)
    ]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--period", required=True, help="Official reference month, YYYY-MM")
    p.add_argument("--delimiter", choices=("comma", "semicolon"), default="comma")
    p.add_argument("--encoding", choices=("utf-8-sig", "latin-1"), default="utf-8-sig")
    p.add_argument("general", type=Path)
    p.add_argument("nonemployed", type=Path)
    p.add_argument("output", type=Path, help="New aggregate-only output, outside the Git workspace recommended")
    args = p.parse_args()
    with (args.general.open(encoding=args.encoding, newline="") as a,
          args.nonemployed.open(encoding=args.encoding, newline="") as b):
        delim = "," if args.delimiter == "comma" else ";"
        rows = gaps(csv.DictReader(a, delimiter=delim), csv.DictReader(b, delimiter=delim), args.period)
    with args.output.open("x", encoding="utf-8", newline="") as stream:
        w = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
