"""Download the declared raw snapshots into raw/ (gzipped) and record URL, date and checksum.

Usage: python3 fetch.py   (network; the build and its tests never call this)
"""
import datetime
import gzip
import hashlib
import json
import os
import urllib.request

import sources as s

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")


def fetch(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        data = resp.read()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:  # sha256 in the manifest is of the uncompressed bytes
        fh.write(gzip.compress(data, mtime=0))
    return data


def main():
    today = datetime.date.today().isoformat()
    items = []
    for file, url, meta in list(s.ilostat_requests()) + list(s.eurostat_requests()):
        data = fetch(url, os.path.join(RAW, file))
        items.append({"file": file, "url": url, "retrieved": today, "bytes": len(data),
                      "sha256": hashlib.sha256(data).hexdigest(), **meta})
        print(f"{file}: {len(data)} bytes")
    with open(os.path.join(RAW, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump({"retrieved": today, "sources": items}, fh, indent=1)


if __name__ == "__main__":
    main()
