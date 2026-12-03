"""Optional next six coordinates at q<10^537 (beyond kmax 400000)."""
import argparse
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import partial
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Projected537 import Q, old, scope
from LowerShort import need, preconditions
from OrderProof import check

LO,HI=400001,650000
KEYS=((149,88),(156,85),(189,71),(196,68),(229,54),(236,51))


def main():
    need(__debug__,'assertions required')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cpp-prefilter',type=Path)
    p.add_argument('--workers',type=int,default=2,choices=range(1,5))
    p.add_argument('--union-only',action='store_true')
    a=p.parse_args();preconditions(Q)
    m,live,done=scope();live.difference_update(done)
    todo=old.positions(m,live,Q,LO,HI)
    need(len(live)==22207 and tuple(todo)==KEYS,'wrong post-537 scope')
    z=json.loads((HERE/'Projected537-650000.json').read_bytes())
    need(z['Q']==str(Q) and (z['minimum'],z['maximum'])==(LO,HI),'incorrect band premise')
    rows=z['rows']
    need([tuple(r['ij']) for r in rows]==todo and
         all(r['kmax']==Q//(2*m[ij]) and r['status']=='excluded' for ij,r in zip(todo,rows,strict=True)),
         'incomplete widened coordinate set')
    if not a.union_only:
        b=str(a.cpp_prefilter.resolve(strict=True)) if a.cpp_prefilter else None
        pool=ThreadPoolExecutor if b else ProcessPoolExecutor
        with pool(max_workers=a.workers) as exe:
            need(rows==list(exe.map(partial(check,binary=b,Q=Q),todo)), 'cold arithmetic differs')
    print('SET' if a.union_only else 'PASS',json.dumps(dict(previous=len(live),new=len(todo),
          remaining=len(live)-len(todo),fermat_survivors=sum(r['fermat_survivors'] for r in rows)),sort_keys=True))


if __name__=='__main__':
    main()
