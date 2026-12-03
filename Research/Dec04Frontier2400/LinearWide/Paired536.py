"""Exact positive coordinates under the corrected Q536 theorem; no axis or origin credit."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import json, sys, time
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Projected537Million import domain, old, Q as PREV, LO, HI
from LowerShort import need, preconditions, FLOOR
from OrderProof import check
Q=10**536
LIMIT=1_000_000
PACK=HERE/'Paired536.json'

def scope():
    m,live,done=domain()
    prior=json.loads((HERE/'Projected537-1000000.json').read_bytes())
    need((prior['Q'],prior['minimum'],prior['maximum'])==(str(PREV),LO,HI) and
         [tuple(row['ij']) for row in prior['rows']]==done and all(row['status']=='excluded' and row['kmax']==PREV//(2*m[ij]) for row,ij in zip(prior['rows'],done,strict=True)), 'wrong last baseline band')
    live=live-set(done); todo=old.positions(m,live,Q,1,LIMIT)
    need(len(live)==22193 and all(2*m[k]-1<Q for k in live) and len(todo)==42 and all(FLOOR<=2*m[k]-1 for k in todo), 'unexpected projection or order guard')
    return live,todo

def main():
    need(__debug__, 'assertions required')
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cpp-prefilter',type=Path);p.add_argument('--workers',type=int,choices=range(1,9),default=3);p.add_argument('--record',action='store_true');a=p.parse_args()
    preconditions(Q); live,todo=scope(); t=time.perf_counter();binary=str(a.cpp_prefilter.resolve(strict=True)) if a.cpp_prefilter else None
    with ProcessPoolExecutor(a.workers) as pool: rows=list(pool.map(partial(check,binary=binary,Q=Q),todo))
    z=dict(Q=str(Q),maximum=LIMIT,rows=rows)
    if a.record:
        with PACK.open('x',encoding='ascii',newline='\n') as out:json.dump(z,out,indent=1);out.write('\n')
    else:need(z==json.loads(PACK.read_bytes()),'disagreement with cold scan')
    print('PASS',len(live),len(rows),len(live-set(todo)),sum(r['fermat_survivors'] for r in rows),time.perf_counter()-t)

if __name__=='__main__':main()
