"""Lead-one Mexico reference forecasts, using first-published national ENOE rates."""

import argparse
import hashlib
import json
from datetime import date
from decimal import Decimal
from pathlib import Path


def shift_month(month, offset):
    y, m = map(int, month.split("-"))
    yr, index = divmod(y * 12 + m - 1 + offset, 12)
    return f"{yr:04d}-{index + 1:02d}"


def predict(records, origin):
    date.fromisoformat(origin)
    target = shift_month(origin[:7], 1)
    available = {month: item for month, item in records.items() if item[0] <= origin}
    last = max(available)
    same_season = shift_month(target, -12)
    if same_season not in available:
        raise ValueError(f"missing seasonal reference at {origin}: {same_season}")
    return dict(origin_date=origin, target_month=target, persistence_month=last,
                persistence_release=available[last][0], persistence=str(available[last][1]),
                seasonal_naive_month=same_season, seasonal_naive_release=available[same_season][0],
                seasonal_naive=str(available[same_season][1]))


def score(records, forecasts):
    rows = []
    for f in forecasts:
        if f != predict(records, f["origin_date"]):
            raise ValueError("forecast does not match release-safe rules")
        released, observed = records[f["target_month"]]
        if released <= f["origin_date"]:
            raise ValueError("target was already available at origin")
        errors = {k: str(abs(Decimal(f[k]) - observed)) for k in ("persistence", "seasonal_naive")}
        rows.append(dict(f, actual=str(observed), target_release=released, absolute_error_pp=errors))
    if not rows or len({f["origin_date"] for f in rows}) != len(rows):
        raise ValueError("expected distinct paired origins")
    return dict(
        origins=len(rows), rows=rows,
        mae_pp={k: str(sum(Decimal(r["absolute_error_pp"][k]) for r in rows) / len(rows))
                for k in ("persistence", "seasonal_naive")})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("operation", choices=("predict", "score"))
    p.add_argument("--input", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--predictions", type=Path)
    args = p.parse_args()
    raw = args.input.read_bytes()
    data = json.loads(raw)["records"]
    records = {r["reference_month"]: (r["publication_date"], Decimal(r["national_nsa_unemployment_rate"]))
               for r in data}
    if len(records) != len(data):
        p.error("duplicate source month")
    digest = hashlib.sha256(raw).hexdigest()
    if args.operation == "predict":
        out = dict(input_sha256=digest, forecasts=[predict(records, f"2025-{m:02d}-15")
                                                   for m in range(1, 13)])
    else:
        if args.predictions is None:
            p.error("scoring requires the frozen prediction file")
        raw_predictions = args.predictions.read_bytes()
        predictions = json.loads(raw_predictions)
        if predictions["input_sha256"] != digest:
            p.error("prediction input does not match scoring input")
        out = score(records, predictions["forecasts"])
        out["predictions_sha256"] = hashlib.sha256(raw_predictions).hexdigest()
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
