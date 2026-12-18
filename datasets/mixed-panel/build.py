"""Build the harmonized country-quarter panel from the ILOSTAT snapshots in raw/.

One survey per country-quarter: where several ILOSTAT sources report the same
quarter, keep the source with the longest coverage of the 15+ unemployment rate.
Every indicator of a country-quarter is read from that same source. A change of
source, or an ILOSTAT break status ("B"), marks a break at that quarter. Nothing
is imputed or spliced. Usage: python3 build.py  (offline; writes panel.csv)
"""
import csv
import gzip
import io
import json
import hashlib
from collections import Counter, defaultdict
from pathlib import Path

import sources as s

HERE = Path(__file__).resolve().parent
AGE = {"AGE_YTHADULT_YGE15": "15", "AGE_YTHADULT_Y15-24": "1524", "AGE_YTHADULT_YGE25": "25"}
EDU = {"EDU_AGGREGATE_TOTAL": "tot", "EDU_AGGREGATE_LTB": "ltb", "EDU_AGGREGATE_BAS": "bas",
       "EDU_AGGREGATE_INT": "int", "EDU_AGGREGATE_ADV": "adv", "EDU_AGGREGATE_X": "x"}
FIELDS = ("une15", "une1524", "une25", "part15", "emp15", "pop15", "lf15", "unemp15", "ltu12",
          "share_adv", "share_int", "share_bas", "share_ltb", "une_adv", "une_int", "une_bas")


def quarter(text):
    year, q = text.split("Q")
    return int(year) * 4 + int(q) - 1


def read(name):
    raw = gzip.open(HERE / "raw/ilostat" / f"{name}_Q.csv.gz", "rt", encoding="utf-8-sig").read()
    return list(csv.DictReader(io.StringIO(raw)))


def choose_sources(une):
    """country -> {quarter: source}: the longest-covering source wherever several report a quarter."""
    span = Counter((r["ref_area"], r["source"]) for r in une if r["classif1"] == "AGE_YTHADULT_YGE15")
    best = {}
    for r in une:
        if r["classif1"] != "AGE_YTHADULT_YGE15" or r["obs_value"] == "":
            continue
        key = (r["ref_area"], quarter(r["time"]))
        if key not in best or span[(r["ref_area"], r["source"])] > span[(r["ref_area"], best[key])]:
            best[key] = r["source"]
    out = defaultdict(dict)
    for (c, q), src in best.items():
        out[c][q] = src
    return out


def build():
    une = read("UNE_DEAP_SEX_AGE_RT")
    chosen = choose_sources(une)
    cells, breaks = defaultdict(dict), set()

    def take(rows, field_of):
        for r in rows:
            c, q = r["ref_area"], quarter(r["time"])
            if chosen.get(c, {}).get(q) != r["source"] or r["obs_value"] == "":
                continue
            field = field_of(r)
            if field:
                cells[c, q][field] = float(r["obs_value"])
                if r["obs_status"] == "B":
                    breaks.add((c, q))

    take(une, lambda r: "une" + AGE[r["classif1"]])
    take(read("EAP_DWAP_SEX_AGE_RT"), lambda r: "part15" if r["classif1"] == "AGE_YTHADULT_YGE15" else None)
    take(read("EMP_DWAP_SEX_AGE_RT"), lambda r: "emp15" if r["classif1"] == "AGE_YTHADULT_YGE15" else None)
    take(read("POP_XWAP_SEX_AGE_NB"), lambda r: "pop15" if r["classif1"] == "AGE_YTHADULT_YGE15" else None)
    take(read("EAP_TEAP_SEX_AGE_NB"), lambda r: "lf15" if r["classif1"] == "AGE_YTHADULT_YGE15" else None)
    take(read("UNE_TUNE_SEX_AGE_DUR_NB"), lambda r: {"DUR_AGGREGATE_TOTAL": "unemp15",
                                                     "DUR_AGGREGATE_MGE12": "dur12"}.get(r["classif2"]))
    take(read("EAP_TEAP_SEX_AGE_EDU_NB"), lambda r: "lfedu_" + EDU[r["classif2"]] if r["classif2"] in EDU else None)
    take(read("UNE_DEAP_SEX_AGE_EDU_RT"), lambda r: {"EDU_AGGREGATE_ADV": "une_adv", "EDU_AGGREGATE_INT": "une_int",
                                                     "EDU_AGGREGATE_BAS": "une_bas"}.get(r["classif2"]))
    rows = []
    for (c, q), v in sorted(cells.items()):
        if "une15" not in v:
            continue
        if v.get("unemp15") and "dur12" in v:
            v["ltu12"] = 100 * v["dur12"] / v["unemp15"]
        if v.get("lfedu_tot"):
            for k in ("adv", "int", "bas", "ltb"):
                if f"lfedu_{k}" in v:
                    v[f"share_{k}"] = 100 * v[f"lfedu_{k}"] / v["lfedu_tot"]
        prev = chosen[c].get(q - 1)
        brk = (c, q) in breaks or (prev is not None and prev != chosen[c][q])
        rows.append(dict(country=c, group=s.GROUP[c], quarter=q, period=f"{q // 4}Q{q % 4 + 1}",
                         source=chosen[c][q], brk=int(brk), **{f: v.get(f, "") for f in FIELDS}))
    return rows


def main():
    rows = build()
    with open(HERE / "panel.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    data = (HERE / "panel.csv").read_bytes()
    audit = dict(rows=len(rows), countries=len({r["country"] for r in rows}),
                 breaks=sum(r["brk"] for r in rows), sha256=hashlib.sha256(data).hexdigest(),
                 coverage={c: [min(r["period"] for r in rows if r["country"] == c),
                               max(r["period"] for r in rows if r["country"] == c),
                               sum(r["country"] == c for r in rows)] for c in s.COUNTRIES})
    (HERE / "audit.json").write_text(json.dumps(audit, indent=1) + "\n")
    print(audit["rows"], "rows,", audit["countries"], "countries,", audit["breaks"], "breaks")


if __name__ == "__main__":
    main()
