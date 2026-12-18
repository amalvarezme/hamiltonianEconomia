"""Single frozen download for the v05 held-out evaluation (operator authorization 2026-12-18).

Fetches the same requests as the development snapshot (sources.ilostat_requests, eurostat.requests and the
lfsi_long_q release request) into raw-v05/, never touching raw/ or the development flows snapshot, and writes
raw-v05/manifest.json with URL, retrieval timestamp and sha256 of the uncompressed bytes. Refuses to run when
raw-v05/manifest.json already exists: v05 allows one download.

Usage: python3 heldout_fetch.py   (network: public ILOSTAT and Eurostat APIs, no credentials)
"""
import datetime
import gzip
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

import eurostat
import sources as s

HERE = Path(__file__).resolve().parent
OUT = HERE / "raw-v05"
FLOWS = ("lfsi_long_q", "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/lfsi_long_q"
         "?format=JSON&lang=en&sex=T&unit=THS_PER&s_adj=NSA")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
    with urllib.request.urlopen(req, timeout=600) as resp:
        return resp.read()


def main():
    if (OUT / "manifest.json").exists():
        sys.exit("raw-v05/manifest.json exists: the v05 download was already made and is frozen")
    jobs = [(f, u, dict(meta)) for f, u, meta in s.ilostat_requests()]
    jobs += [(f"eurostat/{ds}.json.gz", u, dict(provider="eurostat", dataset=ds)) for ds, u in eurostat.requests()]
    jobs += [(f"flows/{FLOWS[0]}.json.gz", FLOWS[1], dict(provider="eurostat", dataset=FLOWS[0]))]
    items = []
    for file, url, meta in jobs:
        data = get(url)
        path = OUT / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(gzip.compress(data, mtime=0))
        items.append(dict(file=file, url=url, retrieved_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                          bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), **meta))
        print(f"{file}: {len(data)} bytes")
    (OUT / "manifest.json").write_text(json.dumps({"protocol": "v05", "sources": items}, indent=1) + "\n")


if __name__ == "__main__":
    main()
