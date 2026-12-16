"""Build the frozen 2015–25 regional comparison offline. See README.md for scope."""
import csv
import gzip
import hashlib
import io
import json
import math
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
REGIONS = {"Latin America": ("CHL", "COL", "DOM", "URY"), "Balkans": ("MKD", "MNE", "SRB")}
COUNTRIES = {c: region for region, members in REGIONS.items() for c in members}
QUARTERS = [f"{year}-Q{q}" for year in range(2015, 2026) for q in range(1, 5)]
AGES = {"AGE_YTHADULT_YGE15": "15+", "AGE_YTHADULT_Y15-24": "15-24", "AGE_YTHADULT_YGE25": "25+"}
RATES = {"EAP_DWAP": "participation_pct", "EMP_DWAP": "employment_pct", "UNE_DEAP": "unemployment_pct"}
STOCKS = {"POP_XWAP": "population_k", "EAP_TEAP": "labour_force_k", "EMP_TEMP": "employed_k",
          "UNE_TUNE": "unemployed_k", "EIP_TEIP": "inactive_k"}
FIELDS = {**RATES, **STOCKS}
EDUCATION = {"EDU_AGGREGATE_" + code: "lf25_" + code.lower() + "_k"
             for code in ("LTB", "BAS", "INT", "ADV", "X")}
DURATION = {"DUR_AGGREGATE_MLT6": "u_lt6_k", "DUR_AGGREGATE_MGE6LT12": "u_6to12_k",
            "DUR_AGGREGATE_MGE12": "u_ge12_k", "DUR_AGGREGATE_X": "u_unknown_k",
            "DUR_DETAILS_MLT1": "u_lt1_k"}
# Additional breaks reported by Eurostat in the archived cross-check, not ILOSTAT flags.
CROSS_BREAKS = {("MNE", "2019-Q1"), ("MNE", "2021-Q1"), ("MKD", "2021-Q1"), ("SRB", "2021-Q1")}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def eurostat(document, name):
    dimensions = document["id"]
    codes = []
    for dim in dimensions:
        index = document["dimension"][dim]["category"]["index"]
        codes.append(sorted(index, key=index.get))
    for flat, coordinates in enumerate(product(*codes)):
        key = str(flat)
        pos = dict(zip(dimensions, coordinates))
        if pos["time"] not in QUARTERS or key not in document["value"]:
            continue
        measure = pos.get("wstatus", pos.get("indic_em"))
        yield dict(country={"RS": "SRB", "MK": "MKD", "ME": "MNE"}[pos["geo"]],
                   period=pos["time"], dataset=name, measure=measure, adjustment=pos["s_adj"],
                   unit=pos.get("unit", "percent" if measure == "JVR" else "posts"),
                   value=document["value"][key], status=document.get("status", {}).get(key, ""),
                   raw_index=flat)


def load():
    data, surveys, external = defaultdict(dict), {}, []
    raw = ROOT / "raw"
    for item in json.loads((raw / "manifest.json").read_text()):
        path = raw / item["file"]
        blob = gzip.decompress(path.read_bytes())
        if digest(blob) != item["sha256"]:
            raise ValueError(f"Checksum mismatch: {path.name}")
        if path.name.endswith(".json.gz"):
            external.extend(eurostat(json.loads(blob), path.name.split(".")[0]))
            continue
        for r in csv.DictReader(io.StringIO(blob.decode("utf-8-sig"))):
            c, t = r["ref_area"], r["time"].replace("Q", "-Q")
            if t not in QUARTERS:
                continue
            sex, age = r["sex"].removeprefix("SEX_"), AGES[r["classif1"]]
            field = FIELDS[r["indicator"][:8]]
            if "classif2" in r:
                field = (EDUCATION if "_EDU_" in r["indicator"] else DURATION).get(r["classif2"])
                if not field or (field in EDUCATION.values() and age != "25+"):
                    continue
            key = c, t, sex, age
            if c not in COUNTRIES or surveys.setdefault(c, r["source"]) != r["source"]:
                raise ValueError(f"Unexpected country or survey change: {key}")
            if field in data[key]:
                raise ValueError(f"Duplicate observation: {key} {field}")
            value = float(r["obs_value"]) if r["obs_value"] else None
            if value is not None and (not math.isfinite(value) or value < 0 or
                                      (field in RATES.values() and value > 100)):
                raise ValueError(f"Invalid value: {key} {field}")
            data[key][field] = value, r["obs_status"]
    return data, surveys, external


def assemble(data, surveys):
    main, strata = [], []
    for c, t, sex, age in product(COUNTRIES, QUARTERS, ("T", "F", "M"), AGES.values()):
        key = c, t, sex, age
        cells = data[key]
        if not set(FIELDS.values()) <= cells.keys():
            raise ValueError(f"Missing series for {key}")
        flags = {field: cells[field][1] for field in FIELDS.values() if cells[field][1]}
        row = dict(region=COUNTRIES[c], country=c, period=t, survey=surveys[c], sex=sex, age=age,
                   break_flag=int("B" in flags.values() or (c, t) in CROSS_BREAKS),
                   flags=";".join(f"{k}:{v}" for k, v in flags.items()))
        row.update({f: cells[f][0] for f in FIELDS.values()})
        p, e, u = (row[f] for f in RATES.values())
        row["identity_gap_pp"] = None if None in (p, e, u) else round(e - p * (1 - u/100), 8)
        if age != "15+" or sex != "T":
            strata.append(row)
            continue
        if None in row.values() or "U" in flags.values():
            raise ValueError(f"Incomplete or unreliable core: {key}")
        adult = data[c, t, "T", "25+"]
        row["lf25_total_k"] = adult["labour_force_k"][0]
        notes = []
        for group, source in ((EDUCATION, adult), (DURATION, cells)):
            for f in group.values():
                row[f], status = source.get(f, (None, ""))
                if status:
                    notes.append(f"{f}:{status}")
        row["extension_flags"] = ";".join(notes)
        advanced, status = adult.get("lf25_adv_k", (None, ""))
        row["advanced_lf25_pct"] = None if advanced is None or status == "U" else round(
            100 * advanced / row["lf25_total_k"], 6)
        main.append(row)
    return main, strata


def contrasts(main):
    for t in QUARTERS:
        peers = [r for r in main if r["period"] == t]
        row = dict(period=t, breaks=";".join(r["country"] for r in peers if r["break_flag"]))
        for field in RATES.values():
            latam, balkans = (mean(r[field] for r in peers if r["region"] == region) for region in REGIONS)
            row[field + "_latam"] = round(latam, 6)
            row[field + "_balkans"] = round(balkans, 6)
            row[field + "_gap_pp"] = round(latam - balkans, 6)
        yield row


def build(out):
    data, surveys, external = load()
    main, strata = assemble(data, surveys)
    tables = {"countries.csv": main, "strata.csv": strata, "contrast.csv": list(contrasts(main)),
              "eurostat.csv": external}
    counts = Counter(r["period"] for r in main if r["advanced_lf25_pct"] is not None)
    audit = dict(rows={k: len(v) for k, v in tables.items()},
                 max_abs_identity_gap_pp=max(abs(r["identity_gap_pp"]) for r in main),
                 advanced_common_quarters=[t for t in QUARTERS if counts[t] == len(COUNTRIES)],
                 observations_by_country={c: sum(r["country"] == c for r in main) for c in COUNTRIES},
                 breaks=[r["country"] + ":" + r["period"] for r in main if r["break_flag"]],
                 sha256={})
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        path = out / name
        with path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        audit["sha256"][name] = digest(path.read_bytes())
    (out / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT)
