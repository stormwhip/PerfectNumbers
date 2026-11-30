"""Reserve one tenth of both anonymous blocks via certified complete divisor/quotient AP sweeps."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Joint import *
from functools import cache
from math import gcd
from collections import Counter
@cache
def rt(n,k):
    if n<2:return n
    x=1<<((n.bit_length()+k-1)//k)
    while True:
        z=((k-1)*x+n//x**(k-1))//k
        if z>=x:return x
        x=z

def sweep(a=19,b=10,fd=10,fn=1):
    # assume fixed losses for external primes; extra exponents (per true internal ordinary component) require
    # supplying all ordin. root/LTE charges after reserving fn/fd * c. We will actually reserve f*h/2 for c=1 and f*h when c>=2.
    count=Counter();loss=0
    def ap(Z,l,r,m,hi,c):
        if hi<R:return
        per=2*l*m;x=1+2*l*((r-1)*pow(2*l,-1,m)%m)
        lo=max(R,x);lo+= (x-lo)%per
        if lo>hi:return
        k0=Z*pow(pow(x,c,per),-1,per)%per
        kmin=max(R,Z//(hi**c));kmin+=(k0-kmin)%per;kmax=Z//(lo**c)
        if (kmax-kmin)//per<(hi-lo)//per:
            for k in range(kmin,kmax+1,per):
                count['cofactor']+=1
                if Z%k==0:
                    y=rt(Z//k,c);assert not(y**c*k==Z and lo<=y<=hi and y%per==x)
        else:
            for y in range(lo,hi+1,per):
                count['base']+=1
                assert Z%y or (c==2 and (Z//y)%y)
    def test(r,m,h):
        if m==1:return
        for c in (1,2):
            # c=2 represents any multiplicity >=2, hence reserve f*h
            d=2 if c==1 else 1
            e=b*h*(fd*d-fn);z=a*fd*d;f=gcd(e,z);e//=f;z//=f
            for Z,ell in [(A,269),(C,103)]:
                hi=rt(Z//R,c);period=2*ell*m
                x=1+2*ell*((r-1)*pow(2*ell,-1,m)%m)
                lo=R+(x-R)%period
                if lo>hi or (lo.bit_length()-1)*e>=m.bit_length()*z:continue
                if lo**e>=m**z:continue
                ap(Z,ell,r,m,min(hi,rt(m**z-1,e)),c)
    for u,aa in [(1,[0]),*lifts(p,3,268)]:
        for v,bb in vc:
            m=u*v;inv=pow(u,-1,v)
            for x,y in product(aa,bb):test(x+u*((y-x)*inv%v),m,2)
    for t,o,k in [(p,5,268),(p,15,268),(s,269,101),(s,807,101)]:
        if R**(b*(o-3)*(fd-fn))>=t**(k*a*fd):continue
        for m,rr in lifts(t,o,k):
            for x in rr:test(x,m,o-3)
    assert 3**(b*(31-1)*(fd-fn))>=31**(a*fd) and 3**(b*(3229-1)*(fd-fn))>=3229**(a*fd)
    print('internal',a,b,fn,fd,dict(count),'all admissible deficits absent',flush=True)
if __name__=='__main__':assert __debug__;sweep(*map(int,sys.argv[1:]))
