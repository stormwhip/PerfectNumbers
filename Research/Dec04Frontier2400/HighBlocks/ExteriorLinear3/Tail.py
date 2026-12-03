"""Certificate geometry only: no primality or completeness claims for factor search."""
from functools import cache
from math import gcd,isqrt,prod
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Verify import B,D,X,P,S,iroot,prime64,net
W=12573336849685673179724354311367478522820441284883378

@cache
def phi(d,r):
    fac=prod(phi(e,r) for e in range(1,d) if d%e==0)
    assert (r**d-1)%fac==0
    return (r**d-1)//fac


def windows(Q):
    out=[]
    for h in range(2,40,2):
        hi=min(10**8,iroot(W//Q,h))
        for d in range(3,h+2,2):
            if (h+1)%d or hi<3 or phi(d,hi)<Q:
                continue
            l,r=2,hi
            while r-l>1:
                m=(r+l)//2
                if phi(d,m)>=Q:r=m
                else:l=m
            lo=max(3,r)
            out.append((h,d,lo,hi))
    return out


def main():
    assert __debug__
    min_prime_output=isqrt(W//2)+1
    assert min_prime_output<10**26 # sigma(q emitter)/q is odd, so a nonunit cofactor is >=3
    for Q,n in ((10**20,100131947),(10**24,9627978),(10**26,187169)):
        rows=windows(Q)
        assert sum(hi-lo+1 for _,_,lo,hi in rows)==n
        print(json.dumps(dict(Q=str(Q),rows=rows,bases=n),sort_keys=True))
    r,q,t=3162499,100028032089237271243675001,21705038203
    n=5000699962501
    assert prime64(r) and prime64(n) and r*n>(isqrt(q))
    assert (q-1)%(r*n)==0 and pow(2,q-1,q)==1
    assert all(gcd(pow(2,(q-1)//p,q)-1,q)==1 for p in (r,n))
    assert q==phi(5,r) and q>=10**26 and q*r**4<=W and q%4==1
    assert gcd(q+1,7*11*19*P*S)==1 and gcd(q,X*D)==1
    assert (q+1)%t==0 and t>10**8 and prime64(t) and gcd(t,D)==1
    C,_=net(t)
    Y=P**268*S**101
    F=X**40*D**5*Y**78*10**1200
    assert F*(q*r**4)**40*C.numerator**2>B**40*2**594*C.denominator**2
    print(json.dumps(dict(proved_relaxed_witness=[r,4,q],excluded_by_named_satellite=t),sort_keys=True))

if __name__=='__main__':main()
