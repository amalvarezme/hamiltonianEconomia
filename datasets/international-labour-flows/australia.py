"""ABS GM1 (March 2026), Table 1, matched cells only, weighted by destination month."""
import csv
from datetime import date, timedelta
import hashlib
import io
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zipfile

RAW=Path(__file__).resolve().parent/'abs_raw'
LABELS=['Employed full-time','Employed part-time','Unemployed','Not in the labour force (NILF)']


def extract(path):
    """Print a narrow four-state table from the published workbook, without evaluating Excel."""
    with zipfile.ZipFile(path) as z:
        ss=[''.join(t.itertext()) for t in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        sheet=ET.fromstring(z.read('xl/worksheets/sheet2.xml')).find('{*}sheetData')
    cells={}
    for row in sheet:
        i=int(row.attrib['r'])
        cells[i]={}
        for c in row:
            v=c.findtext('{*}v')
            if v is not None:
                cells[i][c.attrib['r'][0]]=ss[int(v)] if c.get('t')=='s' else v
    if (not cells[10]['A'].startswith("Persons - current month ('000)") or
            cells[11]['B']!='Labour force status - previous month' or
            [cells[11][j] for j in 'CDEF']!=LABELS or any(cells[i]['B']!='(All)' for i in [6,7,8])):
        raise ValueError('Check ABS weight, axes or population filters')
    writer=csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow(['period','first_row',*(i+j for i in 'FPUI' for j in 'FPUI')])
    for i,row in cells.items():
        if i<12 or 'A' not in row:
            continue
        dt=date(1899,12,30)+timedelta(days=int(row['A']))
        if dt.day!=1 or [cells[k]['B'] for k in range(i,i+4)]!=LABELS:
            raise ValueError('Unexpected month or ordering')
        writer.writerow([dt.strftime('%Y-%m'),i,*(cells[k][j] for k in range(i,i+4) for j in 'CDEF')])


def tables():
    for m in json.loads((RAW/'manifest.json').read_text()):
        blob=(RAW/m['file']).read_bytes()
        if hashlib.sha256(blob).hexdigest()!=m['extract_sha256']:
            raise ValueError('Invalid GM1 extract hash')
        data={}
        for r in csv.DictReader(io.StringIO(blob.decode())):
            t=r.pop('period')
            first=int(r.pop('first_row'))
            if t in data or list(r)!=[i+j for i in 'FPUI' for j in 'FPUI']:
                raise ValueError('Duplicate or malformed ABS observation')
            data[t]=(first,list(map(float,r.values())))
        yield data


def records():
    recent,old=tables()
    for t in sorted(set(old)|set(recent)):
        if t in recent and t in old and any(abs(a-b)>1e-6 for a,b in zip(recent[t][1],old[t][1],strict=True)):
            raise ValueError(f'Unresolved historical overlap: {t}')
        first,values=(recent if t in recent else old)[t]
        file='current' if t in recent else 'historical'
        for origin in 'EUI':
            for dest in 'EUI':
                value=sum(v for i,v in enumerate(values)
                          if 'EEUI'[i//4]==origin and 'EEUI'[i%4]==dest)
                yield dict(country='AUS',provider='ABS_GM1',period=t,frequency='M',
                           adjustment='unspecified',unit='thousands',age='15+',
                           origin=origin,destination=dest,value=value,flag='',
                           source_ref=f'abs_raw/{file}.csv#Table1!C{first}:F{first+3}')


if __name__=='__main__':
    extract(sys.argv[1])
