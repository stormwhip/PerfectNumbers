"""Exact direct/reciprocal CRT reduction on the h78 owner-height two prefix."""
from fractions import Fraction
from functools import cache
from itertools import product
from math import gcd,prod
from pathlib import Path
import json
import sys

H=Path(__file__).resolve().parent
sys.path.insert(0,str(H/'B'))
from Emitter78 import T,S,E,O,R,HINTS,divisors,part,parity_floor,profile,registry,seed,losses,crt
from PairedPrice import root
from LargeOrder import lift


@cache
def residues(p,i,n):
    if not i:return (0,)
    assert p>n
    return tuple(z for d in divisors(n)[1:] if (p-1)%d==0 for z in lift(p,d,i))


def compute():
    assert __debug__
    rg=registry();O.owner_registry=lambda:rg
    rows={**seed(78),854308671269:2}
    z=profile(rows,'exterior')
    assert z['unnamed_nonlinear_closed'] and z['named_euler_survivors']==0 and not z['interior_coordinates']
    assert not(z['named_coordinates'] or z['free_pairs']) and z['coprime'] and not z['fixed_euler']
    X,out,D=E.state(rows);B=R.B;cap=B//X;g,k=z['gaps']
    owners={p:R.C.valuation(D,p) for p in sorted(set(O.primes(3000))|set(HINTS)) if D%p==0}
    unknown=D//prod(p**c for p,c in owners.items()); Z=[]
    for p,e in rows.items():
        for d in divisors(e+1)[1:]:
            w=gcd(part(p,d),unknown)
            if w>1:Z.append((p,d,w))
    assert [s for s in [(p,d,len(str(w))-1) for p,d,w in Z]]==z['blocks']
    assert [(p,d) for p,d,_ in Z]==[(T,13),(S,79)]
    assert all(w%d and gcd(w,2*T*S)==1 for _,d,w in Z)
    J=[parity_floor(w) for _,_,w in Z]
    costs={};topup={}
    for p,c in owners.items():
        opts=[]
        for e in range(c+c%2,cap.bit_length()+1,2):
            more=p**(e-c)
            if more>cap//D:break
            s=R.C.sigma(p,e)
            if any(R.C.valuation(s,r)+R.C.valuation(out,r)>a for r,a in rows.items()):continue
            opts.append((more,Fraction(p**e,(T**R.C.valuation(s,T)*S**R.C.valuation(s,S))**2)))
        assert opts
        topup[p]=min(a for a,b in opts);costs[p]=min(b for a,b in opts)
    E0=prod(topup.values());kept=X*(D//unknown)*E0
    budgets=[B//(kept*(unknown//w)*(prod(J)//f)) for (_,_,w),f in zip(Z,J)]
    qcap=B//(kept*unknown*prod(J))
    bank=losses(T,S,g,k,cap,tuple(set(rows)|owners.keys()),False)[0]
    raw=Fraction(X*T**(2*g)*S**(2*k)*prod(costs.values()),bank)
    ts=[T**i for i in range(g+1)];ss=[S**u for u in range(k+1)]
    all_h=[{} for _ in Z]; counts=[0]*len(Z)
    for j,v in product(range(g+1),range(k+1)):
        M=ts[j]*ss[v];q0=max(5,2*M-1)
        if q0>qcap or q0*raw>B*M*M:continue
        low=Fraction(2*q0*q0)*raw/(3*B*M*M)
        for i,u in product(range(g-j+1),range(k-v+1)):
            h=ts[i]*ss[u]
            if h<low:continue
            for a,b in enumerate(budgets):
                if 2*q0*q0*h>=3*b:continue
                counts[a]+=1;all_h[a][i,u]=min(q0,all_h[a].get((i,u),q0))
    assert counts==list(z['block_pairs'].values())
    report=[]
    for (_,d,W),b,hh in zip(Z,budgets,all_h):
        out=dict(index=d,return_shapes=len(hh),lifted_classes=0,divisions=0,unresolved=[],open=[])
        rough=next((p for p in range(2*d+1,1_000_001,2*d) if W%p==0),1_000_001)
        for (i,u),q0 in sorted(hh.items()):
            target=ts[i]*ss[u]; bound=b//q0
            for e in range(2,bound.bit_length()+1,2):
                if rough**e>bound:break
                lo=max(rough,root(2*q0*target//3,e)+1);hi=root(bound,e)
                cmax=0;power=lo
                while cmax<e and power<=W:cmax+=1;power*=lo
                if cmax<e:hi=min(hi,root(bound//W,e-cmax))
                if lo>hi:continue
                xs=residues(T,i,e+1); ys=residues(S,u,e+1); m=2*d*target
                assert gcd(target,2*d)==1
                a=(W+hi-1)//hi; zhi=W//lo
                for x,y in product(xs,ys):
                    r=crt(crt(x,ts[i],y,ss[u]),target,1,2*d)
                    z=W*pow(r,-1,m)%m
                    r0=lo+(r-lo)%m; z0=a+(z-a)%m
                    n0=max(0,(hi-r0)//m+1); n1=max(0,(zhi-z0)//m+1)
                    out['lifted_classes']+=1
                    n=min(n0,n1)
                    if n>256:
                        out['unresolved'].append([i,u,e,str(r),str(n)])
                        continue
                    direct=n0<=n1
                    for w in range(r0 if direct else z0,(r0 if direct else z0)+n*m,m):
                        out['divisions']+=1
                        if W%w==0:out['open'].append([i,u,e,str(w if direct else W//w)])
        report.append(out)
    return {'scope':[12,78,854308671269,2],'closed':all(not (r['unresolved'] or r['open']) for r in report),'roles':report}

if __name__=='__main__':
    print(json.dumps(compute()))
