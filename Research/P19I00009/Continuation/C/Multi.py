"""Exact multi-receiver role pricing on named compulsory height refinements."""
from fractions import Fraction as F
from itertools import product
from math import gcd,isqrt,prod
from pathlib import Path
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Axis import B,T,S,SIG,VP,scope,factors,init,prime,strip,state,floor,parts,parity,axis
from Scope import O, prime64
from ManyTargets import cost

P28=42526362956769321296169587048864899850955315395041848262425539134773976844166497603758733
HINTS28={1:(4157,39667139),2:(1049839291,),4:()}


def spans(lo,hi,a,m):
    start=lo+(a-lo)%m
    return start,max(0,1+(hi-start)//m)


def crt(a,x,b,y):
    assert gcd(x,y)==1
    return a+x*((b-a)*pow(x,-1,y)%y)


def mixed(h,rows,hints=(),*,lim=20000,windows=False,receivers=None,banned=(),lower=()):
    assert __debug__ and rows.items()>=scope(h).items() and all(prime(p) for p in rows)
    X,out,D=state(rows); cap=B//X
    eligible=tuple(p for p,e in rows.items() if p>cap.bit_length()+1 and VP(out,p)<e)
    targets=eligible if receivers is None else tuple(p for p in receivers if p in eligible)
    assert {T,S}<=set(targets) and len(targets)==len(set(targets))<=3
    own={p:VP(D,p) for p in set(factors(h))|set(hints)|set(O.primes(3000)) if D%p==0}
    assert all(prime(p) for p in own)
    lower=dict(lower)
    assert not set(banned)&(rows.keys()|own.keys()) and all(prime(p) for p in banned)
    assert set(lower)<=set(own) and gcd(out,prod(banned))==1
    ban=prod(banned)
    raw,nl,oc,bank,g=cost(rows,targets,own,details=True)
    assert set(oc)==set(own)
    G=tuple(tuple(p**j for j in range(a+1)) for p,a in zip(targets,g))
    pg=[(js,prod(zs)) for js,zs in ((js,tuple(C[j] for C,j in zip(G,js))) for js in product(*(range(a+1) for a in g)))]
    pg.sort(key=lambda a:a[1])
    assert len(pg)==prod(a+1 for a in g)
    E={}; named={}
    growth={}
    ext=B//(X*D)
    for p,c in own.items():
        tab=[]
        for e in range(c+c%2,c+ext.bit_length()+1,2):
            a=p**e; w=a//p**c
            if w>ext:break
            sig=SIG(p,e)
            if e<lower.get(p,0) or gcd(sig,ban)>1:continue
            if any(VP(sig,r)+VP(out,r)>v for r,v in rows.items()):continue
            ex=tuple(VP(sig,r) for r in targets)
            H=prod(C[j] for C,j in zip(G,ex))
            z=strip(sig,rows.keys()|own.keys());z//=gcd(z,D)
            tab.append((w,ex,F(a,H*H),z))
        assert tab  # unsupported if any ordinary comparator has empty domain
        minimum=min(z[2] for z in tab)
        assert minimum>=oc[p] and (banned or lower or minimum==oc[p])
        growth[p]=minimum/oc[p]
        oc[p]=minimum
        E[p]=min(z[0] for z in tab)
        named[p]=tab
    # Keep the anonymous rebate overestimate. If named Euler is chosen,
    # it can undo at most its own increase in the ordinary comparator.
    raw*=prod(growth.values())
    nl*=max([1,*growth.values()])
    J=prod(E.values()); carrier=parts(rows,own,D)
    # Most peeled blocks are recognized nonramified prime-index cyclotomics.
    # An unrecognized block uses modulus one, losing no feasible divisor.
    P=[]
    for z in carrier:
        index=next((e+1 for p,e in rows.items() if e%2==0 and prime64(e+1) and z%(e+1) and SIG(p,e)%z==0),1)
        P.append((z,index,parity(z)))
    D0=prod(carrier); base=B//(X*(D//D0)*J)
    Q=prod(debt for _,_,debt in P)
    budgets={d:base//z for d,z in [(0,D0*Q),*((i+1,(D0//z)*(Q//p)) for i,(z,_,p) in enumerate(P))]}
    roles={'other':raw/nl}
    inside=[]; exterior=[]; npath=[]; counts=[0,0]
    if not any(e%2 for e in rows.values()):
        for js,M in pg:
            q0=max(5,2*M-1); qcap=int(B*M*M/raw)
            if q0>qcap:continue
            for z,d,pr in P:
                if X*D*J*(Q//pr)>B:continue
                qhi=min(qcap,z)
                if qhi<q0:continue
                # Every divisor of a nonramified odd prime-index block is 1 mod 2d.
                qm=(4*d if gcd(M,d)==1 else 4);cm=(2*d if gcd(M,d)==1 else 2)
                qa=crt((-1)%M,M,1,qm)
                ca=crt((-z)%M,M,1,cm)
                qfirst,nq=spans(q0,qhi,qa,M*qm)
                cfirst,nc=spans((z+qhi-1)//qhi,z//q0,ca,M*cm)
                n=min(nc,nq)
                if not n:continue
                if n<=lim:
                    counts[0]+=n
                    q1=range(qfirst,qfirst+nq*M*qm,M*qm)
                    q2=(z//c for c in range(cfirst,cfirst+nc*M*cm,M*cm) if z%c==0)
                    vals=[q for q in (q1 if nq<=nc else q2) if q0<=q<=qhi and q%(M*qm)==qa and z%q==0 and tuple(VP((q+1)//2,p) for p in targets)==js and pow(2,q-1,q)==1]
                    counts[1]+=len(vals)
                    if not vals:continue
                inside.append([list(js),d,n])
            qcap=min(qcap,ext//J)
            if q0>qcap:continue
            for p,tab in named.items():
                for w,is_,z,C in tab:
                    if any(i+j>a for i,j,a in zip(is_,js,g)):continue
                    hq=min(int(B*M*M*oc[p]/(raw*z)),ext//((J//E[p])*w*Q),C//((-C)%M or M))
                    if hq>=q0:npath.append([list(js),p,hq])
            Hlo=F(2*q0*q0)*raw/(3*B*M*M)
            Hhi=(3*max(budgets.values())-1)//(2*q0*q0)
            if Hlo>Hhi:continue
            shapes={}
            for is_,H in pg:
                if H<Hlo:continue
                if H>Hhi:break
                if any(i+j>a for i,j,a in zip(is_,js,g)):continue
                u=isqrt(int(3*B*M*M*H/(2*raw)))
                for src,cb in budgets.items():
                    v=isqrt((3*cb-1)//(2*H)) if cb else 0
                    z=min(qcap,u,v)
                    a=(q0+2*M)//(2*M);a+=a%2==0
                    while gcd(a,prod(targets))>1:a+=2
                    b=(z+1)//(2*M);b-=b%2==0
                    while b>=a and gcd(b,prod(targets))>1:b-=2
                    if a<=b:
                        prev=shapes.setdefault(src, [a,b,[]]);prev[1]=max(prev[1],b)
                        if windows:prev[2].append([list(is_),a,b])
            if shapes:exterior.append([list(js),shapes])
    uk={'interior':inside,'exterior_unnamed':exterior,'exterior_named':npath}
    if any(e%2 for e in rows.values()):uk={}
    return dict(scope=[18,h,*[v for p,e in rows.items() if p not in scope(h) for v in (p,e)]],rows=list(rows.items()),
                targets=targets,gaps=g,other_floor=floor(roles['other']),
                strict_roles=sorted((['other'] if roles['other']>B else [])+[r for r,a in uk.items() if not a]),
                counts={r:len(a) for r,a in uk.items()},interior_scan=counts,
                closed=roles['other']>B and all(not z for z in uk.values()),
                **({'residual':uk} if windows else {}))


if __name__=='__main__':
    init()
    for e in map(int,sys.argv[1:] or (2,)):
        print(json.dumps(mixed(28,scope(28)|{P28:e},HINTS28[e])),flush=True)
