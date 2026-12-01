"""Bounded exact exploration of a stricter rational threshold for the Euler prime."""
import argparse,json,sys,subprocess,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from VerifyThirtyOne import v
from ReverseJoin31 import join
from Analytic31 import lift_roots,ceil_div


def cutoff_cases(q):
    v.census_squarefree_upgraded(q)
    from PowerCofactor import A,C,L,R,K,X,phi
    analytic=[]; synthetic=[]
    for h in range(2,6000,2):
        if R**h*q*X>v.B: break
        for d in range(3,h+2,2):
            if (h+1)%d: continue
            rlo=max(R,v.iroot(q-1,phi(d)))
            if h>=11 and rlo**11*R<=A and L*q*K*R**2*rlo**(h-11)<=v.B:
                hi=min(v.iroot(v.B//(L*q*K*R**2),h-11),v.iroot(A//R,11))
                analytic.append((h,d,rlo,hi))
            for c in range(2,h+1,2):
                if rlo**c*R>A: break
                if L*q*K*R**2*rlo**(h-c)>v.B: continue
                raw=A//rlo**c
                if not R**3<=raw<R**4:continue
                hi=v.iroot(A//R,c)
                if h>c:hi=min(hi,v.iroot(v.B//(L*q*K*R**2),h-c))
                u=min(raw//R**2,v.B//(L*q*K*R*rlo**(h-c)))
                if u>=R:synthetic.append((h,d,c,rlo,hi,u))
    return analytic,synthetic


def analytic(q):
    cases,_=cutoff_cases(q)
    if len(cases)!=1 or cases[0][:2]!=(18,19):return dict(excluded=False,cases=cases,reason='analytic scope')
    h,d,lo,hi=cases[0]
    from PowerCofactor import X,R
    if not (lo<=hi and (hi+1)**18<191*q and all(any(n%d==0 for d in range(2,v.isqrt(n)+1)) for n in range(39,191,38)) and (R+1)**18<2*R**18 and q**5>v.B):
        return dict(excluded=False,cases=cases,reason='analytic bounds')
    caps=[]
    for p,count in [(31,30),(3229,14)]:
        while count<=120:
            m,res=lift_roots(p,count,d)
            if all(r+m*ceil_div(lo-r,m)>hi for r in res):break
            count+=1
        else:return dict(excluded=False,cases=cases,reason='Hensel')
        caps.append(count-1)
    exact=X*q**3//(4*31**caps[0]*3229**caps[1]); return dict(excluded=exact>v.B, cases=cases, caps=caps, floor=len(str(exact))-1)


def synthetic(q,scanner):
    _,cases=cutoff_cases(q)
    from PowerCofactor import A,R,P,L,K,X,phi
    # The synthetic branch alone is sufficient only after checking that no
    # genuine c=2 nonsquare window contributes to the shared census key.
    for h in range(2,6000,2):
        if R**h*q*X>v.B: break
        for d in range(3,h+2,2):
            if (h+1)%d: continue
            lo=max(R,v.iroot(q-1,phi(d)))
            raw=A//lo**2
            if raw<R or L*q*K*R**2*lo**(h-2)>v.B: continue
            assert raw<R**4, ('raw c=2 branch',h,d)
            if h>=4:
                assert L*q*K*R*A*lo**(h-4)>v.B, ('squarefree c=2 branch',h,d)
            else:
                lo=max(lo,v.ceil_iroot((L*q*K*R*A+v.B-1)//v.B,4-h))
                assert A//lo**2<R, ('squarefree c=2 branch',h,d)
    rough_max=max((min(hi,u) for h,d,c,lo,hi,u in cases),default=R-1)
    # Reuse the same independent rough progression. If a candidate survives
    # both bounds, the analytic square-power cofactor method handles it below.
    threshold=min(rough_max,500_000_000_000)
    if threshold>=R:
        output=subprocess.run([scanner,'269',str(R),str(threshold),'240'],input=str(A)+'\n',text=True,capture_output=True,timeout=245,check=True).stdout.strip()
        if not output.startswith(f'PASS 269 {R} {threshold} '):raise ValueError(output)
    todo=[rec for rec in cases if min(rec[-2:])>threshold]
    payload=[]
    for h,d,c,lo,hi,u in todo:
        checked=join(A,269,1,2,R,u,P,list_cap=16_000_000,cost_cap=200_000_000)
        payload.append((h,d,c,checked))
    return dict(excluded=all(p[-1]['excluded'] for p in payload),cases=cases,rough=threshold,payload=payload)


def task(key,U,q,scanner):
    a=time.perf_counter()
    v.census_squarefree_upgraded(q)
    from PowerCofactor import A,C,P,R,root
    ell,c,power=key
    Z=A if ell==269 else C
    if key==(269,11,1):result=analytic(q)
    elif key==(269,2,1):result=synthetic(q,scanner)
    elif key==(269,31,2):result=join(Z,ell,c,power,v.ceil_iroot((Z+U**power-1)//U**power,c),root(Z//R**power,c),P)
    else:
        result=join(Z,ell,power,c,R,U,P,list_cap=16_000_000,cost_cap=300_000_000)
    return dict(key=key,U=str(U),result=result,seconds=round(time.perf_counter()-a,2))


def main():
    if not __debug__:raise SystemExit('do not use -O')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('threshold',type=int);p.add_argument('scanner',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--workers',type=int,default=3);p.add_argument('--special-only',action='store_true');a=p.parse_args()
    if a.threshold!=8 or a.special_only: raise SystemExit('This verifier is scoped to the complete 8*10^582 bound')
    q=8*10**582
    bins=v.census_squarefree_upgraded(q)
    assert len(bins)==23 and {(269,11,1),(269,2,1)}<=bins.keys()
    rows=[]
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futures=[ex.submit(task,k,U,q,str(a.scanner.resolve(strict=True))) for k,U in sorted(bins.items())]
        for fu in as_completed(futures):
            row=fu.result(); print(row['key'],row['result']['excluded'],row['result'].get('reason',''),row.pop('seconds'),flush=True)
            if not row['result']['excluded']: raise ValueError('unresolved scaled cutoff window',row)
            rows.append(row)
    rows.sort(key=lambda r:r['key'])
    with a.out.open('x',encoding='utf-8') as f:
        json.dump(dict(factor=8,exponent=582,bins=rows),f,indent=2,sort_keys=True); f.write('\n')
    print('PASS all',len(rows),'exact windows for q < 8*10^582',flush=True)


if __name__=='__main__':main()
