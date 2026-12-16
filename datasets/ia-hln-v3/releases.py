"""Load observed European flows without reconstructing missing cells."""
import csv
import gzip
from collections import defaultdict
from math import isfinite
from pathlib import Path

import numpy as np

SOURCE = Path(__file__).resolve().parents[1] / 'international-labour-flows' / 'cells.csv.gz'
STATES = 'EUI'
CELL_ORDER = tuple(a + b for a in STATES for b in STATES)
# Freeze the reference cohort; future target availability must not reselect training peers.
PEERS = frozenset('AUT BEL CHE CYP CZE DEU FIN GRC HUN ITA LTU NLD NOR POL PRT ROU SRB SVN SWE TUR'.split())
SPLITS = {'train': (2015 * 4, 2021 * 4), 'val': (2021 * 4, 2023 * 4),
          'test': (2023 * 4, 2026 * 4), 'later': (2026 * 4, 2026 * 4 + 3)}


def load():
    """Return (clean, partial) tables in thousands, keyed by country and destination quarter."""
    grouped = defaultdict(dict)
    with gzip.open(SOURCE, 'rt', encoding='utf-8', newline='') as stream:
        for row in csv.DictReader(stream):
            scope = tuple(row[k] for k in ('provider', 'frequency', 'adjustment', 'unit', 'age'))
            if scope != ('Eurostat', 'Q', 'NSA', 'thousands', '15-74'):
                continue
            year, quarter = row['period'].split('-Q')
            if quarter not in {'1', '2', '3', '4'}:
                raise ValueError(f"Invalid quarter: {row['period']}")
            key = row['country'], int(year) * 4 + int(quarter) - 1
            cell = row['origin'] + row['destination']
            raw = row['value']
            value = float(raw) if raw != '' else None
            if (cell not in CELL_ORDER or cell in grouped[key] or
                    (value is not None and (not isfinite(value) or value < 0))):
                raise ValueError(f'Invalid source cell: {key} {cell} {raw!r}')
            grouped[key][cell] = value, row['flag']

    clean, partial = {}, {}
    for key, group in grouped.items():
        if len(group) != 9:
            raise ValueError(f'Incomplete source grid: {key}')
        cells = [group[cell] for cell in CELL_ORDER]
        observed = sum(value is not None for value, flag in cells)
        if observed == 9 and all(flag == '' for value, flag in cells):
            table = np.array([value for value, flag in cells], dtype=np.float64).reshape(3, 3)
            if (table.sum(axis=1) > 0).all():
                clean[key] = table
        elif 0 < observed < 9 and all(flag == ('u' if value is None else '') for value, flag in cells):
            partial[key] = np.array(
                [np.nan if value is None else value for value, flag in cells],
                dtype=np.float64,
            ).reshape(3, 3)
    return clean, partial


def windows(clean, partial):
    """Select target keys from four preceding quarters; the target is never a lag."""
    parts = {name: [] for name in (*SPLITS, 'natural')}
    for country, q in sorted(clean):
        if q < SPLITS['train'][0]:
            continue
        if not all((country, lag) in clean for lag in range(q - 4, q - 1)):
            continue
        previous = country, q - 1
        if previous in clean and country in PEERS:
            for name, (first, end) in SPLITS.items():
                if first <= q < end:
                    parts[name].append((country, q))
                    break
        if q >= SPLITS['test'][0] and previous in partial:
            parts['natural'].append((country, q))
    return parts
