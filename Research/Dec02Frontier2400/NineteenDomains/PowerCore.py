"""Exact emitter excess power gap in the protected (19,46), q^12 linear levels."""
from AbundanceTwelve import *
from fractions import Fraction as F
from math import isqrt
from functools import cache

W=q**13

def ceil(x): return -(-x.numerator//x.denominator)

def power_gap(a,j):
    ell=2*19**a*q**j-1
    cap=B//(X*Z*ell)
    if X*Z*ell*((2*ell+2)//3)<=B:return None
    H=max(F(1),F(W,ell));Y=q**j
    # The source is in Z. The proof of frozen Balance supplies the identities
    # for nonzero multiples A0,B0 of Y. See Proof.md for exact inequalities.
    if cap==0:return [0,0,0,0,[]]
    v=Y-F(3,2)*H*cap
    if v<=0:return None
    rlo=max(ROUGH+1,ceil(F(Y,H*cap))-2)
    rhi=1+int(F(W,v))
    tlo=max(1,ceil(lower(q,13,j,ell,12)))
    if rlo>rhi:return [cap,rlo,rhi,tlo,[]]
    possibilities=[]
    h=0
    while rlo**h<=cap:
        if rhi**h>=tlo:
            possibilities.append(h)
        h+=1
    return [cap,rlo,rhi,tlo,possibilities]

def root(n,k):
    if n<=0:return 0
    if k==1:return n
    if k==2:return isqrt(n)
    lo,hi=0,1<<((n.bit_length()+k-1)//k)
    while lo<hi:
        m=(lo+hi+1)//2
        if m**k<=n:lo=m
        else:hi=m-1
    return lo

@cache
def emission_intervals(a,j):
    """Necessary (h-c,c) cells with square valuation cofactor and primitive source.

    c is the incoming multiplicity in Z; h is the exact ordinary emitter
    exponent. Every integer comparator is deliberately inclusive.
    """
    g=power_gap(a,j)
    if g is None:return None
    cap,rlo,rhi,tlo,ks=g
    ell=2*19**a*q**j-1
    rows=[]
    for k in ks:
        aa=max(rlo,root(tlo-1,k)+1);bb=min(rhi,root(cap,k))
        if aa>bb:continue
        e=1
        while aa**e <= Z:
            if e%2==k%2:
                h=e+k
                # r^h > (2/3) π by geometric majorant for r>=3.
                lo=max(aa,root((2*ell)//3,h)+1)
                hi=min(bb,root(Z,e))
                # If the c-th root of Z is far below q^j, use the sharper
                # B0 expression with v=(π+1)/Y and |B0|/Y >= 1.
                # s=r^c, w=σ(r^h)/π, H=W/ell (>1 in these rows).
                # B0=(W*(w+σ(r^(c-1)))-(π+1)*w)/s.
                # From A0 forced: if |A0|<Y impossible; q-adic valuation
                # capacity ensures |B0|>=Y. Tested elsewhere with exact caps.
                if lo<=hi:rows.append((k,e,lo,hi))
            e+=1
    return rows

if __name__=='__main__':
    check_rough()
    for j in range(6,11):
        for a in range(7 if j==6 else 0,41 if j==10 else 47):
            rows=emission_intervals(a,j)
            if rows is not None:
                print(a,j,len(rows),[(k,e,l.bit_length(),u.bit_length()) for k,e,l,u in rows] if len(rows)<14 else '-')
