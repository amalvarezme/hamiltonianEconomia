"""Exploratory one-quarter study. Each population has its own model and target."""
import argparse
import csv
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
import torch as t

from iahln import IAHLN, decode, objective, support

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'flow-value-poc'))
import rates
import bounds

CFG = json.loads((ROOT / 'settings.json').read_text())


def national():
    def features(part, arm):
        z, _ = rates.inputs(part, arm)
        n = len(z)
        ids = t.cat([z[:, 2, :4], z[:, 3, :19]], 1)
        return t.cat([z[:, 1, :24].reshape(n, 8, 3), ids[:, None].expand(-1, 8, -1),
                      z[:, 5].reshape(n, 8, 5)[:, :, :4],
                      z[:, 6:10, :8].transpose(1, 2)], -1)

    return [dict(keys=p['keys'], b=t.tensor(p['b']), sign=None,
                 x=features(p, 'energy'), masked=features(p, 'masks'),
                 y=t.tensor(p['y']), w=t.tensor(p['w']), controls=p['controls'])
            for p in rates.prepare(1)]


def composition(table):
    _, (e, u, i) = bounds.margins(table)
    return [100*(e+u)/(e+u+i), 100*e/(e+u+i), 100*u/(e+u)]


def linked():
    with bounds.FLOW_PATH.open() as f:
        tables = {(r['country'], 4*int(r['period'][:4])+int(r['period'][-1])-1): table
                  for r, table in bounds.eligible_quarter_counts(csv.DictReader(f))}
    peers = sorted(c for c in {c for c, _ in tables}
                   if all((c, q) in tables for q in range(2023*4, 2026*4)))

    def part(start, end):
        keys, x, signs, y, ref, seasonal = [], [], [], [], [], []
        for c, q in product(peers, range(start*4, end*4)):
            if not all((c, k) in tables for k in range(q-4, q+1)):
                continue
            keys.append((c, q))
            hist = [tables[c, k] for k in range(q-4, q)]
            levels = np.array([composition(tab) for tab in hist])
            calendar = np.eye(4)[q % 4]
            features = []
            for row, tab in zip(levels, hist):
                r, dest = bounds.margins(tab)
                shift = [(a-b)*100/sum(tab) for a, b in zip(r[:2], dest[:2])]
                features.append(np.r_[(row-[60, 55, 10])/10, shift, calendar])
            x.append(features)
            signs.append([np.sign(bounds.circulation(tab)) for tab in hist])
            y.append(composition(tables[c, q]))
            ref.append(levels[-1])
            seasonal.append(levels[0, 2])
        base = np.array(ref)
        return dict(keys=keys, x=t.tensor(np.array(x)), sign=t.tensor(np.array(signs), dtype=t.float64),
                    y=t.tensor(y), b=t.tensor(base), w=t.full((len(keys),), 1/len(keys)),
                    controls={'carry':base[:, 2], 'seasonal':np.array(seasonal)})

    parts = [part(2015, 2021), part(2021, 2023), part(2023, 2026)]
    # OLS: same observable history summary as the earlier lag-sign probe.
    def design(p):
        x = p['x']
        return t.cat([t.ones(len(x), 1), x[:, -1, [0, 2, 3, 4, 5, 6, 7]],
                      x[:, :1, 2] - x[:, -1:, 2]], 1)
    tr = parts[0]
    beta = t.linalg.lstsq(design(tr), tr['y'][:, 2]-tr['b'][:, 2], driver='gels').solution
    for p in parts:
        p['controls']['OLS'] = (p['b'][:, 2] + design(p) @ beta).numpy()
    return parts


def forward(net, p, arm):
    b, w = net(p['masked'] if arm == 'masks' else p['x'], p['b'])
    if arm == 'no_port' or p['sign'] is None:
        return b, t.zeros_like(w), t.zeros_like(w), 0.
    return b, w, p['sign'], 0. if arm == 'erm' else CFG['robust_weight']


def train(tr, val, encoder, arm, seed, epochs=CFG['epochs']):
    t.manual_seed(seed)
    net = IAHLN(tr['x'].size(-1), encoder, arm)
    opt = t.optim.Adam(net.parameters(), lr=CFG['lr'])
    best = float('inf')

    def loss(p, strength_override=None):
        b, w, s, strength = forward(net, p, arm)
        if strength_override is not None:
            strength = strength_override
        return p['w'] @ objective(b, w, s, p['y'], arm, strength)

    for epoch in range(1, epochs+1):
        net.train()
        opt.zero_grad()
        loss(tr).backward()
        opt.step()
        net.eval()
        with t.no_grad():
            score = loss(val, 0.).item()
            if not np.isfinite(score):
                raise ValueError('Nonfinite validation score')
            if score < best:
                best, selected, state = score, epoch, deepcopy(net.state_dict())
    net.load_state_dict(state)
    return net, selected


def evaluate(net, test, arm):
    with t.no_grad():
        b, w, s, _ = forward(net, test, arm)
        scenarios = {'observed':1., 'last_hidden':s.new_tensor([1., 1., 1., 0.]), 'all_hidden':0.}
        if test['sign'] is None:
            scenarios = {'national':0.}
        outputs = []
        for name, mask in scenarios.items():
            lo, hi, shift = support(w, s, mask)
            pred = decode(b, shift, arm)
            effect = pred[:, 2] - b[:, 2].clamp(0, 100)
            outputs.append((name, pred, effect, hi-lo))
    return outputs


def write(path, rows):
    with path.open('x', newline='') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def erase(part, index):
    """Replace one economic history by its encoding center, preserving availability."""
    x = part['x'].clone()
    x[:, :, -4+index] = 0
    return x


