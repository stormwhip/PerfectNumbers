"""Pure exact small-support lookahead for h=22. No packet inputs/imports. See Proof.md."""
from fractions import Fraction
from functools import cache
from itertools import product
from math import gcd,prod

@cache
def sig(p,e):return (p**(e+1)-1)//(p-1)
@cache
def ab(p,e):return Fraction(sig(p,e),p**e)
# All primes below 100; any is ordinary by the exterior Euler theorem.
SMALL=(3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97)
@cache
def outputs(p,e):return tuple(y for y in SMALL if sig(p,e)%y==0)

def impossible(fixed,roots,banned,extra=(),head=6):
    """fixed={ordinary base:exact exponent}; roots={ordinary base:min exponent}; banned set.
    Return True only if actual completion impossible with additional small primes in extra.
    Tests exact even 3 and 13 valuations up to head plus the entire tail at head+2.
    """
    assert head>=2 and head%2==0
    absent=set(banned); fixed=dict(fixed);lo={z:max(2,2*((e+1)//2)) for z,e in roots.items()};lo.update({z:max(2,lo.get(z,0)) for z in extra})
    if (set(fixed)|lo.keys())&absent:return True
    def dead(fx,req):
        active=set(req)|fx.keys()
        if active&absent or any(req[p]>e for p,e in fx.items() if p in req):return True
        J=prod(ab(p,e) for p,e in fx.items())*prod(ab(p,e) for p,e in req.items() if p not in fx)
        if J>2:return True
        for p in (3,13):
            if p not in req or p in fx or req[p]>head:continue
            # Enumerate this one small compelled prime. Exact rows force every
            # listed divisor and carry their full sigma supply into other fixed rows.
            for e in range(req[p],head+1,2):
                if gcd(sig(p,e),prod(absent))>1:continue
                nf=fx|{p:e};new=req.copy()
                for q in outputs(p,e):new[q]=max(2,new.get(q,0))
                if any(prod(sig(z,j) for z,j in nf.items())%q**(k+1)==0 for q,k in nf.items()):continue
                if not dead(nf,new):return False
            # All subsequent even powers have I >= I(p^(head+2)); no sigma guess.
            return dead(fx,req|{p:head+2})
        return False
    return dead(fixed,lo)

def infer(fixed,roots,banned,head=6):
    new=set(banned);con=impossible(fixed,roots,new,head=head)
    if con:return True,new
    for p in SMALL:
        if p not in new and p not in fixed and p not in roots and impossible(fixed,roots,new,(p,),head):new.add(p)
    return False,new
