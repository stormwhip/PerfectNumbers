"""Negative scope, ordinary price and forest mutation tests (stdlib)."""
from copy import deepcopy
import gzip
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from fractions import Fraction

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Replay import H, evaluate, need, old_cost, n, residual
from Independent import footprint, depth, permitted


def reject(f,msg):
    try:
        f()
    except ValueError as exc:
        need(msg in str(exc),f'wrong rejection {exc}; wanted {msg}')
    else:
        raise ValueError(f'accepted malicious mutation {msg}')


def main():
    receipt = json.loads(gzip.decompress((H/'Forest.json.gz').read_bytes()))
    qa,qb = '7077449','321413'
    D,S = receipt['direct'],receipt['split']
    q = int(qa)
    reject(lambda: old_cost(q,[D[qa][0],D[qa][0]]),'invalid or reused owner')
    reject(lambda: old_cost(q,[[138902479,0,{}]]),'invalid or reused owner')
    reject(lambda: old_cost(q,[[3,0,{'2':[]}]]),'leaf has branch records')
    row=deepcopy(S[qb]); row[-1][2]['999'] = []
    reject(lambda: old_cost(int(qb),row),'owner branches outside finite legal head')
    for q0,r in [(int(qa),D[qa]),(int(qb),S[qb])]:
        need(old_cost(q0,r)==footprint(q0,r)>0,'range replay')
    # Mutations which previously could pass an active-bases-only assertion
    # are checked against the entire canonical 960-element residual set.
    key = next(q for q in D if q!=qa)
    with TemporaryDirectory(prefix='near-pilot-') as tmp:
        path=Path(tmp)/'test.json.gz'
        r=D.pop(key)
        path.write_bytes(gzip.compress(json.dumps(receipt).encode()))
        reject(lambda:evaluate(path),'missing residual pair')
        D[key]=r
        S[key]=r
        path.write_bytes(gzip.compress(json.dumps(receipt).encode()))
        reject(lambda:evaluate(path),'non-new or repeated base')
    for r in (3,43,151,577,4597,7490827):
        for a in range(2,25,2):
            z=(r**(a+1)-1)//(r-1)
            need(all(depth(r,a,t)==n.value(z,t) for t in (31,3229)),'LTE valuation disagreement')
    print('PASS near-pilot negative ownership, reused row, branch, and complete-scope guards')


if __name__=='__main__':
    main()
