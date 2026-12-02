"""Strict Q544 cutoff: exact K136 replay and primary CRT filter modulo 121."""
import argparse,json,sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from SatelliteCutoff import F,R,BASE_R,BOTH_R,BOTH_PIN,PIN,pinned,windows,refined,need,verify,join,v
from OwnerProfileAudit import inputs
from SmallBudget import P,S,prime
from PowerResidueJoin import join_power,allowed_power

Q=10**544
K=10**136
K_A=K*BOTH_R//R
CAP=100_000_000
POWER=(269,11,1)


def no_scan(Z,l,lo,hi):
    need(hi<lo,'new rough scan not allowed')
    return 0


def one(task):
    key,U=task;ell,c,a=key
    if key==POWER:
        b,lo,hi=a,R,U
        result=join_power(F.A,ell,a,c,lo,hi,11,cap=CAP)
        need(result['power_modulus']==121 and any(121 in g for g in result['groups']),'missing primary prime-power modulus')
    else:
        lower=v.ceil_iroot((F.A+U**a-1)//U**a,c);upper=F.root(F.A//R**a,c)
        dirs=((a,c,R,U),(c,a,lower,upper))
        def run(direction,cap):
            b,e,lo,hi=direction
            return join(F.A,ell,b,e,lo,hi,F.P,list_cap=16_000_000,cost_cap=cap)
        choice=min(dirs,key=lambda d: run(d,-1).get('projected_pairs',0))
        b,_,lo,hi=choice
        result=run(choice,CAP)
    need(result['excluded'] is True and result['candidates']<=CAP,('unresolved bin',key))
    print(key,lo,hi,result,flush=True)
    return dict(key=key,U=U,power=b,lower=lo,upper=hi,result=result)


def execute(workers):
    pinned('Budget75Q572.json',PIN,R,[1013173907])
    pinned('Budget75Q573Both.json',BOTH_PIN,BOTH_R,[646176364,1697759404])
    need(K_A*R<=K*BOTH_R<(K_A+1)*R,'opposite block correction')
    for ell,p,z,quot in ((269,P,F.A,S),(103,S,F.C,1)):
        need(prime(ell) and p>1 and z%2==1 and z%ell!=0 and z*quot*(p-1)==p**ell-1,
             'cyclotomic order progression not certified')
    # For t|Z prime, t cannot divide the base or be the index ell. If the
    # base is 1 modulo t, the geometric sum is ell modulo t, impossible.
    # Hence ord_t(base)=ell and odd t is 1 mod 2*ell. Products preserve it.
    F.R=BASE_R;windows.cache_clear()
    need(not any(key[0]==103 for key in windows(K,Q)),'nonempty historical C census')
    F.R=R;windows.cache_clear()
    A,trace=refined(K_A,Q,no_scan,ell_only=269)
    need(POWER in A and not trace,'missing primary bin or new odd fallback')
    hints,sat=inputs(Q);need(len(sat)==23,'changed K136 satellite support')
    mass=verify(K,extras=hints,eu_min=Q,owner_cap=BOTH_R-1,block_roughness=BOTH_R,satellites=sat,distinct_free=True)
    print('mass proof',mass,flush=True)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        tests=list(pool.map(one,sorted(A.items())))
    return dict(Q=str(Q),K=str(K),K_A=str(K_A),base=PIN,both=BOTH_PIN,A_R=R,C_R_for_mass=BOTH_R,
                C_R_for_census=BASE_R,owner_cap=BOTH_R-1,satellites=sat,cap=CAP,mass=mass,
                modulus=121,allowed=allowed_power(F.A,11,1,11),refinements=trace,tests=tests)


if __name__=='__main__':
    need(__debug__,'frozen helpers require assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workers',type=int,default=2)
    p.add_argument('--out',type=Path)
    p.add_argument('--compare',type=Path)
    a=p.parse_args();t=perf_counter();z=json.loads(json.dumps(execute(a.workers)))
    if a.compare:need(z==json.loads(a.compare.read_bytes()),'Q544 receipt differs')
    if a.out:
        with a.out.open('x',encoding='ascii') as f:json.dump(z,f,indent=1);f.write('\n')
    print('COMPLETE',len(z['tests']),sum(x['result']['candidates'] for x in z['tests']),perf_counter()-t)
