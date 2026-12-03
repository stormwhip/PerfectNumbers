"""Independent finite-head and exact-tail verifier for named ordinary net prices.

Only the historical 39/20 improved loss bank and 1/8 reserve are inherited.
No FastOriginNet or legacy forest calls in this arithmetic implementation.
"""
from fractions import Fraction
from functools import cache
from math import gcd, prod
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Replay import n, need

B, T = 10**2400, (31,3229)
BADS = (7,11,19)
CAP = 5030
need(3**(CAP+1)>B,'invalid exponent capacity')


def depth(r,a,t):
    """Compute exact sigma valuation by a modulus including any denominator."""
    # If t divides r−1, divide the returned integer geometric sum by
    # the same t-power implicitly by increasing its numerator modulus.
    d=0
    v = r-1
    while v%t==0:
        v//=t
        d+=1
    m=t**(d+1)
    while pow(r,a+1,m)==1:
        d+=1
        m*=t
    # Count separately to avoid confusing denominator valuation with return.
    k=0
    x=r-1
    while x%t==0:
        x//=t
        k+=1
    return d-k


def permitted(r,a):
    return all((a+1)%b if r%b==1 else pow(r,a+1,b)!=1 for b in BADS)


def net_at(r,a,power):
    return Fraction(power**20,prod(t**depth(r,a,t) for t in T)**39)


@cache
def outward_ceiling(r):
    z = 1
    for t in T:
        # For productive order >1, LTE has primitive contribution no
        # greater than v_t(r^(t−1)−1), plus index v_t(a+1). At order
        # 1 the primitive contribution cancels; defaulting to zero is exact.
        if r%t == 1:
            d=0
        else:
            d=1
            m=t*t
            while pow(r,t-1,m)==1:
                d+=1
                m*=t
        k=0
        while t**(k+1)<=CAP+1:
            k+=1
        z*=t**(d+k)
    return z**39


@cache
def tail(r,lower):
    answer=None
    powr=r**lower
    upper = outward_ceiling(r)
    for h in range(lower,CAP+1,2):
        if powr>B:
            break
        w=powr**20
        if answer is not None and w*answer.denominator >= upper*answer.numerator:
            # Every later numerator increases while the common upper
            # bound at scale 39 holds for every later feasible exponent.
            break
        if permitted(r,h):
            t=net_at(r,h,powr)
            if answer is None or t<answer:
                answer=t
        powr*=r*r
    return answer


def footprint(q,tree):
    seen={q}
    def walk(scope,source):
        total=Fraction(1)
        for r,k,branches in scope:
            need(r not in seen and r not in n.REFUNDS and gcd(r,n.X*n.D*n.BANS)==1 and
                 n.prime(r) and source%r==0,'invalid independent owner')
            seen.add(r)
            c=0
            z=source
            while z%r==0:
                c+=1
                z//=r
            lo=c+c%2
            lasts=[tail(r,lo+2*k)]
            done=set()
            for h in range(lo,lo+2*k,2):
                if not permitted(r,h):
                    continue
                done.add(str(h))
                power=r**h
                child_sigma=(r*power-1)//(r-1)
                factor=net_at(r,h,power)
                if str(h) in branches:
                    factor*=walk(branches[str(h)],child_sigma)
                lasts.append(factor)
            need(branches.keys()<=done,'out-of-head child')
            lower=min((x for x in lasts if x is not None),default=None)
            need(lower is not None and lower>=1,'invalid independent net lower')
            total*=lower
        return total
    return walk(tree,n.sig(q))


def all_check(path=None):
    from Replay import H,evaluate
    z=evaluate(H/'Forest.json.gz' if path is None else path,compare=footprint)
    return z


if __name__=='__main__':
    all_check()
