"""Cold integer cofactor bounds for the established small zero-return emitter scope."""
from math import gcd,prod
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Tail import B,D,X,P,S,W,phi,prime64,net

BAN=7*11*19*P*S


def max_cap(h,d,c):
    # Max over the two monotone envelopes, including both boundary representatives.
    lo,hi=2,10**8+1
    while hi-lo>1:
        m=(lo+hi)//2
        if phi(d,m)*m**h<=c*W:lo=m
        else:hi=m
    return max(phi(d,lo)//c,W//hi**h if hi<=10**8 else 0)


def pock(n,factors):
    m=prod(factors)
    assert len(set(factors))==len(factors) and all(prime64(p) for p in factors)
    assert (n-1)%m==0 and m*m>n and pow(2,n-1,n)==1
    assert all(gcd(pow(2,(n-1)//p,n)-1,n)==1 for p in factors)


def caps():
    composite=[]; nonpure=[]
    for h in range(2,40,2):
        ell=h+1
        if not prime64(ell):
            for d in range(3,ell+1,2):
                if ell%d==0:composite.append((h,d,max_cap(h,d,1)))
        elif h>=4:
            # Nonramified factors are prime members of 1 mod 2ell;
            # the sole possible ramified prime is ell, when not forbidden.
            t=next(t for t in range(2*ell+1,10000,2*ell) if gcd(t,BAN)==1 and prime64(t))
            c=min(t,ell) if gcd(ell,BAN)==1 else t
            nonpure.append((h,c,max_cap(h,ell,c)))
    assert max(z for h,d,z in composite)==332526110902432119900001
    assert phi(3,10**8)<10**24 # h=2 gives q no larger than full output.
    upper=max(z for h,c,z in nonpure)
    assert upper==50146455740326778648860674
    assert max(z for h,c,z in nonpure if h!=4)==30877577486158744665942834
    assert next(t for t in range(11,10000,10) if gcd(t,BAN)==1 and prime64(t))==41
    assert max_cap(4,5,41)<4*10**25
    assert max_cap(4,5,25)<4*10**25
    # The forced ordinary 5 is outside the emitter, but cannot be given a
    # uniform extra positive 39/20 net charge: even exponent 2 is affordable.
    assert (5*5+5+1)==P and 5**40<P**39
    return composite,nonpure,upper


def main():
    assert __debug__
    composite,nonpure,upper=caps()
    r,q,t=3978031,50084432536731392398906861,10183902508485439690709
    assert prime64(r)
    pock(q,(1185480911891,5310191))
    pock(t,(30695267,3286453,25238027))
    assert r%5==1 and phi(5,r)==5*q and q%4==1
    assert 4*10**25<=q<=upper and q*r**4<=W
    assert gcd(phi(5,r),BAN)==gcd(q+1,BAN)==gcd(q,D*X)==1
    assert ((q+1)//2)%t==0 and t>10**8 and gcd(t,D*X*BAN)==1 and t not in (q,r)
    z,_=net(t)
    F=X**40*D**5*(P**268*S**101)**78*10**1200
    assert F*(q*r**4)**40*z.numerator**2>B**40*2**594*z.denominator**2
    print(json.dumps(dict(composite_length_caps=composite,nonpure_prime_length_caps=nonpure,
          purity_strictly_above=str(upper),relaxed_nonpure_witness=[r,4,q],excluded_by_named_satellite=t),sort_keys=True))

if __name__=='__main__':main()
