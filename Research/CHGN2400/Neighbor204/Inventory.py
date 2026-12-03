"""Compare known exact f16 heights in the pinned Dec02 and V22 inventory."""
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
RESEARCH=HERE.parents[1]
DEC=RESEARCH/'Dec02Frontier2400'/'NineteenDomains'/'Q10RowCoverage.json'
V22=RESEARCH/'ProofTreeV22'/'Results.json'
DEC_DIGEST='372bb506add1b498c8b03fa6244ff42aee1d82836179bcf29867abf49ba60d4b'


def main():
    raw=DEC.read_bytes().replace(b'\r\n',b'\n')
    if sha256(raw).hexdigest()!=DEC_DIGEST:raise ValueError('pinned Dec02 receipt changed')
    doc=json.loads(raw)
    heights=set(doc['remaining']['16'])
    if len(heights)!=102 or len(heights)!=len(doc['remaining']['16']):raise ValueError('f16 coverage discrepancy')
    source=json.loads(V22.read_bytes())
    prefix='19x46.q10.f16.h'
    known={int(r['query'].removeprefix(prefix)) for r in source['proved_q46_cells'] if r['query'].startswith(prefix)}
    if known!={210,212,218,222,226,228,232} or not known<=heights:raise ValueError('unexpected V22 overlap')
    old={208}
    fresh=set(map(int,sys.argv[1:])) or {204,198}
    if not fresh<={204,198} or any(not (HERE/f'H{h}.json.gz').is_file() for h in fresh):
        raise ValueError('inventory heights require their local archived receipts')
    if (known&old) or (known&fresh) or (old&fresh) or not (old|fresh)<=heights:
        raise ValueError('exact neighbor coverage overlaps')
    remaining=sorted(heights-known-old-fresh,reverse=True)
    if len(remaining)!=94-len(fresh):raise ValueError('unexpected scoped residual count')
    print(f'Dec02 frozen f16 102; V22 7; earlier h208 1; selected {len(fresh)}; '
          f'scoped remainder {len(remaining)} (run each selected replay first)')
    print('remaining exact h (descending, not a completeness proof of the bibliography):',remaining)


if __name__=='__main__':main()
