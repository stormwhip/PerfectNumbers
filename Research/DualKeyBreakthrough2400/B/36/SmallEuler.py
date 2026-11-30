"""Resolve 1093-linear deep-bound exception j=1 by the exact forced factors of q+1; no free Euler at any of the cheap representatives."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *

def work(f=11):
    V,E=price2(rows,p);y=p;limit=root(((B*y*y*V.denominator)**f)//(V.numerator**f*D),f-1);out=[]
    assert limit<R0 # Euler cannot be inside D at all
    limit=root(((B*y*y*V.denominator)**f)//(V.numerator**f*D),f)
    for k in range(1,(limit+1)//(2*y)+1,2):
        q=2*k*y-1
        if gcd(k,p*prod(BAN))>1 or not prime(q):continue
        ds=[];x=k
        for a in range(3,k+1,2):
            if x%a:continue
            e=vp(x,a);x//=a**e;ds.append((a,e))
        assert x==1 and D%q
        premium=F(1)
        for r,v in ds:
            if r in fixed:continue
            assert D%r and r!=q
            # r^h is ordinary, h even and at least v. Its cost after supplying 1093; permanent allowance if sigma(r^h) violates a canonical ban or exact root cap.
            best=None;h=2*((v+1)//2)
            while X*D*q*r**h<=B:
                n=sig(r,h);u=vp(n,p)
                if gcd(n,prod(BAN))==1 and vp(n,3)+vp(k,3)<=6 and u<=254:
                    z=F(r**h,p**(2*u));best=z if best is None else min(best,z)
                h+=2
            if best is None:premium=B;break
            premium*=max(F(1),best)
        if (V*q*premium)**f*D<=(B*y*y)**f:out.append((q,k))
    print('j1 linear allowed after forced q+1',len(out),out,flush=True);return out
if __name__=='__main__':
    assert __debug__;sys.set_int_max_str_digits(0);out=work();assert out==[(59021,27)]
    from Premium36 import prove
    prove(256,1,59021,True);V,_=price2(rows,p);assert (V*59021*10)**11*D>(B*p*p)**11;print('all j=1 eliminated')
