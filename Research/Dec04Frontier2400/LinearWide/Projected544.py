"""New exact lower-order windows conditional on the cold-checked strict Q544 endpoint."""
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
from ProjectedFractional import census as fractional_census

Q=10**544
BANDS=((1,8003,18),(8004,250000,62))


def scope():
    preconditions(Q)
    m,base,old=domains()
    maxima=(8003,250000)
    u=union(maxima)
    for hi in maxima:
        old|={tuple(r['ij']) for r in projected_receipt(hi)['rows']}
    live=base-old
    need(len(live)==u['remaining']==22597,'wrong Q546 residual')
    need(all(2*m[ij]-1<Q for ij in live),'nonempty new size-only band')
    return m,live


def main():
    need(__debug__,'Assertions required')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workers',default=3,type=int,choices=range(1,9))
    p.add_argument('--cpp-prefilter',type=Path)
    p.add_argument('--union-only',action='store_true')
    a=p.parse_args()
    m,live=scope()
    claimed=set(); binary=None if a.cpp_prefilter is None else str(a.cpp_prefilter.resolve(strict=True))
    pool=ProcessPoolExecutor if binary is None else ThreadPoolExecutor
    for lo,hi,n in BANDS:
        todo=sorted(ij for ij in live if FLOOR<=2*m[ij]-1 and lo<=Q//(2*m[ij])<=hi)
        need(len(todo)==n and not claimed.intersection(todo),'wrong disjoint census')
        data=json.loads((HERE/f'Projected544-{hi}.json').read_bytes()); rows=data['rows']
        need((data['exponent'],data['minimum'],data['maximum'])==(544,lo,hi),'wrong band endpoints')
        need([tuple(r['ij']) for r in rows]==todo and all(r['status']=='excluded' and r['kmax']==Q//(2*m[ij])
                for ij,r in zip(todo,rows,strict=True)),'incomplete prior packet')
        if not a.union_only:
            with pool(max_workers=a.workers) as ex:
                need(rows==list(ex.map(partial(check,binary=binary,Q=Q),todo)),'cold arithmetic differs')
        claimed.update(todo)
        print('PASS',lo,hi,n,sum(r['fermat_survivors'] for r in rows),flush=True)
    _,previous_fractional,_=fractional_census()
    previous_fractional=set(previous_fractional)
    need(len(previous_fractional)==26 and previous_fractional<=claimed,'fractional scope not absorbed')
    print(json.dumps(dict(previous=len(live),new=len(claimed),fractional_overlap=len(previous_fractional),
                          extra_after_fractional=len(claimed-previous_fractional),remaining=len(live-claimed)),sort_keys=True))


if __name__=='__main__':
    main()
