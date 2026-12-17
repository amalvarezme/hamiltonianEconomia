"""Offline IA-HLN v5 replay. Writes only to a fresh output directory."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean

import numpy as np
import torch

from Unemployment_Forecast import joint, releases
from Unemployment_Forecast_Full import linked

from disclosure import choose, replay
from diagnostic import compare, learn
from response import SHAPES, fit, score, updated
from states import bounds, decided, signed, truth_labels

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'international-labour-flows/cells.csv.gz'
DIGEST = 'a49644d965676367db2d6cbc6491b05ef5ffbdc88455599a32acde58da4a4356'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False, sort_keys=True) + '\n')


def write_csv(path, rows):
    with path.open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def identity(key, label, cell):
    country, q = key
    return dict(country=country, target=f'{q // 4}-Q{q % 4 + 1}', state=str(label),
                request=releases.CELL_ORDER[cell] if cell >= 0 else None)


def requests(d):
    """No hidden values, fabricated labels or scores for genuinely incomplete tables."""
    labels = bounds(d['shown'], d['box']).label
    choice = choose(d['shown'], d['box'])
    return [identity(*x) for x in zip(d['keys'], labels, choice, strict=True)]


def evaluate(d, points):
    result = replay(d['shown'], d['box'], d['actual'], points)
    before, after = result.before.label, result.after.label
    truth = truth_labels(d['truth'].numpy())
    inside = d['inside'].numpy()
    valid = result.before.valid
    if not np.array_equal(valid, d['valid'].numpy()):
        raise AssertionError('Original release eligibility changed')
    if np.any(inside & (~result.after.valid | (result.after.lo < result.before.lo - joint.TOL)
                         | (result.after.hi > result.before.hi + joint.TOL))):
        raise AssertionError('Compatible refinements must remain nested')
    for labels in [before, after]:
        if np.any(inside & decided(labels) & (labels != truth)):
            raise AssertionError('In-set certificate contradicted')

    def summarize(ix):
        def pair(a, b):
            return dict(resolved=float(a[ix].sum()), signed=float(b[ix].sum()))

        return dict(n=int(ix.sum()), queries=int((ix & (result.choice >= 0)).sum()),
                    invalid_after=int((ix & ~result.after.valid).sum()),
                    before=pair(decided(before), signed(before)),
                    uniform=pair(result.uniform, result.uniform_signed),
                    first=pair(result.first, result.first_signed),
                    off_diagonal=pair(result.off_diagonal, result.off_diagonal_signed),
                    selected=pair(decided(after), signed(after)),
                    oracle=pair(result.oracle, result.oracle_signed),
                    wrong_before=int((ix & decided(before) & (before != truth)).sum()),
                    wrong_after=int((ix & decided(after) & (after != truth)).sum()),
                    zero_after=int((ix & (after == 'zero')).sum()),
                    positive_after=int((ix & (after == '+')).sum()))

    multiple = np.isnan(d['shown']).sum((1, 2)) > 1
    _, first = np.unique(np.isnan(d['shown']).reshape(-1, 9), axis=0, return_index=True)
    m = len(d['keys']) // len(set(d['keys']))
    unique = np.isin(np.arange(len(valid)) % m, first % m)
    return result, dict(eligible=summarize(valid), compatible=summarize(valid & inside),
                        choice=summarize((result.choice >= 0) & multiple),
                        distinct=summarize(valid & unique),
                        invalid_before=int((~valid).sum()), total=len(valid))


def geometry(ctx, out):
    records, panels, rows = {}, {}, []
    history = linked.v4(ctx, 'train', mode='partial')
    prefs = learn(history['shown'], history['box'], history['actual'])
    records['training_cell_by_mask'] = prefs
    for split in ['primary', 'later']:
        d = linked.v4(ctx, split)
        r, main = evaluate(d, 17)
        main['diagnostic'] = compare(d['shown'], d['box'], d['actual'], r, d['truth'].numpy(), prefs)
        records[split] = {'17': main}
        for size in (9, 33):
            other, metrics = evaluate(d, size)
            metrics['different_queries'] = int((other.choice != r.choice).sum())
            records[split][str(size)] = metrics
        panels[split] = {'before': d, 'after': updated(d, r.after)}
        m = len(ctx['masks'])
        for i, (key, state, cell, after, truth) in enumerate(zip(
                d['keys'], r.before.label, r.choice, r.after.label,
                truth_labels(d['truth'].numpy()), strict=True)):
            rows.append(dict(split=split, **identity(key, state, cell), mask=i % m,
                             after=str(after), truth=str(truth), inside=bool(d['inside'][i]),
                             uniform_resolution=float(r.uniform[i]), uniform_sign=float(r.uniform_signed[i])))
    records['natural'] = requests(linked.v4(ctx, 'natural'))
    write_json(out / 'geometry.json', records)
    write_csv(out / 'decisions.csv', rows)
    return panels


def models(ctx, panels, out):
    tr, val = linked.v4(ctx, 'train'), linked.v4(ctx, 'val')
    scores, history, averages = [], [], []
    for encoder in joint.CFG['families']:
        sizes = set()
        for shape in SHAPES:
            for seed in joint.CFG['seeds']:
                model, selected, log = fit(tr, val, encoder, shape, seed)
                size = sum(a.numel() for a in model.parameters())
                sizes.add(size)
                meta = dict(encoder=encoder, shape=shape, seed=seed)
                history.extend(dict(**meta, **row) for row in log)
                for split, stages in panels.items():
                    for stage, batch in stages.items():
                        scores.append(dict(**meta, parameters=size, epoch=selected, split=split,
                                           stage=stage, **score(model, batch)))
            for split in panels:
                for stage in panels[split]:
                    group = [s for s in scores if (s['encoder'], s['shape'], s['split'], s['stage'])
                             == (encoder, shape, split, stage)]
                    averages.append(dict(encoder=encoder, shape=shape, split=split, stage=stage,
                                         mae=mean(s['mae'] for s in group), anchor=group[0]['anchor_mae'],
                                         issued=sum(s['issued'] for s in group),
                                         erasures=sum(s['erasures'] for s in group),
                                         reversals=sum(s['reversals'] for s in group)))
        if len(sizes) != 1:
            raise AssertionError("Unmatched encoder budgets")
    write_csv(out / 'fits.csv', scores)
    write_csv(out / 'history.csv', history)
    write_csv(out / 'comparison.csv', averages)


def run(out):
    out.mkdir(parents=True, exist_ok=False)
    if digest(SOURCE) != DIGEST:
        raise ValueError("Unexpected release snapshot")
    torch.set_default_dtype(torch.float64)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    ctx = linked.setup(SOURCE)
    panels = geometry(ctx, out)
    models(ctx, panels, out)
    src = Path(linked.__file__).resolve().parents[1]
    used = sorted(f for name in ('Unemployment_Forecast', 'Unemployment_Forecast_Full',
                                 'Unemployment_Forecast_Benchmark') for f in (src/name).glob('*.py'))
    write_json(out / 'run.json', dict(
        status='complete', source_sha256=DIGEST, tolerance=joint.TOL, calibrated_band=ctx['band'].tolist(),
        torch=torch.__version__, numpy=np.__version__, epochs=joint.CFG['epochs'],
        seeds=joint.CFG['seeds'], shapes=SHAPES, grids=[17, 9, 33],
        local_code={f.name: digest(f) for f in sorted(HERE.glob('*.py'))},
        shared_code={str(f.relative_to(src)): digest(f) for f in used},
        outputs={f.name: digest(f) for f in sorted(out.iterdir())}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True, help='Fresh directory, never an existing run')
    run(parser.parse_args().out)
