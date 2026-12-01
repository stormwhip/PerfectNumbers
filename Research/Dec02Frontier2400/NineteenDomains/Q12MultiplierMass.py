"""Charge the Euler multiplier itself when it is strictly below the rough block."""
from Q12Shifted import *
from VerifyQ12PrimeExtension import R25


def mass_bounds(a,j,k,c,lo,hi,t0,rough):
    W=q**13;Y=q**j;pi0=2*19**a*Y*t0-1
    H=max(F(1),F(W,pi0));pay=rough if c%2==0 else 1
    cap=B//(X*Z*pi0*pay*t0)
    if not cap:return None
    lo=max(lo,ceil(F(Y,H*cap))-2,root((2*pi0)//3,c+k)+1)
    u=Y-F(3,2)*H*cap
    if u>0:hi=min(hi,1+int(F(W,u)))
    hi=min(hi,root(cap,k),root(Z,c));return (lo,hi) if lo<=hi else None


def mass_max(a,j,k,c,lo,hi,rough,high):
    assert high<rough and high>=1
    low,t=0,high+1
    while low+1<t:
        x=(low+t)//2
        if mass_bounds(a,j,k,c,lo,hi,x,rough):low=x
        else:t=x
    return low

if __name__=='__main__':
    r=R25+1
    for a in range(16,24):
        for k,c,l,h in domain(a,10,r) or []:
            h0=maxmult(a,10,k,c,l,h,r)
            if h0>=r:continue
            n=mass_max(a,10,k,c,l,h,r,h0)
            print(a,k,c,h0,n,flush=True)
