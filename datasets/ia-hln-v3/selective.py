"""Post-hoc sign reliability at matched coverage, using saved stress scores only."""
from collections import defaultdict
import csv
import gzip
from pathlib import Path
import sys


def compare(rows):
    k = sum(x[3] for x in rows)

    def errors(key):
        selected = sorted(rows, key=key)[:k]
        return sum(m*s <= 0 for m, w, s, applied, wrong in selected)

    return dict(eligible=len(rows), issued=k, v3_wrong=sum(x[4] for x in rows if x[3]),
                largest_wrong=errors(lambda r: -abs(r[0])),
                narrowest_wrong=errors(lambda r: r[1]))


def summarize(folder):
    for split in ('test','later'):
        groups = defaultdict(list)
        with gzip.open(folder/(split+'_partial.csv.gz'),'rt') as f:
            for row in csv.DictReader(f):
                if not row['truth_shift'] or row['arm']!='v3':
                    continue
                mid = float(row['observed'])+.5*(float(row['inferred_lo'])+float(row['inferred_hi']))
                groups[row['encoder'],row['seed']].append((mid, float(row['width']),
                    float(row['truth_shift']), row['applied']=='1', row['wrong_sign']=='1'))
        for (enc,seed), rows in groups.items():
            yield dict(split=split, encoder=enc, seed=seed, **compare(rows))


if __name__ == '__main__':
    rows = list(summarize(Path(__file__).parent/'Results'))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
