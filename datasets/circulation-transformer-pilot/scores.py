"""Paired, equal-country, descriptive comparisons. Reads only the frozen run."""
from collections import Counter, defaultdict
import hashlib
import itertools
import json

import numpy as np

from runner import ROOT, CFG, CELLS, invariant, read, save, rate
import windows

RESULTS=ROOT/'Results'
METRICS=('matrix_mae_pp','u_mae_pp','kappa_mae')
CONTRASTS=[('ph_100','markov_100'),('ph_100','ctmc_100'),('ctmc_100','markov_100'),
           ('seasonal_100','seasonal_0'),('last_100','last_0')]
for kind in CFG['models']:
    CONTRASTS += [(kind+'_100',kind+'_'+r) for r in ('0','50','frozen_0','frozen_50')]
    CONTRASTS += [(kind+'_100',r) for r in ('seasonal_100','last_100','mean')]


def paired(a,b,block):
    if a.shape!=b.shape or a.ndim!=2:
        raise ValueError('Unpaired forecasts')
    delta=a-b
    n=delta.shape[1]
    rng=np.random.default_rng(CFG['bootstrap_seed'])
    jumps=rng.integers(n,size=(CFG['replications'],(n+block-1)//block,1))
    take=((jumps+np.arange(block))%n).reshape(len(jumps),-1)[:,:n]
    # A calendar date is sampled jointly across the entire group.
    lo,hi=np.quantile(delta.mean(axis=0)[take].mean(axis=1),[.025,.975])
    return dict(delta=delta.mean(),lo=lo,hi=hi,wins=int((delta.mean(axis=1)<0).sum()),
                countries=len(delta), dates=n, block=block)


def audit(freq):
    directory=RESULTS/freq
    for name,expected in json.loads((directory/'run.json').read_text())['hashes'].items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=expected:
            raise ValueError('Changed file: '+name)
    data=windows.load(freq)['test']
    pos={k:i for i,k in enumerate(data['keys'])}
    y=data['y']
    f=invariant(y)[:,:,None]*y
    i,j=[0,1,2],[1,2,0]
    kappa=(abs(f[:,i,j]-f[:,j,i])/(f[:,i,j]+f[:,j,i])).max(1)
    linked=rate(data['current'])
    reference=windows.controls(data['x'])
    grouped=defaultdict(list)
    for r in read(directory/'predictions.csv.gz'):
        grouped[r['method'],int(r['seed'])].append(r)
    methods=[k+'_'+s for k in CFG['models'] for s in ['0','50','100','frozen_0','frozen_50']]
    if set(grouped)!=set(itertools.product(methods,CFG['seeds']))|{(b,0) for b in reference}:
        raise ValueError('Missing run')
    errors=defaultdict(list)
    for (name,seed),rows in grouped.items():
        if [(r['country'],r['period']) for r in rows]!=data['keys']:
            raise ValueError('Mismatched release dates')
        p=np.array([[float(r[k]) for k in CELLS] for r in rows]).reshape(y.shape)
        if (p<0).any() or not np.allclose(p.sum(2),1,atol=1e-9,rtol=0):
            raise ValueError('Not a stochastic matrix')
        if seed==0:
            np.testing.assert_array_equal(p,reference[name])
        loss=100*abs(p-y).mean(axis=(1,2))
        rate_loss=abs(rate((data['prev'][:,None,:]@p)[:,0,:])-linked)
        np.testing.assert_allclose(loss,[float(r['matrix_mae_pp']) for r in rows],atol=1e-10)
        np.testing.assert_allclose(rate_loss,[float(r['u_mae_pp']) for r in rows],atol=1e-10)
        errors[name].append(np.stack((loss,rate_loss,abs(kappa-[float(r['kappa']) for r in rows])),axis=1))
    by_country=defaultdict(list)
    for (country,period),ix in pos.items():
        by_country[country].append(ix)
    return data, dict(by_country), {k:np.mean(v,axis=0) for k,v in errors.items()}


def check_calendar(dates,period):
    ticks=[int(t[:4])*period+int(t.split('-')[1].removeprefix('Q')) for t in dates]
    if len(dates)<2*period or any(b!=a+1 for a,b in zip(ticks,ticks[1:])):
        raise ValueError('Bootstrap requires a long enough contiguous run')


def build():
    tables=defaultdict(list)
    for freq in ('Q','M'):
        data,ix,errs=audit(freq)
        latest=abs(rate(data['prev'])-rate(data['current']))
        scopes={freq+'_all':sorted(ix)}
        if freq=='Q':
            scopes['Q_common']=[c for c in sorted(ix) if len(ix[c])==12]
        else:
            scopes.update({c:[c] for c in sorted(ix)})
        for c in ix:
            for method,values in errs.items():
                tables['countries'].append(dict(freq=freq,country=c,dates=len(ix[c]),method=method,
                      **dict(zip(METRICS,values[ix[c]].mean(0),strict=True))))
        for scope,countries in scopes.items():
            naive=np.mean([latest[ix[c]].mean() for c in countries])
            for method,values in errs.items():
                means=np.mean([values[ix[c]].mean(axis=0) for c in countries],axis=0)
                tables['summary'].append(dict(scope=scope,method=method,countries=len(countries),
                    country_periods=sum(len(ix[c]) for c in countries),
                    **dict(zip(METRICS,means,strict=True)),u_persistence_mae_pp=naive))
            if scope.endswith('_all'):
                continue
            calendars={tuple(data['keys'][i][1] for i in ix[c]) for c in countries}
            dates,=calendars
            block=CFG['blocks'][freq]
            check_calendar(dates,block)
            grid={k:np.stack([v[ix[c]] for c in countries]) for k,v in errs.items()}
            for a,b in CONTRASTS:
                for j,metric in enumerate(METRICS):
                    tables['paired'].append(dict(scope=scope,method=a,reference=b,metric=metric,
                        **paired(grid[a][:,:,j],grid[b][:,:,j],block)))
    return tables


def curves():
    """Show five-seed learning curves. Check every selection against the validation log."""
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 860">',
         '<rect width="1200" height="860" fill="#f6f8fa"/>',
         '<g font-family="sans-serif" font-size="13" fill="#17324a">']
    def label(x,y,text,size=13):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}">{text}</text>')
    label(30,35,'Matrix MAE · training and validation by frequency',23)
    label(30,60,'Mean ± one SD across five seeds, percentage points. Vertical scales vary by row.')
    palette=['#23618a','#ae4916','#008478']
    for i,color in enumerate(palette):
        x=815+i*125
        svg.append(f'<rect x="{x}" y="22" width="15" height="15" fill="{color}"/>')
        label(x+21,35,['Off','Half','Full'][i])
    for column,name in enumerate(['Discrete Markov','Continuous Markov','Anchored pH']):
        label(118+column*390,94,name,17)
    for idx,freq in enumerate(['Q','M']):
        log=read(RESULTS/freq/'epochs.csv.gz')
        assert len(log)==45*CFG['epochs']
        for k,metric in enumerate(['train_mae_pp','validation_mae_pp']):
            series={}
            for model,w in itertools.product(CFG['models'],CFG['strengths']):
                vals=[]
                for seed in CFG['seeds']:
                    items=[r for r in log if r['kind']==model and float(r['alpha'])==w and int(r['seed'])==seed]
                    if len(items)!=CFG['epochs'] or [int(r['epoch']) for r in items if r['selected']=='True']!=[
                            1+int(np.argmin([float(r['validation_mae_pp']) for r in items]))]:
                        raise ValueError('Missing epochs or wrong checkpoint')
                    vals.append([float(r[metric]) for r in items])
                series[model,w]=(np.mean(vals,axis=0),np.std(vals,axis=0,ddof=1))
            low=min(min(m-s) for m,s in series.values())
            high=max(max(m+s) for m,s in series.values())
            y=134+178*(idx*2+k)
            label(25,y-10,('Quarterly' if not idx else 'Monthly')+' · '+('validation' if k else 'training'),14)
            for col,model in enumerate(CFG['models']):
                x=75+col*390
                for line in range(3):
                    v=y+line*60
                    label(x-47,v+4,f'{high-(high-low)*line/2:.2f}')
                    svg.append(f'<path d="M{x} {v}h310" stroke="#ccd6df"/>')
                label(x,y+138,1)
                label(x+294,y+138,CFG['epochs'])
                for w,color in zip(CFG['strengths'],palette,strict=True):
                    m,s=series[model,w]
                    def points(values):
                        return [f'{x+310*i/(len(m)-1):.1f},{y+120*(high-z)/(high-low):.1f}'
                                for i,z in enumerate(values)]
                    band=' '.join(points(m-s)+points(m+s)[::-1])
                    path=' '.join(points(m))
                    svg.append(f'<polygon points="{band}" fill="{color}" opacity=".11"/>')
                    svg.append(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="2"/>')
    label(25,840,'Horizontal axis: epoch. Separate refits at each strength. The checkpoint is selected per fit, not from the mean.')
    return '\n'.join(svg+['</g></svg>',''])


if __name__=='__main__':
    for name,records in build().items():
        save(RESULTS/(name+'.csv'),records)
    (RESULTS/'curves.svg').write_text(curves(),encoding='utf-8')
