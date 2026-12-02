"""Check the exact integral 537 overlay following the fractional 1.2e537 ledger."""
import argparse
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import partial
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Projected12e537 import domains, old, BANDS, rows_for
from LowerShort import need, preconditions
from OrderProof import check

Q = 10**537


def scope():
    m, live = domains()
    for lo,hi,n in BANDS:
        done,_=rows_for(lo,hi,n,m,live)
        live.difference_update(done)
    need(len(live)==22211 and all(2*m[ij]-1 < Q for ij in live), 'wrong fractional or size scope')
    todo=old.positions(m,live,Q,1,400000)
    need(todo==[(142,91),(182,74),(222,57),(262,40)], 'wrong post-fractional domain')
    return m,live,todo


def main():
    need(__debug__, 'assertions required')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workers', type=int, choices=range(1,5), default=2)
    p.add_argument('--cpp-prefilter', type=Path)
    p.add_argument('--union-only', action='store_true')
    a=p.parse_args()
    preconditions(Q)
    m,live,todo=scope()
    packet=json.loads((HERE/'Projected537-400000.json').read_bytes())
    need([tuple(r['ij']) for r in packet]==todo and all(r['status']=='excluded' and
         r['kmax']==Q//(2*m[ij]) for ij,r in zip(todo,packet,strict=True)), 'incomplete packet')
    binary=None if a.cpp_prefilter is None else str(a.cpp_prefilter.resolve(strict=True))
    if not a.union_only:
        pool=ProcessPoolExecutor if binary is None else ThreadPoolExecutor
        with pool(max_workers=a.workers) as ex:
            need(packet==list(ex.map(partial(check,binary=binary,Q=Q),todo)), 'cold arithmetic differs')
    print('SET' if a.union_only else 'PASS',json.dumps(dict(previous=len(live), new=len(todo),
          fermat_survivors=sum(r['fermat_survivors'] for r in packet), remaining=len(live)-len(todo)),sort_keys=True))


if __name__=='__main__':
    main()
