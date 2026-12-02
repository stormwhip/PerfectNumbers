"""Exact cutoff with finitely many prime, block-disjoint ordinary satellites."""
import argparse,json,sys
from functools import partial
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from DeepMediumCutoff import BASE_R,BOTH_R,BOTH_PIN,F,H,PIN,R,pinned,need,prime,refined,sig,verify,windows
from Cofactor import join,v
from MediumCutoff import job
from SatellitePrimes import certified


def cheap_join(row,K,Q):
    ell,c,a=row[0];U=row[1]
    F.R=R
    if ell==269 and (c,a) in ((11,2),(17,2)):
        return job(row,K,Q,((269,11,2),(269,17,2)))
    Z=F.A if ell==269 else F.C
    lo=v.ceil_iroot((Z+U**a-1)//U**a,c);hi=F.root(Z//R**a,c)
    dirs=[(a,c,R,U),(c,a,lo,hi)]
    def get(dirs,cap):
        b,e,lower,upper=dirs
        return join(Z,ell,b,e,lower,upper,F.P,list_cap=16_000_000,cost_cap=cap)
    plans=[get(pair,0) for pair in dirs]
    ix=min(range(2),key=lambda i:plans[i].get('projected_pairs',0))
    need(plans[ix].get('projected_pairs',0)<=120_000_000,'no moderate exact direction')
    b,e,lower,upper=dirs[ix]
    result=get(dirs[ix],120_000_000)
    need(result['excluded'],('unresolved satellite window',row,result))
    print(row,b,lower,upper,result,flush=True)
    return dict(key=(ell,c,a),U=U,power=b,lower=lower,upper=upper,result=result)


def execute(K,Q,workers,hint_layers=()):
    pinned('Budget75Q572.json',PIN,R,[1013173907])
    pinned('Budget75Q573Both.json',BOTH_PIN,BOTH_R,[646176364,1697759404])
    U=BOTH_R-1
    F.R=BASE_R;windows.cache_clear()
    need(not any(k[0]==103 for k in windows(K,Q)),'nonempty C census at historical floor')
    d=json.loads((H/'SatelliteFactors.json').read_bytes())
    base=json.loads((H/'DeepMediumFactors.json').read_bytes())
    data={(r,h):ps for r,h,ps in base}
    for r,h,ps in [*d,*(row for name in hint_layers for row in json.loads(Path(name).read_bytes()))]:
        need((r,h) not in data,'repeated satellite hint source')
        data[r,h]=ps
    need(all(type(p) is int and 2<p<Q and certified(p) and sig(r,h)%p==0 and F.A%p and F.C%p
             for (r,h),ps in data.items() for p in ps),'invalid or overlapping satellite factor hint')
    sat=sorted({p for ps in data.values() for p in ps if p>U})
    mass=verify(K,extras=data,eu_min=Q,owner_cap=U,block_roughness=BOTH_R,satellites=sat)
    print('mass proof',mass,flush=True)
    # Frozen uniform-R census uses R both for A's internal support and for
    # the compulsory parity increment in the other (C) block. De-rate K in
    # every A size bound so model K_A*R <= true K*R_C. The ordinary cap and
    # C-original census above use the actual proved K, not this relaxation.
    K_A=K*BOTH_R//R
    need(K_A>0 and K_A*R<=K*BOTH_R,'opposite block compensation')
    F.R=R;windows.cache_clear()
    def no_scan(Z,ell,lower,upper):
        need(upper<lower,'new rough prime scan refused');return 0
    bins,traces=refined(K_A,Q,scan=no_scan,ell_only=269)
    print('tightened keys',sorted(bins),flush=True)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        tested=list(pool.map(partial(cheap_join,K=K_A,Q=Q),sorted(bins.items())))
    return dict(Q=str(Q),K=str(K),K_A=str(K_A),A_R=R,C_R_for_mass=BOTH_R,C_R_for_census=BASE_R,
                owner_cap=U,satellites=sat,base=PIN,both=BOTH_PIN,mass=mass,refinements=traces,tests=tested)


if __name__=='__main__':
    need(__debug__,'frozen proof uses assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--exponent',type=int,default=563)
    p.add_argument('--budget',type=int,default=108)
    p.add_argument('--workers',type=int,default=2)
    p.add_argument('--out',type=Path)
    p.add_argument('--compare',type=Path)
    p.add_argument('--hints',action='append',type=Path,default=[])
    a=p.parse_args();t=perf_counter(); z=json.loads(json.dumps(execute(10**a.budget,10**a.exponent,a.workers,a.hints)))
    if a.compare:need(z==json.loads(a.compare.read_bytes()),'receipt differs')
    if a.out:
        with a.out.open('x',encoding='ascii') as f:json.dump(z,f,indent=1);f.write('\n')
    print('COMPLETE',len(z['tests']),perf_counter()-t)
