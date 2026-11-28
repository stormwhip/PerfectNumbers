#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent audit (part B) of Overnight11-16: replay of the 25 frozen
(11,16) first-fiber forests and the four nested packets
(Second-11-16-{10,13,25,26}.json.gz), with my own State/Forest/exact-leaf,
parity-capacity nested DP, Seal25 price and ECPP verification.

Auditor: auditor-one (task-14).  No worker code is imported.

Run:
    python -I -S -B -X int_max_str_digits=0 audit_11x16_b.py
Exit 0 iff all checks pass.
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
ASTRA = HERE.parent
EL = ASTRA / "ElevenThirteen"
CERT = ASTRA / "Overnight11-16" / "certificate_11x16.json"
FORESTS = EL / "Forests.json.gz"
SECOND = {f: EL / ("Second-11-16-%d.json.gz" % f) for f in (10, 13, 25, 26)}
B = 10 ** 2400
P, E, T = 11, 16, 50544702849929377
BANS = (19, 7)
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)
SEAL_S = 239337374873
SEAL_ROW = ((P, E), (T, 25), (SEAL_S, 16))


class Audit:
    def __init__(self):
        self.passed = 0
        self.failed = []

    def sec(self, t):
        print("\n== %s ==" % t)

    def check(self, cond, msg, detail=""):
        if cond:
            self.passed += 1
            print("  [PASS] %s" % msg)
        else:
            self.failed.append((msg, detail))
            print("  [FAIL] %s   %s" % (msg, detail))


A = Audit()


def is_prime64(n):
    if not isinstance(n, int) or isinstance(n, bool) or not 2 <= n < 2 ** 64:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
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


# --------------------------------------------------------------- ECPP (own affine arithmetic)
class Composite(Exception):
    pass


def ec_inv(v, n):
    v %= n
    if v == 0:
        raise Composite("zero denominator")
    g = gcd(v, n)
    if g != 1:
        raise Composite("non-unit denominator")
    return pow(v, -1, n)


def ec_add(p1, p2, a, n):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if (x1 - x2) % n == 0:
        if (y1 + y2) % n == 0:
            return None
        if y1 % n != y2 % n:
            raise Composite("inconsistent points")
        den = (2 * y1) % n
        if den == 0:
            return None
        lam = (3 * x1 * x1 + a) % n * ec_inv(den, n) % n
    else:
        lam = (y2 - y1) % n * ec_inv((x2 - x1) % n, n) % n
    x3 = (lam * lam - x1 - x2) % n
    y3 = (lam * (x1 - x3) - y1) % n
    return (x3, y3)


def ec_mul(k, pt, a, n):
    acc = None
    addend = pt
    while k:
        if k & 1:
            acc = ec_add(acc, addend, a, n)
        addend = ec_add(addend, addend, a, n)
        k >>= 1
    return acc


def ecpp_level(row):
    n, t, s, a, pt = row
    assert n > 3 and gcd(n, 6) == 1 and t * t < 4 * n and s > 0
    m = n + 1 - t
    assert m % s == 0
    q = m // s
    assert q > (isqrt(isqrt(n)) + 2) ** 2 and q < n
    x, y = pt
    b = (y * y - x ** 3 - a * x) % n
    assert gcd(4 * a ** 3 + 27 * b * b, n) == 1
    p0 = (x % n, y % n)
    u = ec_mul(s, p0, a, n)
    assert u is not None
    assert ec_mul(q, u, a, n) is None
    return q


def certify_ecpp(n, rows):
    """Verify a frozen ECPP chain: rows[i][0] == current prime, ends < 2^64."""
    cur = n
    for row in rows:
        assert row[0] == cur
        cur = ecpp_level(row)
    return is_prime64(cur)


class PrimeBook:
    def __init__(self, book):
        self.book = book
        self.used = set()

    def prime(self, z):
        if z < 2 ** 64:
            return is_prime64(z)
        key = str(z)
        if key not in self.book:
            return False
        self.used.add(key)
        return certify_ecpp(z, self.book[key])


# --------------------------------------------------------------- frozen forest convention
def geometric(p, e):
    return (p ** (e + 1) - 1) // (p - 1)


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


