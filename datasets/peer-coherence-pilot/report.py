"""Render per-epoch means plus/minus one seed SD. No model fitting or label selection."""
import csv
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev


def curves(history):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1140" height="1000" viewBox="0 0 1140 1000">',
             '<title>Training and validation by horizon, model and accounting treatment</title>',
             '<rect width="100%" height="100%" fill="#f6f8fb"/>',
             '<g font-family="sans-serif" fill="#17324a" font-size="13">']
    def text(x, y, label, size=13):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}">{label}</text>')
    text(30,38,'Learning curves · quarterly labour forecasts',24)
    text(30,64,'Mean ± 1 SD across five seeds. Independent y scales by panel. Loss in squared percentage points.')
    text(30,87,'C2 includes the penalty only in training. C1 is post-processing: no separate training curve.')
    palette = {'C0':'#174e91','C2':'#c25012','C3':'#008071'}
    for i,(key,colour) in enumerate(palette.items()):
        x = 650+i*153
        parts.append(f'<rect x="{x}" y="24" width="14" height="14" fill="{colour}"/>')
        text(x+21,36,{'C0':'C0 Free','C2':'C2 Penalty','C3':'C3 Exact'}[key])
    for row, (h,model) in enumerate((h,m) for h in ('1','4') for m in ('GRU','Transformer')):
        for col,metric in enumerate(('loss','val_loss')):
            x,y = 89+col*550,145+row*218
            title = 'Training objective' if not col else 'Validation MSE'
            text(x,y-15,f'{model}  /  h = {h}   ·   {title}',16)
            by_epoch = defaultdict(list)
            for r in history:
                if (r['h'],r['model'])==(h,model):
                    by_epoch[r['arm'],int(r['epoch'])].append(float(r[metric]))
            values = {k:(mean(a),stdev(a)) for k,a in by_epoch.items()}
            lo = min(m-s for m,s in values.values())
            hi = max(m+s for m,s in values.values())
            span = max(hi-lo,1e-8)
            def point(t, v):
                return f'{x+(t-1)*448/39:.2f},{y+150*(hi-v)/span:.2f}'
            for j in range(4):
                line=y+50*j
                parts.append(f'<path d="M{x} {line}h448" stroke="#d8dfe7"/>')
                text(x-59,line+4,f'{hi-j*span/3:.3f}')
            for t in (1,10,20,30,40):
                text(x+(t-1)*448/39-4,y+170,t)
            for arm,colour in palette.items():
                def series(sign):
                    result = []
                    for t in range(1,41):
                        m,s = values[arm,t]
                        result.append(point(t,m+sign*s))
                    return result
                band = ' '.join(series(1)+series(-1)[::-1])
                parts.append(f'<polygon points="{band}" fill="{colour}" opacity=".11"/>')
                points = ' '.join(series(0))
                parts.append(f'<polyline points="{points}" fill="none" stroke="{colour}" stroke-width="2"/>')
    text(30,989,'Horizontal axis: epoch. Validation selects the earliest minimum for each seed separately.')
    return '\n'.join(parts+['</g></svg>',''])


if __name__ == '__main__':
    directory = Path(sys.argv[1])
    with (directory/'history.csv').open() as f:
        (directory/'curves.svg').write_text(curves(list(csv.DictReader(f))),encoding='utf-8')
