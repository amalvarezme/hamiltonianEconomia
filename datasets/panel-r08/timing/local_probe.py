"""Bounded CPU-only cost rehearsal, not an E1 campaign or a scoring command."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import fcntl
import hashlib
import json
import os
from pathlib import Path
import platform
import tempfile
import time

import probe_e1 as p


def write_json(path, value):
    # Only the parent publishes completed units.
    with tempfile.NamedTemporaryFile('w', dir=path.parent, delete=False) as f:
        json.dump(value, f, indent=2, allow_nan=False)
        f.write('\n')
    os.replace(f.name, path)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def measure(job):
    name, arm, width, steps, cached, data = job
    p.torch.set_num_threads(1)
    p.torch.use_deterministic_algorithms(True)
    start = time.perf_counter()
    try:
        result = p.fit(arm, width, data, p.PROBES[name]['leads'], steps=steps, cached=cached)
    except ArithmeticError as exc:
        return dict(status='failed', error=str(exc), elapsed=time.perf_counter()-start)
    return dict(status='ok', **result)


def run(path, workers, steps, repeats, cached=True):
    path.mkdir(parents=True, exist_ok=True)
    directory = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(directory, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return _run(path, workers, steps, repeats, cached)
    finally:
        os.close(directory)


def _run(path, workers, steps, repeats, cached):
    if not 1 <= workers <= 20 or not 1 <= steps <= p.STEPS or not 1 <= repeats <= 20:
        raise ValueError('expected workers 1–20, steps 1–300 and repeats 1–20')
    if repeats > 1 and steps > 10:
        raise ValueError('scaling repetitions are limited to 10 updates')
    p.torch.set_num_threads(1)
    widths, counts = p.matched_widths()
    data = {k: p.windows(spec['track'], spec['iso']) for k, spec in p.PROBES.items()}
    sources = [__file__, p.__file__, p.models.__file__, p.enroll.__file__, p.base.__file__,
               p.enroll.audit_time.__file__, p.enroll.OUT/'manifest.json']
    stamp = dict(source={Path(f).name: p.base.digest(Path(f)) for f in sources},
                 host=platform.platform(), python=platform.python_version(), torch=p.torch.__version__,
                 numpy=p.np.__version__, seed=0, steps=steps, repeats=repeats, cache_b=cached,
                 threads=1, dtype='float64', parameters=counts, widths=widths,
                 data={k: {f: v for f, v in d.items() if f != 'z'} for k, d in data.items()})
    manifest = path/'stamp.json'
    if manifest.exists():
        if json.loads(manifest.read_text()) != stamp:
            raise ValueError('changed rehearsal stamp; use a separate output directory')
    elif any(path.iterdir()):
        raise ValueError('unidentified output directory')
    else:
        write_json(manifest, stamp)
    jobs = {f'{kind}-{arm}-{i}': (kind, arm, widths[arm], steps, cached, data[kind])
            for i in range(repeats) for kind in p.PROBES for arm in widths}
    results = {}
    for file in path.glob('unit-*.json'):
        key = file.stem[5:]
        record = json.loads(file.read_text())
        if (key not in jobs or record['key'] != key or record['stamp'] != digest(stamp)
                or record['digest'] != digest(record['result']) or record['result']['status'] not in ('ok','failed')):
            raise ValueError(f'incompatible checkpoint: {file.name}')
        results[key] = record['result']
    pending = [k for k in jobs if k not in results]
    start = time.perf_counter()
    if pending:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            todo = {pool.submit(measure, jobs[k]): k for k in pending}
            for future in as_completed(todo):
                key = todo[future]
                row = future.result()
                write_json(path/f'unit-{key}.json', dict(key=key, stamp=digest(stamp),
                           result=row, digest=digest(row)))
                results[key] = row
                print(key, row['status'], row.get('error', round(row.get('train_seconds', 0), 3)), flush=True)
    ordered = {k: results[k] for k in jobs}
    failed = [k for k, r in ordered.items() if r['status'] != 'ok']
    previous = path/'report.json'
    if not pending and previous.exists():
        saved = json.loads(previous.read_text())
        if saved['stamp'] != digest(stamp) or saved['units'] != ordered or saved['failed'] != failed:
            raise ValueError('report disagrees with checkpoints')
    else:
        report = dict(purpose='cost only; no scores', workers=workers, stamp=digest(stamp),
                      elapsed_seconds=time.perf_counter()-start, new_units=len(pending),
                      resumed=len(jobs)-len(pending), failed=failed, units=ordered)
        if not failed and steps == p.STEPS and repeats == 1:
            report['projection'] = p.projection({k: [ordered[f'{k}-{a}-0'] for a in widths]
                                                 for k in p.PROBES})
        write_json(path/'report.json', report)
    return list(ordered.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=p.HERE/'checked_e1',
                        help='separate directory per run; identical units resume')
    parser.add_argument('--workers', type=int, default=1, help='1–20 local processes')
    parser.add_argument('--steps', type=int, default=p.STEPS, help='1–300; only 300 gives projections')
    parser.add_argument('--repeats', type=int, default=1, help='1–20 identical repetitions at <=10 updates')
    parser.add_argument('--uncached', action='store_true', help='recompute exact B weights for comparison')
    args = parser.parse_args()
    rows = run(args.out, args.workers, args.steps, args.repeats, not args.uncached)
    if any(row['status'] != 'ok' for row in rows):
        raise SystemExit('Rehearsal failed; inspect report.json. No projection.')


if __name__ == '__main__':
    main()
