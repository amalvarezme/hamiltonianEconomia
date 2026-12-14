"""Build the Colombia contrast panel from the raw snapshots in raw/.

Every output value is one raw source value: no interpolation, no frequency
conversion, no splicing across sources. Unknown classification codes stop the
build. Usage: python3 build.py   (writes panel.csv.gz, coverage.csv, breaks.csv, manifest.json)
"""
import csv
import gzip
import io
import json
import os
from collections import defaultdict

import sources as s

HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = ("country", "freq", "period", "provider", "dataset", "source_series", "variable", "unit",
          "sex", "age", "education", "isced", "duration", "dur_scheme", "dur_lo_m", "dur_hi_m",
          "category", "value", "status", "is_break", "role", "raw_file", "raw_key")
EUROSTAT_VARIABLE = {
    ("lfsq_ugad", "THS_PER"): ("une_count", "thousands"),
    ("lfsq_urgaed", "PC"): ("une_rate", "pct"),
    ("lfsq_agaed", "THS_PER"): ("lf_count", "thousands"),
    ("une_ltu_q", "LTU", "PC_ACT"): ("ltu_rate", "pct_labour_force"),
    ("une_ltu_q", "LTU", "PC_UNE"): ("ltu_share", "pct_unemployed"),
    ("une_ltu_q", "VLTU", "PC_ACT"): ("vltu_rate", "pct_labour_force"),
    ("une_ltu_q", "VLTU", "PC_UNE"): ("vltu_share", "pct_unemployed"),
    ("jvs_q_nace2", "JOBVAC"): ("vacancy_count", "number"),
    ("jvs_q_nace2", "JVR"): ("vacancy_rate", "pct"),
}


def opener(path):
    return gzip.open if path.endswith(".gz") else open


def lookup(table, code, what):
    if code not in table:
        raise ValueError(f"unmapped {what} code: {code!r}")
    return table[code]


def blank(**kw):
    row = dict.fromkeys(FIELDS, "")
    row.update(kw)
    return row


def classify(row, code):
    """Fill age, education, duration or category from one native classification code."""
    if not code:
        return
    if code.startswith("AGE_"):
        row["age"] = lookup(s.AGE, code, "age")
    elif code.startswith("EDU_"):
        row["education"], row["isced"] = lookup(s.EDUCATION, code, "education")
    elif code.startswith("DUR_"):
        scheme, lo, hi = lookup(s.DURATION, code, "duration")
        row.update(duration=code.split("_", 2)[2], dur_scheme=scheme, dur_lo_m=lo, dur_hi_m=hi)
    elif code.startswith("CAT_"):
        row["category"] = code
    else:
        raise ValueError(f"unmapped classification code: {code!r}")


def period(time):
    if "M" in time:
        year, month = time.split("M")
        return f"{year}-{month}", "M"
    if "Q" in time:
        year, quarter = time.replace("-", "").split("Q")
        return f"{year}-Q{quarter}", "Q"
    raise ValueError(f"unsupported period: {time!r}")


def load_ilostat(path, meta):
    rows = []
    with opener(path)(path, "rt", encoding="utf-8-sig", newline="") as fh:
        for line, rec in enumerate(csv.DictReader(fh), start=2):
            if rec["obs_value"] in ("", None):
                continue
            per, freq = period(rec["time"])
            row = blank(country=rec["ref_area"], freq=freq, period=per, provider="ilostat",
                        dataset=meta.get("dataset", rec["indicator"]), source_series=rec["source"],
                        variable=meta["variable"], unit=meta["unit"],
                        sex=lookup(s.SEX, rec["sex"], "sex"), value=float(rec["obs_value"]),
                        status=rec["obs_status"], is_break="B" in rec["obs_status"].upper(),
                        role="primary", raw_file=meta.get("file", os.path.basename(path)), raw_key=str(line))
            classify(row, rec.get("classif1", ""))
            classify(row, rec.get("classif2", ""))
            rows.append(row)
    return rows


