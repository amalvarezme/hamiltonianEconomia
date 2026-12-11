"""Normalize the five manually transcribed official Colombia table rows; no network access."""
import argparse
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = "country period frequency clock bin unit value quality source".split()


def build(out):
    with (HERE/"oecd_source_rows.csv").open(newline="") as stream:
        source = list(csv.DictReader(stream))
    records=[]
    for r in source:
        for year in range(2012,2022):
            rec = ["COL",year,"A","oecd_reported_unemployment_duration",r["bin"],"thousand_persons",
                   r[str(year)],"published_annual_rounded","OECD-LFS-2022:T"+r["table"]]
            records.append(rec)
    with out.open("x",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(records)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path,help="Fresh output file")
    build(p.parse_args().output)
