"""Quarterly/monthly E-U-I linked-flow tables. No network or population imputation."""
import csv
import gzip
import hashlib
import io
from itertools import product
import math
from collections import defaultdict

STATES = 'EUI'
CELLS = tuple(a+b for a,b in product(STATES,repeat=2))
SCOPE = ('country','provider','frequency','adjustment','unit','age')


def write_table(path, rows):
    stream=io.StringIO()
    writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    data=stream.getvalue().encode('utf-8')
    if path.suffix=='.gz':
        data=gzip.compress(data,mtime=0)
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def imbalance(p):
    """Invariant weights via the three-state tree formula; no arbitrary zero-edge scores."""
    tree = {}
    for j in STATES:
        i,k = (a for a in STATES if a!=j)
        tree[j] = p[i+j]*p[k+j] + p[i+j]*p[k+i] + p[i+k]*p[k+j]
    if min(tree.values())<=0:
        return None
    pi = {j:w/sum(tree.values()) for j,w in tree.items()}
    for j in STATES:
        if not math.isclose(sum(pi[i]*p[i+j] for i in STATES),pi[j],abs_tol=1e-10):
            raise ValueError('Invalid stationary distribution')
    ratios = []
    for i,j in ('EU','UI','IE'):
        a,b = pi[i]*p[i+j],pi[j]*p[j+i]
        if a+b<=0:
            return None
        ratios.append(abs(a-b)/(a+b))
    return max(ratios)


def assemble(cells):
    grouped = defaultdict(dict)
    for r in cells:
        key = tuple(r[k] for k in SCOPE+('period',))
        code = r['origin']+r['destination']
        v = r['value']
        if (code not in CELLS or code in grouped[key] or
                (v is not None and (not math.isfinite(v) or v<0))):
            raise ValueError((key,code,v))
        grouped[key][code] = v,r['flag']
    result = []
    for key, group in sorted(grouped.items()):
        row = dict(zip(SCOPE+('period',),key,strict=True))
        values = {k:group.get(k,(None,None))[0] for k in CELLS}
        missing = [k for k,v in values.items() if v is None]
        flags = [k+':'+flag for k,(_,flag) in sorted(group.items()) if flag]
        sums = {i:sum(values[i+j] for j in STATES) for i in STATES} if not missing else {}
        ok = not missing and not flags and min(sums.values())>0
        if ok and row['unit']=='row_percent' and any(abs(s-100)>0.16 for s in sums.values()):
            raise ValueError(f'Invalid rounded probability row: {key}')
        p = {k:values[k]/sums[k[0]] if ok else None for k in CELLS}
        row.update(numeric_cells=9-len(missing),missing=';'.join(missing),
                   flags=';'.join(flags),eligible=int(ok),**values)
        row.update({'p_'+k:v for k,v in p.items()})
        row['kappa_max'] = imbalance(p) if ok else None
        result.append(row)
    return result


def coverage(matrices):
    groups=defaultdict(list)
    for r in matrices:
        groups[tuple(r[k] for k in SCOPE)].append(r)
    for key, rows in sorted(groups.items()):
        observed = [r for r in rows if r['numeric_cells']]
        clean = [r for r in rows if r['eligible']]
        common = [r for r in clean if '2015'<=r['period'][:4]<='2025']
        yield dict(zip(SCOPE,key,strict=True), first_observed=min((r['period'] for r in observed),default=''),
                   last_observed=max((r['period'] for r in observed),default=''),
                   observed=len(observed), complete=sum(r['numeric_cells']==9 for r in rows),
                   eligible=len(clean), kappa_available=sum(r['kappa_max'] is not None for r in clean),
                   first_eligible=min((r['period'] for r in clean),default=''),
                   last_eligible=max((r['period'] for r in clean),default=''),
                   eligible_2015_2025=len(common),
                   eligible_2024_2025=sum(r['period'][:4]>='2024' for r in common))
