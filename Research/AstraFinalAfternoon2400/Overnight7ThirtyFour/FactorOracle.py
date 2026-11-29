"""Discovery-only partial integer factorisation oracle for sigma emissions.

Peels small and medium primes with trial division and bounded ECM; never hangs
(it checks a wall-clock budget between ECM calls).  Unresolved composite
cofactors are simply not returned: a forest may use only the primes actually
proved prime here, and leftover fresh mass stays counted in the residual.
"""
import time
from functools import lru_cache

import sympy
from sympy.ntheory import ecm as _ecm

SMALL = list(sympy.primerange(3, 20000))


def factor_partial(n, budget=20.0):
    out = []
    for p in SMALL:
        if p > 1 and p * p > n:
            break
        if n % p == 0:
            out.append(int(p))
            while n % p == 0:
                n //= p
    if n == 1:
        return out
    stack = [n]
    t0 = time.time()
    while stack and time.time() - t0 < budget:
        m = stack.pop()
        if m == 1:
            continue
        if sympy.isprime(m):
            out.append(int(m))
            continue
        got = None
        for B1, B2, curves in ((2000, 20000, 40), (10000, 100000, 60),
                               (50000, 500000, 40)):
            try:
                res = _ecm(m, B1=B1, B2=B2, max_curve=curves)
                for v in res:
                    if 1 < v < m:
                        got = int(v)
                        break
            except Exception:
                got = None
            if got is not None:
                break
            if time.time() - t0 >= budget:
                break
        if got is None:
            continue
        stack.extend((got, m // got))
    return out
