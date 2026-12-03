"""Exact inert receiver / common Euler-return lock. No discovery dependencies."""
from __future__ import annotations

import json
from functools import cache
from math import gcd, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
R1930 = RESEARCH / 'Dec04Frontier2400/Root1930'
sys.path.insert(0, str(RESEARCH / 'ProofTreeV22'))
from BigPrime import PrimeRegistry, load_registry, prime64

BOUND = 10**2400
T = (19**31 - 1)//18
SECOND = {2: 1517447385988826624856071573502814124388188817307601190223067900871037679977,
          12: 130027, 18: 42409}
ANCHOR = 43534329360652033


def vp(n, p):
    e = 0
    while n % p == 0:
        n //= p
        e += 1
    return e


def sigma(p, e):
    return (p**(e+1)-1)//(p-1)


def odd(n):
    return n//(n & -n)


@cache
def length_cap(cap):
    """All nonfixed lengths are at most this, since every base is >=3."""
    lo, hi = 0, cap.bit_length()
    while lo + 1 < hi:
        m = (lo + hi)//2
        if 3**m <= cap:
            lo = m
        else:
            hi = m
    return lo + 1


def inert(r, lim):
    # A nontrivial ordinary order has a prime odd divisor <= lim.
    # Checking all odd integers works without factoring r-1.
    return r > lim and all((r-1) % d for d in range(3, lim+1, 2))


def arithmetic(rows):
    assert __debug__ and rows.get(19) == 30 and rows.get(T) in SECOND
    assert rows.get(SECOND[rows[T]], 0) > 0
    assert all(isinstance(p, int) and p >= 3 and p % 2 and isinstance(e, int) and e > 0 for p,e in rows.items())
    eu = [(p,e) for p,e in rows.items() if e % 2]
    X = prod(p**e for p,e in rows.items()); blocks = [sigma(p,e) for p,e in rows.items()]
    S = prod(blocks); O = odd(S); D = O//gcd(O, X)
    if (len(eu)>1 or any(p%4 != 1 or e%4 != 1 for p,e in eu) or
            X*D>BOUND or S>2*X or any(vp(O,p)>e for p,e in rows.items())):
        return None
    return X, blocks, O, D, eu


def check(rows, witnesses, prime):
    assert isinstance(witnesses, (set, list, tuple)) and len(set(witnesses)) == len(witnesses)
    assert all(prime(p) for p in rows) and all(prime(p) for p in witnesses)
    data = arithmetic(rows)
    if data is None:
        return {'closed': True, 'reason': 'exact-state contradiction'}
    X, blocks, O, D, eu = data
    lim = length_cap(BOUND//X)
    for r in witnesses:
        assert inert(r, lim)
        assert (vp(O,r) != rows[r]) if r in rows else (vp(D,r) % 2 == 1)
    fixed = set(rows).intersection(witnesses)
    if eu:
        return {'closed': bool(witnesses), 'reason': 'Euler already fixed', 'length_cap': lim}
    others = set(witnesses)-fixed
    # If an inert mandatory prime itself occupies the sole Euler slot, its exact
    # exponent is the fixed incoming exponent. Ordinary rows cannot add to it.
    for q in sorted(others):
        a = vp(D,q)
        if q % 4 != 1 or a % 4 != 1:
            continue
        rturn = odd(sigma(q,a))
        if any(vp(O*rturn,p) != rows[p] for p in fixed):
            continue
        if any(vp(D*rturn,r) % 2 for r in others-{q}):
            continue
        if any(vp(O*rturn,p) > e for p,e in rows.items()):
            continue
        if X*D*prod(others-{q}) <= BOUND:
            return {'closed': False, 'reason': 'possible named Euler', 'q': str(q), 'length_cap': lim}
    # If q is not an inert witness, it must send each required inert return
    # through order 2. For a fixed target its depth is exact since r>lim.
    M = prod(r**(rows[r]-vp(O,r)) for r in fixed)*prod(others)
    paid = X*D*prod(others)  # one extra factor for each odd incoming ordinary receiver
    if paid > BOUND:
        return {'closed': True, 'reason': 'odd topup', 'length_cap': lim}
    q0 = max(3, 2*M-1)
    modulus = 4*M; residue = 2*M-1  # self-inverse mod 4M, also at M=1
    # Every odd-prime divisor q of D appears in one exact source block.
    internal = [j for j,z in enumerate(blocks) if q0*((z*residue)%modulus or modulus) <= z]
    # An exterior q also has an ordinary emitter outside the fixed rows.
    # q < 3*s^h/2 and q^a*s^h*X | N give this separate bound without D.
    exterior = paid*q0 <= BOUND and 2*X*q0*q0 < 3*BOUND
    return {'closed': not (internal or exterior), 'reason': 'unnamed Euler CRT/size',
            'length_cap': lim, 'internal': internal, 'exterior': exterior, 'modulus_digits': len(str(modulus))}


def scope(f, h, a=None, b=None, i=None):
    rows = {19:30,T:f,SECOND[f]:h}
    if a is not None:
        assert (f,h)==(2,6) and b is not None
        rows[ANCHOR]=a; rows[{2:719850697,16:187304926621,22:47}[a]]=b
    if i is not None:
        assert a==16
        rows[137]=i
    return rows


def verify(path):
    pack = json.loads(path.read_bytes()); book = pack['ecpp']
    base = load_registry(R1930/'Registry.json'); used = set()
    @cache
    def prime(q):
        if q<2**64:
            return prime64(q)
        if base(q):
            return True
        s = str(q)
        assert s in book and PrimeRegistry({s:book[s]})(q)
        used.add(s)
        return True
    seen=set()
    for row in pack['rows']:
        key=tuple(row['scope']); assert key not in seen; seen.add(key)
        r=check(scope(*key), list(map(int,row['witnesses'])), prime)
        assert r['closed'], (key,r)
        print(json.dumps({'scope':key,**r}), flush=True)
    assert seen and used==set(book)


if __name__=='__main__':
    assert len(sys.argv)==2
    verify(Path(sys.argv[1]))
