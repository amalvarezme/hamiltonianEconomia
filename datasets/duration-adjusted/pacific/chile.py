"""Author's two search-duration calculations from public INE Chile ENE microdata.
Source: INE Chile, Encuesta Nacional de Empleo. Adapted aggregates: CC BY-SA 4.0.
No person records, identifiers, or downloadable originals are stored.
"""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
from adjust import write_csv

BINS=("total","0m","1_2m","3_5m","6_11m","exactly12m","gt12m","unknown")
LABELS=("02-efm","05-amj","08-jas","11-ond")
ROOT="https://www.ine.gob.cl/docs/default-source/ocupacion-y-desocupacion/bbdd"


def month_bin(n):
    if n is None or n<0: return "unknown"
    if n==0: return "0m"
    if n<=2: return "1_2m"
    if n<=5: return "3_5m"
    if n<=11: return "6_11m"
    return "exactly12m" if n==12 else "gt12m"


def summarize(rows):
    raw,adj=({k:0. for k in BINS} for _ in range(2))
    imputed_weight=0.
    for r in rows:
        if r['cae_especifico'] not in ('8','9'):continue
        w=float(r['fact_cal'].replace(',','.'))
        if not math.isfinite(w) or w<=0: raise ValueError("invalid weight")
        y,m=int(r['ano_encuesta']),int(r['mes_encuesta'])
        sy=int(r['e6_ano']) if r['e6_ano'].isdigit() else None
        sm=int(r['e6_mes']) if r['e6_mes'].isdigit() else None
        valid_y=sy is not None and 1900<=sy<=y
        valid_m=sm is not None and 1<=sm<=12
        n=(y-sy)*12+m-sm if valid_y and valid_m else None
        adj_n=n
        if valid_y and sy!=y and not valid_m:
            adj_n=(y-sy)*12+m-6
            imputed_weight+=w
        for a,v in [(raw,n),(adj,adj_n)]: a['total']+=w;a[month_bin(v)]+=w
    for a in (raw,adj):
        if a["total"]<=0 or not math.isclose(sum(a[k] for k in BINS[1:]),a['total']):raise ValueError("bad denominator")
    return raw,adj,imputed_weight


def get(period):
    year,q=period.split('-Q')
    url=f"{ROOT}/{year}/csv/ene-{year}-{LABELS[int(q)-1]}.csv"
    with urlopen(url,timeout=40) as f: data=f.read()
    checksum=hashlib.sha256(data).hexdigest()
    reader=csv.DictReader(io.TextIOWrapper(io.BytesIO(data),encoding="latin-1"),delimiter=";")
    a,b,imputed=summarize(reader)
    manifest=dict(period=period,url=url,sha256=checksum,june_imputation_weighted_persons=round(imputed,6))
    rows=[]
    for clock,counts in [("search_months_known_dates",a),("search_months_june_if_prior_year",b)]:
        rows.extend(dict(country="CHL",period=period,frequency="quarter",clock=clock,bin=k,unit="weighted_persons",
                         value=f"{v:.6f}",quality="custom_aggregate_no_design_variance",source=url) for k,v in counts.items())
    return manifest,rows


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path)
    args=cli.parse_args();args.output.mkdir(exist_ok=False,parents=True)
    periods=[f"{y}-Q{q}" for y in (2024,2025) for q in range(1,5)]
    with ThreadPoolExecutor(max_workers=2) as pool: outcomes=list(pool.map(get,periods))
    write_csv(args.output/'observed.csv',[r for _,rows in outcomes for r in rows])
    (args.output/'sources.json').write_text(json.dumps([rec for rec,_ in outcomes],indent=2)+"\n")
