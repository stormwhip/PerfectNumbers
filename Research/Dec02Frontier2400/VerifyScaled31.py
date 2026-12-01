"""Bounded exact exploration of a stricter rational threshold for the Euler prime."""
import argparse,json,sys,subprocess,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from VerifyThirtyOne import v
from ReverseJoin31 import join
from Analytic31 import ceil_div
from FastJoin31 import fast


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


from functools import cache


@cache
def hensel_base(p,d):
    roots={};inverses=[]
    for r in range(p):
        w=1;s=0
        for _ in range(d-1):
            s=(s*r+w)%p;w=(w*r+1)%p
        roots.setdefault(-w%p,[]).append(r)
        inverses.append(pow(s,-1,p) if s else 0)
    return roots,inverses


def lift_general(p,count,d,k):
    def eval_mod(r,mod):
        w=1
        for _ in range(d-1):w=(w*r+1)%mod
        return (w+k)%mod
    roots,inverses=hensel_base(p,d);m=p
    rs=roots.get(k%p,[])
    if not rs:return p**count,[]
    for _ in range(1,count):
        dest=[];n=m*p
        for r in rs:
            inv=inverses[r%p];y=eval_mod(r,n)
            assert y%m==0
            b=y//m
            if inv:dest.append(r+m*(-b*inv%p))
            elif b==0:dest.extend(r+m*t for t in range(p))
        if len(dest)>10000:raise ValueError('singular Hensel branch overflow')
        m=n;rs=dest
        if not rs:return p**count,[]
    assert all(eval_mod(r,m)==0 for r in rs)
    return m,rs


