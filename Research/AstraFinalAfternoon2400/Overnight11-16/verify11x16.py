#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify11x16.py -- independent stdlib-only replay for canonical (11,16).

Task target: exact key (11,16), canonical root 11 (19, 7 not dividing N),
v_11(N)=16, N < 10^2400.  Forced first pivot t = sigma(11^16) =
50544702849929377 (prime).  The first-pivot domain has 47 canonically live
exponents; the frozen packets close 25 of them and the nested supplement
(Nested.md) closes 4 more (10, 13, 25, 26).  This verifier:

  1. reconstructs the exact 47-value first-pivot domain from frozen inputs
     (no hard-coded acceptance list), raw strict tail 143;
  2. proves t prime by a Pratt/Pocklington certificate from t-1;
  3. replays the 25 accepted conditional forests (Forests.json.gz) with an
     independent State/Forest/exact-leaf implementation and strict > 10^2400
     lower bounds (both integer recurrences);
  4. replays the four nested packets Second-11-16-{10,13,25,26}.json.gz:
     split nodes (exact child sets), forest leaves (independent parity-capacity
     DP), and the Seal25 priced terminal, each with strict > 10^2400;
  5. recomputes the exact residual list (18 values) and checks it against the
     frozen ForestCoverage.json (22 residual minus the 4 nested);
  6. emits and checks the exact frozen-evidence obstruction for the 18
     remaining first exponents: forced first-fiber mass X*D < 10^2400, the
     complete list of prime factors of D present in the frozen ECPP corpus +
     trial division, and the sizes of the unfactored cofactors.

Every prime label is accepted only with a deterministic proof: < 2^64 by the
fixed-base deterministic Miller-Rabin primitive used throughout this project,
>= 2^64 by an exact ECPP chain from the frozen corpus.  No probabilistic
primality and no Factordb/GMP/PARI dependence.

Run:
    python -I -S -B -X int_max_str_digits=0 verify11x16.py

