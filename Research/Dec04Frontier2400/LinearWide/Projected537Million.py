"""Eight complete coordinates at the integral 537 cutoff through kmax 1,000,000."""
import argparse
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import partial
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Projected537Wide import Q, old, scope, KEYS, LO as OLD_LO, HI as OLD_HI
from LowerShort import need, preconditions
from OrderProof import check

LO,HI=650001,1000000


def domain():
    m,live,done=scope()
    live.difference_update(done)
    prev=old.positions(m,live,Q,OLD_LO,OLD_HI)
    need(tuple(prev)==KEYS and len(live)==22207,'wrong lower-band scope')
    prior=json.loads((HERE/'Projected537-650000.json').read_bytes())
    need((prior['Q'],prior['minimum'],prior['maximum'])==(str(Q),OLD_LO,OLD_HI) and
         [tuple(r['ij']) for r in prior['rows']]==prev and all(r['status']=='excluded' and r['kmax']==Q//(2*m[ij])
           for ij,r in zip(prev,prior['rows'],strict=True)), 'wrong prior band packet')
    live.difference_update(prev)
    todo=old.positions(m,live,Q,LO,HI)
    need(len(live)==22201 and len(todo)==8 and sum(Q//(2*m[ij]) for ij in todo)==6492520,'wrong one-million band scope')
    return m,live,todo


def main():
    need(__debug__,'assertions required')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cpp-prefilter',type=Path)
    p.add_argument('--workers',type=int,default=2,choices=range(1,5))
    p.add_argument('--union-only',action='store_true')
    a=p.parse_args();preconditions(Q)
    m,live,todo=domain()
    z=json.loads((HERE/'Projected537-1000000.json').read_bytes());rows=z['rows']
    need((z['Q'],z['minimum'],z['maximum'])==(str(Q),LO,HI) and [tuple(r['ij']) for r in rows]==todo and
         all(r['status']=='excluded' and r['kmax']==Q//(2*m[ij]) for ij,r in zip(todo,rows,strict=True)),
         'wrong new proof band packet')
    if not a.union_only:
        b=str(a.cpp_prefilter.resolve(strict=True)) if a.cpp_prefilter else None
        pool=ThreadPoolExecutor if b else ProcessPoolExecutor
        with pool(max_workers=a.workers) as exe:
            need(rows==list(exe.map(partial(check,binary=b,Q=Q),todo)),'cold arithmetic differs')
    print('SET' if a.union_only else 'PASS',json.dumps(dict(previous=len(live),new=len(todo),remaining=len(live)-len(todo),
         fermat_survivors=sum(r['fermat_survivors'] for r in rows)),sort_keys=True))


if __name__=='__main__':
    main()
