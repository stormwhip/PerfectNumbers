"""INDEPENDENT audit implementation of the weighted integer supplier price (Price46.price semantics).

Written from scratch for task-30; imports NO kernel from the audited overnight packet and no
Price46/Weighted code.  The lemma being audited (proof in Ten/ProofFull.md, code in
Price46.py/Weighted.py): for a fixed prefix P with weights w and caps c_p = v_p(P)-v_p(sigma(P)),
the remaining components of N must supply the weighted demand M = prod p^{w_p c_p}.  Every
non-fixed odd prime-power component r^f supplies at most m_w(r,f)=prod p^{w_p v_p(sigma(r^f))}
(admissible only if v_p <= c_p) and costs r^f, so with E_r = max(1, max_f m_w/r^f),

    N >= V := X * M / prod_r E_r .

If V > 10^2400 the configuration is impossible.  This file recomputes V by a complete
enumeration of all r^f with m_w/r^f > 1:

* f < H = sum(w): enumerate every combination of per-target order/level cells, CRT-combine the
  residues, and scan all bases below the combined numerator bound.
* f >= H: by weighted pigeonhole, a deficient base must violate r^f < p^{H v_p} for at least one
  target p; enumerate each target's order/level classes below that bound separately.
All arithmetic is exact integer/Fraction; no factorization of large integers is used.
"""

from fractions import Fraction
from math import gcd, isqrt, prod
from functools import lru_cache
from itertools import product

B = 10**2400
ONE = Fraction(1)
DEBUG = False
SMALL = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83,
         89, 97)


def vp(x, p):
    k = 0
    while x % p == 0:
        x //= p
        k += 1
    return k


def sigma(p, e):
    return (p**(e + 1) - 1) // (p - 1)


