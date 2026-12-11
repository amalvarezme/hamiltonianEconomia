"""Reproduce national ENOE first-release counts and aggregate authorized Peru CSVs."""
import argparse
import csv
import hashlib
import json
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
from urllib.request import urlopen

HERE=Path(__file__).resolve().parent
FIELDS="country period frequency clock bin unit value quality source".split()
BINS=("total","le1m","gt1_le3m","gt3_le6m","gt6_le12m","gt12m","unknown")


def bounds(counts):
    n=counts["total"]
    return 100*counts["gt12m"]/n,100*(counts["gt12m"]+counts["unknown"])/n


def mexico_counts(text):
    lines=text.replace('\xa0',' ').splitlines()
    for j,l in enumerate(lines):
        if not re.search(r'Duraci[oó]n de (la )?(desocupaci[oó]n|desempleo)',l,re.I): continue
        if not j+7<=len(lines):continue
        block=lines[j:j+7]
        names=[r'duración',r'hasta (?:un|1) mes',r'más de (?:un|1) mes',r'más de (?:tres|3) meses',
               r'más de (?:seis|6) meses',r'más de (?:un|1) año',r'no especificado']
        if not all(re.match(p,line.strip(),re.I) for p,line in zip(names,block)): continue
        single = len(re.split(r'\s{2,}',block[0].strip())) == 3 and re.fullmatch(r'100[.,]0',re.split(r'\s{2,}',block[0].strip())[-1])
        def value(line):
            cols=re.split(r'\s{2,}',line.strip())
            return int(cols[1 if single else 2].replace(' ','').replace(',',''))
        counts=dict(zip(BINS,map(value,block)))
        if sum(counts[b] for b in BINS[1:])!=counts["total"]: raise ValueError("bin total mismatch")
        return counts
    raise ValueError("unrecognized ENOE duration table")


def per_counts(rows,unemp):
    labels=("1_4w","5_9w","ge10w_reported","unknown")
    counts=dict.fromkeys((*labels,"total"),0.)
    for r in rows:
        if str(r['resident']).strip()!='1' or str(r['status']).strip()!=unemp: continue
        if not str(r["weight"]).strip(): continue  # unpublished quarterly weight: not zero or imputable
        w=float(r['weight'])
        if not math.isfinite(w) or w<=0: raise ValueError("invalid survey weight")
        s=str(r['duration']).strip()
        if s in ('','999','.'): key='unknown'
        else:
            n=float(s)
            if not n.is_integer() or not 1<=n<=98: raise ValueError("unrecognized C358 response")
            key=labels[sum(n>k for k in (4,9))]
        counts[key]+=w
        counts['total']+=w
    if not counts['total']: raise ValueError("no eligible unemployed; check coverage and coding")
    return counts


def write_csv(path,rows):
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,FIELDS,lineterminator="\n");w.writeheader();w.writerows(rows)


def mexico(target):
    source=HERE.parents[1]/"labor-panel-pa-balkans"/"mexico-inegi-first-release-rates-2026-extension.json"
    records=json.loads(source.read_text())["records"]
    def parse(rec):
        try:
            with urlopen(rec['source'],timeout=25) as stream: data=stream.read()
            if hashlib.sha256(data).hexdigest()!=rec['sha256']:raise ValueError("release bytes differ from archived digest")
            text=subprocess.run(["pdftotext","-layout","-","-"],input=data,capture_output=True,check=True).stdout.decode()
            return mexico_counts(text),None
        except Exception as exc:
            return {},str(exc)
    target.mkdir(exist_ok=False,parents=True)
    with ThreadPoolExecutor(max_workers=3) as pool: results=list(pool.map(parse,records))
    rows=[];manifest=[]
    for rec,(counts,err) in zip(records,results):
        period=rec['reference_month']
        manifest.append(dict(period=period,release=rec['publication_date'],url=rec['source'],
                             expected_sha256=rec['sha256'],status=err or "verified"))
        for key,v in counts.items():
            rows.append(dict(country="MEX",period=period,frequency="month",clock="ENOE_reported_unemployment_duration",
                             bin=key,unit="persons",value=v,quality="published_estimate_first_release",source=rec["source"]))
    write_csv(target/"observed.csv",rows)
    (target/"sources.json").write_text(json.dumps(manifest,indent=2)+"\n")
    return len(rows),[r for r in manifest if r['status']!='verified']


def local_peru(args):
    with args.file.open(encoding=args.encoding,newline='') as f:
        reader=csv.DictReader(f,delimiter=args.delimiter)
        required=(args.status,args.month,args.year,'C358','FAC_T300','RESIDENT')
        if not set(required)<=set(reader.fieldnames or []):raise ValueError("missing required fields")
        y,quarter=args.period.split('-Q')
        months={3*(int(quarter)-1)+j for j in (1,2,3)}
        def selected():
            for r in reader:
                if r[args.year].strip()!=y or int(r[args.month]) not in months: raise ValueError("wrong period/product")
                yield dict(status=r[args.status],weight=r['FAC_T300'],duration=r['C358'],resident=r['RESIDENT'])
        n=per_counts(selected(),args.unemployed_code)
    args.output.mkdir(exist_ok=False,parents=True)
    write_csv(args.output/"observed.csv",(dict(country="PER",period=args.period,frequency="quarter",
            clock="EPEN_uninterrupted_search_weeks",bin=b,unit="weighted_persons",value=v,
            quality="custom_estimate_not_official_variance",source=args.source) for b,v in n.items()))
    (args.output/"source.json").write_text(json.dumps(dict(source=args.source,sha256=hashlib.file_digest(
        args.file.open('rb'),'sha256').hexdigest(),status=args.status,unemployed_code=args.unemployed_code,
        scope="operator-verified full national quarterly EPEN 2024, age/survey routing of the checked product"),indent=2)+"\n")


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    sub=cli.add_subparsers(dest='cmd',required=True)
    mx=sub.add_parser('mexico');mx.add_argument('output',type=Path)
    pe=sub.add_parser('peru',help="authorized complete national EPEN quarterly CSV only, not departmental annual, not Lima")
    pe.add_argument('file',type=Path)
    for k in ('status','unemployed-code','source'):pe.add_argument('--'+k,required=True)
    pe.add_argument('--output',type=Path,required=True);pe.add_argument('--period',choices=[f'2024-Q{i}' for i in range(1,5)],required=True)
    pe.add_argument('--encoding',default='utf-8-sig');pe.add_argument('--delimiter',default=',')
    pe.add_argument('--year',default='ANIO');pe.add_argument('--month',default='MES')
    args=cli.parse_args()
    if args.cmd=='mexico':
        rows,miss=mexico(args.output)
        print("Observed rows:",rows,"omissions:",[(r["period"],r["status"]) for r in miss])
    else:local_peru(args)
