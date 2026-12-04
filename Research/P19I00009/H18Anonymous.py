"""Exact residual windows for the two anonymous linear Euler positions at f18.h18."""
from fractions import Fraction
from math import gcd,isqrt,prod
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H14F18 import O,R,S,T,PrimeRegistry,run as authenticate
from Linear import ratio_data,strip,losses


def spans(lo,hi,value,mod):
    start=lo+(value-lo)%mod
    return start,max(0,(hi-start)//mod+1)


def run(limit=10000):
    assert __debug__ and 0<=limit<=10000
    fixed={19:30,T:18,S:18}; f=authenticate(True,18)
    assert f['scope']==[18,18]
    hints=tuple(p for p in f['secondary_factors'] if p not in fixed)
    orig=O.owner_registry; old=orig()
    new=PrimeRegistry(json.loads((HERE/'H18F18Registry.json').read_bytes()))
    try:
        O.owner_registry=lambda:lambda p:old(p) or new(p)
        X,D,ext,g,k,owners,special,opts=ratio_data(fixed,hints)
    finally: O.owner_registry=orig
    Z=strip(D,owners)
    assert Z>1 and Z%19 and Z==strip(R.C.sigma(T,18),fixed.keys()|owners.keys())
    assert strip(R.C.sigma(S,18),fixed.keys()|owners.keys())==1
    bank,nl,_,_=losses(T,S,g,k,R.B//X,tuple(sorted(fixed.keys()|owners.keys())),False)
    raw=Fraction(X*T**(2*g)*S**(2*k)*prod(owners.values()),bank)
    high=raw/max(1,nl,*(owners[p]/u for p,u in special.items()))
    assert high>R.B
    E=prod(min(c[1] for c in table) for table in opts.values())
    base=R.B//(X*(D//Z)*E)
    debt=1 if isqrt(Z)**2==Z else next((p for p in range(3,10001,2) if R.C.valuation(Z,p)%2),10001)
    caps={19:base,0:base//(Z*debt)}
    tp,sp=[T**i for i in range(g+1)],[S**i for i in range(k+1)]
    inner=[]; outer=[]; hits=[]; checks=[0,0]; cuts=[[],[]]; cheap=[0,0]
    for j in range(g+1):
        for v in range(k+1):
            M=tp[j]*sp[v]; lo=max(5,2*M-1); num=R.B*M*M*raw.denominator; den=raw.numerator
            hi=min(Z,num//den)
            if lo<=hi:
                assert gcd(M,76)==1
                q=(-1)%M; q+=M*((1-q)*pow(M,-1,76)%76)
                c=(-Z)%M; c+=M*((1-c)*pow(M,-1,38)%38)
                a,n=spans(lo,hi,q,76*M); b,m=spans((Z+hi-1)//hi,Z//lo,c,38*M)
                if 0<min(n,m)<=limit:
                    checks[0]+=min(n,m); cheap[0]+=1
                    if n<=m: vals=(d for d in range(a,a+n*76*M,76*M) if Z%d==0)
                    else: vals=(Z//d for d in range(b,b+m*38*M,38*M) if Z%d==0)
                    keep=[str(q) for q in vals if lo<=q<=hi and q%76==1 and (q+1)%(2*M)==0 and pow(2,q-1,q)==1]
                    if keep: inner.append([j,v,str(min(n,m))]); hits.append([0,j,v,keep])
                    else: cuts[0].append([j,v])
                elif n and m: inner.append([j,v,str(min(n,m))])
            start=(lo+2*M)//(2*M); start+=start%2==0
            while gcd(start,T*S)>1:start+=2
            lo=2*M*start-1; top=min(ext//E,num//den)
            if lo>top:continue
            loH=(2*lo*lo*den+3*num-1)//(3*num)
            topH=(3*base-1)//(2*lo*lo); bounds={d:0 for d in caps}
            for i in range(g-j+1):
                if tp[i]>topH:break
                for u in range(k-v+1):
                    h=tp[i]*sp[u]
                    if h>topH:break
                    if h<loH:continue
                    price=isqrt(3*num*h//(2*den))
                    for d,cap in caps.items():
                        if 2*lo*lo*h>=3*cap:continue
                        bounds[d]=max(bounds[d],min(price,top,isqrt((3*cap-1)//(2*h))))
            out={d:(a+1)//(2*M) for d,a in bounds.items()}
            for d,b in out.items():
                b-=b%2==0
                while b>=start and gcd(b,T*S)>1:b-=2
                out[d]=b
            peak=max(out.values())
            if peak<start:continue
            count=(peak-start)//2+1
            if count<=limit:
                cheap[1]+=1
                cand=[]
                for m in range(start,peak+1,2):
                    if gcd(m,T*S)>1:continue
                    q=2*M*m-1
                    if gcd(q,D)>1:continue
                    checks[1]+=1
                    if all(pow(a,q-1,q)==1 for a in (2,3,5,7,11,13,17,19,23)):cand.append(str(m))
                if not cand:cuts[1].append([j,v]); continue
                hits.append([1,j,v,cand])
            outer.append([j,v,str(start),{str(d):str(b) for d,b in out.items() if b>=start}])
    return dict(scope=[18,18],named_nonlinear_floor=len(str(int(high)))-1,free_parity=debt,
                finite_coordinates=cheap,exact_trials=checks,excluded_finite=cuts,finite_survivors=hits,
                anonymous_interior=inner,anonymous_exterior=outer)


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv: assert json.loads((HERE/'H18AnonymousReceipt.json').read_bytes())==z
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
