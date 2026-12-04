"""Cold replay of additional first-fiber forests for canonical (19,18)."""
import argparse
from functools import cache
import gzip
from hashlib import sha256
import json
from math import gcd, prod
from fractions import Fraction
from pathlib import Path
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path[:0] = [str(RESEARCH / sub) for sub in (
    'ProofTreeV22', 'Nov25/Compose', 'Dec04Frontier2400/LowKeys',
    'P7I00007/H2Next')]
import Compose
from BigPrime import certify_ecpp, load_registry, prime64
from Exhaustive import replay as exhaustive_forest
from Prepare import domain

B = 10**2400
Q = 109912203092239643840221
OPEN_BEFORE = (1, 2, 4, 5, 6, 8, 9)
CERTIFIED = (4, 5, 6, 8, 9)
DIGESTS = {
    '2-E5': '67afc4334f623293f53e88811d35e36b7a95abd56207e1dd25e8d337bf16b6f4',
    '4': '4faf9cd1cfc3518a6a97ee64ca35265f89912b07e52677930f37c6c90316d3db',
    '5': '608799968c9ced568258f54d07619cd7047b50d82da5b83bf63ce59a0b7dd4e7',
    '6': 'ebeb8061a26ba0a50fa6f5983ab133f3bb0a6b968ac8c4776db2a8751f9eb2e7',
    '8': 'd21997241a2cae07d0aaeb462815802f561980bd13fd33062fbac5a582bc18e3',
    '9': '06a799a4e8104522e45328971536b51ffff0deec0daede73c2ec566c5ea9d69f',
}


def sigma(z, e):
    return (z**(e+1)-1)//(z-1)


def abundancy(z, e):
    return Fraction(sigma(z, e), z**e)


def minexp(z, c, fixed_euler):
    even = c+c%2
    return even if fixed_euler or z%4 != 1 else min(even, c+(1-c)%4)


