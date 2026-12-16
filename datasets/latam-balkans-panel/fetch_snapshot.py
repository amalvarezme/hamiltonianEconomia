"""Repeat the public source queries in a NEW folder. Do not replace the study release."""
import csv
import gzip
import hashlib
import io
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent


def main(out):
    out.mkdir(parents=True, exist_ok=False)
    manifest = json.loads((ROOT / "raw/manifest.json").read_text())
    for entry in manifest:
        name, url = entry["file"], entry["url"]
        query = Request(url, headers={"User-Agent": "research-client"})
        with urlopen(query, timeout=90) as response:
            data = response.read()
        if name.endswith(".json.gz"):
            rows = len(json.loads(data)["value"])
        else:
            records = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
            rows = 0
            for r in records:
                if r["indicator"] + "_Q.csv.gz" != name:
                    raise ValueError(f"Unexpected indicator for {name}")
                rows += 1
        if not rows:
            raise ValueError(f"Empty response for {name}")
        (out / name).write_bytes(gzip.compress(data, mtime=0))
        entry.update(rows=rows, retrieved_utc=datetime.now(timezone.utc).isoformat(),
                     sha256=hashlib.sha256(data).hexdigest())
        print(name, rows, flush=True)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
