"""Discovery utility: exact prefix state + small/medium compelled factor extraction.

Discovery only.  Acceptance never imports this file.
"""
from functools import lru_cache
from math import gcd, prod

import sympy


def state(rows):
    """X, raw, S(odd sigma), D(nonsupport) for an exact odd-perfect prefix."""
    X = prod(p ** h for p, h in rows)
    raw = prod((p ** (h + 1) - 1) // (p - 1) for p, h in rows)
    n = sum(h % 2 for p, h in rows)
    S = raw >> (n)  # 2**n divides S exactly
    D = S
    pool = prod(p for p, h in rows)
    while (g := gcd(D, pool)) > 1:
        D //= g
    return X, raw, S, D, n


@lru_cache(maxsize=1)
def small_primes(limit):
    return list(sympy.primerange(3, limit + 1))


def trial_small(D, limit):
    """Prime factors of D below limit (with exponents) by direct trial division."""
    out = {}
    for p in small_primes(limit):
        if p > D:
            break
        if D % p == 0:
            e = 0
            while D % p == 0:
                D //= p
                e += 1
            out[p] = e
    return out, D


def brent_rho(n, seed=1):
    """One nontrivial factor of composite n via Brent rho (discovery only)."""
    if n % 2 == 0:
        return 2
    from math import gcd
    y, c, m = seed % n or 1, 1, 64
    g = r = q = 1
    while g == 1:
        x = y
        for _ in range(r):
            y = (y * y + c) % n
        k = 0
        while k < r and g == 1:
            ys = y
            for _ in range(min(m, r - k)):
                y = (y * y + c) % n
                q = q * abs(x - y) % n
            g = gcd(q, n)
            k += m
        r *= 2
    if g == n:
        g = 1
        while g == 1:
            ys = (ys * ys + c) % n
            g = gcd(abs(x - ys), n)
    return g if g != n else None


def split_medium(D, max_bits=56, rounds=4000):
    """Peel off prime factors of D with bit length up to max_bits (discovery)."""
    found = {}
    work = [D]
    for _ in range(rounds):
        if not work:
            break
        n = work.pop()
        if n == 1:
            continue
        if sympy.isprime(n):
            continue
        if n.bit_length() > 2000 and not any(n % p == 0 for p in ()):
            pass
        g = brent_rho(n)
        if g is None:
            continue
        for part in (g, n // g):
            if part == 1:
                continue
            if sympy.isprime(part):
                found[part] = found.get(part, 0) + 1
            elif part.bit_length() > max_bits and not sympy.isprime(part):
                # too large to split further cheaply; keep as unresolved
                continue
            else:
                work.append(part)
    return found
