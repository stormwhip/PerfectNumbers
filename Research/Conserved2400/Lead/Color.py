"""Integer verification of a support-coloured cut; no factorisation of root outputs."""
from fractions import Fraction
from functools import cache
from math import prod, gcd, isqrt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
B = 10**2400


def possible(n):
    # Only discard proved composites (or non-positive/even representatives).
    return n >= 3 and n % 2 and all(n == d or n % d for d in range(3, 100, 2)) and pow(2,n-1,n) == 1


@cache
def loss(e):
    m=7; roots=[2,4]; book={}
    for b in range(1,e+1):
        for r in roots:
            # No other representative in this class strictly below the modulus.
            if r % 3 == 2 and r != 19 and possible(r):
                book[r]=max(book.get(r,1),Fraction(m,r))
        m*=7;roots=[pow(r,7,m) for r in roots]
    return prod(book.values(),start=Fraction(1))


def positive_loss(e,k,w):
    """A positive colour order-one ordinary supplier pays k-w input shares.
    Marginal steps are independently subsidized at most once per true base.
    """
    a=k-w; c=2*k+w
    assert 0<a<=k
    # Past this endpoint even the first unit pays the whole tariff.
    hi=1
    while hi**(6*a)<7**c: hi*=2
    # We only use weights for which a simple finite screen is cheap.
    if hi>2_000_000: return None
    D=Fraction(1)
    for p in range(43,hi+1,42):
        if not possible(p):continue
        best=Fraction(1);j=1
        while p**(a*(7**j-1))<7**(c*j):
            best=max(best,Fraction(7**(c*j),p**(a*(7**j-1))));j+=1
        D*=best
    return D


def scan():
    frontier=json.loads((ROOT/'JointFrontier2400/OpenFrontier.json').read_text('utf8'))
    rows=[]
    for e in frontier['ByRoot']['7']['Keys']:
        R=loss(e); best={}
        for k,w in [(1,0),(4,3),(5,4),(6,5),(7,6),(8,7),(9,8),(10,9),(11,10),(12,11),(13,12),(14,13),(15,14),(16,15)]:
            a=k-w;c=2*k+w
            # Non-positive-colour order-one bases >=29; length shift of cubic rows.
            assert 29**(6*k)>=7**c and 5**(18*k)>=7**c
            D=positive_loss(e,k,w)
            if D is None:continue
            D*=R**(2*(k+w))
            # Euler is positive-colour. At s=0, q>=5 suffices.
            # The ratio strictly decreases thereafter (Q(s+1)/Q(s)<8 for s>=1).
            end=next((s-1 for s in range(e+1) if 7**(e*k+(e-s)*c)*max(5,2*7**s-1)**a*D.denominator<=B**k*D.numerator),e)
            if not best or end>best['end']:best={'end':end,'k':k,'w':w}
        rows.append([e,best]);print(e,best,flush=True)
    return rows

if __name__=='__main__':
    assert __debug__;scan()