def allowed_multipliers(cap,d,exception):
    # Every eligible prime is 1 mod 2d. Its complete product is in that
    # residue, or in d times that residue with the single exceptional d.
    # Exact least-prime sieve avoids repeated trial factoring of each k.
    # Sieve only integers k=1 (mod 2d). For each prime not dividing
    # the step there is exactly one index residue to mark.
    step=2*d;n=(cap-1)//step+1
    small=bytearray(b'\1')*(v.isqrt(cap)+1)
    for p in range(2,v.isqrt(len(small)-1)+1):
        if small[p]:small[p*p::p]=b'\0'*((len(small)-1-p*p)//p+1)
    pool=bytearray(b'\1')*n;pool[0]=0
    from math import gcd
    for p in range(2,len(small)):
        if not small[p] or gcd(p,step)!=1:continue
        j=(-pow(step,-1,p))%p;L=ceil_div(p*p-1,step)
        j+=p*max(0,ceil_div(L-j,p))
        if j<n:pool[j::p]=b'\0'*((n-1-j)//p+1)
    ps=[1+step*j for j in range(1,n) if pool[j]]
    def composites(k,start):
        for i in range(start,len(ps)):
            p=ps[i]
            if k*p>cap:break
            yield k*p
            if k*p*p<=cap:yield from composites(k*p,i)
    allowed={1,*ps}
    for i,p in enumerate(ps):
        if p*p>cap:break
        allowed.update(composites(p,i))
    if exception:allowed|={k*d for k in allowed if k*d<=cap}
    return sorted(allowed)


def analytic(q):
    cases,_=cutoff_cases(q)
    if len(cases)!=1 or cases[0][:2]!=(18,19):return dict(excluded=False,cases=cases,reason='analytic scope')
    h,d,lo,hi=cases[0]
    from PowerCofactor import X,R
    multiplier_cap=((hi+1)**(d-1)-1)//q
    if not (lo<=hi and multiplier_cap<400000000 and (R+1)**18<2*R**18 and q**5>v.B):
        return dict(excluded=False,cases=cases,reason='analytic bounds')
    # q=Phi_d(r)/k. All prime divisors of k are 1 mod 2d (d
    # itself is forbidden); particular k may impose additional r residues.
    multipliers=[1]
    multipliers=list(allowed_multipliers(multiplier_cap,d,False))
    payload=[]
    for k in multipliers:
        caps=[]
        sublo=max(lo,v.iroot(k*q-1,d-1)); subhi=hi
        if sublo>subhi:continue
        for p,count in [(31,30),(3229,14)]:
            while count<=120:
                m,res=lift_general(p,count,d,k)
                if all(r+m*ceil_div(sublo-r,m)>subhi for r in res):break
                count+=1
            else:return dict(excluded=False,cases=cases,reason='Hensel')
            caps.append(count-1)
        exact=X*q**3*k//(4*31**caps[0]*3229**caps[1]); payload.append(dict(k=k,caps=caps,floor=len(str(exact))-1,excluded=exact>v.B))
    return dict(excluded=all(r['excluded'] for r in payload),cases=cases,multiplier_cap=multiplier_cap,payload=payload)


def analytic_c13(q):
    v.census_squarefree_upgraded(q)
    from PowerCofactor import A,L,R,K,X,phi
    cases=[]; c=13
    for h in range(2,6000,2):
        if R**h*q*X>v.B:break
        if h<c:continue
        for d in range(3,h+2,2):
            if (h+1)%d:continue
            lo=max(R,v.iroot(q-1,phi(d)))
            if lo**c*R**2>A or L*q*K*R*lo**(h-c)>v.B:continue
            hi=min(v.iroot(v.B//(L*q*K*R),h-c),v.iroot(A//R**2,c))
            cases.append((h,d,lo,hi))
    if len(cases)!=1 or cases[0][:2]!=(22,23):return dict(excluded=False,cases=cases,reason='c13 scope')
    _,d,lo,hi=cases[0]
    max_k=((hi+1)**22-1)//q
    if not (lo<=hi and max_k<1000000 and q**5>v.B and (R+1)**22<2*R**22):
        return dict(excluded=False,cases=cases,reason='c13 multiplier')
    allowed=allowed_multipliers(max_k,d,True)
    payload=[]
    for k in allowed:
        sublo=max(lo,v.iroot(k*q-1,22))
        if sublo>hi:continue
        caps=[]
        for p,count in [(31,30),(3229,14)]:
            if not lift_general(p,1,d,k)[1]:caps.append(0);continue
            while count<=120:
                m,roots=lift_general(p,count,d,k)
                if all(r+m*ceil_div(sublo-r,m)>hi for r in roots):break
                count+=1
            else:return dict(excluded=False,cases=cases,reason='c13 Hensel')
            caps.append(count-1)
        n=X*q**3*k//(4*31**caps[0]*3229**caps[1])
        payload.append(dict(k=k,caps=caps,floor=len(str(n))-1,excluded=n>v.B))
    return dict(excluded=all(x['excluded'] for x in payload),cases=cases,multiplier_cap=max_k,payload=payload)


def analytic_c17(q):
    v.census_squarefree_upgraded(q)
    from PowerCofactor import A,L,R,K,X,phi
    cases=[];c=17
    for h in range(2,6000,2):
        if R**h*q*X>v.B:break
        if h<c:continue
        for d in range(3,h+2,2):
            if (h+1)%d:continue
            lo=max(R,v.iroot(q-1,phi(d)))
            if lo**c*R>A or L*q*K*R**2*lo**(h-c)>v.B:continue
            hi=min(v.iroot(v.B//(L*q*K*R**2),h-c),v.iroot(A//R,c))
            cases.append((h,d,lo,hi))
    assert len(cases)==1 and cases[0][:2]==(28,29)
    _,d,lo,hi=cases[0]
    cap=((hi+1)**28-1)//q
    assert lo<=hi and 1<=cap<1000 and q**5>v.B and (R+1)**28<2*R**28
    payload=[]
    for k in allowed_multipliers(cap,d,True):
        sublo=max(lo,v.iroot(k*q-1,28));caps=[]
        if sublo>hi:continue
        for p,n in [(31,27),(3229,12)]:
            while n<=120:
                m,roots=lift_general(p,n+1,d,k)
                if all(r+m*ceil_div(sublo-r,m)>hi for r in roots):break
                n+=1
            else:raise ValueError('incomplete Hensel c17')
            caps.append(n)
        bill=X*q**3*k//(4*31**caps[0]*3229**caps[1])
        payload.append(dict(k=k,caps=caps,excluded=bill>v.B,floor=len(str(bill))-1))
    return dict(excluded=all(r['excluded'] for r in payload),cases=cases,multiplier_cap=cap,payload=payload)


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


def task(key,U,q,scanner,fast_scanner):
    a=time.perf_counter()
    v.census_squarefree_upgraded(q)
    from PowerCofactor import A,C,P,R,root
    ell,c,power=key
    Z=A if ell==269 else C
    if key==(269,11,1):result=analytic(q)
    elif key==(269,13,2):result=analytic_c13(q)
    elif key==(269,17,1):result=analytic_c17(q)
    elif key==(269,19,1) and fast_scanner is not None:
        groups=[[538,191,419,571,761],[229,457,647,1103]]
        extra=[1217,1483,1559,1597,1787,1901,2053,2129,2243,2281]
        if U>=1397275056866257127397326:
            groups[1][-1]=1483;extra=[1217,1103,*[p for p in extra if p not in (1217,1483)]]
        if U>=1878657216076753689873286:
            groups=[[538,191,457,571,1217],[229,647,761,1559]]
            extra=[419,1103,1483,1597,1787,1901,2053,2129,2243,2281]
        if U>=5736263125339484734802954:
            groups=[[538,229,419,647,1559],[191,571,1483,1787]]
            extra=[457,761,1103,1217,1597,1901,2053,2129,2243,2281]
        if U>=15049336597751888818092494:
            groups=[[538,191,571,647,2243],[229,1103,1217,1597]]
            extra=[419,457,761,1483,1559,1787,1901,2053,2129,2281]
        result=fast(Z,ell,power,c,R,U,P,fast_scanner,groups,extra,timeout=(3000 if q<=2*10**581 else 900))
    elif key==(269,2,1):result=synthetic(q,scanner)
    elif key==(269,31,2):result=join(Z,ell,c,power,v.ceil_iroot((Z+U**power-1)//U**power,c),root(Z//R**power,c),P)
    else:
        result=join(Z,ell,power,c,R,U,P,list_cap=16_000_000,cost_cap=(800_000_000 if q<=2*10**581 else 300_000_000))
    return dict(key=key,U=str(U),result=result,seconds=round(time.perf_counter()-a,2))


def summarize(d):
    import hashlib
    rows=[]
    for r in d['bins']:
        x=dict(r['result'])
        if 'payload' in x and x['payload'] and all(isinstance(y,dict) and 'floor' in y for y in x['payload']):
            raw=x.pop('payload')
            x['multiplier_proof']=dict(count=len(raw),min_floor=min(y['floor'] for y in raw),sha256=hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode('ascii')).hexdigest())
        rows.append(dict(key=r['key'],U=r['U'],result=x))
    return dict(d,bins=rows,format='analytic-payload-digest-v1')


def main():
    if not __debug__:raise SystemExit('do not use -O')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('threshold',type=int);p.add_argument('scanner',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--workers',type=int,default=3);p.add_argument('--special-only',action='store_true')
    p.add_argument('--fast-join',type=Path);p.add_argument('--exponent',type=int,choices=(580,581,582),default=582);p.add_argument('--summarize',action='store_true');a=p.parse_args()
    if a.threshold not in ((13,) if a.exponent==580 else (2,3,5,8) if a.exponent==581 else (1,2,3,4,5,8)) or a.special_only: raise SystemExit('Use a supported complete cutoff')
    if (a.threshold<8 or a.exponent<=581) and not a.fast_join: p.error('--fast-join is required below 8*10^582')
    q=a.threshold*10**a.exponent
    bins=v.census_squarefree_upgraded(q)
    assert len(bins)==(27 if a.exponent==580 else {2:27,3:27,5:27,8:26}[a.threshold] if a.exponent==581 else {1:26,2:25,3:24,4:24,5:24,8:23}[a.threshold]) and {(269,11,1),(269,2,1)}<=bins.keys()
    rows=[]
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futures=[ex.submit(task,k,U,q,str(a.scanner.resolve(strict=True)),str(a.fast_join.resolve(strict=True)) if a.fast_join else None) for k,U in sorted(bins.items())]
        for fu in as_completed(futures):
            row=fu.result(); print(row['key'],row['result']['excluded'],row['result'].get('reason',''),row.pop('seconds'),flush=True)
            if not row['result']['excluded']: raise ValueError('unresolved scaled cutoff window',row)
            rows.append(row)
    rows.sort(key=lambda r:r['key'])
    with a.out.open('x',encoding='utf-8') as f:
        result=dict(factor=a.threshold,exponent=a.exponent,bins=rows);json.dump(summarize(result) if a.summarize else result,f,indent=2,sort_keys=True); f.write('\n')
    print('PASS all',len(rows),f'exact windows for q < {a.threshold}*10^{a.exponent}',flush=True)


if __name__=='__main__':main()
