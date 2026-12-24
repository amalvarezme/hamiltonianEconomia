"""Fetch quarterly real GDP (Eurostat namq_10_gdp, World Bank Global Economic Monitor), 1997Q1 to 2022Q4.

Public anonymous APIs; every request stops at 2022Q4. Writes raw/ and raw/manifest.json.
Usage: python3 download.py
"""
import datetime
import hashlib
import json
import urllib.request
from pathlib import Path
from urllib.parse import urlencode

RAW = Path(__file__).resolve().parent / "raw"
GEO = dict(zip("AUT BEL CHE CYP CZE DEU FIN GRC HUN ITA LTU NLD NOR POL PRT ROU SVN SWE TUR SRB MNE MKD".split(),
               "AT BE CH CY CZ DE FI EL HU IT LT NL NO PL PT RO SI SE TR RS ME MK".split()))
LATAM = ("COL", "CHL", "MEX", "PER", "URY", "DOM")
S_ADJ = ("NSA", "SCA", "SA")                       # preference: unadjusted; adjusted only where it is missing
UNITS = ("CLV_I10", "CLV10_MNAC", "CLV_I15", "CLV15_MNAC", "CLV_I20", "CLV20_MNAC")   # chain-linked volumes
WB = ("NYGDPMKTPSAKD", "NYGDPMKTPSAKN")            # GEM constant-price GDP (seasonally adjusted only)
EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/namq_10_gdp?"
LICENSE = dict(eurostat="Eurostat reuse policy (Commission Decision 2011/833/EU): reuse authorised with source "
                        "acknowledgement; https://ec.europa.eu/eurostat/help/copyright-notice",
               worldbank="CC BY 4.0, Global Economic Monitor; https://datacatalog.worldbank.org/search/dataset/0037798")


def requests():
    for c, g in GEO.items():
        q = [("format", "JSON"), ("na_item", "B1GQ"), ("geo", g)] + [("s_adj", a) for a in S_ADJ] + \
            [("unit", u) for u in UNITS] + [("sinceTimePeriod", "1997-Q1"), ("untilTimePeriod", "2022-Q4")]
        yield "eurostat", f"eurostat/{c}.json", EUROSTAT + urlencode(q)
    for ind in WB:
        yield "worldbank", f"worldbank/{ind}.json", (
            f"https://api.worldbank.org/v2/country/{';'.join(LATAM)}/indicator/{ind}?"
            "source=15&format=json&per_page=5000&date=1997Q1:2022Q4")


def main():
    items = []
    for provider, name, url in requests():
        path = RAW / name
        path.parent.mkdir(parents=True, exist_ok=True)
        stamp = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        item = dict(file=name, url=url, timestamp=stamp, provider=provider, license=LICENSE[provider])
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            path.write_bytes(data)
            item.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
        except urllib.error.HTTPError as e:          # recorded and left masked; never worked around
            item.update(error=f"HTTP {e.code}")
        items.append(item)
        print(name, item.get("bytes", item.get("error")))
    (RAW / "manifest.json").write_text(json.dumps(dict(sources=items), indent=1) + "\n")


if __name__ == "__main__":
    main()
