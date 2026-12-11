"""Assemble attributed *observed* data only, with native clocks and calendar periods."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

ROOT=Path(__file__).resolve().parent
KEYS='country period frequency clock bin unit value quality source'.split()


def normalize(r,table):
    out={key:r[key] for key in KEYS}
    out.update(source_table=table,native_unit=r['unit'],native_value=r['value'],
               native_frequency=r['frequency'],additional_metadata=json.dumps({k:v for k,v in r.items() if k not in KEYS},sort_keys=True))
    out['frequency']={'annual':'A','month':'M','monthly':'M','quarter':'Q','quarterly':'Q'}.get(r['frequency'],r['frequency'])
    if out['value']!='':
        v=Decimal(out['value'])
        if not v.is_finite() or v<0: raise ValueError(f'Invalid value: {r}')
        if r['unit']=='thousand_persons':
            out['value']=format(v*1000,'f')
    if r['unit']=='thousand_persons': out['unit']='persons'
    return out


def write(path,rows):
    with path.open('x') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)


def run(out):
    sources=[ROOT/'europe/observed/observations.csv',ROOT/'colombia/observations.csv',*sorted((ROOT/'pacific').glob('*/observed.csv'))]
    if len(sources)<3: raise ValueError('Regional data not prepared')
    records=[]; hashes={}
    for p in sources:
        rel=str(p.relative_to(ROOT))
        hashes[rel]=hashlib.sha256(p.read_bytes()).hexdigest()
        with p.open() as f:
            for row in csv.DictReader(f):
                records.append(normalize(row,rel))
    seen=set()
    for r in records:
        k=tuple(r[s] for s in ('country','period','frequency','clock','bin','unit','source','additional_metadata'))
        if k in seen: raise ValueError(f'Duplicate observation: {k}')
        seen.add(k)
    out.mkdir(parents=True,exist_ok=False)
    write(out/'observations.csv',records)
    grouping=defaultdict(list)
    for row in records: grouping[row['country'],row['frequency'],row['clock'],row['source_table']].append(row)
    coverage=[]
    for (g,f,c,t),rr in sorted(grouping.items()):
        periods={r['period'] for r in rr if r['value']!=''}
        coverage.append(dict(country=g,frequency=f,clock=c,source_table=t,periods_nonmissing=len(periods),
                             first=min(periods,default=''),last=max(periods,default=''),
                             observed=sum(r['value']!='' for r in rr),missing=sum(r['value']=='' for r in rr)))
    write(out/'coverage.csv',coverage)
    (out/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
    print(len(records),'records',Counter(r['country'] for r in records if r['value']!=''))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True,help='fresh directory')
    run(p.parse_args().output)
