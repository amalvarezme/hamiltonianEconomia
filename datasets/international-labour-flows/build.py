"""Build the linked-flow release offline using Python 3.10+."""
import argparse
import hashlib
import json
from itertools import chain
from pathlib import Path

import australia
import cps
import europe
import latin
import matrices as mx
import regional

ROOT = Path(__file__).resolve().parent


def release(out):
    for manifest,key in [('cps_raw/manifest.json','archive_sha256'),
                         ('latin_raw/ury_manifest.json','snapshot_sha256')]:
        m=json.loads((ROOT/manifest).read_text(encoding='utf-8'))
        if hashlib.sha256((ROOT/m['path']).read_bytes()).hexdigest()!=m[key]:
            raise ValueError(f'Checksum failure: {manifest}')
    source=list(chain(europe.records(),cps.records(),australia.records(),latin.records(),regional.costa_rica()))
    tables=mx.assemble(source)
    complete=[t for t in tables if t['eligible']]
    coverage=list(mx.coverage(tables))
    col=list(regional.colombia())
    out.mkdir(parents=True,exist_ok=True)
    outputs={'cells.csv.gz':source,'audit_grid.csv.gz':tables,'matrices.csv':complete,
             'coverage.csv':coverage,'colombia_historical.csv':col}
    audit=dict(country_series=len(coverage),countries_eligible=len({t['country'] for t in complete}),
               counts={k:len(v) for k,v in outputs.items()},
               eligible_by_provider={key:sum(r['provider']==key for r in complete)
                                     for key in sorted({r['provider'] for r in tables})},
               sha256={name:mx.write_table(out/name,rows) for name,rows in outputs.items()})
    (out/'audit.json').write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8')
    return audit


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',nargs='?',type=Path,default=ROOT,help='folder to write the six release files')
    print(json.dumps(release(parser.parse_args().output),indent=2))
