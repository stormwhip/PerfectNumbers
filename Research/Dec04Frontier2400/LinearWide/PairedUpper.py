"""Delta over the 88 verified upper cuts, with direct q-cap and complete windows separated.
Each K endpoint must be proved separately. Does not promote a conditional scan to an upper bound.
"""
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import json,argparse,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Paired536 as a

def scope(q):
    base,old=a.scope();m,_,_=a.domain();q0=10**535;d0=json.loads(a.PACK.read_bytes());d1=json.loads((H/'Paired535.json').read_bytes());need=a.need
    need([(tuple(r['ij']),r['kmax'],r['status']) for r in d0['rows']]==[(x,a.Q//(2*m[x]),'excluded') for x in old],'bad 536 scope');base-=set(old);o1=a.old.positions(m,base,q0,1,a.LIMIT);need([(tuple(r['ij']),r['kmax'],r['status']) for r in d1['rows']]==[(x,q0//(2*m[x]),'excluded') for x in o1] and len(o1)==46,'bad 535 scope');base-=set(o1);need(len(base)==22105,'wrong remaining');Q=10**q;direct=sorted(x for x in base if 2*m[x]-1>=Q);todo=a.old.positions(m,base-set(direct),Q,1,a.LIMIT);need(all(2*m[x]-1>=a.FLOOR for x in todo),'unavailable external emitter gate');return direct,todo,m

def main():
    p=argparse.ArgumentParser();p.add_argument('q',type=int);p.add_argument('--cpp-prefilter',type=Path);p.add_argument('--record',action='store_true');p.add_argument('--workers',type=int,default=3);arg=p.parse_args();a.need(__debug__ and 445<=arg.q<535,'endpoint scope');Q=10**arg.q;a.preconditions(Q);direct,todo,m=scope(arg.q);bb=str(arg.cpp_prefilter.resolve(strict=True)) if arg.cpp_prefilter else None
    with ProcessPoolExecutor(arg.workers) as pool:rs=list(pool.map(partial(a.check,binary=bb,Q=Q),todo))
    ans=dict(q=arg.q,direct=direct,rows=rs);pack=H/f'PairedUpper{arg.q}.json';a.need(all(r['status']=='excluded' for r in rs),'unresolved upper window')
    if arg.record:
        with pack.open('x',encoding='ascii',newline='\n') as f:json.dump(ans,f,indent=1);f.write('\n')
    else:a.need(json.loads(json.dumps(ans))==json.loads(pack.read_bytes()),'wrong receipt')
    print('PASS',arg.q,len(direct),len(rs),sum(r['fermat_survivors'] for r in rs),flush=True)
if __name__=='__main__':main()
