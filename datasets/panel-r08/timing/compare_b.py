"""Trace control B before and after caching. No raw predictions are saved."""
import json
from unittest.mock import patch

import probe_e1 as p
from probe_e1 import torch


def trace(data, leads, cached, steps, width):
    values, grads, decisions, losses = [], [], [], []
    original = p.Shell.forecast
    backward = torch.Tensor.backward
    step = torch.optim.Adam.step

    def forecast(net, *args):
        y = original(net, *args)
        values.append(y.detach().flatten())
        decisions.append(net.stats['substeps'].copy())
        return y

    def update(loss, *args, **kwargs):
        losses.append(loss.item())
        return backward(loss, *args, **kwargs)

    def adam(opt, *args, **kwargs):
        grads.append(torch.cat([w.grad.flatten() for w in opt.param_groups[0]['params']]))
        return step(opt, *args, **kwargs)

    error = None
    with (patch.object(p.Shell, 'forecast', forecast),
          patch.object(torch.Tensor, 'backward', update),
          patch.object(torch.optim.Adam, 'step', adam)):
        try:
            p.fit('b', width, data, leads, cached=cached, steps=steps)
        except ArithmeticError as exc:
            error = str(exc)
    if not losses:
        raise ArithmeticError(error or 'no completed updates')
    return dict(outputs=torch.cat(values), gradients=torch.stack(grads),
                training_loss=torch.tensor(losses), decisions=decisions, error=error)


def compare(spec, steps=p.STEPS):
    data = p.windows(spec['track'], spec['iso'])
    width = p.matched_widths()[0]['b']
    a, b = [trace(data, spec['leads'], flag, steps, width) for flag in (False, True)]
    result = dict(width=width, completed_updates=len(a['training_loss']),
                  matching_substep_counts=a['decisions'] == b['decisions'],
                  same_stop=a['error'] == b['error'], reference_failure=a['error'])
    for name in ['outputs', 'gradients', 'training_loss']:
        if a[name].shape != b[name].shape:
            raise ValueError(f'{name}: trajectory lengths differ')
        result[name+'_max_abs_diff'] = float((a[name]-b[name]).abs().max())
    return result


if __name__ == '__main__':
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    results = {k: compare(spec) for k, spec in p.PROBES.items()}
    print(json.dumps(results, indent=2, allow_nan=False))
    for row in results.values():
        if not (row['matching_substep_counts'] and row['same_stop']) or any(
                v != 0 for k, v in row.items() if k.endswith('_max_abs_diff')):
            raise SystemExit('B trajectories differ')
