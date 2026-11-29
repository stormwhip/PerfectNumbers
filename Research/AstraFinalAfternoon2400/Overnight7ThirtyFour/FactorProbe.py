"""Timing probe: trial-only small-factor extraction from D."""
from math import gcd, prod
import sys
import time
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/Seven'),
                str(R / 'AstraFinalAfternoon2400/Propagation')]
from VerifyForest import child_domain
from Propagation import sigma, val
import sympy

T = 77192844961


def state(rows):
    X = prod(p ** h for p, h in rows)
    raw = prod(sigma(p, h) for p, h in rows)
    n = sum(h % 2 for p, h in rows)
    S = raw // 2 ** n
    D = S
    pool = prod(p for p, h in rows)
    while (g := gcd(D, pool)) > 1:
        D //= g
    return X, S, D


def main():
    dom, tail = child_domain([(7, 34)], (19,), T)
    for f in (1, 4, 54, 78, 108):
        rows = dom[str(f)]
        X, S, D = state(rows)
        print('f', f, 'D digits', len(str(D)), flush=True)
        for lim in (10 ** 6, 10 ** 7):
            t0 = time.time()
            fac = sympy.factorint(D, limit=lim, use_trial=True, use_rho=False,
                                 use_pm1=False, use_ecm=False)
            small = {p: e for p, e in fac.items() if sympy.isprime(p)}
            big = [p for p in fac if not sympy.isprime(p)]
            print('  limit', lim, 'time', round(time.time() - t0, 2),
                  'primes', sorted(small), 'composites digits', [len(str(c)) for c in big],
                  flush=True)


if __name__ == '__main__':
    main()
