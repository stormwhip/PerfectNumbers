"""Census and replay the previously skipped q=2 mod 3 fifth Euler near band.

Uses the published 1/8 internal reserve theorem, not the old near census.
Discovery is optional (SymPy); cold replay verifies every named prime and edge.
"""
from collections import Counter
from fractions import Fraction
from functools import cache
import argparse
import gzip
import json
from math import gcd, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
sys.path[:0] = [str(RESEARCH/'Dec02Frontier2400'),str(RESEARCH/'DualKeyBreakthrough2400/Theory')]
from VerifyOrigin61 import B, D, P, S, X, Y, prime, value
from FastOriginNet import net
from ReserveGrid import improved, getk

BANS = 7*11*19
REFUNDS = {138902479, 104638903, 14716545665249, 325315045204823183}
PRIOR = {1289,5153,7001,7757}
LOW, HIGH = 1000, 10**7


def sig(q):
    return (q+1)*(q*q+q+1)*(q*q-q+1)


def scope(lo=LOW, hi=HIGH):
    if not (LOW <= lo <= hi <= HIGH):
        raise ValueError('invalid near sub-band')
    if [r for r in range(1,7) if sig(r)%7] != [1]:
        raise ValueError('modulo 7 reduction failed')
    # 29 modulo 84 simultaneously expresses q=1 (mod 28), q=2 (mod 3).
    out = {}
    for q in range(lo+1+(28-lo)%84,hi+1,84):
        if gcd(q*(q+1), BANS*P*S) != 1 or not prime(q):
            continue
        z = sig(q)
        if gcd(z,BANS) != 1:
            continue
        if gcd(X*D,q) != 1 or q in REFUNDS:
            raise ValueError(f'near-band exterior premise failed at {q}')
        i,j = value(z,P),value(z,S)
        if not (0 <= i <= 268 and 0 <= j <= 101):
            raise ValueError(f'near-band unsupported return at {q}')
        out[q] = (i,j)
    return out


@cache
def bank():
    return improved()


@cache
def mass(i,j):
    k = (getk(bank(),268-i,101-j)+15)//16
    return X**40 * D**5 * (Y//(P**i*S**j))**78, B**40 * 2**(2*k)


def passes(q, coord, w):
    n,d = mass(*coord)
    return n*q**200*w.numerator**2 > d*w.denominator**2


def prices(q, roots, splits):
    seen = REFUNDS | {q}

    def fresh(values, source):
        if type(values) is not list:
            raise ValueError('owner list malformed')
        for r in values:
            if type(r) is not int or not 2 < r < 2**64 or r in seen or gcd(r,X*D*BANS)!=1 or not prime(r):
                raise ValueError(f'repeated or inadmissible prime {r}')
            seen.add(r)
        if source % prod(values):
            raise ValueError('owner not forced by its parent output')

    fresh(roots,sig(q))
    weight = prod((net(r,2)[0] for r in roots),start=Fraction(1))
    selected = set()
    if type(splits) is not list:
        raise ValueError('split list malformed')
    for r, children in splits:
        if type(r) is not int or r not in roots or r in selected:
            raise ValueError('duplicate or unknown split owner')
        selected.add(r)
        z = r*r+r+1
        branch = net(r,4)[0]
        if gcd(z,BANS)==1:
            fresh(children,z)
            m = P**value(z,P)*S**value(z,S)
            branch = min(branch,Fraction(r**40,m**39)*prod(net(s,2)[0] for s in children))
        elif children:
            raise ValueError('banned square branch may not charge children')
        weight *= branch/net(r,2)[0]
    return weight


def unique_object(pairs):
    dst = dict(pairs)
    if len(dst)!=len(pairs):
        raise ValueError('duplicate JSON key')
    return dst


def replay(path):
    if not __debug__:
        raise ValueError('the inherited price kernel requires assertions')
    raw = gzip.decompress(path.read_bytes()) if path.suffix == '.gz' else path.read_bytes()
    data = json.loads(raw,object_pairs_hook=unique_object)
    if set(data)!= {'lo','hi','pairs'} or not all(type(data[k]) is int for k in ('lo','hi')):
        raise ValueError('invalid receipt schema')
    qualified = scope(data['lo'],data['hi'])
    hits = Counter()
    for key,(roots,splits) in data['pairs'].items():
        q = int(key)
        if str(q)!=key or q not in qualified or q in PRIOR:
            raise ValueError(f'pair outside new scope: {key}')
        if not passes(q,qualified[q],prices(q,roots,splits)):
            raise ValueError(f'non-strict certificate at {q}')
        hits[qualified[q]] += 1
    counts = Counter(qualified.values())
    overlap = Counter(qualified[q] for q in PRIOR if q in qualified)
    return {'eligible':len(qualified),'prior':sum(overlap.values()),'new':sum(hits.values()),
            'remaining':len(qualified)-sum(overlap.values())-sum(hits.values()),
            'byActualReturn':{f'{i},{j}': [counts[i,j],overlap[i,j],hits[i,j]] for i,j in sorted(counts)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('receipt',type=Path,nargs='?')
    args = parser.parse_args()
    if not __debug__:
        raise ValueError('the inherited price kernel requires assertions')
    if args.receipt:
        print(json.dumps(replay(args.receipt),sort_keys=True))
    else:
        q = scope()
        print(len(q), sorted(Counter(q.values()).items()),len(PRIOR & q.keys()))


if __name__ == '__main__':
    main()
