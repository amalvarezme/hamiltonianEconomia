"""Read frozen national monthly labour-status flows from Uruguay's INE."""

import csv
from pathlib import Path

_DATA = Path(__file__).parent / "latin_raw" / "ury_ine_ech.csv"


def records():
    """Yield one published count per origin/destination pair, without filling."""
    with _DATA.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            for origin in "EUI":
                for destination in "EUI":
                    yield {
                        "country": "URY",
                        "provider": "URY_INE_ECH",
                        "period": row["period"],
                        "frequency": "M",
                        "adjustment": "unspecified",
                        "unit": "thousands",
                        "age": "14+",
                        "origin": origin,
                        "destination": destination,
                        "value": float(row[origin + destination]),
                        "flag": "",
                        "source_ref": (
                            f"latin_raw/{_DATA.name}#{row['period']}/{row['table']}"
                            f"/{origin}/{destination}"
                        ),
                    }
