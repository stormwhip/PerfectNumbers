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
from Emitter78 import T,S,E,O,R,HINTS,divisors,part,parity_floor,profile,registry,seed,losses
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
    assert [(p,d,len(str(w))-1) for p,d,w in Z]==z['blocks']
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
        print(f'block {d}: {len(hh)} merged return envelopes',file=sys.stderr,flush=True)
        out=dict(index=d,return_shapes=len(hh),lifted_classes=0,divisions=0,unresolved=[],open=[])
        rough=next((p for p in range(2*d+1,1_000_001,2*d) if W%p==0),1_000_001)
        for (i,u),q0 in sorted(hh.items()):
            A,B0=ts[i],ss[u];target=A*B0; bound=b//q0
            m=2*d*target
            assert gcd(target,2*d)==1
            inv=pow(A,-1,B0) if B0>1 else 0
            iv=pow(target,-1,2*d)
            for e in range(2,bound.bit_length()+1,2):
                if rough**e>bound:break
                # Skip an exponent before root work when an active target
                # has no possible nontrivial order for length e+1.
                ds=divisors(e+1)[1:]
                if (i and not any((T-1)%d==0 for d in ds)) or (u and not any((S-1)%d==0 for d in ds)):
                    continue
                lo=max(rough,root(2*q0*target//3,e)+1);hi=root(bound,e)
                cmax=0;power=lo
                while cmax<e and power<=W:cmax+=1;power*=lo
                if cmax<e:hi=min(hi,root(bound//W,e-cmax))
                if lo>hi:continue
                xs=residues(T,i,e+1); ys=residues(S,u,e+1)
                a=(W+hi-1)//hi; zhi=W//lo
                for x,y in product(xs,ys):
                    r=x+A*((y-x)*inv%B0) if B0>1 else x
                    r+=target*((1-r)*iv%(2*d))
                    r0=lo+(r-lo)%m
                    n0=max(0,(hi-r0)//m+1)
                    out['lifted_classes']+=1
                    if n0<=1:
                        # Zero or one direct representative needs no inverse.
                        n=n0; first=r0; direct=True
                    else:
                        z=W*pow(r,-1,m)%m
                        z0=a+(z-a)%m
                        n1=max(0,(zhi-z0)//m+1)
                        direct=n0<=n1
                        n=min(n0,n1); first=r0 if direct else z0
                    if n>256:
                        out['unresolved'].append([i,u,e,str(r),str(n)])
                        continue
                    for w in range(first,first+n*m,m):
                        out['divisions']+=1
                        if W%w==0:out['open'].append([i,u,e,str(w if direct else W//w)])
        print(f'block {d}: classes={out["lifted_classes"]} unresolved={len(out["unresolved"])} open={len(out["open"])}',file=sys.stderr,flush=True)
        report.append(out)
    return {'scope':[12,78,854308671269,2],'closed':all(not (r['unresolved'] or r['open']) for r in report),'roles':report}

if __name__=='__main__':
    result=compute()
    if '--check' in sys.argv:
        assert result==json.loads((H/'H78V2Receipt.json').read_bytes()) and result['closed']
    print(json.dumps(result))
