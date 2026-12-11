"""Project aggregates from open INEI national quarterly EPEN; do not use Lima-only data."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile
from concurrent.futures import ThreadPoolExecutor
from adjust import per_counts,write_csv

MODULES=(907,917,923,931)
LANDING="https://www.datosabiertos.gob.pe/dataset/encuesta-permanente-de-empleo-nacional-epen-ciudades-2024-instituto-nacional-de-estad%C3%ADstica"

def aggregate(arg):
    q,code=arg
    url=f"https://proyectos.inei.gob.pe/iinei/srienaho/descarga/CSV/{code}-Modulo76.zip"
    with urlopen(url,timeout=40) as f: data=f.read()
    period=f'2024-Q{q}';missing=eligible=0
    weeks=[];geos=set();months=set()
    with ZipFile(io.BytesIO(data)) as z:
        names=[k for k in z.namelist() if k.lower().endswith(".csv")]
        if len(names)!=1 or 'nacional' not in names[0].lower():raise ValueError("not the national CSV release")
        with z.open(names[0]) as stream:
            rd=csv.DictReader(io.TextIOWrapper(stream,encoding="cp1252"))
            def select():
                nonlocal missing,eligible
                for r in rd:
                    if int(r["ANIO"])!=2024: raise ValueError("unexpected reference year")
                    months.add(int(r["MES"]));geos.add(r["AREA"].strip())
                    if r["OCUP300"].strip()!="2" or r["RESIDENT"].strip()!="1": continue
                    eligible+=1;w=r["FAC_T300"].strip()
                    if not w:missing+=1
                    val=r["C358"].strip()
                    if w and val.isdigit() and 1<=int(val)<=98:weeks.append(int(val))
                    yield dict(status="2",resident="1",duration=val,weight=w)
            counts=per_counts(select(),"2")
    if months!=set(range(3*q-2,3*q+1)) or not {'1','2'}.issubset(geos):raise ValueError("incomplete time or geographic coverage")
    meta=dict(period=period,source=url,official_landing=LANDING,zip_sha256=hashlib.sha256(data).hexdigest(),
              csv_member=names[0],open_unemployed_resident_records=eligible,missing_quarter_weight=missing,
              valid_duration_max=max(weeks),valid_duration_min=min(weeks))
    rows=[dict(country="PER",period=period,frequency="quarter",clock="uninterrupted_search_weeks",
               bin=b,unit="weighted_persons",value=f"{v:.6f}",quality="custom_open_unemployment_no_design_variance",
               source=url) for b,v in counts.items()]
    return rows,meta

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument("output",type=Path);out=cli.parse_args().output
    out.mkdir(parents=True,exist_ok=False)
    with ThreadPoolExecutor(max_workers=2) as p: results=list(p.map(aggregate,enumerate(MODULES,1)))
    write_csv(out/"observed.csv",[row for rows,_ in results for row in rows])
    (out/'sources.json').write_text(json.dumps([m for _,m in results],indent=2)+"\n")
