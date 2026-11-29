"""Transpose the E3 Euler-multiplier search to the emitting base and odd order.
Only the standard library; generates the eligible source pairs, not an m-prefix.
"""
from math import gcd,isqrt
from collections import Counter
from functools import lru_cache
from pathlib import Path
import importlib.util
if not __debug__:raise RuntimeError('Run without -O')
P=Path(__file__).resolve().parents[1]/'C'/'Divisors.py'
spec=importlib.util.spec_from_file_location('e3_divs',P)
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
B=10**2400; X=3**856; A=(3*X-1)//2; Y=3**680; ban=7*11*13*19*31
bare=isqrt(B*3**7//X); paid=isqrt(B*3**7//(X*A))

@lru_cache(None)
def ds(o):return [i for i in range(1,o) if o%i==0]
@lru_cache(4096)
def phi(r,o):
    n=r**o-1
    for d in ds(o):
        f=phi(r,d); n,t=divmod(n,f);assert t==0
    return n

def getrows(low):
    assert low%2==1 and low>=3
    def root(cap):
        lo,hi=0,1
        while hi**(low-1)<=cap:hi*=2
        while hi-lo>1:
            t=(hi+lo)//2
            if t**(low-1)<=cap:lo=t
            else:hi=t
        return lo
    small,big=root(paid),root(bare)
    # ord_r(3)=857 for r|A (857 prime, 3 != 1 mod 857), so r=1 mod 1714.
    assert all(857%d for d in range(2,isqrt(857)+1)) and A%857
    from itertools import chain
    inside=(r for r in range(1+1714*((small+1713)//1714),big+1,1714) if r>small and A%r==0)
    for r in chain(range(5,small+1,2),inside):
        if gcd(r,3*ban)==1 and all(r%j for j in range(2,isqrt(r)+1)):
            cap=paid if A%r else bare
            for o in range(low,5101,2):
                if r**(o-1)>cap:break
                if o%3==0:continue
                # Even the minimal source length forces all Phi_d, not just Phi_o.
                z=(r**o-1)//(r-1)
                if gcd(z,ban)!=1:continue
                yield r,o,phi(r,o)

def scan(low):
    kinds=Counter(); remaining=[]
    for r,o,z in getrows(low):
        # q is 1 mod 4o and -1 mod Y. Include q=R itself if R|z.
        b=4*o; assert gcd(b,Y)==1
        s=b*Y; R=(b*pow(b,-1,Y)*(-2)+1)%s
        assert R%Y==Y-1 and R%b==1
        # Remove the entire s-supported part of z before inverting, without
        # losing q since gcd(q,s)=1. No need to factor z.
        while (g:=gcd(z,s))>1: z//=g
        if z<R: kinds['size']+=1;continue
        t=z*pow(R,-1,s)%s
        if R*t>z:kinds['complement']+=1;continue
        assert s**3>z, (r,o)
        div=mod.divisors(z,s,R,fast=True)
        if not div:kinds['exact-list-empty']+=1;continue
        for q in div:
            assert z%q==0 and q%Y==Y-1 and q%b==1
            remaining.append((r,o,q))
        kinds['nonempty']+=1
    expected={401:(28,307,229),201:(193,6233,4567),151:(541,35642,57135)}
    if low in expected:
        assert not remaining and (kinds['size'],kinds['complement'],kinds['exact-list-empty'])==expected[low]
    print('min_order',low,'tested',sum(kinds.values()),dict(sorted(kinds.items())),'remaining',remaining, flush=True)
    return kinds,remaining

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--low',type=int,default=401);s=ap.parse_args();scan(s.low)
