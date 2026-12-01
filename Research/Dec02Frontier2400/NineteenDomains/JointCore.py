"""Feed parity reserves into both exact emitter inequalities, including r^k and size."""
from PowerCore import *
from math import gcd


def fine(a,j,k,c,l,h,rough=ROUGH+1):
    ell=2*19**a*q**j-1
    basecap=B//(X*Z*ell)
    # If c even and Z nonsquare, Z/r^c has disjoint necessary parity gain.
    pay=rough if c%2==0 and isqrt(Z)**2!=Z else 1
    cap=basecap//pay
    W=q**13;Y=q**j;H=max(F(1), F(W,ell))
    if cap<1:return None
    l=max(l,ceil(F(Y,H*cap))-2)
    v=Y-F(3,2)*H*cap
    if v>0:h=min(h,1+int(F(W,v)))
    h=min(h,root(cap,k));
    if l>h:return None
    # r^k dominates available size, while σ(r^(c+k)) must exceed π.
    if root((2*ell)//3,c+k)+1>h:return None
    return (l,h)

def domain(a,j,rough=ROUGH+1):
    out=emission_intervals(a,j)
    if out is None:return None
    return [(k,c,*r) for k,c,l,h in out if (r:=fine(a,j,k,c,l,h,rough)) is not None]

if __name__=='__main__':
    for a in range(41):
        print(a,[(k,c,a.bit_length(),b.bit_length()) for k,c,a,b in domain(a,10)])
