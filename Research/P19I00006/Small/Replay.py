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

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path[:0] = [str(RESEARCH / sub) for sub in (
    'ProofTreeV22', 'Nov25/Compose', 'Dec04Frontier2400/LowKeys')]
import Compose
from BigPrime import certify_ecpp, load_registry, prime64
from Prepare import domain

B = 10**2400
Q = 109912203092239643840221
S2 = 10760206295810970254814774980512127221
OPEN_BEFORE = (1, 2, 4, 5, 6, 8, 9)
DIRECT = (4, 5, 6, 8, 9)
CERTIFIED = (2, *DIRECT)
DIGESTS = {
    '1-P35': 'c686cb860f21927ace0be928e62e228f632e9d6519b05c18655445b909aa3fdb',
    '1-N35S22': '8f6887aff3f24a8cc092884ed7b0faff4da0b49bd8467e90ba589d71bb6426f6',
    '2-E5': '67afc4334f623293f53e88811d35e36b7a95abd56207e1dd25e8d337bf16b6f4',
    '2-P7H3': 'ef7d9754b132d9bcd319f0bd1e8419869b28206a412b79b831bce98c0ab1f24c',
    '2-P7V157': '0522902bbee69c07ae7997fedb340e46c5491a51dd0ae0c1094a6565bed8d9e0',
    '2-P7VS2': '5df0d49af0d6a2953bfe47d00b7a4fdc04a8bb1d3e5ec76f7aad2a726d469ce3',
    '2-E7S26': '427d0ee26b3971f51f92cd25c9847599a159a1ab219f7bd379f627930b39df7e',
    '2-E7SAT3': '94c96536eff2b770bfaeff78148c970fee6ee4159670b2fafe859f31ff71fa22',
    '2-H7S26': '6d33cf0945d02c39c87e99b281374778612479d17c3b328d5ad2e430bf0ee1e1',
    '2-H7S22': '5733b85b8de34b5279652028fc246ab50b736fe8af805f6f13e8c46bd688b9f4',
    '2-H7H8': '9dbcd480c63ba32c6a8d27438662ca9f42b97ec24b9e8576e3f53e7bf3142e93',
    '2-N57E3': 'ebec1790cd18fe4de2289da0b3ae06488e4dfce1cbaebebf4c39b84fe89a0282',
    '2-N57H3': '982e3abc87bc6022ae069dc16db5cd04a7a358572f062be74874c98a7d23227b',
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
    tag = {'5_present':'2-E5','3_and_5_present':'1-P35','7_present_v3_ge_4':'2-P7H3',
           '7_present_v3_2_v157_1':'2-P7V157', '7_present_v3_2_vS2_1':'2-P7VS2',
           'v7_2_v3_2_vS2_6':'2-E7S26','v7_ge_4_v3_2_vS2_6':'2-H7S26',
           'v7_2_v3_2_saturated3':'2-E7SAT3','v7_ge_4_v3_2_vS2_2':'2-H7S22',
           'v7_ge_4_v3_2_vS2_ge_8':'2-H7H8',
           'not5not7_v3_2':'2-N57E3','not5not7_v3_ge_4':'2-N57H3',
           'neither_3_nor_5_vsat_22':'1-N35S22'}.get(branch,str(t))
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
    present, low, assumed_absent, saturated = [], {}, set(), ()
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
    elif branch in ('7_present_v3_2_v157_1','7_present_v3_2_vS2_1'):
        sat = 157 if branch == '7_present_v3_2_v157_1' else S2
        assert t == 2 and all(prime(z) for z in (3,7,sat)) and sigma(Q,t)%(3*sat) == 0
        rows += [(3,2),(sat,1)]
        present, assumed_absent = [7], {5}
    elif branch in ('v7_2_v3_2_vS2_6','v7_ge_4_v3_2_vS2_6'):
        assert t == 2 and all(prime(z) for z in (3,7,157,S2)) and sigma(Q,t)%(3*157*S2) == 0
        # Subcells after v157=1 is separately excluded under the same parents.
        rows += [(3,2),(S2,6)]
        low, assumed_absent = {157:2}, {5}
        if branch == 'v7_2_v3_2_vS2_6':
            rows += [(7,2)]
        else:
            present = [7]
            low[7] = 4
    elif branch == 'v7_ge_4_v3_2_vS2_2':
        assert t == 2 and all(prime(z) for z in (3,7,157,S2)) and sigma(Q,t)%(3*157*S2) == 0
        rows += [(3,2),(S2,2)]
        present, low, assumed_absent, saturated = [7], {7:4,157:2}, {5}, (3,)
    elif branch == 'v7_ge_4_v3_2_vS2_ge_8':
        assert t == 2 and all(prime(z) for z in (3,7,157,S2)) and sigma(Q,t)%(3*157*S2) == 0
        rows += [(3,2)]
        present, low, assumed_absent = [7], {7:4,157:2,S2:8}, {5}
    elif branch == 'v7_2_v3_2_saturated3':
        assert t == 2 and all(prime(z) for z in (3,7,157,S2)) and sigma(Q,t)%(3*157*S2) == 0
        rows += [(3,2),(7,2)]
        low, assumed_absent, saturated = {157:2,S2:2}, {5}, (3,)
    elif branch in ('not5not7_v3_2','not5not7_v3_ge_4'):
        assert t == 2 and prime(3) and sigma(Q,t)%3 == 0
        assumed_absent = {5,7}
        if branch.endswith('_ge_4'):
            low = {3:4}
        else:
            rows += [(3,2)]
    elif branch == 'neither_3_nor_5_vsat_22':
        sat = 16842464147039939
        assert t == 1 and prime(sat) and sigma(Q,1)%sat == 0
        rows += [(sat,22)]
        assumed_absent = {3,5}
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
    for z in saturated:
        assert z in s.rows and odd%z**s.rows[z] == 0 and odd%z**(s.rows[z]+1) != 0
    # Supply equality at exact bases prohibits later sigma contributions;
    # the new moduli are output constraints, not absence of those bases.
    s.bad = (*s.bad,*saturated)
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

    # The fixed exact prefix and residual output are already paid. Saturate
    # individual subtree values once this remaining multiplicative budget
    # is exhausted: all other subtree prices are positive integers.
    d = s.D
    for z in roots:
        d //= z**valuation(s.D,z)
    fixed = s.X*d
    cap = B//fixed+1
    children_product = {z:prod(kids[z]) for z in kids}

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
                    if value < cap and gcd(out,children_product[z]) > 1:
                        for q in kids[z]:
                            if (v := valuation(out,q)):
                                options = join(options,price(q,v))
                    best = min(best[0],options[0]), min(best[1],options[1])
                p *= ratio
        return best

    x = (1,cap)
    for z in roots:
        c = valuation(s.D,z)
        x = join(x,price(z,max(1,c,s.lo.get(z,0))))
    return fixed*min(x)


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
    cli.add_argument('--only', choices=[*map(str,CERTIFIED),*(x for x in DIGESTS if '-' in x)], nargs='+')
    opts = cli.parse_args()
    def want(tag):
        return opts.only is None or tag in opts.only or ('2' in opts.only and tag.startswith('2-'))

    if want('1-P35'):
        verify_forest(HERE / 'P19f1-P35.forest.json.gz', 1, branch='3_and_5_present')
    if want('2-E5'):
        verify_forest(HERE / 'P19f2-E5.forest.json.gz', 2, branch='5_present')
    if want('2-P7H3'):
        verify_forest(HERE / 'P19f2-P7H3.forest.json.gz', 2, branch='7_present_v3_ge_4')
    if want('2-P7V157'):
        verify_forest(HERE / 'P19f2-P7V157.forest.json.gz', 2, branch='7_present_v3_2_v157_1')
    if want('2-P7VS2'):
        verify_forest(HERE / 'P19f2-P7VS2.forest.json.gz', 2, branch='7_present_v3_2_vS2_1')
    if want('1-N35S22'):
        verify_forest(HERE / 'P19f1-N35S22.forest.json.gz', 1, branch='neither_3_nor_5_vsat_22')
    daughter = {'2-E7S26':'v7_2_v3_2_vS2_6','2-H7S26':'v7_ge_4_v3_2_vS2_6',
                '2-H7S22':'v7_ge_4_v3_2_vS2_2','2-H7H8':'v7_ge_4_v3_2_vS2_ge_8',
                '2-N57E3':'not5not7_v3_2','2-N57H3':'not5not7_v3_ge_4'}
    if any(want(tag) for tag in ('2-E7S26','2-H7S26','2-H7S22','2-H7H8','2-E7SAT3')) and not want('2-P7V157'):
        verify_forest(HERE / 'P19f2-P7V157.forest.json.gz', 2, branch='7_present_v3_2_v157_1')
    if want('2-E7SAT3'):
        if not want('2-P7VS2'):
            verify_forest(HERE / 'P19f2-P7VS2.forest.json.gz', 2, branch='7_present_v3_2_vS2_1')
        verify_forest(HERE / 'P19f2-E7SAT3.forest.json.gz', 2, branch='v7_2_v3_2_saturated3')
    for tag, branch in daughter.items():
        if want(tag):
            verify_forest(HERE / f'P19f{tag}.forest.json.gz', 2, branch=branch)
    for t in DIRECT:
        if want(str(t)):
            verify_forest(HERE / f'P19f{t}.forest.json.gz', t)
    if want('2'):
        # In the final high-7 residual, e=4 feeds banned 5. For e=5,
        # Euler is fixed at S2 and the following forced even roots
        # already force overabundance, allowing the monotone jump to 8.
        compuls = (13,37,103,157,211,183361)
        assert all(prime64(p) for p in compuls) and sigma(Q,2)*sigma(S2,5)%prod(compuls)==0
        assert sigma(S2,4)%5 == 0
        assert (abundancy(19,18)*abundancy(Q,2)*abundancy(3,2)*abundancy(S2,5)*abundancy(7,4)
                *prod(abundancy(p,2) for p in compuls) > 2)
        assert sigma(Q,2)%(3*157*S2) == 0 and all(prime64(p) and p%4==3 for p in (3,7))
        assert tuple(e for e in range(1,8) if (e%2==0 or e%4==1)) == (1,2,4,5,6)
        print(json.dumps({'t':2,'scope':'whole_fiber_join','PROVED':True,'whole_fiber':True,
                          'cover':['5 present','5 absent and 7 present','5 and 7 absent'],
                          'odd_S2_small_allowed':[1,5],'low_S2_removed':[1,2,4,5,6],
                          'S2':str(S2)}),flush=True)
    if opts.only is None:
        print(json.dumps({'newly_closed': CERTIFIED, 'OPEN_t_le_9': sorted(set(OPEN_BEFORE)-set(CERTIFIED)),
                          'necessary_in_open_t1': '3 and 5 cannot both divide N; if both absent, v16842464147039939!=22'}))


if __name__ == '__main__':
    main()
