"""Proof experiment: propagate exact affordable named heights and local abundance absences."""
from fractions import Fraction
from math import prod


def tighten(P,fixed,D,known,parity,U,bans,ps):
    """Return logically necessary bans and minima; None denotes a contradiction.

    Euler is already fixed. Every named row costs at most U times its original
    prepaid power. Bans are conditional on these fixed rows, never global.
    """
    assert __debug__ and set(known)==parity.keys() and not fixed.keys() & parity.keys()
    assert all(D%p==0 and u%2==0 and p**u>0 for p,u in parity.items())
    ps=tuple(ps)
    negative=set(bans); minimum=dict(parity); rounds=[]
    if any(D%p==0 for p in negative):return None
    abundance=lambda p,u:Fraction(P.R.C.sigma(p,u),p**u)
    while True:
        mass=prod(abundance(p,u) for p,u in (fixed|minimum).items())
        if mass>2:return None
        pending=[p for p in ps if p not in fixed and p not in minimum and p not in negative
                 and mass*Fraction(p*p+p+1,p*p)>2]
        if any(D%p==0 for p in pending):return None
        negative.update(pending); changes={}
        for p,u in minimum.items():
            a=u; q=p**u; cap=U*p**parity[p]; d=p-1
            while q<=cap:
                if all(pow(p,a+1,r*d)!=1 for r in negative):break
                a+=2;q*=p*p
            else:return None
            if a!=u:changes[p]=a
        minimum.update(changes)
        if not (changes or pending):break
        rounds.append((pending,changes))
    return tuple(sorted(negative)),minimum,rounds