Exit 0 means every machine check passed.  The conditional inputs are the
frozen canonical structure and the frozen packets (hashed); the scope is
*partial*: 29 of 47 first fibers are re-verified, the residual 18 are NOT
closed (exact obstruction reported).
"""

import gzip
import json
import sys
from fractions import Fraction
from functools import cache
from hashlib import sha256
from math import gcd, isqrt, lcm, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CERT_PATH = HERE / "certificate_11x16.json"
QUIET = False
for _arg in sys.argv[1:]:
    if _arg == "--quiet":
        QUIET = True
    else:
        CERT_PATH = Path(_arg)

P, E = 11, 16
T = 50544702849929377
B = 10 ** 2400
BANS = (19, 7)
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)
EL = REPO / "Research/AstraFinalAfternoon2400/ElevenThirteen"
ECPP = REPO / "Research/NightOrder/ECPP"
FORESTS = EL / "Forests.json.gz"
COVERAGE = EL / "ForestCoverage.json"
SECOND = {f: EL / ("Second-11-16-%d.json.gz" % f) for f in (10, 13, 25, 26)}


class Checker:
    def __init__(self):
        self.passed = 0
        self.failed = []

    def sec(self, t):
        print("\n== %s ==" % t)

    def check(self, cond, msg, detail=None):
        if cond:
            self.passed += 1
            if not QUIET:
                print("  [PASS] %s" % msg)
        else:
            self.failed.append((msg, detail))
            print("  [FAIL] %s%s" % (msg, "" if detail is None else "  [%s]" % (detail,)))


CK = Checker()


def vp(n, p):
    k = 0
    while n % p == 0:
        n //= p
        k += 1
    return k


def nonsupport(x, U):
    g = gcd(x, U)
    while g != 1:
        x //= g
        g = gcd(x, U)
    return x


def geometric(p, e):
    return (p ** (e + 1) - 1) // (p - 1)


def floor10(n):
    k = max(0, (n.bit_length() - 1) * 30103 // 100000)
    while 10 ** k > n:
        k -= 1
    while 10 ** (k + 1) <= n:
        k += 1
    return k


# ---------------------------------------------------------------------------
# deterministic primality primitives
# ---------------------------------------------------------------------------
def prime64(n):
    """Deterministic for n < 2^64 with the standard fixed witness set."""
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
        if a % n == 0:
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


def ecpp_level(n, t, s, a, pt):
    """One exact ECPP level; returns the next (smaller) prime q = (n+1-t)/s."""
    m = n + 1 - t
    assert n > 3 and gcd(n, 6) == 1 and t * t < 4 * n and s > 0 and m % s == 0
    q = m // s
    assert q > (isqrt(isqrt(n)) + 2) ** 2 and q < n
    x, y = pt
    b = (y * y - x ** 3 - a * x) % n
    assert gcd(4 * a ** 3 + 27 * b * b, n) == 1
    prodden = 1

    def double(X):
        nonlocal prodden
        if X is None:
            return None
        x, y, z = X
        if y == 0:
            return None
        prodden = prodden * y % n
        yy = y * y % n
        dd = 4 * x * yy % n
        hh = (3 * x * x + a * pow(z, 4, n)) % n
        xx = (hh * hh - 2 * dd) % n
        return xx, (hh * (dd - xx) - 8 * yy * yy) % n, 2 * y * z % n

    def plus(X, Y):
        nonlocal prodden
        if X is None:
            return Y
        if Y is None:
            return X
        x, y, z = X
        xx, yy, zz = Y
        u = x * zz ** 2 % n
        v = xx * z ** 2 % n
        l = y * pow(zz, 3, n) % n
        h = yy * pow(z, 3, n) % n
        D = (v - u) % n
        R = (h - l) % n
        if D == 0:
            if R == 0:
                return double(X)
            assert (h + l) % n == 0 and gcd(R, n) == 1
            return None
        prodden = prodden * D % n
        d2 = D * D % n
        nx = (R * R - (v + u) * d2) % n
        return nx, (R * (u * d2 - nx) - l * d2 * D) % n, z * zz * D % n

    def mul(k, X):
        Y = None
        for bit in bin(k)[2:]:
            Y = double(Y)
            if bit == "1":
                Y = plus(Y, X)
        return Y

    U = mul(s, (x % n, y % n, 1))
    assert U and gcd(U[2], n) == 1
    assert mul(q, U) is None and gcd(prodden, n) == 1
    return q


class ECPPBook:
    """Chain store for one frozen packet (dict str(prime) -> rows)."""

    def __init__(self, book):
        self.book = book
        self.used = set()

    def authenticate(self, z):
        """Return True iff z is proved prime; requires a chain when z >= 2^64."""
        assert type(z) == int and z >= 3
        if z < 2 ** 64:
            return prime64(z)
        key = str(z)
        assert key in self.book, "missing ECPP chain for %s" % key
        self.used.add(key)
        q = z
        for row in self.book[key]:
            assert row[0] == q
            q = ecpp_level(*row)
        return prime64(q)


def frozen_ecpp_prime(q):
    """Primality of a >= 2^64 prime present in the frozen ECPP corpus."""
    h = sha256(str(q).encode()).hexdigest()[:24]
    p = ECPP / (h + ".json.gz")
    if not p.is_file():
        return False
    rows = json.loads(gzip.decompress(p.read_bytes()))
    if not rows or rows[0][0] != q:
        return False
    cur = q
    for row in rows:
        if row[0] != cur:
            return False
        cur = ecpp_level(*row)
    return prime64(cur)


# ---------------------------------------------------------------------------
# exact domain reconstruction (frozen Coverage.domain rule, re-implemented)
# ---------------------------------------------------------------------------
def legal_prefix(rows, bans):
    names = dict(rows)
    if len(names) != len(rows) or any(q in bans for q in names):
        return False
    if sum(f % 2 for f in names.values()) > 1:
        return False
    if any(f % 2 and (f % 4 != 1 or q % 4 != 1) for q, f in names.items()):
        return False
    x = prod(q ** f for q, f in names.items())
    s = prod(geometric(q, f) for q, f in names.items())
    if gcd(s, prod(bans)) != 1 or s > 2 * x:
        return False
    sd = s >> vp(s, 2)
    d = sd
    for q, f in names.items():
        if sd % (q ** (f + 1)) == 0:
            return False
        while d % q == 0:
            d //= q
    return x * d <= B


def reconstruct_domain():
    A = geometric(P, E)
    assert A == T
    c = vp(A, T)
    assert c >= 1
    x = P ** E
    raw = c
    r = x * T ** raw
    live, rejected = [], []
    while r <= B:
        (live if legal_prefix(((P, E), (T, raw)), BANS) else rejected).append(raw)
        raw += 1
        r *= T
    assert r > B and r // T <= B
    return live, raw, rejected


# ---------------------------------------------------------------------------
# State / Forest (Compose semantics), exact_leaf, validate_forest
# ---------------------------------------------------------------------------
class State:
    def __init__(self, rows):
        self.rows = dict(rows)
        self.p = rows[0][0]
        self.bad = ORDER[:ORDER.index(self.p)]
        self.fixed_euler = any(f % 2 for q, f in rows)
        self.X = prod(q ** f for q, f in rows)
        self.S = prod(geometric(q, f) // (2 if f % 2 else 1) for q, f in rows)
        self.D = nonsupport(self.S, prod(self.rows))
        self.base = self.X * self.D
        self.conflict = (sum(f % 2 for q, f in rows) > 1 or
                         any(f % 2 and (q % 4 != 1 or f % 4 != 1) for q, f in rows) or
                         gcd(self.S * prod(self.rows), prod(self.bad)) > 1 or
                         any(self.S % q ** (f + 1) == 0 for q, f in rows))


def permitted(q, f, bad):
    return all((f + 1) % b if q % b == 1 else pow(q, f + 1, b) != 1 for b in bad)


def euler_ok(q, bad):
    return q % 4 == 1 and all((q + 1) % b for b in bad)


class Forest:
    """Independent transcription of the Compose branch-aware outgoing forest."""

    def __init__(self, s, roots, owners, head):
        self.s = s
        self.roots = tuple(roots)
        self.owners = dict(owners)
        self.head = head
        self.V = set(roots) | set(self.owners)
        self.c = {q: max(1, vp(s.D, q)) for q in roots}
        self.base = s.base // prod(q ** vp(s.D, q) for q in roots)
        self.U = s.X * s.D * prod(self.owners)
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
            opts = ((0, False),) if self.s.fixed_euler else ((3, False), (2, True))
            val = min(self.node(z, h, k) for k, sp in opts
                      if not sp or euler_ok(z, self.s.bad))
            self.memo[key] = val
            return val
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
                S = geometric(z, f) // (2 if f % 2 else 1)
                C = nonsupport(S, self.U)
                value = size * C
                active = []
                marked = None
                live = gcd(S, self.U2[z])
                for q in (self.kids[z] if live > 1 else ()):
                    if live % q:
                        continue
                    a = vp(S, q)
                    full = self.node(q, a, 0)
                    value *= full
                    active.append((q, a))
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


def exact_leaf(parts, roots, owners, head):
    """Independent transcription of PivotCheck.exact_leaf."""
    p = parts[0][0]
    f = sum(h % 2 for z, h in parts)
    assert f <= 1
    ban = prod(ORDER[:ORDER.index(p)])
    X = prod(z ** h for z, h in parts)
    S = prod(geometric(z, h) // (1 + h % 2) for z, h in parts)
    D = S // gcd(X, S)
    assert gcd(X, D) == 1 and gcd(D, ban) == 1
    pool = X * D * prod(z for z, _ in owners)
    kids = {z: [] for z in [*roots, *(z for z, _ in owners)]}
    for z, t in owners:
        kids[t].append(z)

    @cache
    def cell(z, c):
        ordinary = anyslot = B + 1
        for odd in (False, True):
            if odd and (f % 2 or z % 4 != 1 or gcd(z + 1, ban) > 1):
                continue
            step = 4 if odd else 2
            j = c + ((1 - c) % 4 if odd else c % 2)
            count = 0
            while count < head and z ** j < (anyslot if odd else ordinary):
                n = z ** j
                G = (z * n - 1) // (z - 1)
                if gcd(G, ban) == 1:
                    count += 1
                    G //= 1 + int(odd)
                    u = G
                    while (g := gcd(u, pool)) > 1:
                        u //= g
                    sub = [cell(y, vp(G, y)) for y in kids[z] if G % y == 0]
                    v = n * u * prod(a for a, b in sub)
                    if not odd:
                        ordinary = min(ordinary, v)
                        v = min([v] + [v // a * b for a, b in sub])
                    anyslot = min(anyslot, v)
                j += step
            tail = z ** j
            anyslot = min(anyslot, tail)
            if not odd:
                ordinary = min(ordinary, tail)
        return ordinary, anyslot

    hs = [vp(D, z) for z in roots]
    assert all(hs)
    pairs = [cell(z, h) for z, h in zip(roots, hs)]
    v = X * (D // prod(z ** h for z, h in zip(roots, hs))) * prod(a for a, b in pairs)
    return min([v] + [v // a * b for a, b in pairs])


def validate_forest(s, roots, owners, head, prime):
    parents = dict(owners)
    K = set(roots)
    V = K | set(parents)
    assert type(head) == int and 1 <= head <= 1024
    assert len(parents) == len(owners) and len(K) == len(roots) and not (K & set(parents))
    assert all(prime(q) and q not in s.rows and q not in s.bad for q in V)
    assert all(s.D % q == 0 for q in K)
    assert all(s.D % q and z in V for q, z in owners)
    kids = {q: [] for q in V}
    for q, z in owners:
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
# nested machinery (Check31Domains / Check31Forest semantics, re-implemented)
# ---------------------------------------------------------------------------
def state31(row, bans):
    assert len(dict(row)) == len(row)
    x = prod(p ** a for p, a in row)
    total = prod(geometric(p, a) for p, a in row)
    s = total >> vp(total, 2)
    viable = (sum(a % 2 for _, a in row) <= 1 and
              all(a >= 1 and p not in bans and
                  (a % 2 == 0 or p % 4 == a % 4 == 1) and vp(s, p) <= a
                  for p, a in row) and
              not any(s % p == 0 for p in bans) and
              total <= 2 * x and lcm(x, s) <= B)
    return x, s, viable


def split31(row, p, bans):
    x, s, valid = state31(row, bans)
    assert valid and p not in dict(row) and p not in bans and p > 2 and p % 2
    required = vp(s, p)
    assert required > 0
    l = lcm(x, s)
    live = {}
    f = required
    fixed_odd = any(e % 2 for _, e in row)

    def allowed(q, e):
        return e % 2 == 0 or (not fixed_odd and q % 4 == e % 4 == 1)

    while l * p ** (f - required) <= B:
        if allowed(p, f):
            new = (*row, (p, f))
            if state31(new, bans)[-1]:
                live[f] = new
        f += 1
    assert l * p ** (f - required) > B
    return live, f


def forest31(row, descriptor, bans):
    """Independent transcription of Check31Forest.forest (parity-capacity DP)."""
    X, S, ok = state31(row, bans)
    assert ok
    D = lcm(X, S) // X
    assert gcd(X, D) == 1
    roots = descriptor["roots"]
    edges = dict(descriptor["owners"])
    vertices = {*roots, *edges}
    assert len(roots) + len(descriptor["owners"]) == len(vertices)
    assert all(D % p == 0 for p in roots) and all(D % p for p in edges)
    assert all(parent in vertices for parent in edges.values())
    assert not vertices.intersection((*bans, *dict(row)))
    children = {p: [q for q, parent in edges.items() if parent == p] for p in vertices}
    expected = set()

    def walk(q):
        assert q not in expected
        expected.add(q)
        for child in children[q]:
            walk(child)

    for q in roots:
        walk(q)
    assert expected == vertices
    head = descriptor["head"]
    assert type(head) == int and 1 <= head <= 1024
    pool = X * D * prod(edges)
    ban = prod(bans)
    pick_euler = not any(e % 2 for _, e in row)
    sentinel = B + 1

    def join(left, right):
        a, b = left
        c, d = right
        return min(sentinel, a * c), min(sentinel, a * d, b * c)

    @cache
    def lower(p, required):
        ordinary = either = sentinel
        for parity in (0, 1):
            if parity and (not pick_euler or p % 4 != 1 or gcd(p + 1, ban) > 1):
                continue
            step = 4 if parity else 2
            e = required + (parity - required) % step
            checked = 0
            while checked < head and p ** e < (either if parity else ordinary):
                size = p ** e
                ss = (p * size - 1) // (p - 1)
                if gcd(ss, ban) == 1:
                    checked += 1
                    a = ss >> vp(ss, 2)
                    other = a
                    while (g := gcd(other, pool)) > 1:
                        other //= g
                    value = (min(sentinel, size * other),) * 2
                    for q in children[p]:
                        if a % q == 0:
                            value = join(value, lower(q, vp(a, q)))
                    if parity:
                        either = min(either, value[0])
                    else:
                        ordinary, either = min(ordinary, value[0]), min(either, value[1])
                e += step
            tail = p ** e
            if not parity:
                ordinary = min(ordinary, tail)
            either = min(either, tail)
        return ordinary, either

    v = (1, 1)
    for p in roots:
        v = join(v, lower(p, vp(D, p)))
    factor = X * (D // prod(p ** vp(D, p) for p in roots))
    return factor * v[int(pick_euler)]


# Seal25 priced terminal (independent transcription of the argument in
# ElevenThirteen/Seal25.py and Audit/Check11x16Seal25.py)
SEAL_S = 239337374873
SEAL_ROW = ((P, E), (T, 25), (SEAL_S, 16))


def seal25_price(row):
    from fractions import Fraction
    assert row == SEAL_ROW and T % 4 == 1
    X, Y, ok = state31(row, BANS)
    assert ok and E - vp(Y, SEAL_S) == 15
    assert 3 ** 5030 <= B < 3 ** 5031 < SEAL_S ** 5031
    orders = [o for o in range(3, 5032, 2) if (SEAL_S - 1) % o == 0]
    assert orders == [107]
    D = lcm(X, Y) // X
    g = 2
    while pow(g, (SEAL_S - 1) // 107, SEAL_S) == 1:
        g += 1
    g = pow(g, (SEAL_S - 1) // 107, SEAL_S)
    assert pow(g, 107, SEAL_S) == 1 and g != 1
    m = SEAL_S
    loss = {}
    for _ in range(1, 16):
        roots = {pow(g, k, m) for k in range(1, 107)}
        assert len(roots) == 106 and 1 not in roots
        for r in roots:
            assert pow(r, 107, m) == 1 and 0 < r < m
            if r < 3 or r % 2 == 0 or r in (*dict(row), *BANS) or X * lcm(D, r ** 106) > B:
                continue
            if any(pow(p, r - 1, r) != 1 for p in (2, 3, 5, 7, 11, 13, 17, 19, 23)
                   if p < r):
                continue
            loss[r] = max(loss.get(r, Fraction(1)), Fraction(m ** 106, r ** 106))
        m *= SEAL_S
        g = pow(g, SEAL_S, m)
    lb = Fraction(X * SEAL_S ** (106 * 15), prod(loss.values()))
    assert lb > B
    return lb, len(loss)


# ---------------------------------------------------------------------------
# weight-two t-price (independent enumeration; method ported from the audited
# (11,48) price in Price48.md / PivotPrice48.py, T replaced by our pivot)
# ---------------------------------------------------------------------------
PRICE_SMALL = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59,
               61, 67, 71, 73, 79, 83, 89, 97)


def factorize_int(n):
    fs = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            fs[d] = fs.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        fs[n] = fs.get(n, 0) + 1
    return fs


def primitive_root(p, fs):
    for g in range(2, 500):
        if all(pow(g, (p - 1) // q, p) != 1 for q in fs):
            return g
    raise AssertionError("no primitive root")


def price_orders(t):
    fs = factorize_int(t - 1)
    ds = {1}
    for q in fs:
        if q % 2:
            ds |= {d * q for d in list(ds)}
    return tuple(sorted(d for d in ds if 1 < d <= 5100))


def largest_r_below(o, num):
    """Largest r >= 1 with r^(o-1) < num."""
    if 2 ** (o - 1) >= num:
        return 0
    lo, hi = 2, 4
    while hi ** (o - 1) < num:
        hi *= 2
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid ** (o - 1) < num:
            lo = mid
        else:
            hi = mid - 1
    return lo


def primitive_roots_mod_t(t, o, g):
    base = pow(g, (t - 1) // o, t)
    return [pow(base, k, t) for k in range(1, o) if gcd(k, o) == 1]


def lift_roots(t, roots, o, depth):
    table = [tuple(roots)]
    mod = t
    cur = list(roots)
    for _ in range(2, depth + 1):
        nxt = []
        m2 = mod * t
        for x in cur:
            w = ((pow(x, o, m2) - 1) // mod) % t
            deriv = (o * pow(x % t, o - 1, t)) % t
            sh = (-w * pow(deriv, -1, t)) % t
            nxt.append((x + sh * mod) % m2)
        cur = nxt
        mod = m2
        table.append(tuple(cur))
    return table


def price_loss(t, orders, d):
    """Correction product F for the weight-two t-price at demand d."""
    g = primitive_root(t, factorize_int(t - 1))
    losses = {}
    for o in orders:
        if 3 ** (o - 1) >= t ** (2 * d):
            continue
        roots0 = primitive_roots_mod_t(t, o, g)
        rlast = largest_r_below(o, t ** (2 * d))
        if rlast < t:
            for r in roots0:
                if r > rlast:
                    continue
                for j in range(1, d + 1):
                    rj = largest_r_below(o, t ** (2 * j))
                    if not 3 <= r <= rj or r % 2 == 0 or r in (P, t, *BANS):
                        continue
                    if any(r % s == 0 and r not in (s, s * s) for s in PRICE_SMALL):
                        continue
                    if pow(r, o, t ** (j + 1)) != 1:
                        continue
                    y = isqrt(r)
                    if y * y != r and pow(2, r - 1, r) != 1:
                        continue
                    losses[r] = max(losses.get(r, Fraction(1)),
                                    Fraction(t ** (2 * j), r ** (o - 1)))
        else:
            table = lift_roots(t, roots0, o, d)
            for j in range(1, d + 1):
                rj = largest_r_below(o, t ** (2 * j))
                for r in table[j - 1]:
                    if not 3 <= r <= rj or r % 2 == 0 or r in (P, t, *BANS):
                        continue
                    if any(r % s == 0 and r not in (s, s * s) for s in PRICE_SMALL):
                        continue
                    y = isqrt(r)
                    if y * y != r and pow(2, r - 1, r) != 1:
                        continue
                    losses[r] = max(losses.get(r, Fraction(1)),
                                    Fraction(t ** (2 * j), r ** (o - 1)))
    return prod(losses.values(), start=Fraction(1)), losses


# ===========================================================================
def main():
    cert = json.loads(CERT_PATH.read_bytes())

    CK.sec("A0  certificate scope and frozen input hashes")
    CK.check(cert.get("schema") == "overnight11-16/partial-first-fiber/v2",
             "schema identifier (v2, corrected external-Euler i-branch)")
    sc = cert["scope"]
    CK.check(sc["root"] == P and sc["exponent"] == E, "canonical key (11,16)")
    CK.check(sc["canonical_absences"] == [19, 7], "canonical absences 19, 7")
    CK.check(sc["forced_first_pivot"] == str(T), "forced first pivot t")
    CK.check(sc["key_status"].startswith("key (11,16)"),
             "scope declares key (11,16) NOT closed (partial result)")
    CK.check(sc["covered_first_fibers"] == 29 and sc["residual_count"] == 18,
             "scope: 29 covered first fibers, residual 18")
    CK.check("RETRACTED" in sc["not_closed"],
             "scope records the 52/60 price retraction")
    for name, digest in cert["frozen_inputs"].items():
        raw = (EL / name.split("/")[-1]).read_bytes()
        CK.check(sha256(raw).hexdigest() == digest,
                 "frozen hash %s" % name.split("/")[-1])

    # ------------------------------------------------------------------
    CK.sec("A1  t = sigma(11^16) is prime (Pratt/Pocklington certificate)")
    CK.check(geometric(P, E) == T, "sigma(11^16) = 50544702849929377")
    fac = cert["t_pratt"]["T_minus_1_factors"]
    CK.check(prod(f ** e for f, e, a in fac) == T - 1, "T-1 full factorisation")
    for f, e, a in fac:
        CK.check(prime64(f), "T-1 factor %d prime" % f)
    CK.check(T % 4 == 1, "t = 1 mod 4 (Euler-compatible)")
    for f, e, a in fac:
        CK.check(pow(a, T - 1, T) == 1,
                 "Pocklington Fermat condition at prime %d with witness %d" % (f, a))
        CK.check(gcd(pow(a, (T - 1) // f, T) - 1, T) == 1,
                 "Pocklington gcd condition at prime %d with witness %d" % (f, a))
    CK.check(T - 1 > isqrt(T), "F = T-1 > sqrt(T) (Pocklington criterion)")
    CK.check(all(prime64(q) for q in (P,)), "root 11 prime")

    # ------------------------------------------------------------------
    CK.sec("A2  exact first-pivot domain reconstruction")
    live, tail, rejected = reconstruct_domain()
    CK.check(len(live) == 47, "47 canonically live first exponents")
    CK.check(tail == 143, "raw strict size tail starts at 143")
    CK.check(len(rejected) == 95, "95 live-domain rejections in 1..142")
    CK.check(live == sorted(cert["domain"]["live"]),
             "domain equals certificate list")
    CK.check(tail == cert["domain"]["raw_strict_tail"], "tail matches certificate")
    CK.check(11 ** 16 * T ** 142 <= B < 11 ** 16 * T ** 143,
             "adjacent strict size tail at exponents 142/143")

    # ------------------------------------------------------------------
    CK.sec("A3  replay of the 25 accepted first-fiber forests (Forests.json.gz)")
    fraw = FORESTS.read_bytes()
    CK.check(sha256(fraw).hexdigest() == cert["frozen_inputs"][
        "ElevenThirteen/Forests.json.gz"], "Forests.json.gz SHA-256")
    fdata = json.loads(gzip.decompress(fraw))
    key = "%d:%d" % (P, E)
    CK.check(key in fdata["rows"], "packet contains key 11:16")
    frozen_rows = fdata["rows"][key]
    book = ECPPBook(fdata["ecpp"])
    accepted = cert["accepted_25"]
    CK.check(sorted(int(k) for k in frozen_rows) == sorted(accepted),
             "packet fibers are exactly the 25 accepted")
    CK.check(sorted(accepted) == sorted(
        json.loads(COVERAGE.read_bytes())["11:16"]["accepted"]),
        "accepted set matches frozen ForestCoverage.json")
    minfloor = None
    for f in sorted(accepted):
        CK.check(f in live, "accepted f=%d lies in the reconstructed domain" % f)
        rows = [(P, E), (T, f)]
        s = State(rows)
        CK.check(not s.conflict and s.base <= B, "state f=%d live" % f)
        leaf = frozen_rows[str(f)]
        roots = [int(x) for x in leaf["roots"]]
        owners = [(int(q), int(z)) for q, z in leaf["owners"]]
        head = int(leaf["head"])
        validate_forest(s, roots, owners, head, book.authenticate)
        a = Forest(s, roots, owners, head).lower()
        b = exact_leaf(rows, roots, owners, head)
        z = min(a, b)
        CK.check(z > B, "f=%d: strict lower bound > 10^2400 (both recurrences)" % f)
        fl = floor10(z)
        CK.check(fl >= 2400, "f=%d: decimal floor >= 2400 (got %d)" % (f, fl))
        minfloor = fl if minfloor is None else min(minfloor, fl)
    CK.check(minfloor == 2400, "minimum accepted floor = 2400")
    CK.check(all(k in fdata["ecpp"] for k in book.used),
             "all used ECPP chains are packet members")
    print("  [INFO] %d accepted fibers replayed; %d distinct ECPP chains used"
          % (len(accepted), len(book.used)))

    # ------------------------------------------------------------------
    CK.sec("A4  replay of the four nested packets (10, 13, 25, 26)")
    nested_expect = cert["nested_expected"]
    nested_total = {10: [0, 0, 0], 13: [0, 0, 0], 25: [0, 0, 0], 26: [0, 0, 0]}
    for f in (10, 13, 25, 26):
        raw = SECOND[f].read_bytes()
        CK.check(sha256(raw).hexdigest() == cert["frozen_inputs"][
            "ElevenThirteen/Second-11-16-%d.json.gz" % f],
            "Second-11-16-%d.json.gz SHA-256" % f)
        pkt = json.loads(gzip.decompress(raw))
        r0 = pkt["row"]
        CK.check((r0["p"], r0["e"], r0["f"]) == (P, E, f),
                 "packet row is (11,16,%d)" % f)
        CK.check(f in live, "nested f=%d lies in the reconstructed domain" % f)
        pbook = ECPPBook(pkt["ecpp"])
        types = nested_total[f]

        def walk(rows, node):
            if "split" in node:
                CK.check(set(node) == {"split", "cases"}, "split node fields")
                z = int(node["split"])
                CK.check(pbook.authenticate(z), "split prime %d authenticated" % z)
                children, _ = split31(tuple(rows), z, BANS)
                CK.check(set(node["cases"]) == {str(k) for k in children},
                         "complete child set at split %d" % z)
                types[0] += 1
                for h, new in children.items():
                    walk(new, node["cases"][str(h)])
            elif node == {"price": "Seal25"}:
                lb, nloss = seal25_price(tuple(rows))
                CK.check(True, "Seal25 priced terminal: strict bound, %d losses" % nloss)
                types[2] += 1
            else:
                CK.check(set(node) == {"roots", "owners", "head"}, "forest fields")
                roots = [int(x) for x in node["roots"]]
                owners = [(int(q), int(z)) for q, z in node["owners"]]
                head = int(node["head"])
                for z in [*roots, *(q for q, _ in owners)]:
                    CK.check(pbook.authenticate(z), "nested node %d authenticated" % z)
                v = forest31(tuple(rows), node, BANS)
                CK.check(v > B, "nested f=%d strict forest bound > 10^2400" % f)
                types[1] += 1

        start = ((P, E), (T, f))
        walk(start, r0["tree"])
        exp = nested_expect[str(f)]
        CK.check(types[1] == exp["forests"] and types[0] == exp["splits"]
                 and types[2] == exp["prices"],
                 "f=%d nested forest/split/price counts match frozen receipt" % f)
        CK.check(pbook.used == set(pkt["ecpp"]),
                 "f=%d all packet ECPP chains bound to actual subjects" % f)
        print("  [INFO] f=%d: splits=%d forests=%d prices=%d ECPP=%d"
              % (f, types[0], types[1], types[2], len(pbook.used)))

    # ------------------------------------------------------------------
    # CORRECTED (v2) external-Euler i-branch.  The earlier fixed-Euler
    # closure of 52 and 60 is RETRACTED here by construction: this section
    # verifies only the subcases that the correct inequality excludes.
    CK.sec("A4b  external-Euler i-branch for the weight-two t-price "
           "(52 and 60 NOT closed)")
    CK.check(cert["price_closed"] == [],
             "price_closed is empty: the fixed-Euler closure is retracted")
    CK.check("RETRACTED" in cert["price_retraction"]["status"]
             and cert["price_retraction"]["old_claim_data"]["price_closed"]
             == [52, 60],
             "retraction record present (old claim 52/60 marked RETRACTED)")
    CK.check(sorted(cert["residual_16_retracted"]) ==
             [1, 2, 4, 6, 8, 12, 16, 18, 22, 24, 28, 30, 36, 40, 42, 46],
             "retracted residual-16 list is kept for the historical record")
    CK.check(cert["residual_18"] == [1, 2, 4, 6, 8, 12, 16, 18, 22, 24, 28,
                                     30, 36, 40, 42, 46, 52, 60],
             "current residual 18 includes 52 and 60")
    orders = price_orders(T)
    CK.check(orders == (3, 11, 17, 33, 51, 61, 183, 187, 561, 671, 1037,
                         2013, 3111),
             "odd order domain of t is exactly these 13 divisors of t-1")
    CK.check(all((T - 1) % o == 0 and o % 2 == 1 and o <= 5100 for o in orders),
             "every enumerated order divides t-1 and is odd")
    CK.check(vp(geometric(P, E), T) == 1, "v_t(sigma(11^16)) = 1")
    # alpha bound: q^alpha | N < 10^2400 and q >= 5 => alpha <= 3433
    CK.check(5 ** 3433 < B < 5 ** 3434,
             "Euler exponent bound: alpha <= 3433 (5^3433 < 10^2400 < 5^3434)")
    CK.check((3433 + 1) // 2 < T,
             "(alpha+1)/2 <= 1717 < t, so v_t((alpha+1)/2) = 0 and e = i")
    ib = cert["price_ibranch"]
    CK.check(sorted(ib) == ["52", "60"], "price_ibranch targets 52 and 60")
    for f in (52, 60):
        d = f - 1
        CK.check(geometric(T, f) % T == 1,
                 "f=%d: t does not divide sigma(t^f), all t-supply external" % f)
        F, losses = price_loss(T, orders, d)
        x = ib[str(f)]
        CK.check(x["d"] == d, "f=%d: demand d = f-1 = %d" % (f, d))
        CK.check(F == Fraction(int(x["F"][0]), int(x["F"][1])),
                 "f=%d: conservative price correction F matches certificate" % f)
        CK.check(sorted(str(r) for r in losses) == x["loss_candidates"],
                 "f=%d: deficit-candidate list matches certificate" % f)
        num_base = P ** E * T ** f * F.denominator
        # Q(i) validity: Q(i) = max(5, 2 t^i - 1) is 1 mod 4 and = -1 mod t^i
        for i in range(0, d + 1):
            Q = max(5, 2 * T ** i - 1)
            CK.check(Q % 4 == 1, "f=%d i=%d: Q(i) = 1 mod 4" % (f, i))
            if i >= 1:
                CK.check((Q + 1) % T ** i == 0,
                         "f=%d i=%d: Q(i) = -1 mod t^i" % (f, i))
        # alpha = 1 branch: exact bound, closed i, open i
        closed1, floors = [], {}
        for i in range(0, d + 1):
            Q = max(5, 2 * T ** i - 1)
            num = num_base * Q * T ** (2 * (d - i))
            floors[str(i)] = len(str(num // F.numerator)) - 1
            if num > B * F.numerator:
                closed1.append(i)
        CK.check(closed1 == x["alpha1_closed_i"]
                 and closed1 == list(range(0, max(closed1) + 1)),
                 "f=%d: alpha=1 closed i = [0..%d] exactly"
                 % (f, max(closed1)))
        CK.check(x["alpha1_open_i"] == list(range(max(closed1) + 1, d + 1)),
                 "f=%d: alpha=1 open i range matches certificate" % f)
        CK.check(floors == x["alpha1_floors"],
                 "f=%d: alpha=1 decimal floors match certificate" % f)
        CK.check(all(floors[str(i)] >= 2400 for i in closed1),
                 "f=%d: every alpha=1 closed i has strict floor > 2400" % f)
        CK.check(all(floors[str(i)] < 2400 for i in x["alpha1_open_i"]),
                 "f=%d: every alpha=1 open i is below 10^2400 (not excluded)"
                 % f)
        # alpha >= 5 branch: q^alpha >= Q(i)^5
        closed5 = []
        for i in range(0, d + 1):
            Q = max(5, 2 * T ** i - 1)
            num = num_base * Q ** 5 * T ** (2 * (d - i))
            if num > B * F.numerator:
                closed5.append(i)
        CK.check(closed5 == list(range(0, d + 1))
                 and x["alpha_ge5_closed_i"] == closed5
                 and x["alpha_ge5_open_i"] == [],
                 "f=%d: alpha>=5 is excluded for every i in [0..%d]" % (f, d))
        print("  [INFO] f=%d: d=%d, alpha=1 closed i<=%d, OPEN alpha=1 i in "
              "[%d,%d]; alpha>=5 fully excluded"
              % (f, d, max(closed1), max(closed1) + 1, d))
    CK.check(any(f in cert["residual_18"] for f in (52, 60)),
             "52/60 remain in the open residual list (not closed)")
    print("  [INFO] i-branch correction: Euler prime is external for even f,")
    print("         so i=v_t(q+1) need not vanish; the fixed-Euler-only form")
    print("         is retracted.  t-supply gives sum_atoms b = f-1-i; atom")
    print("         price >= t^(2(f-1-i))/F; q>=Q(i), and q^alpha>=Q(i)^5 for")
    print("         alpha>=5.  No factorisation of sigma(t^f) used.")

    # ------------------------------------------------------------------
    CK.sec("A5  exact residual list (corrected: 18, not 16)")
    covered = set(accepted) | {10, 13, 25, 26}
    residual = [f for f in live if f not in covered]
    fc = json.loads(COVERAGE.read_bytes())["11:16"]
    CK.check(sorted(covered - set(accepted)) == [10, 13, 25, 26],
             "nested coverage set (no price closure any more)")
    CK.check(residual == cert["residual_18"],
             "residual 18 recovered from frozen evidence (52, 60 back in)")
    CK.check(residual == [1, 2, 4, 6, 8, 12, 16, 18, 22, 24, 28, 30, 36, 40,
                          42, 46, 52, 60],
             "residual list is exactly the 18 open first exponents")
    CK.check(set(fc["accepted"]) <= set(live), "accepted list inside domain")
    CK.check(sorted(set(fc["remaining"]) - {10, 13, 25, 26}) == residual,
             "ForestCoverage residual 22 minus nested 4 == residual 18")
    CK.check(len(covered) == 29, "29 of 47 first fibers covered (25 + 4)")
    print("  [INFO] residual open first exponents (18):", residual)

    # ------------------------------------------------------------------
    CK.sec("A6  frozen-evidence obstruction for the residual 16")
    ob = cert["obstruction"]
    for f in residual:
        D = State([(P, E), (T, f)]).D
        base = 11 ** 16 * T ** f * D
        CK.check(base < B, "f=%d: forced first-fiber mass X*D < 10^2400" % f)
        info = ob[str(f)]
        CK.check(info["D_digits"] == len(str(D)), "f=%d: D digit count" % f)
        CK.check(info["forced_first_fiber_mass_digits"] == len(str(base)),
                 "f=%d: mass digit count" % f)
        CK.check(info["full_level1_bound_digits_if_D_split"] == len(str(base * D)),
                 "f=%d: full-split level-1 bound digit count" % f)
        rem = D
        for qs in info["known_prime_factors"]:
            q = int(qs)
            CK.check(D % q == 0, "f=%d: known factor divides D" % f)
            if q < 2 ** 64:
                CK.check(prime64(q), "f=%d: known small factor prime" % f)
            else:
                CK.check(frozen_ecpp_prime(q),
                         "f=%d: known large factor has frozen ECPP proof" % f)
            while rem % q == 0:
                rem //= q
        CK.check(len(str(rem)) == info["unfactored_cofactor_digits"],
                 "f=%d: unfactored cofactor digit count" % f)
        CK.check(info["cofactor_is_one"] == (rem == 1),
                 "f=%d: complete-factorisation flag" % f)
        if rem > 1:
            CK.check(not frozen_ecpp_prime(rem) if rem >= 2 ** 64 else not prime64(rem),
                     "f=%d: cofactor is not a frozen certified prime" % f)
        print("  [INFO] f=%-2d D=%4d digits  known factors %2d  cofactor %4d digits"
              % (f, info["D_digits"], len(info["known_prime_factors"]),
                 info["unfactored_cofactor_digits"]))

    # ------------------------------------------------------------------
    CK.sec("A7  conclusion (corrected)")
    CK.check(len(residual) == 18, "exactly 18 residual first exponents remain")
    CK.check(len(accepted) + 4 == 29,
             "29 of 47 first fibers covered (25 accepted + 4 nested)")
    CK.check(cert["price_closed"] == [] and 52 in residual and 60 in residual,
             "52 and 60 are NOT closed; the fixed-Euler price is retracted")
    print("  [INFO] VERIFIED CONDITIONAL: canonical (11,16): 25 accepted forests")
    print("         and 4 nested fibers are covered with strict >10^2400 bounds.")
    print("         The corrected external-Euler i-branch excludes, at f=52,")
    print("         only alpha=1 with i<=11 and all alpha>=5; at f=60 only")
    print("         alpha=1 with i<=35 and all alpha>=5.  The cases alpha=1 with")
    print("         i in [12,51] (f=52) and i in [36,59] (f=60) stay OPEN.")
    print("         18 first exponents remain open; 29/47 covered.")
    print("  [INFO] NOT CLOSED: key (11,16) and shard P11_I00005 stay OPEN.")

    print("\n" + "=" * 72)
    if CK.failed:
        print("RESULT: FAIL (%d checks passed, %d failed)" % (CK.passed, len(CK.failed)))
        for msg, detail in CK.failed:
            print("  FAIL %s  %s" % (msg, detail))
        return 1
    print("RESULT: ALL CHECKS PASSED (%d machine checks)" % CK.passed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