def verify_forest(path, t, euler5=False):
    raw = path.read_bytes()
    digest = sha256(raw).hexdigest()
    assert digest == DIGESTS['2-E5' if euler5 else str(t)]
    book = json.loads(gzip.decompress(raw))
    assert set(book) == {'ec', 'pock', 'edges', 'roots', 'bad', 't', 'head'}
    assert book['t'] == t
    ec = book['ec']
    pk = book['pock']
    assert not set(ec) & set(pk)

    pivot_registry = load_registry(RESEARCH / 'Dec04Frontier2400/LowKeys/Registry.json')

    @cache
    def prime(n):
        assert type(n) is int and n >= 2
        if n == Q:
            return pivot_registry(n)
        if n < 2**64:
            return prime64(n)
        z = str(n)
        if z in ec:
            return certify_ecpp(n, ec[z])
        factors = pk[z]
        assert factors and type(factors) is list
        seen = set()
        F = 1
        for p, e, a in factors:
            assert type(p) is type(e) is type(a) is int and 1 < p < n and p not in seen
            assert 1 <= e <= n.bit_length() and 1 < a < n and prime(p)
            assert pow(a, n-1, n) == 1 and gcd(pow(a, (n-1)//p, n)-1, n) == 1
            seen.add(p)
            F *= p**e
        assert (n-1)%F == 0 and F*F > n
        return True

    assert prime(19) and prime(Q) and sigma(19, 18) == Q
    roots, edges, bad, head = (book[k] for k in ('roots', 'edges', 'bad', 'head'))
    rows = [(19,18),(Q,t)]
    if euler5:
        # Cover the entire 5-present branch; derive the extra exact rows.
        assert t == 2
        compulsory = (3,13,157,183361)
        assert all(prime(z) for z in (5,*compulsory)) and sigma(Q,t)%prod(compulsory) == 0
        j = prod(abundancy(z,e) for z,e in rows)
        assert j*abundancy(5,2)*prod(abundancy(z,minexp(z,1,False)) for z in compulsory) > 2
        assert j*abundancy(5,1)*abundancy(3,4)*prod(abundancy(z,2) for z in compulsory[1:]) > 2
        rows += [(5,1),(3,2)]
    x = prod(z**e for z,e in rows)
    odd = prod(sigma(z,e)//(1+e%2) for z,e in rows)
    d = odd
    for z,e in rows:
        assert d%z**(e+1) != 0
        d //= gcd(d,z**e)
    assert list(Compose.ORDER[:Compose.ORDER.index(19)]) == []
    s = Compose.State(rows, absent=bad)
    assert not s.conflict and s.X == x and s.D == d and tuple(bad) == s.bad
    assert all(d%z == 0 and prime(z) for z in roots)
    lower = prod(abundancy(z,e) for z,e in rows)
    lower *= prod(abundancy(z, minexp(z, Compose.valuation(d, z), s.fixed_euler)) for z in roots)
    assert lower <= 2
    # Every banned prime separately gives strict overabundance with just the
    # fixed prefix and forced roots; no conditional bans go unchecked.
    assert len(bad) == len(set(bad)) and all(z not in (set(s.rows)|set(roots)) and prime(z) and
        lower*abundancy(z, minexp(z, 1, s.fixed_euler)) > 2 for z in bad)
    Compose.validate_forest(s, roots, edges, head, prime)
    parent = dict(edges)
    assert len(parent) == len(edges) and len(set(roots)) == len(roots)
    assert not set(roots) & set(parent)
    for z in set(roots) | set(parent):
        seen = set()
        assert z not in {2,*s.rows,*bad} and prime(z)
        assert z in roots or d%z != 0
        while z not in roots:
            assert z not in seen
            seen.add(z)
            z = parent[z]
    one, _ = Compose.Forest(s, roots, edges, head).lower()
    # The frozen exhaustive checker treats Euler as optional across the forest;
    # when the Euler component is fixed, an optional Euler here is a relaxation.
    # Supply the fixed-Euler adaptation instead, for a matching parity budget.
    two = independent_forest(s, roots, edges)
    assert one > B and two > B
    print(json.dumps({'t': t, 'scope': '5_present' if euler5 else 'whole_fiber',
                      'PROVED': True, 'sha256': digest,
                      'roots': len(roots), 'edges': len(edges),
                      'bans': bad, 'compose_bits': one.bit_length(),
                      'compose_strict_scaled_floor': (one//B if one < 10**9*B else '>=1000000000'),
                      'independent_gt_B': two > B}), flush=True)


def independent_forest(s, roots, edges):
    if not s.fixed_euler:
        return exhaustive_forest(SimpleNamespace(rows=s.rows, X=s.X, D=s.D, bad=s.bad), roots, edges)
    # For an occupied Euler slot only the all-even exact recurrence is needed.
    U = prod(s.rows)*prod(roots)*prod(p for p, _ in edges)*s.D
    kids = {z: [] for z in set(roots) | {p for p, _ in edges}}
    for p, z in edges:
        kids[z].append(p)
    banned = prod(s.bad)

    def valuation(n, p):
        k = 0
        while n%p == 0:
            n //= p
            k += 1
        return k

    @cache
    def price(z, need):
        p = z**(need+need%2)
        best = B+1
        while p < best:
            out = (z*p-1)//(z-1)
            if gcd(out, banned) == 1:
                unpaid = out
                while (g := gcd(unpaid, U)) > 1:
                    unpaid //= g
                value = p*unpaid
                for q in kids[z]:
                    if (v := valuation(out, q)):
                        value *= price(q, v)
                    if value >= best:
                        break
                best = min(best, value)
            p *= z*z
        return best

    x = s.X
    d = s.D
    for z in roots:
        c = valuation(s.D, z)
        d //= z**c
        x = min(B+1, x*price(z, c))
    return min(B+1, x*d)


def main():
    if not __debug__:
        raise RuntimeError('assertions are required')
    assert sigma(19, 18) == Q and load_registry(RESEARCH / 'Dec04Frontier2400/LowKeys/Registry.json')(Q)
    live, tail = domain(19, Q)
    independent = []
    for t in range(1, 10):
        x = 19**18 * Q**t
        s = Q * sigma(Q, t)
        odd = s//(1+t%2)
        if (t%2 == 0 or Q%4 == t%4 == 1) and s <= 2*x and odd%19**19 and odd%Q**(t+1) and x*(odd//gcd(x, odd)) <= B:
            independent.append(t)
    assert tail == 104 and tuple(t for t in live if t <= 9) == tuple(independent) == OPEN_BEFORE
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--only', choices=[*map(str,CERTIFIED),'2-E5'], nargs='+')
    opts = cli.parse_args()
    if opts.only is None or '2-E5' in opts.only:
        verify_forest(HERE / 'P19f2-E5.forest.json.gz', 2, euler5=True)
    for t in CERTIFIED:
        if opts.only is None or str(t) in opts.only:
            verify_forest(HERE / f'P19f{t}.forest.json.gz', t)
    if opts.only is None:
        print(json.dumps({'newly_closed': CERTIFIED, 'OPEN_t_le_9': sorted(set(OPEN_BEFORE)-set(CERTIFIED)),
                          'necessary_in_open_t2': '5 absent'}))


if __name__ == '__main__':
    main()
