"""Certify the 542-cap grid overlay, following the exact 544-cap replay."""
import argparse
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
from functools import partial
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from LowerShort import FLOOR,need,preconditions
from OrderProof import check
from Projected544 import BANDS as PRIOR,Q as PRIOR_Q,scope as prior_scope

Q=10**542
BANDS=((1,8003,22),(8004,250000,63))


def domains():
    preconditions(Q)
    m,live=prior_scope()
    for lo,hi,n in PRIOR:
        p=json.loads((HERE/f'Projected544-{hi}.json').read_bytes())
        todo=sorted(ij for ij in live if FLOOR<=2*m[ij]-1 and lo<=PRIOR_Q//(2*m[ij])<=hi)
        got=[tuple(r['ij']) for r in p['rows']]
        need((p['exponent'],p['minimum'],p['maximum'])==(544,lo,hi) and len(got)==n and got==todo and
             all(r['status']=='excluded' and r['kmax']==PRIOR_Q//(2*m[ij]) for ij,r in zip(got,p['rows'],strict=True)),
             'inherited 544 packet mismatch')
        live.difference_update(got)
    need(len(live)==22517 and all(2*m[ij]-1<Q for ij in live),'wrong previous scope or new size interval')
    return m,live


def main():
    need(__debug__,'Assertions required')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workers',default=3,type=int,choices=range(1,9))
    p.add_argument('--cpp-prefilter',type=Path)
    p.add_argument('--union-only',action='store_true')
    a=p.parse_args()
    m,live=domains();new=set()
    binary=None if a.cpp_prefilter is None else str(a.cpp_prefilter.resolve(strict=True))
    pool=ProcessPoolExecutor if binary is None else ThreadPoolExecutor
    for lo,hi,n in BANDS:
        todo=sorted(ij for ij in live if FLOOR<=2*m[ij]-1 and lo<=Q//(2*m[ij])<=hi)
        d=json.loads((HERE/f'Projected542-{hi}.json').read_bytes()); rows=d['rows']
        need((d['exponent'],d['minimum'],d['maximum'])==(542,lo,hi) and
             len(todo)==n and not new.intersection(todo) and [tuple(r['ij']) for r in rows]==todo and
             all(r['status']=='excluded' and r['kmax']==Q//(2*m[ij]) for ij,r in zip(todo,rows,strict=True)),
             'incomplete current packet')
        if not a.union_only:
            with pool(max_workers=a.workers) as ex:
                need(rows==list(ex.map(partial(check,binary=binary,Q=Q),todo)),'cold arithmetic differs')
        new.update(todo)
        print('PASS',lo,hi,n,sum(r['fermat_survivors'] for r in rows),flush=True)
    print(json.dumps(dict(previous=len(live),new=len(new),remaining=len(live-new)),sort_keys=True))


if __name__=='__main__':
    main()
