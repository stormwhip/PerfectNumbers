"""Discover ordinary split witnesses for NearOrigin31; requires SymPy."""
import argparse
from fractions import Fraction
from functools import cache
import json
from math import gcd, prod
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import NearOrigin31 as n
from sympy import factorint


@cache
def priceable(r, minimum=2):
    try:
        return n.net(r, minimum)[0]
    except AssertionError:
        # A genuinely cheaper line such as 5^2 can have negative net log
        # cost. Leave any such owner in the remaining bank, not in our forest.
        return None


@cache
def candidate_factors(value):
    return tuple(sorted(int(p) for p in factorint(value, limit=3000) if p < 2**64 and n.prime(int(p))))


def candidate(q, coords):
    def ok(r):
        return r>2 and r!=q and r not in n.REFUNDS and gcd(r,n.X*n.D*n.BANS)==1
    sig_factors = set().union(*(candidate_factors(z) for z in (q+1,q*q+q+1,q*q-q+1)))
    roots = sorted(r for r in sig_factors if ok(r) and priceable(r) is not None)
    w = prod((priceable(r) for r in roots),start=Fraction(1))
    if n.passes(q,coords,w):
        return [roots,[]]
    used = set(roots)
    splits = []
    for r in sorted(roots,reverse=True):
        z = r*r+r+1
        children = []
        a = priceable(r)
        b = priceable(r,4)
        if b is None:
            continue
        if gcd(z,n.BANS)==1:
            children = [s for s in candidate_factors(z) if ok(s) and s not in used and priceable(s) is not None]
            m = n.P**n.value(z,n.P) * n.S**n.value(z,n.S)
            b = min(b,Fraction(r**40,m**39)*prod(n.net(s,2)[0] for s in children))
        if b > a:
            used.update(children)
            splits.append([r,children])
            w *= b/a
            if n.passes(q,coords,w):
                return [roots,splits]
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lo',type=int)
    parser.add_argument('hi',type=int)
    parser.add_argument('out',type=Path)
    args = parser.parse_args()
    qualified = n.scope(args.lo,args.hi)
    rows = {}
    for num,(q,coords) in enumerate(qualified.items(),1):
        if q not in n.PRIOR:
            hit = candidate(q,coords)
            if hit is not None:
                rows[str(q)] = hit
        if num % 200 == 0:
            print(f'{num}/{len(qualified)} {len(rows)} hits',flush=True)
    args.out.write_text(json.dumps({'lo':args.lo,'hi':args.hi,'pairs':rows},separators=(',',':'))+'\n',encoding='ascii')
    print(n.replay(args.out))


if __name__ == '__main__':
    main()
