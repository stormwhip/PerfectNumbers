"""Specialized exact completion for small odd-c nonsquare rough cofactors."""
from math import isqrt
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Cofactor import F,v,windows,work,need
from SmallBudget import sieve,verify
from concurrent.futures import ProcessPoolExecutor
import argparse,json
from functools import partial
from subprocess import run
from time import perf_counter
from Cofactor import H


def no_progression_prime_divisor(Z,ell,lower,upper):
    """Every prime in [lower,upper] and 1 mod 2ell must fail to divide Z."""
    if upper<lower:return 0
    mod=2*ell
    need(lower>isqrt(upper) and lower>mod,'rough scan scope')
    start=(lower+mod-2)//mod; end=(upper-1)//mod
    ps=[(p,pow(-mod,-1,p)) for p in sieve(isqrt(upper)) if mod%p]
    hits=0
    for a in range(start,end+1,1<<20):
        length=min(1<<20,end-a+1)
        bits=bytearray(b'\x01')*length
        for p,r in ps:
            k=(r-a)%p
            if k<length:bits[k::p]=bytes((length-1-k)//p+1)
        at=bits.find(b'\x01')
        while at>=0:
            q=1+mod*(a+at);hits+=1
            need(Z%q!=0,('rough prime divisor',q))
            at=bits.find(b'\x01',at+1)
    return hits


def compiled_scan(Z,ell,lo,hi,binary):
    if hi<lo:return 0
    need(lo>max(2*ell,isqrt(hi)),'rough scan scope')
    cp=run([str(binary)],input=f'{ell} {lo} {hi} {Z}\n',text=True,capture_output=True,check=True,timeout=7200)
    tag,count=cp.stdout.split()
    need(tag=='COMPLETE' and count.isascii() and count.isdecimal(),'invalid rough scan transcript')
    count=int(count)
    need(count<=(hi-1)//(2*ell)-(lo+2*ell-2)//(2*ell)+1,'invalid rough prime count')
    return count


def refined(K,Q,scan=no_progression_prime_divisor,ell_only=None):
    B=F.B; R=F.R; L=F.L; X=F.X
    original={k:u for k,u in windows(K,Q).items() if ell_only is None or k[0]==ell_only}
    historical=windows(10**56,Q)
    need(original.keys()<=historical.keys() and all(u<=historical[k] for k,u in original.items()),'not a subwindow of historical comparison')
    # For each reported fallback key every contributing source is re-enumerated;
    # it is not enough to refine the source that attained the maximum.
    out=dict(original); traces=[]
    for ell,c,a in sorted(original):
        U=original[(ell,c,a)]
        if a!=1 or c%2!=1 or U<R**3:continue
        Z=F.A if ell==269 else F.C
        sources=[]
        for h in range(c+1,6000,2):
            if R**h*Q*X>B:break
            for d in range(3,h+2,2):
                if (h+1)%d:continue
                r=max(R,v.iroot(Q-1,F.phi(d)))
                if r**c*R>Z or L*Q*K*R**2*r**(h-c)>B:continue
                sources.append((h,d,r,Z//r**c))
        if not sources or max(u for _,_,_,u in sources)>=R**4:continue
        need(max(u for _,_,_,u in sources)==U,'refined source census differs from baseline')
        out.pop((ell,c,a));sfmax=0;cube=0;umax=0
        for h,d,r,u in sources:
            if h>=2*c:
                sf=u if L*Q*K*R*Z*r**(h-2*c)<=B else 0
            else:
                r2=max(r,v.ceil_iroot((L*Q*K*R*Z+B-1)//B,2*c-h)); sf=Z//r2**c
            sfmax=max(sfmax,sf)
            cube=max(cube,min(v.iroot(u,3),B//(L*Q*K*R*r**(h-c))))
            umax=max(umax,min(u//R**2,B//(L*Q*K*R*r**(h-c))))
        trials=scan(Z,ell,R,umax)
        if sfmax>=R:out[(ell,c,1)]=sfmax
        if cube>=R:out[(ell,c,3)]=max(cube,out.get((ell,c,3),0))
        trace=dict(key=[ell,c,a],sources=sources,original=U,squarefree_bound=sfmax,cube_bound=cube,odd_prime_bound=umax,odd_prime_trials=trials)
        print(trace,flush=True);traces.append(trace)
    return out,traces


def with_analytic_17(item,K,Q,worker):
    (ell,c,a),U=item
    if (ell,c,a)!=(269,17,2):return worker(item)
    from SupplierAnalytic import analytic_17
    out=analytic_17(K,Q)
    print(item,'analytic multiplier',out,flush=True)
    return dict(key=(ell,c,a),U=U,result=out)


def main():
    need(__debug__,'replay necessarily uses assertions in frozen inputs')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--budget',type=int,default=75)
    parser.add_argument('--factor',type=int,default=1)
    parser.add_argument('--exponent',type=int,default=576)
    parser.add_argument('--workers',type=int,default=3)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--compare',type=Path)
    parser.add_argument('--fast',type=Path,help='optional compiled frozen FastJoinDouble31 executable')
    parser.add_argument('--fast-rough',type=Path,help='optional compiled RoughProgression executable')
    parser.add_argument('--analytic-17',action='store_true',help='try exact multiplier/Hensel instead of the c=17 square join')
    a=parser.parse_args();t=perf_counter()
    K=10**a.budget;Q=a.factor*10**a.exponent
    met=verify(K,extras={(r,e):v for r,e,v in json.loads((H/'SmallFactors.json').read_bytes())},eu_min=Q)
    scan=no_progression_prime_divisor if a.fast_rough is None else partial(compiled_scan,binary=a.fast_rough.resolve(strict=True))
    wins,traces=refined(K,Q,scan)
    print('mass',met,'refined windows',len(wins),flush=True)
    worker=work
    if a.fast is not None:
        from SpeedJoin import exact_work
        worker=partial(exact_work,binary=a.fast.resolve(strict=True))
    if a.analytic_17:worker=partial(with_analytic_17,K=K,Q=Q,worker=worker)
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        tests=list(pool.map(worker,sorted(wins.items())))
    report=dict(threshold=str(Q),budget=str(K),small=met,old_windows=len(windows(K,Q)),new_windows=len(wins),traces=traces,tests=tests)
    if a.out:a.out.write_text(json.dumps(report,indent=1)+'\n',encoding='ascii')
    if a.compare:need(json.loads(json.dumps(report))==json.loads(a.compare.read_bytes()),'receipt difference')
    need(all(s['result']['excluded'] for s in tests),'unresolved exact cofactor window')
    print('COMPLETE',len(wins),perf_counter()-t)


if __name__=='__main__':main()
