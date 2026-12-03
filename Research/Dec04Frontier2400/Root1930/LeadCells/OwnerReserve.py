"""Exact fixed-owner return pricing: replace only the named owners' generic joint price.
Euler at a named owner, an unlisted linear prime, or nonlinear/absent are alternatives.
"""
from fractions import Fraction
from functools import cache
from math import gcd,prod,isqrt
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from PairedPrice import R,registry,losses,linear_cap,root

@cache
def owner_registry():
    here=Path(__file__).resolve().parent
    extra=[R.load_registry(p) for p in [here/'OwnerPrimes.json',*sorted(here.glob('SplitPrimes*.json'))]]
    return lambda n:registry()(n) or any(reg(n) for reg in extra)

@cache
def primes(n):return tuple(i for i in range(3,n+1,2) if all(i%q for q in range(3,isqrt(i)+1,2)))

def coupled(rows,owners,p,t,g,k,external,ordinary):
    # In the exterior case exactly one nonfixed ordinary emitter of q exists.
    # If owned/explored, r^e is explicitly paid; do not reuse that input.
    # This routine instead applies to the separate owner-free generic price.
    assert not owners
    blocks=[R.C.sigma(r,e) for r,e in rows.items()];worst=Fraction(1);Y=p**g*t**k
    for j in range(g+1):
        for v in range(k+1):
            M=p**j*t**v
            # Least q>=3 with q+1=0 mod 2M; q/M^2 >= 1/(M^2/q0).
            q0=max(3,2*M-1); single=Fraction(M*M,q0)
            if single<=worst:continue
            if any(q0*((-Z)%M or M)<=Z for Z in blocks):worst=max(worst,single)
            if q0>external:continue
            # r^e > (2/3) q H with H|Y/M the emitter's joint target mass.
            # Both rows are paid ONCE, no reserve and no ordinary price for r.
            joint=Fraction(3*M*M*(Y//M),2*q0*q0)
            worst=max(worst,min(single,joint))
    return ordinary/worst

def emitter_refund(rows,p,t,g,k,external,owners,mincost):
    # Separate the possible named emitter from all unnamed emitters. For a
    # named r, replace, not stack, its ordinary minimum mincost[r]. Use
    # QR <= sigma(r^e) < 3 r^e/2 where R is its target-return product.
    factors=[R.C.sigma(r,e) for r,e in rows.items()]; Y=p**g*t**k
    worst=Fraction(1);est=max([Fraction(1),*mincost.values()]);
    for j in range(g+1):
        for v in range(k+1):
            M=p**j*t**v;q0=max(3,2*M-1);solo=Fraction(M*M,q0)
            if solo<=worst:continue
            if any(q0*((-Z)%M or M)<=Z for Z in factors):worst=max(worst,solo)
            if q0<=external:
                joint=Fraction(3*M*M*(Y//M),2*q0*q0)
                worst=max(worst,min(solo,joint*est))
    return worst

def price(f,h,hints):
    p=R.T;t=R.SECOND[f];rows={19:30,p:f,t:h}; assert all(registry()(r) for r in rows)
    X=prod(r**e for r,e in rows.items());out=prod(R.C.sigma(r,e) for r,e in rows.items());D=(out//gcd(out,2))//gcd(out//gcd(out,2),X);cap=R.B//X;external=cap//D
    g=f-R.C.valuation(out,p);k=h-R.C.valuation(out,t);Y=p**g*t**k;has=any(e%2 for e in rows.values())
    owners=[(r,R.C.valuation(D,r)) for r in sorted(set(primes(3000))|set(hints)) if D%r==0]
    assert all(owner_registry()(r) and r not in rows for r,c in owners)
    premium=Fraction(1); specials=[]; costs={}
    for r,c in owners:
        best=[None,None];power=r**(c-1)
        for e in range(c,cap.bit_length()+1):
            power*=r
            if power//r**c>external:break
            slot=e%2
            if slot and (has or r%4!=1 or e%4!=1):continue
            z=(r*power-1)//(r-1)
            if any(R.C.valuation(z,q)+R.C.valuation(out,q)>a for q,a in rows.items()):continue
            j=R.C.valuation(z,p);v=R.C.valuation(z,t)
            m=Fraction(power,(p**j*t**v)**2)
            if best[slot] is None or best[slot]>m:best[slot]=m
        if best[0] is None:
            # Such an owner forces Euler; allow the weaker generic price instead of dividing by zero.
            return None
        costs[r]=best[0];premium*=best[0]
        if best[1] is not None:specials.append(best[1]/best[0])
    loss,nlin,_,_=losses(p,t,g,k,cap,tuple(set(rows)|{r for r,c in owners}),has)
    high=X*Y**2*premium/loss
    if not has:high*=min([1/Fraction(nlin),*specials]);lin=X*Y**2*premium/loss/linear_cap(rows,p,t,g,k,external,cap)
    else:lin=high
    if not has:lin=max(lin,X*Y**2*premium/loss/emitter_refund(rows,p,t,g,k,external,owners,costs))
    cost=min(high,lin)
    return dict(f=f,h=h,owners=[str(r) for r,c in owners],lo=len(str(cost.numerator//cost.denominator))-1,high=len(str(high.numerator//high.denominator))-1,closed=cost>R.B)

if __name__=='__main__':
    assert __debug__
    for arg in sys.argv[1:]:
        f,h=map(int,arg.split(':'));print(price(f,h,()),flush=True)
