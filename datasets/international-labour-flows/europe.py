"""Country-level Eurostat lfsi_long_q: preserve every national quarterly slot."""
import gzip
import hashlib
from itertools import product
import json
from pathlib import Path

RAW = Path(__file__).resolve().parent/'eurostat_raw'
GEO = dict(item.split(':') for item in (
    'BE:BEL BG:BGR CZ:CZE DK:DNK DE:DEU EE:EST IE:IRL EL:GRC ES:ESP FR:FRA HR:HRV '
    'IT:ITA CY:CYP LV:LVA LT:LTU LU:LUX HU:HUN MT:MLT NL:NLD AT:AUT PL:POL PT:PRT '
    'RO:ROU SI:SVN SK:SVK FI:FIN SE:SWE IS:ISL NO:NOR CH:CHE UK:GBR BA:BIH '
    'ME:MNE MK:MKD RS:SRB TR:TUR').split())
STATE = {'EMP':'E', 'UNE':'U', 'INAC':'I'}


def records():
    blob = gzip.decompress((RAW/'lfsi_long_q.json.gz').read_bytes())
    if hashlib.sha256(blob).hexdigest() != json.loads((RAW/'manifest.json').read_text())['sha256']:
        raise ValueError('Eurostat release hash mismatch')
    doc = json.loads(blob)
    dimensions = doc['id']
    codes = []
    for dim, length in zip(dimensions,doc['size'],strict=True):
        index = doc['dimension'][dim]['category']['index']
        if sorted(index.values()) != list(range(length)):
            raise ValueError(f'Unexpected category index for {dim}')
        codes.append(sorted(index,key=index.get))
    for j, values in enumerate(product(*codes)):
        r = dict(zip(dimensions,values,strict=True))
        if r['geo'] in ('EU27_2020','EA21'):
            continue
        if (r['freq'],r['unit'],r['s_adj'],r['sex']) != ('Q','THS_PER','NSA','T'):
            raise ValueError('Unexpected Eurostat scope')
        key = str(j)
        origin,destination = r['wstatus'].split('_')
        yield dict(country=GEO[r['geo']], provider='Eurostat', period=r['time'], frequency='Q',
                   adjustment='NSA',unit='thousands',age='15-74',origin=STATE[origin],
                   destination=STATE[destination],value=doc['value'].get(key),
                   flag=doc.get('status',{}).get(key,''),
                   source_ref='eurostat_raw/lfsi_long_q.json.gz#'+key)
