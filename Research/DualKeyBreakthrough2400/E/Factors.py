"""Factor exploration for (19,30) second pivots.

For f=1,2: D is small enough to factor by trial division + Brent rho.
For f=12: D=Phi_13(t), for f=18: D=Phi_19(t); only primes r = 1 mod 26 resp 38
can divide.  Segmented trial division, pure Python.
"""
from math import gcd, isqrt
import sys, time

T = 243270318891483838103593381595151809701

def sieve(n):
    bs = bytearray([1])*(n+1)
    bs[:2] = b'\x00\x00'
    for i in range(2, isqrt(n)+1):
        if bs[i]:
            bs[i*i::i] = bytearray(len(bs[i*i::i]))
    return [i for i in range(2, n+1) if bs[i]]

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

def brent(n):
    if n % 2 == 0: return 2
    if n % 3 == 0: return 3
    import random
    rng = random.Random(424242)
    while True:
        y = rng.randrange(1, n); c = rng.randrange(1, n); m = 128
        g = r = 1; q = 1
        while g == 1:
            x = y
            for _ in range(r): y = (y*y+c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r-k)):
                    y = (y*y+c) % n
                    q = q*abs(x-y) % n
                g = gcd(q, n); k += m
            r *= 2
        if g == n:
            while True:
                ys = (ys*ys+c) % n
                g = gcd(abs(x-ys), n)
                if g > 1: break
        if g != n: return g

def factor_small(n, limit=10**7):
    """Return (factor list, remaining composite) using primes < limit then rho."""
    out = []
    # wheel-free trial division over odd numbers is too slow; sieve
    ps = sieve(min(limit, 2_000_000))
    for r in ps[1:]:
        if r*r > n: break
        if n % r == 0:
            k = 0
            while n % r == 0: n //= r; k += 1
            out.append((r,k))
    if n == 1: return out, 1
    # rho on remaining, but only for modest sizes
    rem = [n]
    comp = []
    while rem:
        m = rem.pop()
        if m == 1: continue
        if isprime64(m):
            comp.append(m); continue
        if m.bit_length() > 400:
            comp.append(m); continue    # give up on rho for huge
        try:
            d = brent(m)
        except Exception:
            comp.append(m); continue
        rem.extend([d, m//d])
    return out, sorted(comp)

def main():
    # f=1 and f=2 blocks
    D1 = (T+1)//2
    D2 = T*T + T + 1
    for name, D in (('f=1 D=(t+1)/2', D1), ('f=2 D=Phi_3(t)', D2)):
        t0 = time.time()
        fs, cof = factor_small(D)
        print(name, 'bits', D.bit_length(), 'time %.1fs' % (time.time()-t0))
        print('  small factors:', fs)
        print('  remaining prime cofactors:', [(m.bit_length(), m) for m in cof])
    # f=12: Phi_13(t) ; f=18: Phi_19(t)
    for name, D, step in (('f=12 D=Phi_13(t)', (T**13-1)//(T-1), 26),
                          ('f=18 D=Phi_19(t)', (T**19-1)//(T-1), 38)):
        t0 = time.time()
        limit = 10**7
        found = []
        ps = sieve(limit)
        n = D
        for r in ps:
            if r % step == 1 and r > 2 and n % r == 0:
                k = 0
                while n % r == 0: n //= r; k += 1
                found.append((r,k))
        print(name, 'bits', D.bit_length(), 'trial<1e7 time %.1fs' % (time.time()-t0))
        print('  found factors:', found, 'remaining bits', n.bit_length())

if __name__ == '__main__':
    main()
