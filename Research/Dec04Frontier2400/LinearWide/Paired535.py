"""Complete double-positive upper windows conditional on cold supplier and prior grid proofs."""
import argparse,json,sys,hashlib
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Paired536 as prev
Q=10**535;PACK=H/'Paired535.json'
def main():
    prev.need(__debug__,'assertions required');p=argparse.ArgumentParser();p.add_argument('--cpp-prefilter',type=Path);p.add_argument('--workers',type=int,choices=range(1,9),default=3);p.add_argument('--record',action='store_true');a=p.parse_args();prev.preconditions(Q);m,_,_=prev.domain();base,old=prev.scope();rows=json.loads(prev.PACK.read_bytes())['rows'];prev.need([tuple(r['ij']) for r in rows]==old and all(r['status']=='excluded' and r['kmax']==prev.Q//(2*m[t]) for r,t in zip(rows,old,strict=True)),'not exact Q536 prior');base-=set(old);todo=prev.old.positions(m,base,Q,1,prev.LIMIT);prev.need(len(base)==22151 and len(todo)==46 and all(2*m[z]-1<Q for z in base) and all(2*m[z]-1>=prev.FLOOR for z in todo),'new cutoff scope');binary=str(a.cpp_prefilter.resolve(strict=True)) if a.cpp_prefilter else None
    with ProcessPoolExecutor(a.workers) as pool: rs=list(pool.map(partial(prev.check,binary=binary,Q=Q),todo))
    z=dict(Q=str(Q),prior_Q=str(prev.Q),maximum=prev.LIMIT,rows=rs);prev.need(all(r['status']=='excluded' for r in rs),'some point not excluded');
    if a.record:
        with PACK.open('x',encoding='ascii',newline='\n') as out:json.dump(z,out,indent=1);out.write('\n')
    else:prev.need(z==json.loads(PACK.read_bytes()),'stored windows mismatch')
    print('PASS',len(rs),'distinct of',len(base),sum(r['fermat_survivors'] for r in rs),flush=True)
if __name__=='__main__':main()
