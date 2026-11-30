"""Exploration of exact (19,30) remaining first fibers f=1,2,12,18.

Uses the frozen baseline machine (Nov25/Compose) unchanged.
Writes nothing; prints structure only.
"""
from functools import cache
from math import gcd, prod, isqrt
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
R = ROOT/'Research'
sys.path.insert(0, str(R/'Nov25/Compose'))
import Compose as C

B = 10**2400
P, E = 19, 30
T = 243270318891483838103593381595151809701

def isprime64(n):
    if not 2 <= n < 2**64: return False
    for r in (2,3,5,7,11,13,17,19,23,29,31,37):
        if n % r == 0: return n == r
    d = n-1; s = 0
    while d % 2 == 0: d //= 2; s += 1
    for a in (2,325,9375,28178,450775,9780504,1795265022):
        if not a % n: continue
        x = pow(a,d,n)
        if x in (1,n-1): continue
        for _ in range(s-1):
            x = x*x % n
            if x == n-1: break
        else: return False
    return True

def miller(n, rounds=25):
    if n < 2: return False
    if n < 2**64: return isprime64(n)
    for r in (2,3,5,7,11,13,17,19,23,29,31,37):
        if n % r == 0: return n == r
    d = n-1; s = 0
    while d % 2 == 0: d //= 2; s += 1
    import random
    rng = random.Random(12345)
    for _ in range(rounds):
        a = rng.randrange(2, n-1)
        x = pow(a,d,n)
        if x in (1,n-1): continue
        for _ in range(s-1):
            x = x*x % n
            if x == n-1: break
        else: return False
    return True

def pollard(n, tries=100000):
    import random
    rng = random.Random(98765)
    if n % 2 == 0: return 2
    for _ in range(tries):
        c = rng.randrange(1, n)
        f = lambda x: (x*x + c) % n
        x = y = rng.randrange(2, n)
        d = 1
        while d == 1:
            x = f(x); y = f(f(y)); d = gcd(abs(x-y), n)
        if d != n: return d
    return None

def factor(n, trial=200000):
    """Return (found_factors, cofactor) with trial division + rho for small parts."""
    fs = []
    for r in range(3, trial, 2):
        if r*r > n: break
        if n % r == 0:
            k = 0
            while n % r == 0: n //= r; k += 1
            fs.append((r,k))
    if n == 1: return fs, 1
    # rho loop on composite cofactor
    stack = [n]
    out = []
    guard = 0
    while stack:
        m = stack.pop()
        if m == 1: continue
        if miller(m):
            out.append(m); continue
        d = pollard(m)
        guard += 1
        if d is None or guard > 200:
            out.append(m); continue
        stack.extend([d, m//d])
    return fs, sorted(out)

def sig_odd(x, f):
    return C.sigma(x, f)//(2 if f % 2 else 1)

def main():
    A = C.sigma(P, E); assert A == T
    print('A = T prime:', A == T, 'bits', A.bit_length())
    for f in (1, 2, 12, 18):
        s = C.State([(P, E), (T, f)])
        print('\n=== f =', f, '===')
        print(' X bits', s.X.bit_length(), 'S bits', s.S.bit_length(), 'D bits', s.D.bit_length(),
              'base bits', s.base.bit_length(), 'conflict', s.conflict, 'fixed_euler', s.fixed_euler)
        print(' S mod T?', s.S % T == 0, 'D mod T?', s.D % T == 0)
        # expected: D = sig_odd(T,f) after removing gcd with X (which includes T^1)
        Sodd = sig_odd(T, f)
        print(' sig_odd(T,f) bits', Sodd.bit_length(), 'S == T*Sodd?', s.S == T*Sodd)
        g = gcd(Sodd, s.X)
        print(' gcd(Sodd, X) =', g)
        # factor Sodd enough
        fs, cof = factor(Sodd)
        print(' small prime powers:', fs)
        print(' remaining cofactors:', [(m.bit_length(), m) if m.bit_length() <= 200 else (m.bit_length(),'BIG') for m in cof])
        if isinstance(cof, int) and cof > 1:
            print(' cofactor composite?', not miller(cof), 'bits', cof.bit_length())
        # minimum prime factor candidate
        print(' live:', not s.conflict and s.base <= B and prod(sig_odd(z,g0) for z,g0 in s.rows.items()) <= 2*s.X)

if __name__ == '__main__':
    main()
