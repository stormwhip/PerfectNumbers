"""Deeper exterior cutoff with separately pinned A-only and both-block floors."""
import argparse,json,sys
from pathlib import Path
from functools import partial
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from time import perf_counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from MediumCutoff import F,H,R,PIN,job,need,prime,refined,sig,square,verify,windows

BASE_R=100_000_000_001
BOTH_R=5_000_000_000_000
BOTH_PIN='3fbed848102304193438c102e04d936d6d090691e411d77df44c33068c6ce1b5'


def pinned(name,digest,floor,counts):
    raw=(H/name).read_bytes().replace(b'\r\n',b'\n')
    need(sha256(raw).hexdigest()==digest,'published roughness receipt changed')
    z=json.loads(raw)
    need((z['R'],z['base_roughness'],z['rough_trial_counts'])==(floor,BASE_R,counts),'unexpected roughness scope')


def execute(K,Q,workers):
    pinned('Budget75Q572.json',PIN,R,[1013173907])
    pinned('Budget75Q573Both.json',BOTH_PIN,BOTH_R,[646176364,1697759404])
    U=BOTH_R-1
    F.R=BASE_R;windows.cache_clear()
    need(not any(k[0]==103 for k in windows(K,Q)),'nonempty C census at historical floor')
    extras={(r,h):f for r,h,f in json.loads((H/'DeepMediumFactors.json').read_bytes())}
    need(all(type(p) is int and 2<p<=U and prime(p) and sig(r,h)%p==0 and F.A%p and F.C%p
             for (r,h),ps in extras.items() for p in ps),'invalid or overlapping deep-medium factor hint')
    mass=verify(K,extras=extras,eu_min=Q,owner_cap=U,block_roughness=BOTH_R)
    print('mass proof',mass,flush=True)
    K_A=K*BOTH_R//R
    need(K_A>0 and K_A*R<=K*BOTH_R,'opposite block compensation')
    F.R=R;windows.cache_clear()
    bins,traces=refined(K_A,Q,ell_only=269)
    print('tightened keys',sorted(bins),flush=True)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        tested=list(ex.map(partial(job,K=K_A,Q=Q,analytic=((269,11,2),(269,17,2))),sorted(bins.items())))
    need(all(t['result']['excluded'] for t in tested),'unresolved bin')
    return dict(Q=str(Q),K=str(K),A_R=R,C_R_for_mass=BOTH_R,C_R_for_census=BASE_R,
                owner_cap=U,base=PIN,both=BOTH_PIN,mass=mass,refinements=traces,tests=tested)


if __name__=='__main__':
    need(__debug__,'frozen proof uses assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--exponent',type=int,default=565)
    p.add_argument('--budget',type=int,default=94)
    p.add_argument('--workers',type=int,default=2)
    p.add_argument('--out',type=Path)
    p.add_argument('--compare',type=Path)
    a=p.parse_args();t=perf_counter();z=json.loads(json.dumps(execute(10**a.budget,10**a.exponent,a.workers)))
    if a.compare:need(z==json.loads(a.compare.read_bytes()),'receipt differs')
    if a.out:
        with a.out.open('x',encoding='ascii') as f:json.dump(z,f,indent=1);f.write('\n')
    print('COMPLETE',len(z['tests']),perf_counter()-t)
