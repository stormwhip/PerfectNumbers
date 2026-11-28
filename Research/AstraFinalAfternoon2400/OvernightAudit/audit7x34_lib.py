#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent audit library for canonical (7,34).  Stdlib only.

Reimplements, from first principles / frozen semantics, the exact arithmetic
needed to audit the (7,34) overnight covering certificate:
  * exact state / direct first domain kernel (Euler legality, banned support,
    strict size and abundancy conditions);
  * State + branch-aware Forest lower recurrence + independent absence bound;
  * masked-support DP (present/lo) used by the five late firsts;
  * forest structural validation;
  * ECPP projective level and a Pocklington/ECPP prime book.

This file imports NOTHING from the worker's discovery or verification code.
"""
from functools import cache
from math import gcd, isqrt, prod

B = 10 ** 2400
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)
ROOT, E = 7, 34
T = 77192844961
BANS = (19,)
FACT = (29, 2801, 4733, 2127431041, T)


def sigma(p, e):
    return (p ** (e + 1) - 1) // (p - 1)


def vp(n, p):
    a = 0
    while n % p == 0:
        n //= p
        a += 1
    return a


def odd(x):
    return x >> vp(x, 2)


def nonsupport(x, U):
    g = gcd(x, U)
    while g != 1:
        x //= g
        g = gcd(x, U)
    return x


def floor10(n):
    k = max(0, (n.bit_length() - 1) * 30103 // 100000)
    while 10 ** k > n:
        k -= 1
    while 10 ** (k + 1) <= n:
        k += 1
    return k


def prime64(n):
    if not 2 <= n < 2 ** 64:
        return False
    for r in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % r == 0:
            return n == r
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if not a % n:
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def factor_small(n):
    fs = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            fs[d] = fs.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        fs[n] = fs.get(n, 0) + 1
    return fs


# ---------------------------------------------------------------------------
# exact state / direct first domain (frozen (7,34) semantics, re-derived)
# ---------------------------------------------------------------------------
def exact_state(P, bad):
    """Return (live, X, D, n_odd) for a tuple of exact rows ((p,e),...)."""
    if len({p for p, _ in P}) != len(P):
        return False, 0, 0, 0
    X = prod(p ** e for p, e in P)
    raw = prod(sigma(p, e) for p, e in P)
    n = sum(e % 2 for _, e in P)
    S = raw >> n
    D = S
    for p, _ in P:
        while D % p == 0:
            D //= p
    live = (n <= 1
            and all(e % 2 == 0 or (p % 4 == e % 4 == 1) for p, e in P)
            and gcd(S * prod(p for p, _ in P), prod(bad)) == 1
            and all(S % p ** (e + 1) for p, e in P)
            and X * D <= B
            and raw <= 2 * X)
    return live, X, D, n


def child_domain(P, bad, q):
    live, X, D, n = exact_state(P, bad)
    assert live and q not in dict(P) and q not in bad and D % q == 0
    a = vp(D, q)
    h, m = a, X * D
    out = {}
    while m <= B:
        if h % 2 == 0 or (n == 0 and q % 4 == h % 4 == 1):
            child = P + ((q, h),)
            if exact_state(child, bad)[0]:
                out[str(h)] = child
        h += 1
        m *= q
    return out, h


# ---------------------------------------------------------------------------
# State / forest recurrences
# ---------------------------------------------------------------------------
def euler(q, bad):
    return q % 4 == 1 and all((q + 1) % b for b in bad)


def permitted(q, f, bad):
    return all((f + 1) % b if q % b == 1 else pow(q, f + 1, b) != 1
               for b in bad)


class State:
    def __init__(self, rows, present=(), absent=(), lo=None):
        rows = tuple(rows)
        self.rows = dict(rows)
        self.p = rows[0][0]
        self.present = frozenset(present)
        self.bad = tuple(ORDER[:ORDER.index(self.p)]) + tuple(absent)
        self.lo = {} if lo is None else dict(lo)
        self.fixed_euler = any(f % 2 for q, f in rows)
        self.X = prod(q ** f for q, f in rows)
        self.S = prod(sigma(q, f) // (2 if f % 2 else 1) for q, f in rows)
        self.D = nonsupport(self.S, prod(self.rows))
        self.base = self.X * self.D
        self.conflict = (sum(f % 2 for q, f in rows) > 1
                         or any(f % 2 and (q % 4 != 1 or f % 4 != 1)
                                for q, f in rows)
                         or gcd(self.S * prod(self.rows) * prod(present),
                                prod(self.bad)) > 1
                         or any(self.S % q ** (f + 1) == 0
                                for q, f in rows))


class Forest:
    """Raw integer branch-aware forest lower bound (independent transcription)."""

    def __init__(self, s, roots, owners, head):
        self.s = s
        self.roots = tuple(roots)
        self.owners = dict(owners)
        self.head = head
        K = set(roots)
        self.V = K | set(self.owners)
        self.c = {q: max(1, vp(s.D, q), s.lo.get(q, 0)) for q in roots}
        self.base = s.base // prod(q ** vp(s.D, q) for q in roots)
        self.U = s.X * s.D * prod(self.owners) * prod(set(s.present) - s.rows.keys())
        self.kids = {q: [] for q in self.V}
        for q, z in self.owners.items():
            self.kids[z].append(q)
        self.U2 = {q: prod(self.kids[q]) for q in self.V}
        self.memo = {}

    def node(self, z, h, m):
        key = (z, h, m)
        if key in self.memo:
            return self.memo[key]
        if m == 1:
            ms = (((0, False),) if self.s.fixed_euler
                  else ((3, False), (2, True)))
            res = min(self.node(z, h, k) for k, sp in ms
                      if not sp or euler(z, self.s.bad))
            self.memo[key] = res
            return res
        sp = m == 2
        step = 4 if sp else 2
        f = h + ((1 - h) % 4 if sp else h % 2)
        best = B + 1
        count = 0
        while count < self.head:
            size = z ** f
            if size >= best:
                break
            if permitted(z, f, self.s.bad):
                count += 1
                S = sigma(z, f) // (2 if sp else 1)
                C = nonsupport(S, self.U)
                value = size * C
                marked = None
                live = gcd(S, self.U2[z])
                for q in (self.kids[z] if live > 1 else ()):
                    if live % q:
                        continue
                    a = vp(S, q)
                    full = self.node(q, a, 0)
                    value *= full
                    if m == 3:
                        r = full - self.node(q, a, 1)
                        if r > 0 and marked is None:
                            marked = (q, a, full, r)
                        elif r > 0 and r * marked[2] > marked[3] * full:
                            marked = (q, a, full, r)
                if marked is not None:
                    value //= marked[2]
                    value *= marked[2] - marked[3]
                if value < best:
                    best = value
            f += step
        if z ** f < best:
            best = z ** f
        self.memo[key] = best
        return best

    def lower(self):
        vals = [self.node(z, h, 0) for z, h in self.c.items()]
        w = self.base * prod(vals)
        b = w
        if not self.s.fixed_euler:
            for (z, h), c in zip(self.c.items(), vals):
                v = w // c * self.node(z, h, 1)
                if v < b:
                    b = v
        return b


def exact_absence_bound(parts, roots, owners, head, bad, BB=B):
    """Second, structurally different recurrence (masked-support absence)."""
    X = prod(p ** e for p, e in parts)
    S = prod(sigma(p, e) // (2 if e % 2 else 1) for p, e in parts)
    D = S
    for p, e in parts:
        while D % p == 0:
            D //= p
    U = X * D * prod(q for q, p in owners)
    ban = prod(bad)
    fixed_euler = any(e % 2 for p, e in parts)
    children = {q: [] for q in [*roots, *(q for q, p in owners)]}
    for q, p in owners:
        children[p].append(q)

    @cache
    def solve(p, h):
        plain = special = BB + 1
        for isodd in (False, True):
            if isodd and (fixed_euler or p % 4 != 1 or gcd(p + 1, ban) > 1):
                continue
            best = special if isodd else plain
            e = h + ((1 - h) % 4 if isodd else h % 2)
            step = 4 if isodd else 2
            n = 0
            while n < head and p ** e < best:
                T = (p ** (e + 1) - 1) // (p - 1)
                if gcd(T, ban) == 1:
                    n += 1
                    T //= 1 + isodd
                    u = T
                    while (g := gcd(u, U)) > 1:
                        u //= g
                    f = [solve(q, vp(T, q)) for q in children[p] if T % q == 0]
                    a = p ** e * u * prod(v for v, w in f)
                    if not isodd:
                        plain = min(plain, a)
                    special = min([special, a] + ([a // v * w for v, w in f]
                                                  if not fixed_euler and not isodd
                                                  else []))
                    best = special if isodd else plain
                e += step
            if not isodd:
                plain = min(plain, p ** e)
            special = min(special, p ** e)
        return plain, special if not fixed_euler else plain

    hs = [vp(D, p) for p in roots]
    assert all(hs)
    S0 = X * (D // prod(p ** h for p, h in zip(roots, hs)))
    f = [solve(p, h) for p, h in zip(roots, hs)]
    a = S0 * prod(v for v, w in f)
    return min([a] + [a // v * w for v, w in f]) if not fixed_euler else a


def independent_masked(P, bad, roots, edges, head, present, lo):
    """Masked-support (present/lo) DP used by the five late firsts."""
    live, X, D, fixed_euler_n = exact_state(P, bad)
    assert live
    fixed_euler = bool(fixed_euler_n)
    banned = prod(bad)
    pool = X * D * prod(set(roots) | {z for z, _ in edges})
    K = [(p, max(1, vp(D, p), lo.get(p, 0))) for p in roots]
    kids = {p: [] for p in roots}
    for p, q in edges:
        kids[p] = []
    for p, q in edges:
        kids[q].append(p)

    @cache
    def solve(p, k):
        a = b = B + 1
        for isodd in (False, True):
            if isodd and (fixed_euler or p % 4 != 1 or gcd(p + 1, banned) > 1):
                continue
            e = k + ((1 - k) % 4 if isodd else k % 2)
            step = 4 if isodd else 2
            n = 0
            while n < head and (ph := p ** e) < (b if isodd else a):
                s = (p * ph - 1) // (p - 1)
                if gcd(s, banned) == 1:
                    n += 1
                    s //= 1 + isodd
                    d = s
                    while (g := gcd(d, pool)) > 1:
                        d //= g
                    sub = [solve(q, vp(s, q)) for q in kids[p] if s % q == 0]
                    z = ph * d * prod(x for x, y in sub)
                    if not isodd:
                        a = min(a, z)
                        if not fixed_euler:
                            z = min([z] + [z // x * y for x, y in sub])
                    b = min(b, z)
                e += step
            if not isodd:
                a = min(a, p ** e)
            b = min(b, p ** e)
        return a, a if fixed_euler else b

    X = X * (D // prod(p ** vp(D, p) for p, h in K))
    r = [solve(p, h) for p, h in K]
    a = X * prod(u for u, v in r)
    return min([a] + [a // u * v for u, v in r])


def validate_forest(s, roots, edges, head, prime):
    parents = dict(edges)
    K = set(roots)
    V = K | set(parents)
    assert isinstance(head, int) and 1 <= head <= 1024
    assert len(parents) == len(edges) and len(K) == len(roots)
    assert not K & set(parents)
    assert all(prime(q) and q not in s.rows and q not in s.bad for q in V)
    assert all(s.D % q == 0 or q in s.present for q in K)
    assert all(q in K for q in s.lo)
    assert all(s.D % q and q not in s.present and z in V for q, z in edges)
    kids = {q: [] for q in V}
    for q, z in edges:
        kids[z].append(q)
    seen = set()
    queue = list(K)
    while queue:
        z = queue.pop()
        assert z not in seen
        seen.add(z)
        queue.extend(kids[z])
    assert seen == V


# ---------------------------------------------------------------------------
# ECPP projective level and prime authentication
# ---------------------------------------------------------------------------
def level(n, t, s, a, P):
    """Frozen projective ECPP level (Atkin-Goldwasser-Kilian style step)."""
    def need(c, msg):
        if not c:
            raise ValueError(msg)
    m = n + 1 - t
    need(n > 3 and gcd(n, 6) == 1 and t * t < 4 * n and s > 0
         and m % s == 0, 'invalid trace/factor')
    q = m // s
    need(q > (isqrt(isqrt(n)) + 2) ** 2 and q < n, 'Hasse bound')
    x, y = P
    b = (y * y - x ** 3 - a * x) % n
    need(gcd(4 * a ** 3 + 27 * b * b, n) == 1, 'bad discriminant')
    state = [1]

    def double(X):
        if X is None:
            return None
        x, y, z = X
        if y == 0:
            return None
        state[0] = state[0] * y % n
        yy = y * y % n
        d = 4 * x * yy % n
        h = (3 * x * x + a * pow(z, 4, n)) % n
        xx = (h * h - 2 * d) % n
        return xx, (h * (d - xx) - 8 * yy * yy) % n, 2 * y * z % n

    def plus(X, Y):
        if X is None:
            return Y
        if Y is None:
            return X
        x, y, z = X
        xx, yy, zz = Y
        u = x * zz ** 2 % n
        v = xx * z ** 2 % n
        ll = y * pow(zz, 3, n) % n
        hh = yy * pow(z, 3, n) % n
        D = (v - u) % n
        R = (hh - ll) % n
        if D == 0:
            if R == 0:
                return double(X)
            need((hh + ll) % n == 0 and gcd(R, n) == 1, 'mixed infinity')
            return None
        state[0] = state[0] * D % n
        dd = D * D % n
        nx = (R * R - (v + u) * dd) % n
        return nx, (R * (u * dd - nx) - ll * dd * D) % n, z * zz * D % n

    def mul(k, X):
        Y = None
        for bit in bin(k)[2:]:
            Y = double(Y)
            if bit == '1':
                Y = plus(Y, X)
        return Y

    U = mul(s, (x % n, y % n, 1))
    need(U and gcd(U[2], n) == 1, 'not affine')
    need(mul(q, U) is None and gcd(state[0], n) == 1, 'invalid multiplication')
    return q


class PrimeBook:
    """Authenticate primes from sealed ECPP and Pocklington pools."""

    def __init__(self, ecpp, pock):
        self.ecpp = ecpp or {}
        self.pock = pock or {}
        self.seen = set()
        self.used_ecpp = set()
        self.used_pock = set()

    def certify(self, p, depth=0):
        assert isinstance(p, int) and p > 1 and depth < 64
        if p < 2 ** 64:
            assert prime64(p), ('not prime', p)
            return True
        if p in self.seen:
            return True
        if str(p) in self.ecpp:
            self.used_ecpp.add(p)
            n = p
            while n >= 2 ** 64:
                rows = self.ecpp[str(n)]
                assert rows
                for row in rows:
                    assert row[0] == n
                    n = level(*row)
            assert prime64(n), 'chain terminus not a 64-bit prime'
            self.seen.add(p)
            return True
        assert str(p) in self.pock, ('uncertified prime', p, p.bit_length())
        rec = self.pock[str(p)]
        self.used_pock.add(p)
        fac = [(int(q), int(e)) for q, e in rec['factors']]
        F = prod(q ** e for q, e in fac)
        # Pocklington: certified part F of p-1 must satisfy F^2 > p.
        assert F * F > p, 'Pocklington fraction too small'
        wit = {int(q): int(a) for q, a in rec['witness'].items()}
        assert set(wit) == {q for q, e in fac}
        for q, e in fac:
            self.certify(q, depth + 1)
            a = wit[q]
            assert 1 < a < p
            assert pow(a, p - 1, p) == 1
            assert gcd(pow(a, (p - 1) // q, p) - 1, p) == 1
        self.seen.add(p)
        return True