def floor10(n):
    k = max(0, (n.bit_length() - 1) * 30103 // 100000)
    while 10 ** k > n:
        k -= 1
    while 10 ** (k + 1) <= n:
        k += 1
    return k


def permitted(q, f, bad):
    return all((f + 1) % b if q % b == 1 else pow(q, f + 1, b) != 1 for b in bad)


def euler_ok(q, bad):
    return q % 4 == 1 and all((q + 1) % b for b in bad)


class St:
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


class Forest:
    """My transcription of the frozen Compose branch-aware outgoing forest."""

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


def exact_leaf(parts, roots, owners, head):
    """My transcription of the frozen PivotCheck.exact_leaf (direct recurrence)."""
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
    assert all(s.D % q == 0 for q in K), "root not compelled by D"
    assert all(s.D % q and z in V for q, z in owners), "owner conflict"
    kids = {q: [] for q in V}
    for q, z in owners:
        kids[z].append(q)
    seen = set()
    queue = list(K)
    while queue:
        z = queue.pop()
        assert z not in seen, "cycle"
        seen.add(z)
        queue.extend(kids[z])
    assert seen == V, "unreachable node"


# --------------------------------------------------------------- nested-packet convention
def state31(row, bans=BANS):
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


def split31(row, p, bans=BANS):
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


def forest31(row, descriptor, bans=BANS):
    """My transcription of the frozen parity-capacity nested forest DP."""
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


def seal25_price(row):
    assert row == SEAL_ROW, "Seal25 prefix mismatch"
    X, Y, ok = state31(row, BANS)
    assert ok and 16 - vp(Y, SEAL_S) == 15
    assert 3 ** 5030 <= B < 3 ** 5031
    orders = [o for o in range(3, 5032, 2) if (SEAL_S - 1) % o == 0]
    assert orders == [107]
    D = lcm(X, Y) // X
    a = 2
    while pow(a, (SEAL_S - 1) // 107, SEAL_S) == 1:
        a += 1
    g = pow(a, (SEAL_S - 1) // 107, SEAL_S)
    assert pow(g, 107, SEAL_S) == 1 and g != 1
    m = SEAL_S
    loss = {}
    for _ in range(1, 16):
        roots = {pow(g, k, m) for k in range(1, 107)}
        assert len(roots) == 106 and 1 not in roots
        for r in roots:
            assert pow(r, 107, m) == 1 and 0 < r < m
            if (r < 3 or r % 2 == 0 or r in (*dict(row), *BANS)
                    or X * lcm(D, r ** 106) > B):
                continue
            if any(pow(p, r - 1, r) != 1 for p in (2, 3, 5, 7, 11, 13, 17, 19, 23)
                   if p < r):
                continue
            loss[r] = max(loss.get(r, Fraction(1)), Fraction(m ** 106, r ** 106))
        m *= SEAL_S
        g = pow(g, SEAL_S, m)
    lb = Fraction(X * SEAL_S ** (106 * 15), prod(loss.values()))
    return lb, len(loss)


def main():
    cert = json.loads(CERT.read_bytes())

    # ------------------------------------------------------------------ 1
    A.sec("1  frozen packet hashes")
    for name, digest in cert["frozen_inputs"].items():
        f = EL / name.split("/")[-1]
        A.check(f.is_file() and sha256(f.read_bytes()).hexdigest() == digest,
                "SHA-256 of %s" % name.split("/")[-1])

    # ------------------------------------------------------------------ 2
    A.sec("2  replay of the 25 frozen first-fiber forests")
    fdata = json.loads(gzip.decompress(FORESTS.read_bytes()))
    A.check(set(fdata) == {"rows", "ecpp"}, "Forests.json.gz layout rows/ecpp")
    frozen_rows = fdata["rows"]["11:16"]
    accepted = cert["accepted_25"]
    A.check(sorted(int(k) for k in frozen_rows) == sorted(accepted),
            "frozen 11:16 fibers are exactly the 25 accepted")
    book = PrimeBook(fdata["ecpp"])
    floors = []
    for f in sorted(accepted):
        leaf = frozen_rows[str(f)]
        A.check(set(leaf) == {"roots", "owners", "head"},
                "f=%d: forest leaf has roots/owners/head" % f)
        roots = [int(x) for x in leaf["roots"]]
        owners = [(int(q), int(z)) for q, z in leaf["owners"]]
        head = int(leaf["head"])
        s = St([(P, E), (T, f)])
        A.check(not s.conflict and s.base <= B, "f=%d: state is live" % f)
        ok = True
        try:
            validate_forest(s, roots, owners, head, book.prime)
        except AssertionError as ex:
            ok = False
            A.check(False, "f=%d: forest structural validation" % f, str(ex))
        if ok:
            A.check(True, "f=%d: forest structure, primes and roots validated" % f)
        fo = Forest(s, roots, owners, head)
        b1 = fo.lower()
        b2 = exact_leaf([(P, E), (T, f)], roots, owners, head)
        A.check(b1 > B, "f=%d: outgoing-forest recurrence > 10^2400 (floor %d)"
                % (f, floor10(b1)))
        A.check(b2 > B, "f=%d: direct exact-leaf recurrence > 10^2400 (floor %d)"
                % (f, floor10(b2)))
        z = min(b1, b2)
        floors.append((f, floor10(z)))
    A.check(all(fl >= 2400 for _, fl in floors),
            "all 25 strict floors >= 2400 (min %d)" % min(fl for _, fl in floors))
    A.check(min(fl for _, fl in floors) == 2400, "minimum frozen floor is 2400")
    A.check(all(k in fdata["ecpp"] for k in book.used),
            "every used ECPP chain is a packet member")
    print("  [INFO] 25/25 forests replayed; %d distinct ECPP chains used" % len(book.used))

    # ------------------------------------------------------------------ 3
    A.sec("3  replay of the four nested packets (10, 13, 25, 26)")
    expect = {10: (1, 4, 0), 13: (1, 4, 0), 25: (3, 56, 1), 26: (2, 57, 0)}
    for f in (10, 13, 25, 26):
        raw = SECOND[f].read_bytes()
        A.check(sha256(raw).hexdigest() == cert["frozen_inputs"][
            "ElevenThirteen/Second-11-16-%d.json.gz" % f],
            "Second-11-16-%d.json.gz SHA-256" % f)
        pkt = json.loads(gzip.decompress(raw))
        A.check(set(pkt) == {"row", "ecpp"}, "f=%d: packet layout row/ecpp" % f)
        row = pkt["row"]
        A.check((row["p"], row["e"], row["f"]) == (P, E, f),
                "f=%d: packet row is (11,16,%d)" % (f, f))
        pbook = PrimeBook(pkt["ecpp"])
        types = [0, 0, 0]
        start = ((P, E), (T, f))
        A.check(state31(start, BANS)[-1], "f=%d: start state viable" % f)

        def walk(rows, node):
            if "split" in node:
                A.check(set(node) == {"split", "cases"}, "f=%d: split node fields" % f)
                z = int(node["split"])
                A.check(pbook.prime(z), "f=%d: split prime %d authenticated" % (f, z))
                children, tail = split31(tuple(rows), z, BANS)
                A.check(set(node["cases"]) == {str(k) for k in children},
                        "f=%d: exact child set at split %d (%d children)"
                        % (f, z, len(children)))
                types[0] += 1
                for h, new in children.items():
                    walk(new, node["cases"][str(h)])
            elif node == {"price": "Seal25"}:
                lb, nloss = seal25_price(tuple(rows))
                ib = lb.numerator // lb.denominator
                A.check(lb > B, "f=%d: Seal25 priced terminal strict bound > 10^2400 "
                                "(floor %d, %d losses)" % (f, floor10(ib), nloss))
                types[2] += 1
            else:
                A.check(set(node) == {"roots", "owners", "head"},
                        "f=%d: forest leaf fields" % f)
                roots = [int(x) for x in node["roots"]]
                owners = [(int(q), int(z)) for q, z in node["owners"]]
                head = int(node["head"])
                for z in [*roots, *(q for q, _ in owners)]:
                    A.check(pbook.prime(z), "f=%d: nested node %d authenticated" % (f, z))
                v = forest31(tuple(rows), node, BANS)
                A.check(v > B, "f=%d: nested parity-capacity forest bound > 10^2400 "
                               "(floor %d)" % (f, floor10(v)))
                types[1] += 1

        walk(start, row["tree"])
        A.check(tuple(types) == expect[f],
                "f=%d: split/forest/price counts %r match frozen receipt %r"
                % (f, tuple(types), expect[f]))
        A.check(pbook.used == set(pkt["ecpp"]),
                "f=%d: all packet ECPP chains bound to actual subjects" % f)
        print("  [INFO] f=%d: splits=%d forests=%d prices=%d ECPP=%d"
              % (f, types[0], types[1], types[2], len(pbook.used)))

    print("\n" + "=" * 72)
    if A.failed:
        print("AUDIT 11x16-B: FAIL (%d passed, %d failed)" % (A.passed, len(A.failed)))
        for msg, det in A.failed:
            print("  FAIL: %s   %s" % (msg, det))
        return 1
    print("AUDIT 11x16-B: ALL %d INDEPENDENT CHECKS PASSED" % A.passed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
