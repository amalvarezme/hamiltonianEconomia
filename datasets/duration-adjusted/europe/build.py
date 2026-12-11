"""Rebuild native-frequency tables from attributed Eurostat aggregate data."""
import argparse
import csv
import hashlib
import itertools
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

CODES={'ME':'MNE','MK':'MKD','BA':'BIH','RS':'SRB'}
FIELDS='country period frequency clock bin unit value quality source'.split()
TABLES={
    'lfsq_ugad':dict(unit='THS_PER'),
    'lfsq_upgal':dict(unit='PC'),
    'lfsa_upgan':dict(unit='PC',citizen='TOTAL')}
ALB='https://instat.gov.al/media/ebwma5bq/tregu_i_punes_2024_final.pdf#page=17'


def records(d,ds):
    dim=d['id']
    axes=[sorted(d['dimension'][k]['category']['index'],key=d['dimension'][k]['category']['index'].get) for k in dim]
    if list(map(len,axes))!=d['size']:
        raise ValueError('unexpected dimensions')
    for i,keys in enumerate(itertools.product(*axes)):
        cell=dict(zip(dim,keys))
        v=d['value'].get(str(i))
        flag=d.get('status',{}).get(str(i),'')
        yield dict(country=CODES[cell['geo']],period=cell['time'],frequency='A' if ds=='lfsa_upgan' else 'Q',
                   clock='eu_unemployment_duration',bin=cell.get('duration','M_GE12'),
                   unit='thousand_persons' if ds=='lfsq_ugad' else 'percent_of_unemployed',
                   value='' if v is None else v,quality=('missing:'+flag if v is None else flag or 'reported'),
                   source='https://doi.org/10.2908/'+ds)


def fetch(out):
    if out.exists():
        raise FileExistsError(out)
    all_rows=[]; meta={}
    for ds,filters in TABLES.items():
        bounds=('2005','2025') if ds=='lfsa_upgan' else ('2005-Q1','2025-Q4')
        url='https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/'+ds+'?'+urlencode(
            dict(lang='en',age='Y15-74',sex='T',geo=list(CODES),sinceTimePeriod=bounds[0],untilTimePeriod=bounds[1],**filters),doseq=True)
        with urlopen(url,timeout=45) as f:
            raw=f.read()
        d=json.loads(raw); rows=list(records(d,ds))
        if not {r['country'] for r in rows}==set(CODES.values()):
            raise ValueError('country coverage changed; inspect release')
        meta[ds]=dict(url=url,updated=d.get('updated'),sha256=hashlib.sha256(raw).hexdigest(),
                      observed=sum(r['value']!='' for r in rows))
        all_rows.extend(rows)
    all_rows.append(dict(country='ALB',period='2024',frequency='A',clock='national_long_term_unemployment',
                         bin='M_GE12',unit='percent_of_unemployed',value=75.8,quality='reported',source=ALB))
    out.mkdir(parents=True)
    with (out/'observations.csv').open('w') as f:
        w=csv.DictWriter(f,FIELDS,lineterminator='\n');w.writeheader();w.writerows(all_rows)
    (out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--output',required=True,type=Path)
    fetch(cli.parse_args().output)
