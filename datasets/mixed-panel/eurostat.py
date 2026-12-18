"""Eurostat quarterly series for the post-hoc economic-Hamiltonian contrasts (operator authorization 2026-12-17).

- jvs_q_nace2: job vacancy rate (JVR), business economy B-S, all sizes, not seasonally adjusted
  (Beveridge plane: unemployment against vacancies).
- namq_10_gdp: compensation of employees (D1) and GDP (B1GQ), current prices in national currency, not
  seasonally adjusted; wage share = 100 D1 / B1GQ (Goodwin plane: employment rate against wage share).
Latin American countries are not covered by Eurostat. Raw JSON is kept gzipped with a manifest of URL,
date and sha256 of the uncompressed bytes. MIXED_PANEL_EUROSTAT_RAW names another snapshot directory
(protocol v05: raw-v05/eurostat, the frozen held-out download). Usage: python3 eurostat.py fetch | python3 eurostat.py (load check)
"""
import datetime
import gzip
import hashlib
import json
import os
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urlencode

HERE = Path(__file__).resolve().parent
RAW = Path(os.environ.get("MIXED_PANEL_EUROSTAT_RAW", HERE / "raw" / "eurostat"))   # v05: raw-v05/eurostat
URL = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
GEO = {"AT": "AUT", "BE": "BEL", "CH": "CHE", "CY": "CYP", "CZ": "CZE", "DE": "DEU", "FI": "FIN", "EL": "GRC",
       "HU": "HUN", "IT": "ITA", "LT": "LTU", "NL": "NLD", "NO": "NOR", "PL": "POL", "PT": "PRT", "RO": "ROU",
       "SI": "SVN", "SE": "SWE", "TR": "TUR", "RS": "SRB", "ME": "MNE", "MK": "MKD"}
DATASETS = {
    "jvs_q_nace2": {"nace_r2": ["B-S"], "sizeclas": ["TOTAL"], "s_adj": ["NSA"], "indic_em": ["JVR"]},
    "namq_10_gdp": {"na_item": ["D1", "B1GQ"], "unit": ["CP_MNAC"], "s_adj": ["NSA"]},
}


def requests():
    for ds, filters in DATASETS.items():
        pairs = [("format", "JSON"), ("lang", "en"), ("sinceTimePeriod", "2000-Q1")] + [("geo", g) for g in GEO]
        pairs += [(k, v) for k, vals in filters.items() for v in vals]
        yield ds, URL + ds + "?" + urlencode(pairs)


def fetch():
    RAW.mkdir(parents=True, exist_ok=True)
    items = []
    for ds, url in requests():
        req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = resp.read()
        (RAW / f"{ds}.json.gz").write_bytes(gzip.compress(data, mtime=0))
        items.append(dict(dataset=ds, file=f"{ds}.json.gz", url=url, retrieved=datetime.date.today().isoformat(),
                          bytes=len(data), sha256=hashlib.sha256(data).hexdigest()))
        print(ds, len(data), "bytes")
    (RAW / "manifest.json").write_text(json.dumps(items, indent=1) + "\n")


def flatten(doc):
    """JSON-stat to {(dimension codes...): (value, flag)} keyed by a dict of codes."""
    ids, sizes = doc["id"], doc["size"]
    cats = {d: sorted(doc["dimension"][d]["category"]["index"].items(), key=lambda kv: kv[1]) for d in ids}
    for flat, value in doc["value"].items():
        rest, pos = int(flat), {}
        for d, n in zip(reversed(ids), reversed(sizes)):
            rest, pos[d] = divmod(rest, n)
        yield {d: cats[d][pos[d]][0] for d in ids}, float(value), (doc.get("status") or {}).get(flat, "")


def quarter(t):
    y, q = t.split("-Q")
    return int(y) * 4 + int(q) - 1


def load():
    """{(country, quarter index): {"vacancy": pct, "wage_share": pct, "brk_v": bool, "brk_w": bool}}."""
    man = {m["file"]: m for m in json.loads((RAW / "manifest.json").read_text())}
    out = {}
    gdp = {}
    for file, m in man.items():
        data = gzip.decompress((RAW / file).read_bytes())
        if hashlib.sha256(data).hexdigest() != m["sha256"]:
            raise ValueError(f"checksum mismatch: {file}")
        for code, value, flag in flatten(json.loads(data)):
            c, q = GEO[code["geo"]], quarter(code["time"])
            if m["dataset"] == "jvs_q_nace2":
                out.setdefault((c, q), {})["vacancy"] = value
                out[c, q]["brk_v"] = "b" in flag
            else:
                gdp.setdefault((c, q), {})[code["na_item"]] = (value, "b" in flag)
    for k, v in gdp.items():
        if "D1" in v and "B1GQ" in v and v["B1GQ"][0] > 0:
            out.setdefault(k, {})["wage_share"] = 100 * v["D1"][0] / v["B1GQ"][0]
            out[k]["brk_w"] = v["D1"][1] or v["B1GQ"][1]
    return out


if __name__ == "__main__":
    if sys.argv[1:] == ["fetch"]:
        fetch()
    d = load()
    for var in ("vacancy", "wage_share"):
        cs = sorted({c for (c, q), r in d.items() if var in r})
        print(var, len(cs), "countries:", " ".join(f"{c}:{min(q for (cc, q), r in d.items() if cc == c and var in r) // 4}" for c in cs))
