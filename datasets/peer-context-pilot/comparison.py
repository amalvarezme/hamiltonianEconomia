"""Audit paired releases and compute seed-averaged, equal-country effects offline."""
import csv
import json
from collections import defaultdict
from itertools import product
from pathlib import Path

import numpy as np

import context_model as cm
import design
import panel
import pilot
import report
import run

ARMS = ['C0','C1','C2','C3']
SEEDS = list(map(str,pilot.CFG['seeds']))


def effects(grid, h, columns):
    def paired(label, a, b):
        delta = (a-b).mean(axis=1)
        return dict(contrast=label, wins=int((delta < -1e-10).sum()),
                    losses=int((delta > 1e-10).sum()), median_country_pp=np.median(delta),
                    **pilot.compare(a.mean(axis=0),b.mean(axis=0),h))

    for factor in 'QIE':
        on = [k for k in cm.FACTORS if factor in k]
        off = [k.replace(factor,'') or 'base' for k in on]
        yield paired('factor_'+factor, np.mean([grid[k] for k in on],axis=0),
                     np.mean([grid[k] for k in off],axis=0))
    for label,on,off in [('calendar_only','Q','base'),('country_only','I','base'),
                         ('economics_only','E','base'),('calendar_country','QI','base'),
                         ('joint','QIE','base'),('economics_after_QI','QIE','QI'),
                         ('masks_vs_QI','QI_masks','QI'),('values_vs_masks','QIE','QI_masks'),
                         ('exclude_aus_industry','QIE_no_AUS_industry','QIE')]:
        yield paired(label,grid[on],grid[off])
    for col in columns:
        yield paired(col,grid['QI_'+col],grid['QI_masks'])


def check_history(directory, variants):
    histories = defaultdict(list)
    for r in run.load(directory/'history.csv.gz'):
        histories[r['variant'],r['arm'],r['seed']].append(r)
    if set(histories) != set(product(variants,pilot.ARMS,SEEDS)):
        raise ValueError('Incomplete fit set')
    for items in histories.values():
        selected = [i for i,r in enumerate(items) if r['selected']=='True']
        if len(items)!=pilot.CFG['epochs'] or selected!=[int(np.argmin([float(r['val_loss']) for r in items]))]:
            raise ValueError('Checkpoint mismatch')


def cube(items, dates):
    keys = [(r['country'],r['target'],r['seed']) for r in items]
    index = dict(zip(keys,items,strict=True))
    expected = list(product(panel.SURVEYS, dates, SEEDS))
    if set(index)!=set(expected) or len(index)!=len(keys):
        raise ValueError('Missing or duplicate prediction')
    return np.array([abs(index[k]['u_hat']-index[k]['u']) for k in expected]).reshape(
        len(panel.SURVEYS),len(dates),len(SEEDS)).mean(axis=2)


def build(root):
    with (cm.PREVIOUS/'Results/forecasts.csv').open() as f:
        first = list(csv.DictReader(f))
    original = {(r['model'], r['h'],r['arm'],r['country'],r['target'],r['seed']):r for r in first}
    data, columns, _, _ = design.prepare()
    variants = run.variants(columns)
    results = defaultdict(list)
    for kind,h in product(pilot.CFG['kinds'],pilot.CFG['horizons']):
        directory = root/f'{kind}-{h}'
        info = json.loads((directory/'run.json').read_text())
        if info['hashes'] != run.hashes() or info['columns']!=columns or info['variants']!=variants:
            raise ValueError('Unexpected input provenance')
        check_history(directory,variants)
        dates = sorted({panel.quarter(t) for c,t in panel.windows(data,h)[2]})
        rows = defaultdict(list)
        for r in run.load(directory/'forecasts.csv.gz'):
            variant = r.pop('variant')
            previous = original[kind,str(h),r['arm'],r['country'],r['target'],r['seed']]
            fields = list(previous) if variant=='base' else ['p','e','u','origin','h','model']
            if any(previous[k]!=r[k] for k in fields):
                raise ValueError(f'First pilot mismatch: {kind}, {h}, {variant}')
            for key in ('p','e','u','p_hat','e_hat','u_hat','gap'):
                r[key]=float(r[key])
            rows[variant,r['arm']].append(r)
        if set(rows)!=set(product(variants,ARMS)):
            raise ValueError('Missing condition')
        benchmarks = {}
        for control in ('B0','B1','B2','B3','B4'):
            by_date = [[original['control',str(h),control,c,t,''] for t in dates] for c in panel.SURVEYS]
            benchmarks[control] = np.array([[abs(float(r['u'])-float(r['u_hat'])) for r in group]
                                            for group in by_date])
        for arm in ARMS:
            tag = dict(model=kind,h=h,arm=arm)
            grid = {}
            for label in variants:
                key = dict(**tag,variant=label)
                items = rows[label,arm]
                losses = cube(items,dates)
                grid[label] = losses
                results['scores'].append(dict(**key,**pilot.metrics(items)))
                for c,mae in zip(panel.SURVEYS,losses.mean(axis=1),strict=True):
                    results['countries'].append(dict(**key,country=c,mae_u=mae))
                for name,control in benchmarks.items():
                    results['references'].append(dict(**key,reference=name,mae_reference=control.mean(),
                        **pilot.compare(losses.mean(axis=0),control.mean(axis=0),h)))
            results['contrasts'].extend(dict(**tag,**r) for r in effects(grid,h,columns))
    return results


def joint_curves(root):
    curves = [r for path in sorted(root.glob('*/history.csv.gz'))
              for r in run.load(path) if r['variant']=='QIE']
    return report.curves(curves).replace('Learning curves · quarterly labour forecasts',
                                         'Learning curves · full context (QIE)')


if __name__ == '__main__':
    out = Path(__file__).resolve().parent/'Results'
    for name, records in build(out).items():
        pilot.save(out/(name+'.csv'),records)
    (out/'curves.svg').write_text(joint_curves(out),encoding='utf-8')
