"""Exact post-539 coordinate overlay at the independently proved 538 cutoff."""
import argparse
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
from functools import partial
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Projected539 import old,BANDS as BANDS539
from LowerShort import need,preconditions
from OrderProof import check
Q=10**538
BANDS=((8004,250000,33),(250001,400000,8))


def scope():
    m,live=old.prior_domains()
    for exp,bb in ((542,old.PRIOR),(540,old.BANDS),(539,BANDS539)):
        for lo,hi,n in bb:
            todo,_=old.rows_for(exp,lo,hi,n,m,live);live.difference_update(todo)
    return m,live


def main():
    need(__debug__,'Assertions required')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workers',default=3,type=int,choices=range(1,9))
    p.add_argument('--cpp-prefilter',type=Path)
    p.add_argument('--union-only',action='store_true')
    a=p.parse_args();preconditions(Q);m,live=scope()
    need(len(live)==22294 and not old.positions(m,live,Q,1,8003)
         and all(2*m[ij]-1<Q for ij in live),'wrong prior scope, new short interval or new size interval')
    binary=None if a.cpp_prefilter is None else str(a.cpp_prefilter.resolve(strict=True))
    pool=ProcessPoolExecutor if binary is None else ThreadPoolExecutor
    new=set()
    for lo,hi,n in BANDS:
        todo,rows=old.rows_for(538,lo,hi,n,m,live)
        need(not new.intersection(todo),'duplicate keys across windows')
        if not a.union_only:
            with pool(max_workers=a.workers) as ex:
                need(rows==list(ex.map(partial(check,binary=binary,Q=Q),todo)),'cold arithmetic differs')
        new.update(todo)
        print('SET' if a.union_only else 'PASS',lo,hi,n,sum(r['fermat_survivors'] for r in rows),flush=True)
    print(json.dumps(dict(previous=len(live),new=len(new),remaining=len(live-new)),sort_keys=True))


if __name__=='__main__':
    main()