def experiment(population, parts, output):
    tr, val, test = parts
    y = test['y'].numpy()
    blind = {k:test[k] for k in ('b', 'x', 'masked', 'sign') if k in test}
    keys = test['keys']
    countries = list(dict.fromkeys(c for c, _ in keys))
    n = len(countries)
    dates = len(keys)//n
    if keys != list(product(countries, sorted({q for _, q in keys}))):
        raise ValueError('Expected a balanced country-major test panel')
    rows, epochs, metrics, sensitivity = [], [], [], []
    errors = {}
    arms = CFG['common'] + CFG[population]
    controls = test['controls']
    for encoder, arm, seed in product(CFG['encoders'], arms, CFG['seeds']):
        net, chosen = train(tr, val, encoder, arm, seed)
        epochs.append(dict(encoder=encoder, arm=arm, seed=seed, epoch=chosen,
                           parameters=sum(p.numel() for p in net.parameters())))
        for mode, pred, effects, width in evaluate(net, blind, arm):
            if mode == 'national' and arm == 'ph':
                for j, feature in enumerate(rates.COLS[:4]):
                    alt = evaluate(net, dict(blind, x=erase(blind, j)), arm)[0][1]
                    for (c, q), change in zip(keys, pred[:, 2]-alt[:, 2]):
                        sensitivity.append(dict(encoder=encoder, seed=seed, country=c,
                            target=rates.panel.quarter(q), feature=feature, change_pp=float(change)))
            versions = {arm:pred.numpy()}
            if arm == 'unclosed':
                versions['post'] = rates.networks.reconcile(pred.numpy().copy())
            for tag, arr in versions.items():
                p, e, u = arr.T
                gap = abs(e - p*(1-u/100))
                if not np.isfinite(arr).all() or (tag not in ('unclosed','post') and gap.max()>1e-9):
                    raise ValueError('Invalid forecast')
                key = (encoder, mode, tag)
                errors.setdefault(key, []).append(np.stack([abs(u-y[:, 2]),
                    gap > CFG['tolerance_pp'], abs(effects.numpy()), width.numpy(),
                    abs(p-y[:, 0]), abs(e-y[:, 1])]))
                for i, (c, q) in enumerate(keys):
                    rows.append(dict(country=c, target=rates.panel.quarter(q), encoder=encoder,
                        mode=mode, arm=tag, seed=seed, p=p[i], e=e[i], u=u[i],
                        actual_p=y[i, 0], actual_e=y[i, 1], actual_u=y[i, 2],
                        port_pp=float(effects[i]), width_pp=float(width[i]), gap=gap[i]))
        if seed == CFG['seeds'][-1]:
            print(population, encoder, arm, flush=True)
    if sensitivity:
        write(output/'sensitivity.csv', sensitivity)
    write(output/'predictions.csv', rows)
    write(output/'fits.csv', epochs)
    write(output/'controls.csv', [dict(country=c, target=rates.panel.quarter(q),
        actual_u=y[i, 2], **{k:v[i] for k,v in controls.items()}) for i,(c,q) in enumerate(keys)])
    comparisons, local = [], []
    for (encoder, mode, arm), records in errors.items():
        ae, bad, effect, width, ep, ee = np.mean(records, axis=0)
        metrics.append(dict(encoder=encoder, mode=mode, arm=arm, mae=ae.mean(),
            incoherent=bad.mean(), mean_abs_port=effect.mean(), mean_width=width.mean(),
            mae_p=ep.mean(), mae_e=ee.mean()))
        for c, value in zip(countries, ae.reshape(n, dates).mean(1)):
            local.append(dict(encoder=encoder, mode=mode, arm=arm, country=c, mae=value))
        if arm != 'ph':
            continue
        refs = {k:abs(v-y[:, 2]) for k,v in controls.items()}
        refs.update({tag:np.mean(errors[encoder, mode, tag], axis=0)[0]
                     for tag in arms+['post'] if tag != 'ph'})
        for tag, ref in refs.items():
            a, b = [x.reshape(n, dates) for x in (ae, ref)]
            pair = rates.pilot.compare(a.mean(0), b.mean(0), 1)
            upper = pair['upper95_pp']
            comparisons.append(dict(encoder=encoder, mode=mode, ref=tag,
                mae=a.mean(), ref_mae=b.mean(), wins=int((a.mean(1)<b.mean(1)).sum()),
                delta=pair['delta_mae_pp'], upper95=upper, below_margin=upper<CFG['margin_pp']))
    for name, result in [('scores', metrics), ('comparisons', comparisons), ('countries', local)]:
        write(output/(name+'.csv'), result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='new directory; never overwrite previous runs')
    out = parser.parse_args().output
    if out.exists():
        parser.error('output already exists')
    t.set_num_threads(1)
    t.set_default_dtype(t.float64)
    t.use_deterministic_algorithms(True)
    out.mkdir()
    bootstrap = {k: rates.pilot.CFG[k] for k in
                 ('resamples', 'block_quarters', 'bootstrap_seed', 'relative_margin')}
    manifest = dict(settings=CFG, python=sys.version.split()[0], torch=t.__version__,
                    numpy=np.__version__, sizes={}, comparison=bootstrap)
    for name, prepare in [('national', national), ('linked', linked)]:
        parts = prepare()
        manifest['sizes'][name] = [len(p['keys']) for p in parts]
        (out/name).mkdir()
        experiment(name, parts, out/name)
    (out/'run.json').write_text(json.dumps(manifest, indent=2)+'\n')


if __name__ == '__main__':
    main()
