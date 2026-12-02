"""Rational, monotone abundance bans; only ever remove a prime on a proved domain."""
from fractions import Fraction
from math import prod

def abundance_bans(rows, forced, prime, cap=800):
    def I(p,k):return Fraction(p**(k+1)-1,(p-1)*p**k)
    atoms=dict(rows);assert len(atoms)==len(rows) and sum(k%2 for p,k in rows)==1
    S=prod((p**(k+1)-1)//(p-1) for p,k in rows)
    for z in forced:
        assert z not in atoms and prime(z) and S%z==0;atoms[z]=2
    base=prod(I(p,k) for p,k in atoms.items());assert base<=2
    return tuple(z for z in range(3,cap+1,2) if z not in atoms and prime(z) and base*I(z,2)>2)
