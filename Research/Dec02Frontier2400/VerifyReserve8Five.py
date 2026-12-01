"""Three complete exponent-5 dual-positive coordinates, paid without double charge."""
from pathlib import Path
import json,sys
from functools import cache
from math import gcd,prod
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from VerifyOrigin61 import net,prime
sys.path.insert(0,str(H.parent/'DualKeyBreakthrough2400/Theory'))
import ReserveGrid as v


@cache
def cost(r,k=2):
    return net(r,k,set())[0]


def main():
    if not __debug__:raise SystemExit('Assertions must be enabled')
    expected=json.loads((H/'Reserve8FiveFactors.json').read_bytes());used=set()
    left=v.run(8,18)['remaining_by_alpha'];assert left['5']==[[1,1],[2,1],[3,1]]
    B=v.B;p,s=v.p,v.s;E=40;banned=7*11*19
    for i,j in left['5']:
        m=p**i*s**j;u=(v.getk(v.improved(),268-i,101-j)+15)//16;assert u==237
        F=B**40*2**(2*u)//(v.X**40*(v.Y//m)**78)
        def cap(q):
            tax=10**42 if q>10**8 else 10**18
            T=F//tax**40
            return min(v.root(T//v.A**5,200),v.root(T//v.D**5,175)),v.root(T//v.D**5,200)
        hi_large,ext_large=cap(10**8+1);_,ext_small=cap(10**8)
        hi=max(10**8,hi_large);outside=0;floor=None
        # q cannot divide A since q=-1 mod 31, and every q in C is 1 mod 206.
        for k in range(1,(hi+1)//(2*m)+1,2):
            if gcd(k,banned*p*s)!=1:continue
            q=2*m*k-1
            if q>(ext_large if q>10**8 else ext_small) and (q%206!=1 or v.C%q):continue
            sig=(q**6-1)//(q-1)
            if gcd(sig,banned)!=1 or not prime(q):continue
            assert sig%m==0 and sig%(m*p)!=0 and sig%(m*s)!=0
            assert v.A%q!=0 and v.C%q!=0
            outside+=1
            # Exact replacements for the necessary tax used in the finite window.
            roots=expected[str(q)];used.add(str(q));assert len(roots)==len(set(roots))
            assert sig%prod(roots)==0 and all(prime(r) and gcd(r,v.X*v.D*q*banned)==1 for r in roots)
            bill=prod(cost(r) for r in roots)
            if q==2602573:
                r=6773383617757;leaves=(2581531,697519,2128016431)
                assert r in roots and not set(leaves)&{*roots,q}
                assert (r*r+r+1)%prod(leaves)==0 and all(prime(t) and gcd(t,v.X*v.D*banned)==1 for t in leaves)
                bill=bill/cost(r)*min(cost(r)*prod(cost(t) for t in leaves),cost(r,4))
            num=v.X**E*v.D**5*q**200*(v.Y//m)**78*bill.numerator**2
            den=2**(2*u)*bill.denominator**2
            assert num>B**E*den,(i,q)
            f=(len(str(num//den))-1)//E;floor=f if floor is None else min(floor,f)
        print('PASS exponent-5 dual-positive coordinate',i,j,'external exact bases',outside,'min floor',floor,flush=True)
    assert used==expected.keys()
    print('PASS all three exponent-5 coordinates; dual-positive high exponent region empty',flush=True)

if __name__=='__main__':main()
