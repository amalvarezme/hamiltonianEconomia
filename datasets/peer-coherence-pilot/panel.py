"""Offline ILOSTAT release and common, break-safe as-of windows for the pilot."""
import csv
import gzip
import hashlib
import io
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
SURVEYS = dict(x.split('/', 1) for x in (
    'CHL/BA:460 COL/BA:358 DOM/BA:13413 URY/BA:348 MKD/BA:501 MNE/BA:14129 SRB/BA:467 '
    'CAN/BA:147 AUS/BA:518 KOR/BA:222 FRA/BA:148 GBR/BA:666 MEX/BA:463 CRI/BA:12883 '
    'BRA/BX:6355 PHL/BA:629 MNG/BA:702 THA/BA:741 LKA/BA:1359').split())
CROSS_BREAKS = {('MNE','2019Q1'), ('MNE','2021Q1'), ('MKD','2021Q1'), ('SRB','2021Q1')}
FIELDS = dict(zip('EAP_DWAP EMP_DWAP UNE_DEAP POP_XWAP EAP_TEAP EMP_TEMP UNE_TUNE EIP_TEIP'.split(),
                  'participation_pct employment_pct unemployment_pct population_k labour_force_k employed_k unemployed_k inactive_k'.split()))


def quarter(t):
    return f'{t//4}Q{t%4+1}'


def release():
    raw = ROOT / 'raw'
    values = defaultdict(dict)
    breaks = set(CROSS_BREAKS)
    for item in json.loads((raw/'manifest.json').read_text()):
        content = gzip.decompress((raw/item['file']).read_bytes())
        if hashlib.sha256(content).hexdigest() != item['sha256']:
            raise ValueError('Source hash mismatch: ' + item['file'])
        for r in csv.DictReader(io.StringIO(content.decode('utf-8-sig'))):
            c, q = key = r['ref_area'], r['time']
            if (r['source'] != SURVEYS[c] or not '1976Q1' <= q <= '2025Q4'
                    or r['classif1'] != 'AGE_YTHADULT_YGE15' or r['sex'] != 'SEX_T'):
                continue
            if r['obs_status'] == 'B':
                breaks.add(key)
            if not r['obs_value'] or r['obs_status'] in ('U', 'S'):
                continue
            field = FIELDS[r['indicator'][:8]]
            v = float(r['obs_value'])
            if field in values[key] or not np.isfinite(v) or v < 0 or (field.endswith('pct') and v > 100):
                raise ValueError((key, field, v))
            values[key][field] = v
    for (c, q), row in sorted(values.items()):
        if len(row) != 8:
            continue
        p, e, u, *stocks = [row[f] for f in FIELDS.values()]
        gap = e - p * (1 - u/100)
        if abs(gap) <= .002:
            yield [c, q, SURVEYS[c], int((c,q) in breaks), p, e, u, *stocks, round(gap,8)]


def read():
    data = {c: {} for c in SURVEYS}
    for c,q,_,b,p,e,u,*_ in release():
        data[c][int(q[:4])*4+int(q[-1])-1] = ([p,e,u], b)
    return data


def history(z, origin):
    segments, starts = [], []
    for t in sorted(z):
        if t > origin:
            break
        row, flag = z[t]
        if not segments or flag or t-1 not in z:
            starts.append(t)
            segments.append([])
        segments[-1].append(row)
    return [np.asarray(segment, dtype=float) for segment in segments], starts


def windows(data, h):
    """Date partitions refer to targets. Embargo h-1 quarters after each label cutoff."""
    train, validation, test = [], [], []
    for c,z in data.items():
        for t in sorted(z):
            first = t-h-7
            if first not in z or any(k not in z or z[k][1] for k in range(first+1,t+1)):
                continue
            if t < 2022*4:
                train.append((c,t))
            elif t-h >= 2022*4-1 and t < 2024*4:
                validation.append((c,t))
            elif t-h >= 2024*4-1 and t < 2026*4:
                test.append((c,t))
    return train, validation, test


def arrays(data, keys, h):
    counts = Counter(c for c,t in keys)
    x = [[data[c][k][0] for k in range(t-h-7,t-h+1)] for c,t in keys]
    y = [data[c][t][0] for c,t in keys]
    w = [1 / (len(counts)*counts[c]) for c,t in keys]
    return np.asarray(x), np.asarray(y), np.asarray(w)


if __name__ == '__main__':
    with (ROOT/'countries.csv').open('w', newline='', encoding='utf-8') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['country','quarter','survey','break_flag',*FIELDS.values(),'identity_gap_pp'])
        writer.writerows(release())
    data = read()
    for h in (1,4):
        print(h, [len(keys) for keys in windows(data,h)])
