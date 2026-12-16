"""Lock candidate availability using training features only; audit other partitions separately."""
import csv
import json

import context_model as cm
import panel
import pilot

PLAN = json.loads((cm.ROOT/'plan.json').read_text())


def load_table(rows):
    result = {}
    for r in rows:
        q = r['period']
        t = int(q[:4])*4 + int(q[-1])-1
        key = r['country'],t
        if panel.quarter(t) != q or key in result:
            raise ValueError(f'Invalid or duplicate source key {key}')
        result[key] = {k:float(v) if v != '' else None for k,v in r.items()
                       if k not in ('country','period')}
    return result


def read_context(data):
    joined = {(c,t):{} for c,z in data.items() for t in z}
    for name in ('macro.csv','labour.csv'):
        with (cm.ROOT/name).open(encoding='utf-8') as f:
            table = load_table(csv.DictReader(f))
        if table.keys() != joined.keys():
            raise ValueError('Country-quarter grid mismatch: '+name)
        for key, fields in table.items():
            joined[key].update(fields)
    return joined


def coverage(keys, raw, columns):
    rows = []
    for j, name in enumerate(columns):
        observed = raw[:,:,cm.OFFSET+len(columns)+j].astype(bool)
        economies = {c for (c,t),ok in zip(keys,observed.any(axis=1),strict=True) if ok}
        rows.append(dict(indicator=name, tokens=int(observed.sum()), total=observed.size,
                         share=float(observed.mean()), economies=len(economies),
                         absent=' '.join(sorted({c for c,t in keys}-economies))))
    return rows


def admit(training, columns):
    return [name for name in columns if
            sum(r['economies'] >= PLAN['minimum_economies'] and
                r['share'] >= PLAN['minimum_token_coverage']
                for r in training if r['indicator']==name) == len(pilot.CFG['horizons'])]


def prepare():
    data = panel.read()
    values = read_context(data)
    candidates = PLAN['economic_candidates']
    all_inputs = {k:[r[name] for name in candidates] for k,r in values.items()}
    audit = []
    for h in pilot.CFG['horizons']:
        for split,keys in zip(('training','validation','test'),panel.windows(data,h),strict=True):
            tensor = cm.encode(data,keys,h,all_inputs,candidates)
            audit.extend(dict(h=h,split=split,**row) for row in coverage(keys,tensor,candidates))
    columns = admit([r for r in audit if r['split']=='training'],candidates)
    if not columns or list(cm.FACTORS) != PLAN['factorial'] or PLAN['lag_quarters'] != 1:
        raise ValueError('Unsupported feature design')
    context = {k:[r[name] for name in columns] for k,r in values.items()}
    return data, columns, context, audit


def scenarios(columns):
    return [*cm.FACTORS,'QI_masks',*('QI_'+c for c in columns)]
