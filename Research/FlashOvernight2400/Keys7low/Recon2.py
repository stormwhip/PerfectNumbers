"""Recon 2: exact D(h) for the 13 open first values, trial factors, environment probes."""
import json
import sys
import time
from math import gcd
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
E, P = 18, 4534166740403
H = [2, 4, 6, 8, 12, 22, 28, 30, 36, 40, 42, 46, 58]


def sig(z, h):
    return (z ** (h + 1) - 1) // (z - 1)


def nonsupport(x, U):
    g = gcd(x, U)
    while g != 1:
        x //= g
        g = gcd(x, U)
    return x


def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[:2] = b'\0\0'
    for p in range(2, int(n ** 0.5) + 1):
        if s[p]:
            s[p * p::p] = b'\0' * ((n - p * p) // p + 1)
    return [p for p in range(2, n + 1) if s[p]]


PS = primes_upto(10 ** 7)
t0 = time.time()
print('sieve 1e7 sec', round(time.time() - t0, 1), flush=True)
try:
    import sympy
    print('sympy', sympy.__version__, flush=True)
except Exception as ex:
    sympy = None
    print('no sympy', ex, flush=True)

for h in H:
    X = 7 ** E * P ** h
    S = sig(7, E) * sig(P, h)
    D = nonsupport(S, 7 * P)
    fac = {}
    rem = D
    for q in PS:
        if q * q > rem:
            break
        while rem % q == 0:
            rem //= q
            fac[q] = fac.get(q, 0) + 1
    print('h=%2d D bits %4d digits %4d  trial factors %s  rem bits %s' % (
        h, D.bit_length(), len(str(D)),
        {q: a for q, a in fac.items()}, rem.bit_length()), flush=True)
    if rem > 1 and sympy is not None and rem.bit_length() < 4000:
        t1 = time.time()
        try:
            f2 = sympy.factorint(rem, limit=10 ** 6)
            print('    sympy.factorint(limit=1e6) ->', {k: v for k, v in f2.items()},
                  'sec', round(time.time() - t1, 1), flush=True)
        except Exception as ex:
            print('    factorint failed', ex, flush=True)
    elif rem > 1:
        print('    residual composite or too big for factorint shortcut', flush=True)