@lru_cache(maxsize=None)
def divs(n):
    return tuple(sorted({d for k in range(1, isqrt(n) + 1) if n % k == 0 for d in (k, n // k)}))


@lru_cache(maxsize=None)
def is_prime_small(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


@lru_cache(maxsize=None)
def roots_mod_p(order, p):
    """Primitive order-th roots of unity mod p (p prime, order | p-1), as a tuple."""
    assert order > 1 and (p - 1) % order == 0
    # find element of exact order `order`
    prime_divs = [q for q, _ in factor_small(order)]
    h = 2
    while True:
        x = pow(h, (p - 1) // order, p)
        if x != 0 and all(pow(x, order // q, p) != 1 for q in prime_divs):
            break
        h += 1
    return tuple(pow(x, j, p) for j in range(1, order) if gcd(j, order) == 1)


@lru_cache(maxsize=None)
def factor_small(n):
    out = []
    d = 2
    while d * d <= n:
        if n % d == 0:
            e = 0
            while n % d == 0:
                n //= d
                e += 1
            out.append((d, e))
        d += 1 if d == 2 else 2
    if n > 1:
        out.append((n, 1))
    return tuple(out)


@lru_cache(maxsize=None)
def lifts(p, order, depth):
    """For each level j=1..depth, the tuple of residues r mod p^j whose order mod p is exactly
    `order` (Hensel-lifted primitive roots).  Own implementation (Newton lift / inverse)."""
    roots = list(roots_mod_p(order, p))
    table = []
    m = p
    for _level in range(1, depth + 1):
        table.append(tuple(roots))
        nxt = []
        for z in roots:
            # lift z mod m to z' mod m*p with z'^order == 1 (mod m*p)
            f = (pow(z, order, m * p) - 1) // m
            inv = pow(order * pow(z, order - 1, p), -1, p)
            t = (-f * inv) % p
            nxt.append(z + m * t)
        roots = nxt
        m *= p
    return tuple(table)


def less(x, f, limit):
    """x^f < limit (with a bit-length guard to avoid constructing astronomically large powers)."""
    if (x.bit_length() - 1) * f >= limit.bit_length():
        return False
    return x**f < limit


def weighted_price(P, weights):
    """Return (V, Q, caps, exceptions) for prefix P=[(p,e),...] and integer weights.

    All entries of P must have been certified prime by the caller.  No Euler component may be
    fixed unless its exponent is odd (here all audited prefixes have even exponents)."""
    assert len(P) == len(weights) and len(P) >= 2
    assert all(isinstance(w, int) and w >= 0 for w in weights) and sum(weights) > 0
    fixed = dict(P)
    assert len(fixed) == len(P)
    X = prod(p**e for p, e in P)
    Z = [sigma(p, e) // (1 + e % 2) for p, e in P]
    S = prod(Z)
    C = S // gcd(S, X)
    assert gcd(C, X) == 1
    Q = [(p, e - vp(S, p), w) for (p, e), w in zip(P, weights) if w]
    assert all(c >= 0 for _, c, _ in Q)
    H = sum(weights)
    M = prod(p**(c * w) for p, c, w in Q)
    limit = B // X
    budget = B // (X * C)
    fixed_euler = any(e % 2 for _, e in P)

    def permitted(f):
        return f % 2 == 0 or (not fixed_euler and f % 4 == 1)

    E = {}

    def check(r, f):
        if r < 3 or r % 2 == 0 or r in fixed:
            return
        if not permitted(f):
            return
        if not less(r, f, limit + 1):
            return
        for d in SMALL:
            if r != d and r % d == 0:
                return
        a = 1
        for p, c, w in Q:
            if r % p == 1:
                v = vp(f + 1, p)
            elif pow(r, f + 1, p) != 1:
                v = 0
            else:
                m = p**(c + 1)
                u = (pow(r, f + 1, m) - 1) % m
                v = vp(u, p) if u else c + 1
            if v > c:
                return
            a *= p**(w * v)
        b = r**f
        if a <= b:
            return
        if DEBUG:
            print('GAIN cand r bits', r.bit_length(), 'f', f, 'a bits', a.bit_length(),
                  'b bits', b.bit_length())
        if b // gcd(b, C) > budget:
            return
        if pow(2, r - 1, r) != 1:      # composite base: not a real prime-power component
            return
        E[r] = max(E.get(r, ONE), Fraction(a, b))

    # ---- low exponents f < H: full CRT enumeration of target order/level cells ----
    for f in range(2, H):
        if not permitted(f):
            continue
        choices = []
        for p, c, w in Q:
            shift = vp(f + 1, p)
            options = [(1, 0, 1)]
            if 0 < shift <= c:
                options.append((p, 1, p**(w * shift)))
            for o in divs(gcd(p - 1, f + 1)):
                if o == 1 or c <= shift:
                    continue
                for j, zs in enumerate(lifts(p, o, c - shift), 1):
                    m = p**j
                    options.extend((m, z, (m * p**shift)**w) for z in zs)
            choices.append(options)
        for cells in product(*choices):
            m = 1
            x = 0
            a = 1
            for d, z, pw in cells:
                if d != 1:
                    x += m * ((z - x) * pow(m % d, -1, d) % d)
                    m *= d
                a *= pw
            while less(x, f, a):
                check(x, f)
                x += m

    # ---- high exponents f >= H: per-target weighted pigeonhole cutoff ----
    fmax = 0
    while 3**(fmax + 1) <= limit:
        fmax += 1
    for p, c, _w in Q:
        f = H
        maxcap = p**(H * c)
        lo = 3**f
        while lo <= limit and lo < maxcap:
            if permitted(f):
                shift = vp(f + 1, p)
                if 0 < shift <= c:
                    z = p + 1
                    lim = p**(H * shift)
                    while less(z, f, lim):
                        check(z, f)
                        z += p
                for o in divs(gcd(f + 1, p - 1)):
                    if o == 1 or c <= shift:
                        continue
                    for j, zs in enumerate(lifts(p, o, c - shift), 1):
                        m = p**j
                        lim = p**(H * (j + shift))
                        if lo >= lim:
                            continue
                        for z in zs:
                            while less(z, f, lim):
                                check(z, f)
                                z += m
            f += 1
            lo *= 3
    U = prod(E.values(), start=ONE)
    V = Fraction(X * M, 1) / U
    return V, tuple(Q), tuple(c for _, c, _ in Q), E
