"""Rebuild the quarterly labour covariates from frozen public observations."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "peer-coherence-pilot"))
import panel

EDUCATION = "EAP_TEAP_SEX_AGE_EDU_NB"
TOTAL = "EAP_TEAP_SEX_AGE_NB"
AGE = "AGE_YTHADULT_YGE25"
GEOS = {"FR": "FRA", "UK": "GBR", "MK": "MKD", "ME": "MNE", "RS": "SRB"}
VACANCY = "jvs_q_nace2.json.gz"
COLUMNS = ["country", "period", "advanced_pct", "vacancy_pct"]
ILO_FILES = {name: name + "_Q.csv.gz" for name in (EDUCATION, TOTAL)}


def valid_period(period):
    return bool(re.fullmatch(r"[0-9]{4}Q[1-4]", period)) and "1976Q1" <= period <= "2025Q4"


def verified_bytes(snapshot, entry):
    data = gzip.decompress((snapshot / entry["file"]).read_bytes())
    if hashlib.sha256(data).hexdigest() != entry["sha256"]:
        raise ValueError("Source hash mismatch: " + entry["file"])
    return data


def ilo_stock(content, indicator, education=None):
    values, breaks, seen = {}, set(), set()
    for row in csv.DictReader(io.StringIO(content)):
        if row["indicator"] != indicator:
            raise ValueError("Unexpected ILOSTAT indicator: " + row["indicator"])
        country, period = key = row["ref_area"], row["time"]
        if not valid_period(period) or panel.SURVEYS.get(country) != row["source"]:
            continue
        if row["sex"] != "SEX_T" or row["classif1"] != AGE:
            continue
        if education is not None and row["classif2"] != education:
            continue
        if key in seen:
            raise ValueError(f"Duplicate ILOSTAT stock: {indicator} {key}")
        seen.add(key)
        if row["obs_status"] == "B":
            breaks.add(key)
        if not row["obs_value"] or row["obs_status"]:
            continue
        value = float(row["obs_value"])
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"Invalid ILOSTAT stock: {indicator} {key} {value}")
        values[key] = value
    return values, breaks


def eurostat_rates(dataset):
    required = {"freq": "Q", "s_adj": "NSA", "nace_r2": "B-S", "sizeclas": "TOTAL", "indic_em": "JVR"}
    if set(dataset["id"]) != required.keys() | {"geo", "time"} or dataset["extension"]["id"] != "JVS_Q_NACE2":
        raise ValueError("Unexpected Eurostat vacancy dataset")
    index = {}
    for dimension, size in zip(dataset["id"], dataset["size"], strict=True):
        categories = dataset["dimension"][dimension]["category"]["index"]
        if set(categories.values()) != set(range(size)):
            raise ValueError(f"Invalid Eurostat dimension index: {dimension}")
        if dimension in required and set(categories) != {required[dimension]}:
            raise ValueError(f"Unexpected Eurostat vacancy dimension: {dimension}")
        index[dimension] = categories
    if not index["geo"].keys() <= GEOS.keys():
        raise ValueError("Unexpected Eurostat vacancy geographies")
    strides = {name: math.prod(dataset["size"][i + 1:]) for i, name in enumerate(dataset["id"])}
    values, flags = {}, {}
    for geo, g in index["geo"].items():
        for time, t in index["time"].items():
            period = time.replace("-", "")
            if not valid_period(period):
                continue
            key = GEOS[geo], period
            position = str(g * strides["geo"] + t * strides["time"])
            status = dataset.get("status", {}).get(position, "")
            if status:
                flags[key] = status
            value = dataset["value"].get(position)
            # A reported definition difference or unreliable observation is
            # not comparable; provisional or estimated observations may be.
            if value is None or not set(status) <= {"p", "e", " "}:
                continue
            if not 0 <= value <= 100:
                raise ValueError(f"Invalid Eurostat vacancy rate: {key} {value}")
            values[key] = value
    return values, flags


def render(snapshot, data):
    manifest = json.loads((snapshot / "manifest.json").read_text())
    sources = {entry["file"]: verified_bytes(snapshot, entry) for entry in manifest}
    if len(manifest) != len(sources) or set(sources) != {VACANCY, *ILO_FILES.values()}:
        raise ValueError("Unexpected labour source manifest")
    advanced, advanced_breaks = ilo_stock(sources[ILO_FILES[EDUCATION]].decode("utf-8-sig"),
                                          EDUCATION, "EDU_AGGREGATE_ADV")
    total, total_breaks = ilo_stock(sources[ILO_FILES[TOTAL]].decode("utf-8-sig"), TOTAL)
    vacancies, vacancy_flags = eurostat_rates(json.loads(sources[VACANCY]))
    ilo_breaks = advanced_breaks | total_breaks
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(COLUMNS)
    audit = {"ilo_breaks": sorted(ilo_breaks),
             "eurostat_flags": sorted((*key, flag) for key, flag in vacancy_flags.items()),
             "coverage": {}}
    for country, series in sorted(data.items()):
        counts = audit["coverage"][country] = {"panel": len(series), "advanced_pct": 0, "vacancy_pct": 0}
        for quarter in sorted(series):
            key = country, panel.quarter(quarter)
            numerator, denominator = advanced.get(key), total.get(key)
            edu = ""
            if (not series[quarter][1] and key not in ilo_breaks and numerator is not None
                    and denominator is not None and denominator > 0):
                if numerator > denominator:
                    raise ValueError(f"Advanced labour force exceeds total for {key}")
                edu = f"{100 * numerator / denominator:.6f}"
                counts["advanced_pct"] += 1
            vacancy = vacancies.get(key)
            counts["vacancy_pct"] += vacancy is not None
            writer.writerow([*key, edu, vacancy])
    return output.getvalue(), audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", action="store_true", help="print coverage and source flags instead of CSV")
    args = parser.parse_args()
    content, audit = render(ROOT / "labour_raw", panel.read())
    sys.stdout.write(json.dumps(audit, indent=2) + "\n" if args.audit else content)


if __name__ == "__main__":
    main()
