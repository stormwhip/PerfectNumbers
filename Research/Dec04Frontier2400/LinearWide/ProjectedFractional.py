"""Conditional grid replay, requiring the verified strict 24*10^544 cap."""
import argparse
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import partial
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from LowerShort import FLOOR,need,preconditions
from OrderProof import check
from Projected546 import domains,projected_receipt,union

FACTOR, EXP, LIMIT = 24,544,250000
Q=FACTOR*10**EXP


def census():
    preconditions(Q)
    m,base,old=domains()
    maxima=(8003,250000)
    u=union(maxima)
    for k in maxima:
        old|={tuple(r['ij']) for r in projected_receipt(k)['rows']}
    live=base-old
    need(len(live)==u['remaining']==22597,'wrong previous residual')
    need(all(2*m[ij]-1<Q for ij in live),'fractional threshold deducts a previous size survivor')
    todo=sorted(ij for ij in live if FLOOR<=2*m[ij]-1 and 1<=Q//(2*m[ij])<=LIMIT)
    need(len(todo)==26,'wrong exact new scope')
    return m,todo,len(live)


def main():
    need(__debug__,'Assertions required')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workers',default=3,type=int,choices=range(1,9))
    p.add_argument('--cpp-prefilter',type=Path)
    p.add_argument('--union-only',action='store_true')
    a=p.parse_args()
    m,todo,before=census()
    data=json.loads((HERE/'ProjectedFractional24-250000.json').read_bytes())
    need((data['factor'],data['exponent'],data['maximum'])==(FACTOR,EXP,LIMIT),'wrong comparator scope')
    rows=data['rows']
    need([tuple(r['ij']) for r in rows]==todo,'missing or duplicated coordinates')
    need(all(r['kmax']==Q//(2*m[ij]) and r['status']=='excluded' for ij,r in zip(todo,rows,strict=True)),
         'inconsistent k interval or open row')
    if not a.union_only:
        binary=None if a.cpp_prefilter is None else str(a.cpp_prefilter.resolve(strict=True))
        pool=ProcessPoolExecutor if binary is None else ThreadPoolExecutor
        with pool(max_workers=a.workers) as ex:
            need(rows==list(ex.map(partial(check,binary=binary,Q=Q),todo)),'cold replay differs from exact packet')
    print(json.dumps(dict(before=before,new=len(rows),remaining=before-len(rows),
                          fermat=sum(r['fermat_survivors'] for r in rows)),sort_keys=True))


if __name__=='__main__':
    main()
