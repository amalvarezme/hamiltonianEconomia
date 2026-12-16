"""Read the frozen BLS CPS monthly labour force status flows from FRED."""

import csv
import gzip
from datetime import date
from pathlib import Path


RAW_PATH = "cps_raw/fred_cps_nsa_2026-12-16.csv.gz"
SERIES = (
    ("E", "E", "LNU07000000"),
    ("E", "U", "LNU07400000"),
    ("E", "I", "LNU07800000"),
    ("U", "E", "LNU07100000"),
    ("U", "U", "LNU07500000"),
    ("U", "I", "LNU07900000"),
    ("I", "E", "LNU07200000"),
    ("I", "U", "LNU07600000"),
    ("I", "I", "LNU08000000"),
)


def records():
    """Yield one record per core cell and destination month, without network access."""
    with gzip.open(Path(__file__).parent / RAW_PATH, "rt", encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != ["observation_date", *(series for _, _, series in SERIES)]:
            raise ValueError(f"{RAW_PATH}: unexpected series header")
        previous_month = None
        for row in reader:
            if len(row) != len(SERIES) + 1:
                raise ValueError(f"{RAW_PATH}: expected nine cells on line {reader.line_num}")
            observation, *values = row
            month = date.fromisoformat(observation)
            month_number = 12 * month.year + month.month
            if month.day != 1 or observation != month.isoformat() or (
                previous_month is not None and month_number != previous_month + 1
            ):
                raise ValueError(f"{RAW_PATH}: invalid month sequence at {observation!r}")
            previous_month = month_number
            period = observation[:7]
            period_flag = "modeled" if period == "1994-01" else ""
            for (origin, destination, series), raw in zip(SERIES, values):
                if raw and not (raw.isascii() and raw.isdecimal()):
                    raise ValueError(f"{RAW_PATH}: invalid value on {series}/{observation}")
                value = float(raw) if raw else None
                yield {
                    "country": "USA",
                    "provider": "BLS_CPS",
                    "period": period,
                    "frequency": "M",
                    "adjustment": "NSA",
                    "unit": "thousands",
                    "age": "16+",
                    "origin": origin,
                    "destination": destination,
                    "value": value,
                    "flag": "missing" if value is None else period_flag,
                    "source_ref": f"{RAW_PATH}#{series}/{observation}",
                }
