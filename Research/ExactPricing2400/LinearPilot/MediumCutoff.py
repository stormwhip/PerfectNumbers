"""Exterior cutoff from disjoint medium-owner mass and optional analytic square bins."""
import argparse,json,sys
from pathlib import Path
from functools import partial
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from time import perf_counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Cofactor import F,H,need,work,windows
from OddCompletion import refined
from MediumAnalytic import square
from SmallBudget import verify,prime,sig
from ReusePlan import PIN

R=7_900_000_000_000
T=10**11


def job(row,K,Q,analytic):
    key,U=row
    F.R=R
    if key in analytic:
        return dict(key=key,U=U,result=square(K,Q,R,key[1]))
    return work(row)


def execute(K,Q,workers):
    raw=(H/'Budget75Q572.json').read_bytes().replace(b'\r\n',b'\n')
    need(sha256(raw).hexdigest()==PIN,'base roughness receipt differs from published proof')
    base=json.loads(raw)
    need(base['R']==R and base['base_roughness']==F.R and base['rough_trial_counts']==[1013173907],'wrong inherited A roughness')
    c=[k for k in windows(K,Q) if k[0]==103]
    need(not c,'C obligations at original roughness')
    extras={(r,h):f for r,h,f in json.loads((H/'MediumFactors.json').read_bytes())}
    need(all(type(p) is int and 2<p<=T and prime(p) and sig(r,h)%p==0 and F.A%p and F.C%p
             for (r,h),ps in extras.items() for p in ps),'invalid or overlapping medium factor hint')
    mass=verify(K,extras=extras,eu_min=Q,owner_cap=T)
    print('mass proof',mass,flush=True)
    both=(H/'Budget75Q573Both.json').read_bytes().replace(b'\r\n',b'\n')
    need(sha256(both).hexdigest()=='3fbed848102304193438c102e04d936d6d090691e411d77df44c33068c6ce1b5','opposite block roughness receipt changed')
    R_C=json.loads(both)['R']
    need(R_C==5_000_000_000_000,'unexpected opposite block roughness')
    K_A=K*R_C//R
    F.R=R;windows.cache_clear()
    bins,traces=refined(K_A,Q,ell_only=269)
    print('tightened keys',sorted(bins),flush=True)
    expected=((269,11,2),(269,17,2))
    with ProcessPoolExecutor(max_workers=workers) as ex:
        tested=list(ex.map(partial(job,K=K_A,Q=Q,analytic=expected),sorted(bins.items())))
    need(all(t['result']['excluded'] for t in tested),'unresolved bin')
    return dict(Q=str(Q),K=str(K),K_A=str(K_A),R=R,R_C=R_C,owner_cap=T,base=PIN,mass=mass,refinements=traces,tests=tested)


if __name__=='__main__':
    need(__debug__,'frozen proof uses assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--exponent',type=int,default=571)
    p.add_argument('--budget',type=int,default=80)
    p.add_argument('--workers',type=int,default=2)
    p.add_argument('--out',type=Path)
    p.add_argument('--compare',type=Path)
    a=p.parse_args();t=perf_counter(); z=json.loads(json.dumps(execute(10**a.budget,10**a.exponent,a.workers)))
    if a.compare:need(z==json.loads(a.compare.read_bytes()),'receipt differs')
    if a.out:
        with a.out.open('x',encoding='ascii') as f:json.dump(z,f,indent=1);f.write('\n')
    print('COMPLETE',len(z['tests']),perf_counter()-t)
