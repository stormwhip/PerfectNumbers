"""Exact abundance guard for proposed unfixed primes (not whole-cell closure)."""
from fractions import Fraction
import json
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import BASE, E, O, R, heights, registry, seed


def guards(h, hints=(), horizon=100):
    rows=seed(h)
    O.owner_registry=registry
    X,out,D=E.state(rows)
    small=O.primes(horizon)
    forced={p:R.C.valuation(D,p) for p in sorted(set(small)|set(BASE)|set(hints)) if D%p==0 and registry()(p)}
    def abundance(row):
        return prod(Fraction(R.C.sigma(p,e),p**e) for p,e in row.items())
    # If a proposed additional prime is the Euler prime, all forced primes
    # have even exponents. In the other case try every eligible forced Euler
    # placement and also no forced Euler. Using any smaller exponent only
    # weakens the lower bound on the abundancy ratio.
    ordinary={p:c+(c%2) for p,c in forced.items()}
    euler={p:c+(1-c)%4 for p,c in forced.items() if p%4==1}
    known=[]
    for q in small:
        if q in rows or q in forced:
            continue
        normal={**rows,**ordinary,q:2}
        options=[abundance(normal),*(abundance({**normal,p:e}) for p,e in euler.items())]
        if q%4==1:
            options.append(abundance({**normal,q:1}))
        if min(options)>2:
            known.append(q)
    return known

if __name__=='__main__':
    assert __debug__
    print(json.dumps({h:ps for h in heights() if (ps:=guards(h))}))
