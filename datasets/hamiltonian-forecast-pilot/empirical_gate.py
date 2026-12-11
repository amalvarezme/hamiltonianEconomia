"""Audit numerical redundancy, not vintage or source provenance."""
import argparse
import csv
import json
from decimal import Decimal
from pathlib import Path


def audit(rows):
    n = vacancies = separations = 0
    delta_v, delta_s = Decimal(0), Decimal(0)
    for r in rows:
        n += 1
        v,h,s,z = (r[k].strip() for k in ("vacantes_nivel","flujo_contratacion_shimer_miles",
                                           "separaciones_nivel","flujo_separacion_shimer_miles"))
        if v and h:
            vacancies += 1
            delta_v = max(delta_v, abs(Decimal(v)-Decimal(".82")*Decimal(h)))
        if s and z:
            separations += 1
            delta_s = max(delta_s, abs(Decimal(s)-Decimal(z)))
    return dict(rows=n, vacancy_pairs=vacancies, separation_pairs=separations,
                max_vacancy_difference=str(delta_v), max_separation_difference=str(delta_s),
                vacancies_redundant=bool(vacancies and delta_v<=Decimal(".005")),
                separations_redundant=bool(separations and not delta_s),
                real_h2_cleared=False,
                reason="Numeric checks alone cannot verify independent source or release dates.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel",type=Path)
    args = parser.parse_args()
    with args.panel.open(encoding="utf-8-sig",newline="") as f:
        print(json.dumps(audit(csv.DictReader(f)),indent=2))
