"""Finite order/CRT enumeration of fresh ordinary emitters before carrier scanning."""
from itertools import product
from math import gcd,prod
from functools import cache
from Carrier import divisors,residues,crtsetup,T


def divisors_of_short_length(n):
    return tuple(d for d in range(3,n+1,2) if n%d==0)


@cache
def phi(d):return sum(gcd(i,d)==1 for i in range(1,d))


def screen(ts,rows,D,U,pairs,per_class=128,class_cap=2_000_000):
    out=dict(pairs=sum(map(len,pairs.values())),shapes=0,order_zero=0,classes=0,direct=0,unresolved=0,match=0,guard=0)
    output=prod(T.R.C.sigma(p,e) for p,e in rows.items())
    gaps={p:e-T.R.C.valuation(output,p) for p,e in rows.items()}
    for v,choices in pairs.items():
        active=tuple((p,j) for p,j in zip(ts,v) if j)
        H=prod(p**j for p,j in active); m,coeff=crtsetup(tuple(p**j for p,j in active)+(2,))
        assert m==2*H
        q0=min(a for _,a,_ in choices); wmax=U//q0
        for e in range(2,wmax.bit_length()+1,2):
            if 3**e>wmax:break
            assert q0>e+1
            ds=divisors(e+1)
            if any(not any((p-1)%d==0 for d in ds) for p,j in active):continue
            hi=T.root(wmax,e); lo=max(3,T.root(2*q0*H//3,e)+1)
            if lo>hi:continue
            possible=[]
            for M,a,b in choices:
                for d in ds:
                    if gcd(M,d)>1:continue
                    k=(a+2*M)//(2*M); k+=(pow(M,-1,d)-k)%d
                    if not k%2:k+=d
                    q=2*M*k-1
                    if q<=b and q<=(hi+1)**phi(d):possible.append((M,q,b))
            if not possible:out['order_zero']+=1;continue
            lo=max(3,T.root(2*min(q for _,q,_ in possible)*H//3,e)+1)
            if lo>hi:continue
            out['shapes']+=1
            opts=tuple(residues(p,e,j) for p,j in active); n=prod(map(len,opts))
            if out['classes']+n>class_cap:out['guard']+=1;continue
            for values in product(*opts):
                r=(coeff[-1]+sum(c*x for c,x in zip(coeff,values)))%m
                first=lo+(r-lo)%m; count=max(0,(hi-first)//m+1)
                out['classes']+=1
                if count>per_class:out['unresolved']+=1;continue
                for r in range(first,hi+1,m):
                    out['direct']+=1
                    if r in rows or gcd(r,D)>1 or not T.possible(r,()) or not T.fermat(r):continue
                    z=T.R.C.sigma(r,e)
                    if tuple(T.R.C.valuation(z,p) for p in ts)!=v:continue
                    if any(T.R.C.valuation(z,p)>g for p,g in gaps.items()):continue
                    W=r**e
                    for M,q,cap in possible:
                        cap=min(cap,U//W,z//((-z)%M or M));
                        if cap>=q:out['match']+=1;break
    return out
