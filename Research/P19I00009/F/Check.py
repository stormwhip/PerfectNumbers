"""Exact diagnostics on three published-open seeds. No discovery or closure claim."""
import gzip
import hashlib
import json
import runpy
from itertools import combinations
from math import gcd, isqrt, prod
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R19 = ROOT / 'Research/Dec04Frontier2400/Root1930'
T = 243270318891483838103593381595151809701
S = 1517447385988826624856071573502814124388188817307601190223067900871037679977
A = 43534329360652033
P = 187304926621
BASE = 10**2400


def sig(p, e):
    return (p**(e + 1) - 1) // (p - 1)


def vp(n, p):
    a = 0
    while n % p == 0:
        n //= p
        a += 1
    return a


def abundant(rows):
    return prod(sig(p, e) for p, e in rows.items()) > 2 * prod(p**e for p, e in rows.items())


def state(rows):
    X = prod(p**e for p, e in rows.items())
    Z = prod(sig(p, e) for p, e in rows.items())
    V = Z // (Z & -Z)
    assert Z <= 2 * X and all(vp(V, p) <= e for p, e in rows.items())
    D = V // gcd(X, V)
    assert X * D <= BASE
    return X, V, D


def profile(rows):
    X, Z, D = state(rows)
    return {'floor10_X_D_XD': [len(str(z)) - 1 for z in (X, D, X * D)],
            'fixed_debt': [[str(p), e - vp(Z, p)] for p, e in rows.items()]}


def prime_by_trial(p):
    return p >= 2 and all(p % k for k in range(2, isqrt(p) + 1))


def anchor_packet(height=6, pivot_height=16):
    paired = R19 / 'Paired'
    expected = json.loads((paired / 'ColdSupplement.json').read_bytes())['sha256']
    partial, end = f'KGe16x{pivot_height}Partial.json.gz', 'End16.json.gz'
    raw = {n: (paired / n).read_bytes() for n in (partial, end)}
    assert all(hashlib.sha256(v).hexdigest() == expected[n] for n, v in raw.items())
    prior = json.loads(gzip.decompress(raw[partial]))['proof']
    overlay = json.loads(gzip.decompress(raw[end]))['rows']
    assert prior[:3] == ['s', 137, 'I'] and prior[3][str(height)] == ['?']
    assert f'KGe16x{pivot_height}I{height}' not in overlay


def a_profile():
    anchor_packet()
    rows = {19: 30, T: 2, S: 6, A: 16, P: 16, 137: 6}
    named = {3, 13, 17, 43}
    _, Z, D = state(rows)
    assert all(vp(D, p) == 1 for p in named)
    peeled = {}
    for p, e in rows.items():
        z = sig(p, e)
        for s in rows.keys() | named:
            z //= s**vp(z, s)
        if z > 1:
            assert prime_by_trial(e + 1) and z % (e + 1) and isqrt(z)**2 != z
            peeled[p] = (z, e + 1)
    assert set(peeled) == {S, A, P, 137}
    assert all(gcd(a, b) == 1 for (a, _), (b, _) in combinations(peeled.values(), 2))
    assert prod(z for z, _ in peeled.values()) * prod(named) == D
    assert peeled[137][0] % 4 == 3 and all(peeled[p][0] % 4 == 1 for p in (S, A, P))
    # Prime divisors of Phi_r(p) outside exceptional r are 1 mod 2r.
    # In the final 137 block a 3 mod 4 prime has odd multiplicity, so is ordinary.
    minima = {}
    for p, (z, r) in peeled.items():
        for k in range(1, 101):
            q = 2*r*k + 1
            if p == 137 and q % 4 != 3:
                continue
            if prime_by_trial(q) and z % q == 0:
                minima[p] = q
                break
        else:
            # q >= 2r*101+1: all preceding prime candidates have been excluded.
            minima[p] = 2*r*101+1
    # At most one of the other 3 blocks can lose its ordinary odd-valuation top-up.
    topup = minima[137] * prod(sorted(minima[p] for p in (S, A, P))[:2])
    return profile(rows) | {'block_digits': {p: len(str(z)) for p, (z, _) in peeled.items()},
                            'block_ordinary_bounds': minima, 'ordinary_topup_at_least': topup}


def b_profile():
    rows = {19: 30, T: 12, 130027: 2}
    _, Z, D = state(rows)
    assert vp(sig(130027, 2), 3) == 1 and vp(sig(130027, 2), 7) == 2
    assert all(vp(D, p) == 1 for p in (854308671269, 17970716453))
    assert 3 % 4 == 7 % 4 == 3
    assert abundant(rows | {3: 2, 7: 2, 5: 1})
    return profile(rows) | {'absent_by_abundance': [5]}


def c_profile():
    rows = {19: 30, T: 18, 42409: 1}
    assert (42409 + 1) // 2 == 5*4241 and prime_by_trial(4241)
    lower = rows | {5: 2, 4241: 2}
    assert sig(3, 2) == 13 and sig(3, 4) == 11**2
    assert abundant(lower | {3: 2, 13: 2}) and abundant(lower | {3: 4, 11: 2})
    conditional = [7, 11, 13, 31, 43]
    assert all(abundant(lower | {3: 6, q: 2}) for q in conditional)
    assert not abundant(lower | {3: 6})
    return profile(rows) | {'forced_ordinary_min': [[5, 2], [4241, 2]],
                            'three_present_min': 6, 'three_present_absent': conditional}


if __name__ == '__main__':
    assert __debug__
    a = runpy.run_path(str(R19 / 'Paired/Leaves.py'))['registry']()
    assert all(a(p) for p in (3, 5, 7, 11, 13, 17, 19, 31, 43, T, S, A, P, 137,
                             130027, 42409, 854308671269, 17970716453))
    print(json.dumps({'status': 'scoped deductions only', 'A': a_profile(), 'B': b_profile(),
                      'C': c_profile()}, indent=2))
