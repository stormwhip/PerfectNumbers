"""Discovery/sealing helper: generalized Pocklington certificates.

For a prime p, a certificate is a factorization of some F | p-1 with F*F > p
together with, for every prime q | F, a Lucas witness a such that
a^(p-1) = 1 (mod p) and gcd(a^((p-1)/q)-1, p) = 1.  Prime factors q >= 2^64 are
certified recursively (ECPP chain or another Pocklington certificate).
Discovery only: Verify.py independently rechecks every row.
"""
import time

import sympy
from sympy.ntheory import ecm

SMALL = list(sympy.primerange(3, 100000))


def split_primes(n, budget=120.0):
    """Partial factorization: {prime: exponent} peeled within the time budget."""
    fac = {}
    for p in SMALL:
        if p * p > n:
            break
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            fac[p] = e
    if n == 1:
        return fac
    t0 = time.time()
    stack = [n]
    while stack and time.time() - t0 < budget:
        m = stack.pop()
        if m == 1:
            continue
        if sympy.isprime(m):
            fac[int(m)] = fac.get(int(m), 0) + 1
            continue
        got = None
        for B1, B2, curves in ((5000, 50000, 60), (20000, 200000, 50),
                               (100000, 1000000, 40)):
            try:
                res = ecm(m, B1=B1, B2=B2, max_curve=curves)
                for v in res:
                    if 1 < v < m:
                        got = int(v)
                        break
            except Exception:
                got = None
            if got is not None or time.time() - t0 >= budget:
                break
        if got is None:
            continue
        stack.extend((got, m // got))
    return fac


def pocklington(p, chain_keys, pock, budget=120.0, depth=0):
    """Return certificate dict or None; recurses for large prime factors of F."""
    assert p not in pock
    fac = split_primes(p - 1, budget=budget)
    F = 1
    for q, e in fac.items():
        F *= q ** e
    # keep only the part of F that is actually a divisor of p-1
    assert (p - 1) % F == 0
    if F * F <= p:
        return None
    wit = {}
    for q in fac:
        ok = False
        for a in range(2, 300):
            if pow(a, p - 1, p) != 1:
                continue
            if sympy.gcd(pow(a, (p - 1) // q, p) - 1, p) == 1:
                wit[str(q)] = a
                ok = True
                break
        if not ok:
            return None
    cert = {'factors': [[int(q), int(e)] for q, e in sorted(fac.items())],
            'witness': wit}
    pock[p] = cert
    # certify large prime factors recursively
    for q in fac:
        if q >= 2 ** 64 and q != p:
            if q in chain_keys or q in pock:
                continue
            if depth > 12:
                return cert
            sub = pocklington(q, chain_keys, pock, budget=budget,
                              depth=depth + 1)
            if sub is None:
                # leave it; the verifier will fail loudly if no certificate
                pass
    return cert


if __name__ == '__main__':
    import json
    import sys
    from pathlib import Path
    here = Path(__file__).resolve().parent
    missing = json.loads((here / 'Work' / 'Missing2.json').read_text())
    print('missing', len(missing), flush=True)
    pock = {}
    old = here / 'Work' / 'Pock.json'
    if old.exists():
        pock = {int(k): v for k, v in json.loads(old.read_text()).items()}
        print('loaded existing', len(pock), flush=True)
    for p in missing:
        p = int(p)
        if p in pock:
            continue
        t = time.time()
        cert = pocklington(p, set(), pock, budget=60.0)
        print('p bits %d %s %.0fs' % (p.bit_length(),
                                      'OK' if cert else 'FAIL',
                                      time.time() - t), flush=True)
    print('pocklington total', len(pock), 'solved', len(
        [p for p in missing if int(p) in pock]),
        'failed', [p for p in missing if int(p) not in pock], flush=True)
    (here / 'Work' / 'Pock.json').write_text(json.dumps(
        {str(k): {'factors': v['factors'], 'witness': v['witness']}
         for k, v in pock.items()}, separators=(',', ':')))
