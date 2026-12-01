"""Exact Euler alpha>=5 price; all possible orders, not just order two."""
from math import gcd,prod
from fractions import Fraction
from functools import cache

@cache
def strict_root(n,k):
    lo=0; hi=1<<((n.bit_length()+k-1)//k+1)
    while hi-lo>1:
        z=(lo+hi)//2
        if z**k<n:lo=z
        else:hi=z
    assert lo**k<n<=(lo+1)**k
    return lo

def all_orders(fac, euler):
    t=prod(q**a for q,a in fac.items())+1
    ds={1}
    for q,a in fac.items():
        if q==2:a=min(a,1) if euler else 0
        ds={d*q**i for d in ds for i in range(a+1)}
    return t,sorted(o for o in ds if 1<o<=5099)

def calc(t,fac,d,prime,euler):
    assert prime(t) and all(prime(q) for q in fac) and 3**5099>10**2400 and t>5099
    tt,orders=all_orders(fac,euler);assert tt==t
    g=next(g for g in range(2,20000) if all(pow(g,(t-1)//q,t)!=1 for q in fac))
    loss={}; tested=0; live=[]
    for o in orders:
        # a>=5, a≡1 mod 4, o | a+1. Take the least *admissible* a.
        # For ordinary atoms o is odd, so a=o-1 is allowed.
        a=next((a for a in range(5,5099,4) if (a+1)%o==0),None) if euler else o-1
        if a is None or (5 if euler else 3)**a>=t**(2*d):continue
        # Largest tested b provides an upper envelope for the possible size
        # deficit. A single exact power-root binary search per b; skip scans
        # below the first b economically while still lifting every root.
        live.append((o,a)); m=t;u=pow(g,(t-1)//o,t)
        roots=[pow(u,j,t) for j in range(1,o) if gcd(j,o)==1]
        assert len(set(roots))==len(roots) and all(0<r<t and pow(r,o,t)==1 for r in roots)
        inv={r:pow(o*pow(r,o-1,t),-1,t) for r in roots}
        # Lifts increase as least nonnegative integers. Once a residue
        # exceeds the largest possible deficit cutoff, all its descendants
        # can be discarded for this and every later depth.
        global_cut=strict_root(t**(2*d),a)
        for b in range(1,d+1):
            h=strict_root(t**(2*b),a); assert h<m
            roots=[r for r in roots if r<=global_cut]
            for r in roots:
                tested+=1
                if r<(5 if euler else 3) or r>h or r%2==0 or r in (7,11,19,t) or euler and r%4!=1:continue
                # Fermat filter can discard composites, never a prime.
                if pow(2,r-1,r)!=1:continue
                loss[r]=max(loss.get(r,Fraction(1)),Fraction(t**(2*b),r**a))
            if b==d or not roots:break
            m2=t*m; nr=[]
            for r in roots:
                w=pow(r,o,m2)-1;assert w%m==0
                rr=r+(-(w//m)*inv[r%t]%t)*m; assert 0<rr<m2 and pow(rr,o,m2)==1
                nr.append(rr)
            roots=nr;m=m2
    return prod(loss.values(),start=Fraction(1)),loss,tested,live