def load_eurostat(path, meta):
    with opener(path)(path, "rt", encoding="utf-8") as fh:
        doc = json.load(fh)
    ids, sizes = doc["id"], doc["size"]
    cats = {d: sorted(doc["dimension"][d]["category"]["index"].items(), key=lambda kv: kv[1]) for d in ids}
    status = doc.get("status", {}) or {}
    ds = meta["dataset"]
    rows = []
    for flat, value in sorted(doc["value"].items(), key=lambda kv: int(kv[0])):
        rest, pos = int(flat), {}
        for d, n in zip(reversed(ids), reversed(sizes)):
            rest, pos[d] = divmod(rest, n)
        code = {d: cats[d][pos[d]][0] for d in ids}
        country = lookup(s.EUROSTAT_GEO, code["geo"], "geo")
        key = (ds, code["indic_em"], code["unit"]) if ds == "une_ltu_q" else \
              (ds, code["indic_em"]) if ds == "jvs_q_nace2" else (ds, code.get("unit"))
        variable, unit = EUROSTAT_VARIABLE.get(key, (meta.get("variable"), meta.get("unit")))
        if not variable:
            raise ValueError(f"unmapped Eurostat series: {key!r}")
        per, freq = period(code["time"])
        flag = status.get(flat, "")
        row = blank(country=country, freq=freq, period=per, provider="eurostat", dataset=ds,
                    source_series=ds, variable=variable, unit=unit, sex=lookup(s.SEX, code.get("sex", "T"), "sex"),
                    value=float(value), status=flag, is_break="b" in flag,
                    role="crosscheck" if (ds, country) in s.EUROSTAT_CROSSCHECK else "primary",
                    raw_file=meta.get("file", os.path.basename(path)), raw_key=flat)
        if "age" in code:
            row["age"] = lookup(s.AGE, code["age"], "age")
        if "isced11" in code:
            row["education"], row["isced"] = lookup(s.EDUCATION, code["isced11"], "education")
        if "duration" in code:
            scheme, lo, hi = lookup(s.DURATION, code["duration"], "duration")
            row.update(duration=code["duration"], dur_scheme=scheme, dur_lo_m=lo, dur_hi_m=hi)
        rows.append(row)
    return rows


def row_key(r):
    return tuple(r[k] for k in ("country", "freq", "period", "provider", "dataset", "source_series",
                                "variable", "unit", "sex", "age", "education", "duration", "dur_scheme", "category"))


def build(raw_dir):
    with open(os.path.join(raw_dir, "manifest.json"), encoding="utf-8") as fh:
        raw_manifest = json.load(fh)
    panel = []
    for item in raw_manifest["sources"]:
        meta = dict(item)
        loader = load_ilostat if item["provider"] == "ilostat" else load_eurostat
        panel += [r for r in loader(os.path.join(raw_dir, item["file"]), meta) if r["country"] in s.COUNTRIES]
    seen = set()
    for r in panel:
        k = row_key(r)
        if k in seen:
            raise ValueError(f"duplicate panel cell: {k}")
        seen.add(k)
    panel.sort(key=row_key)
    cov = defaultdict(set)
    for r in panel:
        cov[(r["country"], r["freq"], r["provider"], r["dataset"], r["variable"], r["role"])].add(r["period"])
    coverage = [dict(country=c, freq=f, provider=p, dataset=d, variable=v, role=role,
                     first=min(ps), last=max(ps), n_periods=len(ps))
                for (c, f, p, d, v, role), ps in sorted(cov.items())]
    breaks = sorted({(r["country"], r["freq"], r["provider"], r["dataset"], r["period"])
                     for r in panel if r["is_break"]})
    breaks = [dict(zip(("country", "freq", "provider", "dataset", "period"), b)) for b in breaks]
    counts = defaultdict(int)
    for r in panel:
        counts[f"{r['country']}/{r['freq']}"] += 1
    manifest = {"retrieved": raw_manifest["retrieved"], "sources": raw_manifest["sources"],
                "interpolated": False, "spliced": False, "rows": len(panel), "rows_by_country_freq": dict(sorted(counts.items())),
                "countries": list(s.COUNTRIES)}
    return panel, coverage, breaks, manifest


def write_csv(path, rows, fields):
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
    data = buf.getvalue().encode("utf-8")
    with open(path, "wb") as fh:  # gzip with a fixed timestamp so rebuilds are byte-identical
        fh.write(gzip.compress(data, mtime=0) if path.endswith(".gz") else data)


def main():
    panel, coverage, breaks, manifest = build(os.path.join(HERE, "raw"))
    write_csv(os.path.join(HERE, "panel.csv.gz"), panel, FIELDS)
    write_csv(os.path.join(HERE, "coverage.csv"), coverage, list(coverage[0]))
    write_csv(os.path.join(HERE, "breaks.csv"), breaks, ["country", "freq", "provider", "dataset", "period"])
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=1)
    print(f"{len(panel)} rows, {len(coverage)} coverage lines, {len(breaks)} break periods")


if __name__ == "__main__":
    main()
