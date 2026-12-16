"""Build the quarterly macro CSV offline from the frozen GEM monthly release."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "peer-coherence-pilot"))
import panel

INDICATORS = {
    "CPTOTNSXN": "cpi_yoy",
    "DPANUSLCU": "fx_yoy",
    "IPTOTNSKD": "industry_yoy",
}
MONTH = re.compile(r"(\d{4})M(0[1-9]|1[0-2])")


def load(raw):
    """Verify and read source responses, including the distinction between null and zero."""
    snapshots = json.loads((raw / "manifest.json").read_text(encoding="utf-8"))
    series = {field: defaultdict(dict) for field in INDICATORS.values()}
    for snapshot in snapshots:
        file = snapshot["file"]
        content = gzip.decompress((raw / file).read_bytes())
        if hashlib.sha256(content).hexdigest() != snapshot["sha256"]:
            raise ValueError(f"GEM source hash mismatch: {file}")
        header, records = json.loads(content)
        if int(header["pages"]) != 1 or int(header["total"]) != len(records) or header["sourceid"] != "15":
            raise ValueError(f"Unexpected or incomplete GEM response: {file}")
        indicator = snapshot["indicator"]
        field = INDICATORS[indicator]
        for record in records:
            # GEM leaves countryiso3code empty and puts ISO3 in country.id.
            country = record["country"]["id"]
            match = MONTH.fullmatch(record["date"])
            if (country not in panel.SURVEYS or record["indicator"]["id"] != indicator or not match
                    or not "1976M01" <= record["date"] <= "2025M12"):
                raise ValueError(f"Unexpected GEM observation: {record}")
            date = tuple(map(int, match.groups()))
            values = series[field][country]
            if date in values:
                raise ValueError(f"Duplicate GEM observation: {indicator} {country} {record['date']}")
            values[date] = None if record["obs_status"] else record["value"]
    return series


def yoy(months, t):
    """Percent change of the quarter's mean level from the same quarter a year ago."""
    year, quarter_index = divmod(t, 4)
    means = []
    for y in (year, year - 1):
        values = [months.get((y, m)) for m in range(3 * quarter_index + 1, 3 * quarter_index + 4)]
        if any(v is None or not math.isfinite(v) or v <= 0 for v in values):
            return None
        means.append(math.fsum(values) / 3)
    return 100 * (means[0] / means[1] - 1)


def write_csv(out, grid, series):
    writer = csv.writer(out, lineterminator="\n")
    fields = list(INDICATORS.values())
    writer.writerow(["country", "period", *fields])
    for country in sorted(grid):
        months = [series.get(field, {}).get(country, {}) for field in fields]
        for t in sorted(grid[country]):
            values = [yoy(view, t) for view in months]
            writer.writerow([country, panel.quarter(t), *[None if v is None else f"{v:.12g}" for v in values]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify macro.csv against the frozen inputs without writing it.")
    args = parser.parse_args()
    out = io.StringIO()
    write_csv(out, panel.read(), load(ROOT / "macro_raw"))
    result = out.getvalue().encode("utf-8")
    path = ROOT / "macro.csv"
    if args.check:
        if path.read_bytes() != result:
            parser.exit(1, "macro.csv does not match the frozen inputs\n")
        print("macro.csv matches the frozen inputs")
    else:
        path.write_bytes(result)


if __name__ == "__main__":
    main()
