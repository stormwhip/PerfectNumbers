"""Certify the disjoint 540-cap grid overlay over the complete 542-cap packets."""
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
from Projected542 import BANDS as PRIOR,Q as PRIOR_Q,domains as prior_domains

Q=10**540
BANDS=((1,8003,22),(8004,250000,63),(250001,400000,8))



def positions(m,live,q,lo,hi):
    return sorted(ij for ij in live if FLOOR<=2*m[ij]-1 and lo<=q//(2*m[ij])<=hi)


def rows_for(exponent,lo,hi,n,m,live):
    q=10**exponent
    todo=positions(m,live,q,lo,hi)
    p=json.loads((HERE/f'Projected{exponent}-{hi}.json').read_bytes()); rows=p['rows']
    need((p['exponent'],p['minimum'],p['maximum'])==(exponent,lo,hi) and
         len(todo)==n and [tuple(r['ij']) for r in rows]==todo and
         all(r['status']=='excluded' and r['kmax']==q//(2*m[ij]) for ij,r in zip(todo,rows,strict=True)),
         'incomplete coordinate packet')
    return todo,rows


def main():
    need(__debug__,'Assertions required')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workers',default=3,type=int,choices=range(1,9))
    p.add_argument('--cpp-prefilter',type=Path)
    p.add_argument('--union-only',action='store_true')
    p.add_argument('--band',type=int,choices=tuple(b[1] for b in BANDS),
                   help='replay arithmetic only in this band; still reconcile the full ledger')
    a=p.parse_args();preconditions(Q);m,live=prior_domains()
    need(PRIOR_Q==10**542,'unexpected inherited threshold')
    for lo,hi,n in PRIOR:
        prev,_=rows_for(542,lo,hi,n,m,live);live.difference_update(prev)
    need(len(live)==22432 and all(2*m[ij]-1<Q for ij in live),'wrong previous scope or new size interval')
    binary=None if a.cpp_prefilter is None else str(a.cpp_prefilter.resolve(strict=True))
    pool=ProcessPoolExecutor if binary is None else ThreadPoolExecutor
    new=set()
    for lo,hi,n in BANDS:
        todo,rows=rows_for(540,lo,hi,n,m,live)
        need(not new.intersection(todo),'duplicate keys across windows')
        if not a.union_only and a.band in (None,hi):
            with pool(max_workers=a.workers) as ex:
                need(rows==list(ex.map(partial(check,binary=binary,Q=Q),todo)),'cold arithmetic differs')
        new.update(todo)
        label='PASS' if not a.union_only and a.band in (None,hi) else 'SET'
        print(label,lo,hi,n,sum(r['fermat_survivors'] for r in rows),flush=True)
    print(json.dumps(dict(previous=len(live),new=len(new),remaining=len(live-new)),sort_keys=True))


if __name__=='__main__':
    main()
