"""Two cited historical benchmarks. Never emit pooled Colombian strata as panel dates."""
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path

from matrices import CELLS, STATES

RAW=Path(__file__).resolve().parent/'reference_raw'


def read(name):
    item, = [m for m in json.loads((RAW/'manifest.json').read_text()) if m['file']==name]
    path = RAW/name
    if hashlib.sha256(path.read_bytes()).hexdigest()!=item['extract_sha256']:
        raise ValueError(f'Changed source transcription: {name}')
    with path.open(encoding='utf-8') as f:
        yield from csv.DictReader(f)


def costa_rica():
    for r in read('costa_rica.csv'):
        for dest in STATES:
            yield dict(country='CRI', provider='BCCR_ECE', period='2015-Q3', frequency='Q',
                       adjustment='unspecified', unit='row_percent', age='15+',
                       origin=r['origin'], destination=dest, value=float(r[dest]), flag='',
                       source_ref=f"reference_raw/costa_rica.csv#{r['origin']}/{dest}")


def colombia():
    # First letter is origin. A and N are both employment, D is unemployment.
    code = str.maketrans({'A':'E','N':'E','D':'U'})
    for r in read('colombia.csv'):
        group = r.pop('stratum')
        if set(r)!={i+j for i in 'ANDI' for j in 'ANDI'}:
            raise ValueError('Need 16 mutually exclusive flow shares')
        shares = {k:Decimal(0) for k in CELLS}
        for field,v in r.items():
            shares[field.translate(code)] += Decimal(v)
        total=sum(shares.values())
        if min(shares.values())<0 or abs(total-1)>Decimal('0.002'):
            raise ValueError(f'Check rounded shares: {group}')
        result = dict(country='COL',provider='BanRep_1120_table2',scope='ten_urban_areas',
                      stratum=group,frequency='annual_average',survey_window='1986-2019_Q2',
                      unit='mean_share_of_group_working_age_population',mass_sum=float(total),
                      **{k:float(v) for k,v in shares.items()})
        for origin in STATES:
            denominator=sum(shares[origin+d] for d in STATES)
            for d in STATES:
                k=origin+d
                result['p_'+k]=float(shares[k]/denominator)
        yield result
