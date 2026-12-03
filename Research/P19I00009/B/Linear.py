"""Exact linear-Euler refund with stripped cyclotomic cofactors and CRT."""
from fractions import Fraction
from functools import cache
from itertools import product
from math import gcd, lcm, prod
from Domain import E, R, O
import ManyTargets as V


@cache
def divisors(n):
    return tuple(d for d in range(1,n+1) if n%d==0)

@cache
def part(r,d):
    z=r**d-1
    for a in divisors(d)[:-1]:
        v=part(r,a)
        assert z%v==0
        z//=v
    return z


def crt(a,m,b,n):
    g=gcd(m,n)
    if (b-a)%g:
        return None
    return (a+m*((b-a)//g*pow(m//g,-1,n//g)%(n//g)))%lcm(m,n)


def cost(rows, targets, hints):
    X, out, D=E.state(rows)
    z=V.cost(rows,targets,hints,details=True)
    if z is None:
        return None
    raw,worst,ordinary,_,gaps=z
    if any(e%2 for e in rows.values()):
        return raw,raw
    bank=set(rows)|ordinary.keys()|{2}
    blocks=[]
    exceptions=set()
    for r,e in rows.items():
        for d in divisors(e+1)[1:]:
            Z=part(r,d)
            for p in bank:
                while Z%p==0:
                    Z//=p
            if Z>1:
                for q in divisors(d)[1:]:
                    if q%4==1 and Z%q==0 and D%q==0 and D%(q*q)!=0 and O.owner_registry()(q):
                        exceptions.add(q)
                blocks.append((Z,lcm(4,d)))
    ext=R.B//(X*D*prod(p for p in ordinary if R.C.valuation(D,p)%2))
    Y=prod(p**g for p,g in zip(targets,gaps))
    ref=Fraction(1)
    top=max([1,*ordinary.values()])
    for js in product(*(range(g+1) for g in gaps)):
        M=prod(p**j for p,j in zip(targets,js))
        q0=max(3,2*M-1)
        single=Fraction(M*M,q0)
        if single<=ref:
            continue
        if q0<=ext:
            ref=max(ref,min(single,Fraction(3*M*M*(Y//M),2*q0*q0)*top))
        for q in exceptions:
            if (q+1)%M==0:
                ref=max(ref,Fraction(M*M,q))
        for Z,A in blocks:
            if Z<q0:
                continue
            typ=lcm(M,A)
            q=crt(-1,M,1,A)
            c=crt(-Z,M,Z,A)
            if q is None or c is None:
                continue
            # q=1 or small composite is only a lower bound; advance to the
            # first representative at least 5 with q≡1 mod 4.
            q=q+max(0,(5-q+typ-1)//typ)*typ
            c=c or typ
            if q*c<=Z:
                ref=max(ref,Fraction(M*M,q))
    return raw/worst,raw/ref
