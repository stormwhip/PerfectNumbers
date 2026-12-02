"""Exact refinement from a moving lower bound on the actual exterior Euler π."""
from JointCore import *
from math import gcd


def lower_for_pi(a,j,k,c,lo,hi,pi0,rough):
    W=q**13;Y=q**j;v=F(W,pi0);H=max(F(1),v)
    assert c%2==0
    cap=B//(X*Z*pi0*rough)
    if not cap:return None
    lo=max(lo,ceil(F(Y,H*cap))-2,root((2*pi0)//3,c+k)+1)
    u=Y-F(3,2)*H*cap
    if u>0:hi=min(hi,1+int(F(W,u)))
    hi=min(hi,root(cap,k),root(Z,c));return (lo,hi) if lo<=hi else None


def maxmult(a,j,k,c,lo,hi,rough):
    # Conservation is monotone when π is replaced by a larger rigorous lower bound.
    m=19**a*q**j
    assert lower_for_pi(a,j,k,c,lo,hi,2*m-1,rough)
    prior=(B//(X*Z*rough*lo**k)+1)//(2*m);l,h=1,prior+1
    assert not lower_for_pi(a,j,k,c,lo,hi,2*m*h-1,rough)
    while l+1<h:
        x=(l+h)//2
        if lower_for_pi(a,j,k,c,lo,hi,2*m*x-1,rough):l=x
        else:h=x
    return l

if __name__=='__main__':
    rough=1023003350462
    for a in range(14,25):
        for k,c,l,h in domain(a,10,rough) or []:
            u=maxmult(a,10,k,c,l,h,rough)
            print(a,k,c,'maxmult',u if u.bit_length()<45 else (u.bit_length(),'bits'),flush=True)
