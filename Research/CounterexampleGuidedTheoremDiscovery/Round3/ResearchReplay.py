"""Offline partial-factor/valuation pilot for (7,24):26:g=5,6.

--discover reruns an optional producer; its output is not consumed by the checker.
"""
import argparse
from functools import cache
from math import gcd, isqrt, lcm, prod
import json
from pathlib import Path
import sys

RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / 'ProofTreeV22'))
from BigPrime import certify_ecpp, prime64

B = 10**2400
T = 31280679788951
Z = 936822030701800613196044038383831620789366434072361776629254906648959232334570553
ROWS = ((7, 24), (T, 26))
CAP = 10**7
SMALL = {2: {2: 1, 1409: 1}, 3: {3: 1, 61: 1, 5881: 1},
         6: {163: 1, 38821: 1}, 7: {7: 1, 29: 2, 8597: 1}}
HITS = {2: 114199120421, 6: 2076761600842417}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def geometric(r, m):
    return (r**m - 1) // (r - 1)


def strip(n, p):
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v, n


@cache
def phi(r, d):
    value, remainder = divmod(r**d - 1, prod(phi(r, j) for j in range(1, d) if d % j == 0))
    check(remainder == 0, 'nonintegral cyclotomic block')
    return value


def state(rows):
    x = prod(r**e for r, e in rows)
    s = prod(geometric(r, e+1) for r, e in rows)
    odd = [(r, e) for r, e in rows if e % 2]
    d = s // 2**len(odd)
    for r, _ in rows:
        _, d = strip(d, r)
    ok = (len(odd) <= 1 and all(r % 4 == e % 4 == 1 for r, e in odd)
          and s % 19 != 0 and all(s % r**(e+1) for r, e in rows)
          and x*d <= B and s <= 2*x)
    return ok, x*d, s


def verify_domain():
    check(geometric(7, 25) == 2551*2801*T and all(map(prime64, (7, 2551, 2801, T))), 'root factorization')
    old = json.loads((RESEARCH / 'Dec04Frontier2400/Root724/Forest80.json').read_bytes())
    check(certify_ecpp(Z, old['ecpp'][str(Z)]), 'pivot primality')
    ok, naked, s = state(ROWS)
    check(ok and phi(T, 9) == Z and strip(s, Z)[0] == 1, 'pivot not forced exactly once in output')
    candidates = []
    h = 1
    while naked * Z**(h-1) <= B:
        if state(ROWS + ((Z, h),))[0]:
            candidates.append(h)
        h += 1
    check((candidates, h) == ([1, 2, 4, 5, 6, 9, 10], 22), 'incompatible parent domain')
    return candidates, h


def sieve(bound):
    s = bytearray(b'\1') * (bound+1)
    s[:2] = b'\0\0'
    for p in range(2, isqrt(bound)+1):
        if s[p]:
            s[p*p::p] = b'\0' * (1 + (bound-p*p)//p)
    return s


def residue_screen(d, n, primes):
    # Outside p|d, primitivity implies p=1 mod lcm(2,d) for these odd residuals.
    step = lcm(2, d)
    found = {}
    for p in range(2, d+1):
        if d % p == 0 and primes[p] and n % p == 0:
            found[p], n = strip(n, p)
    for p in range(step+1, len(primes), step):
        if primes[p] and n % p == 0:
            found[p], n = strip(n, p)
    return found, n


def verify():
    domain, tail = verify_domain()
    primes = sieve(CAP)
    factors = {}
    for d, expected in SMALL.items():
        g, r = residue_screen(d, phi(Z, d), primes)
        check(g == expected, f'sieve factor mismatch for index {d}')
        if d in HITS:
            p = HITS[d]
            check(prime64(p) and p % lcm(2, d) == 1, 'invalid ECM factor label')
            g[p], r = strip(r, p)
            check(g[p] == 1 and r > 1, 'input does not have the claimed proper split')
        check(phi(Z, d) == r*prod(p**v for p, v in g.items()), 'partial product mismatch')
        check(gcd(r, prod(g)) == 1, 'residual reuses a claimed prime')
        factors[d] = {'proven_factors': g, 'unclassified_residual_digits': len(str(r))}

    lengths = (2, 3, 5, 6, 7, 10, 11)
    valuations = {}
    for p, d, expected in ((HITS[2], 2, 1), (HITS[6], 6, 1), (29, 7, 2)):
        check(all(strip(geometric(r, e+1), p)[0] == 0 for r, e in ROWS), 'unexpected prefix valuation')
        check(pow(Z, d, p) == 1 and all(pow(Z, k, p) != 1 for k in range(1, d)), 'wrong local order')
        depth = strip(geometric(Z, d), p)[0]
        check(depth == expected, 'incorrect cached valuation')
        column = [depth+strip(m, p)[0] if m % d == 0 else 0 for m in lengths]
        check(column == [strip(geometric(Z, m), p)[0] for m in lengths], 'valuation sharing mismatch')
        valuations[p] = column

    # g=5 consumes the Euler role at Z. Each new prime occurs oddly in
    # the exact prefix's output and is distinct from all prefix inputs.
    live, naked, output = state(ROWS + ((Z, 5),))
    check(live and Z % 4 == 1 and all(strip(output, p)[0] == 1 for p in HITS.values()), 'bad ordinary p^2 charge')
    bonus = prod(HITS.values())
    check(naked*bonus <= B, 'unexpected pilot contradiction')
    return {'scope': '(7,24):26', 'second_domain': domain, 'naked_tail_from': tail,
            'sieve_cap': CAP, 'blocks': factors, 'lengths': lengths, 'valuations': valuations,
            'g5_bare_floor': len(str(naked))-1, 'g5_two_ordinary_prime_bonus': bonus,
            'g5_with_bonus_floor': len(str(naked*bonus))-1, 'coverage_delta': 0}


def discover():
    # Exact producer version/fingerprint and parameters are recorded in Research.md.
    from sympy.ntheory.ecm import _ecm_one_factor
    for d, peel in SMALL.items():
        n = phi(Z, d) // prod(p**v for p, v in peel.items())
        candidate = _ecm_one_factor(n, B1=3000, B2=120000, max_curve=32, seed=26)
        good = candidate is not None and 1 < candidate < n and n % candidate == 0
        print(d, int(candidate) if good else None, flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--discover', action='store_true', help='optional installed SymPy producer only')
    if ap.parse_args().discover:
        discover()
    else:
        print(json.dumps(verify(), indent=2))
