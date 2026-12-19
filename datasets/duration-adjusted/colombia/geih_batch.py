"""Run the GEIH 2024 clock audit on local ZIPs without extracting microdata."""
import argparse
import csv
from io import BytesIO, TextIOWrapper
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

from marco2018 import gaps

MAX_MEMBER_BYTES = 64 * 1024 * 1024


def member_names(archive):
    candidates = [
        i for i in archive.infolist()
        if not i.is_dir() and i.filename.casefold().endswith(".csv")
    ]
    result = []
    for prefix in ("caracter", "no ocupados"):
        matches = [
            i for i in candidates
            if PurePosixPath(i.filename).name.casefold().startswith(prefix)
        ]
        if len(matches) != 1 or matches[0].file_size > MAX_MEMBER_BYTES:
            raise ValueError(f"Expected exactly one bounded CSV module: {prefix}")
        result.append(matches[0])
    return result


def vintage(rows, period):
    for row in rows:
        if row.get("PER") != period[:4]:
            raise ValueError("CSV does not match requested reference year")
        yield row


def audit_csv_zip(archive, period):
    general, nonemployed = member_names(archive)
    with (archive.open(general) as a, archive.open(nonemployed) as b):
        options = dict(encoding="latin-1", newline="")
        x = csv.DictReader(TextIOWrapper(a, **options), delimiter=";")
        y = csv.DictReader(TextIOWrapper(b, **options), delimiter=";")
        return gaps(vintage(x, period), vintage(y, period), period)


def run_month(path, period):
    with ZipFile(path) as outer:
        nested = [
            i for i in outer.infolist()
            if not i.is_dir() and PurePosixPath(i.filename).name.casefold() == "csv.zip"
        ]
        if not nested:
            return audit_csv_zip(outer, period)
        if len(nested) != 1 or nested[0].file_size > MAX_MEMBER_BYTES:
            raise ValueError("Expected one bounded inner CSV.zip")
        with ZipFile(BytesIO(outer.read(nested[0]))) as inner:
            return audit_csv_zip(inner, period)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--month", nargs=2, action="append", required=True, metavar=("YYYY-MM", "ZIP"))
    p.add_argument("--output", required=True, type=Path, help="Fresh aggregate CSV")
    args = p.parse_args()
    if len({period for period, _ in args.month}) != len(args.month):
        p.error("Duplicate reference month")
    rows = [row for month, path in sorted(args.month) for row in run_month(path, month)]
    with args.output.open("x", encoding="utf-8", newline="") as stream:
        w = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
