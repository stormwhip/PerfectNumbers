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
    '1-P35': 'c686cb860f21927ace0be928e62e228f632e9d6519b05c18655445b909aa3fdb',
    '2-E5': '67afc4334f623293f53e88811d35e36b7a95abd56207e1dd25e8d337bf16b6f4',
    '2-P7H3': 'ef7d9754b132d9bcd319f0bd1e8419869b28206a412b79b831bce98c0ab1f24c',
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


def verify_forest(path, t, branch='whole_fiber'):
    raw = path.read_bytes()
    digest = sha256(raw).hexdigest()
    tag = {'5_present':'2-E5','3_and_5_present':'1-P35','7_present_v3_ge_4':'2-P7H3'}.get(branch,str(t))
    if path.resolve().parent == HERE:
        assert digest == DIGESTS[tag]
    else:
        assert branch == 'whole_fiber'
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
    present, low, assumed_absent = [], {}, set()
    if branch == '5_present':
        # Cover the entire 5-present branch; derive the extra exact rows.
        assert t == 2
        compulsory = (3,13,157,183361)
        assert all(prime(z) for z in (5,*compulsory)) and sigma(Q,t)%prod(compulsory) == 0
        j = prod(abundancy(z,e) for z,e in rows)
        assert j*abundancy(5,2)*prod(abundancy(z,minexp(z,1,False)) for z in compulsory) > 2
        assert j*abundancy(5,1)*abundancy(3,4)*prod(abundancy(z,2) for z in compulsory[1:]) > 2
        rows += [(5,1),(3,2)]
    elif branch == '3_and_5_present':
        assert t == 1
        r, v = 3262949, 16842464147039939
        assert all(prime(z) for z in (3,5,11,13,31,r,v)) and sigma(Q,1) == 2*r*v
        present = [3,5]
        low = {3:6,5:6}
        j = prod(abundancy(z,e) for z,e in rows) * abundancy(r,2)*abundancy(v,2)
        k = j*abundancy(3,2)*abundancy(5,2)
        assert k*abundancy(13,2) > 2 and sigma(3,2) == 13
        assert k*abundancy(11,2) > 2 and sigma(3,4)%11 == 0 and sigma(5,4)%11 == 0
        assert j*abundancy(3,6)*abundancy(5,2)*abundancy(31,2) > 2 and sigma(5,2) == 31
    elif branch == '7_present_v3_ge_4':
        assert t == 2 and prime(3) and prime(7)
        assert sigma(Q,t)%3 == 0
        present, low, assumed_absent = [7], {3:4}, {5}
    else:
        assert branch == 'whole_fiber'
    x = prod(z**e for z,e in rows)
    odd = prod(sigma(z,e)//(1+e%2) for z,e in rows)
    d = odd
    for z,e in rows:
        assert d%z**(e+1) != 0
        d //= gcd(d,z**e)
    assert list(Compose.ORDER[:Compose.ORDER.index(19)]) == []
    s = Compose.State(rows, absent=bad, present=present, lo=low)
    assert not s.conflict and s.X == x and s.D == d and tuple(bad) == s.bad
    assert set(present) <= set(roots) and all((d%z == 0 or z in present) and prime(z) for z in roots)
    lower = prod(abundancy(z,e) for z,e in rows)
    lower *= prod(abundancy(z, minexp(z, max(1, low.get(z,0), Compose.valuation(d,z)), s.fixed_euler)) for z in roots)
    assert lower <= 2
    # Every banned prime separately gives strict overabundance with just the
    # fixed prefix and forced roots; no conditional bans go unchecked.
    assert assumed_absent <= set(bad) and len(bad) == len(set(bad))
    assert all(z not in (set(s.rows)|set(roots)) and prime(z) for z in bad)
    assert all(lower*abundancy(z, minexp(z, 1, s.fixed_euler)) > 2
               for z in set(bad)-assumed_absent)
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
    print(json.dumps({'t': t, 'scope': branch,
                      'PROVED': True, 'sha256': digest,
                      'roots': len(roots), 'edges': len(edges),
                      'bans': bad, 'compose_bits': one.bit_length(),
                      'compose_strict_scaled_floor': (one//B if one < 10**9*B else '>=1000000000'),
                      'independent_gt_B': two > B}), flush=True)


def independent_forest(s, roots, edges):
    if not s.fixed_euler and not s.lo and not s.present:
        return exhaustive_forest(SimpleNamespace(rows=s.rows, X=s.X, D=s.D, bad=s.bad), roots, edges)
    # An all-even state is enough after the Euler slot is fixed; otherwise
    # carry an independent two-way parity-budget recurrence, with no head cap.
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

    cap = B+1

    @cache
    def can_euler(z):
        return not s.fixed_euler and (z%4 == 1 or any(can_euler(q) for q in kids[z]))

    def join(a,b):
        return min(cap,a[0]*b[0]), min(cap,a[0]*b[1],a[1]*b[0])

    @cache
    def price(z, need):
        best = (cap,cap)
        for mode, step in ((0,2),(1,4)):
            if mode and (s.fixed_euler or z%4 != 1):
                continue
            p = z**(need+(mode-need)%step)
            ratio = z**step
            can_child_euler = any(can_euler(q) for q in kids[z])
            while p < (best[1] if mode else max(best) if can_child_euler else best[0]):
                out = (z*p-1)//(z-1)
                if gcd(out,banned) == 1:
                    unpaid = out//(1+mode)
                    while (g := gcd(unpaid,U)) > 1:
                        unpaid //= g
                    value = min(cap,p*unpaid)
                    options = (cap,value) if mode else (value,cap)
                    for q in kids[z]:
                        if (v := valuation(out,q)):
                            options = join(options,price(q,v))
                    best = min(best[0],options[0]), min(best[1],options[1])
                p *= ratio
        return best

    x = (s.X,cap)
    d = s.D
    for z in roots:
        c = valuation(s.D,z)
        d //= z**c
        x = join(x,price(z,max(1,c,s.lo.get(z,0))))
    return min(cap,min(x)*d)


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
    cli.add_argument('--only', choices=[*map(str,CERTIFIED),'2-E5','1-P35','2-P7H3'], nargs='+')
    opts = cli.parse_args()
    if opts.only is None or '1-P35' in opts.only:
        verify_forest(HERE / 'P19f1-P35.forest.json.gz', 1, branch='3_and_5_present')
    if opts.only is None or '2-E5' in opts.only:
        verify_forest(HERE / 'P19f2-E5.forest.json.gz', 2, branch='5_present')
    if opts.only is None or '2-P7H3' in opts.only:
        verify_forest(HERE / 'P19f2-P7H3.forest.json.gz', 2, branch='7_present_v3_ge_4')
    for t in CERTIFIED:
        if opts.only is None or str(t) in opts.only:
            verify_forest(HERE / f'P19f{t}.forest.json.gz', t)
    if opts.only is None:
        print(json.dumps({'newly_closed': CERTIFIED, 'OPEN_t_le_9': sorted(set(OPEN_BEFORE)-set(CERTIFIED)),
                          'necessary_in_open_t1': '3 and 5 cannot both divide N',
                          'necessary_in_open_t2': '5 absent, and 7 present implies v3=2'}))


if __name__ == '__main__':
    main()
