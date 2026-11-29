"""Independent second-reviewer audit of the (7,34) v2 sealed packet (task-33).

Own stdlib implementation of: deterministic 64-bit MR, projective ECPP level replay, exact
Pocklington/Lucas authentication (F | p-1, F^2 > p, witness powers, recursive), the exact
first-valuation domain kernel, and BOTH strict forest recurrences (parity-capacity DP and
two-state product/absence DP).  Does not import the worker's Verify.py/Recheck.py or the frozen
discovery machinery; Compose.Forest/PivotCheck semantics were used only as the mathematical
reference, the code below is written separately.

Run:
  python -I -S -B -X int_max_str_digits=0 Audit7X34.py <sealed.json>
"""
import sys, gzip, json, hashlib
sys.setrecursionlimit(300000)
from functools import lru_cache
from math import gcd, isqrt, prod

B = 10 ** 2400
ROOT, E, T = 7, 34, 77192844961
BAN = (19,)
FACT = (29, 2801, 4733, 2127431041, T)
RESIDUAL = (1, 4, 6, 10, 16, 18, 22, 24, 28, 30, 34, 36, 40, 42, 46, 52, 58, 60, 66, 72, 78)
EXPECT_COVERED = (34, 36, 40, 42, 46, 52, 58, 60, 66, 72, 78)
EXPECT_OPEN = (1, 4, 6, 10, 16, 18, 22, 24, 28, 30)
EXPECT_FLOORS = {34: 2477, 36: 2455, 40: 2411, 42: 2406, 46: 2473, 52: 2417,
                 58: 2415, 60: 2402, 66: 2440, 72: 2551, 78: 2682}
PACKET_SHA = 'aaed0fcdc5b9b2be1f149a028caafeb7626fb2add6475a7e12ef54c5e64f86a9'


# ---------------------------------------------------------------- arithmetical helpers
def sig(p, e):
    acc = 0
    for _ in range(e + 1):
        acc = acc * p + 1
    return acc


def vp(n, p):
    k = 0
    while n % p == 0:
        n //= p
        k += 1
    return k


def odd_part(n):
    return n >> vp(n, 2)


def prime64(n):
    if not (2 <= n < 2 ** 64):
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


def ecpp_level(n, t, s, a, P):
    """Own replay of one projective ECPP level: validate n -> q, return q."""
    def ok(c, msg):
        if not c:
            raise AssertionError(msg)
    m = n + 1 - t
    ok(n > 3 and gcd(n, 6) == 1 and t * t < 4 * n and s > 0 and m % s == 0, 'trace/factor')
    q = m // s
    ok(q > (isqrt(isqrt(n)) + 2) ** 2 and q < n, 'Hasse')
    x, y = P
    b = (y * y - x * x * x - a * x) % n
    ok(gcd(4 * a * a * a + 27 * b * b, n) == 1, 'discriminant')
    prod_den = 1

    def dbl(X):
        nonlocal prod_den
        if X is None:
            return None
        x, y, z = X
        if y == 0:
            return None
        prod_den = prod_den * y % n
        yy = y * y % n
        d = 4 * x * yy % n
        h = (3 * x * x + a * pow(z, 4, n)) % n
        xx = (h * h - 2 * d) % n
        return xx, (h * (d - xx) - 8 * yy * yy) % n, 2 * y * z % n

    def add(X, Y):
        nonlocal prod_den
        if X is None:
            return Y
        if Y is None:
            return X
        x1, y1, z1 = X
        x2, y2, z2 = Y
        u = x1 * z2 * z2 % n
        v = x2 * z1 * z1 % n
        l = y1 * pow(z2, 3, n) % n
        r = y2 * pow(z1, 3, n) % n
        D = (v - u) % n
        R = (r - l) % n
        if D == 0:
            if R == 0:
                return dbl(X)
            ok((r + l) % n == 0 and gcd(R, n) == 1, 'mixed infinity')
            return None
        prod_den = prod_den * D % n
        dd = D * D % n
        nx = (R * R - (v + u) * dd) % n
        return nx, (R * (u * dd - nx) - l * dd * D) % n, z1 * z2 * D % n

    def mul(k, X):
        Y = None
        for bit in bin(k)[2:]:
            Y = dbl(Y)
            if bit == '1':
                Y = add(Y, X)
        return Y

    U = mul(s, (x % n, y % n, 1))
    ok(U is not None and gcd(U[2], n) == 1, 'not affine')
    ok(mul(q, U) is None and gcd(prod_den, n) == 1, 'projective multiplication')
    return q


class Auth:
    def __init__(self, ecpp, pock):
        self.ecpp, self.pock = ecpp, pock
        self.done = set()
        self.used_ecpp = set()
        self.used_pock = set()

    def certify(self, p, depth=0):
        assert type(p) is int and p > 1 and depth < 80, ('bad prime', p, depth)
        if p < 2 ** 64:
            assert prime64(p), ('not prime', p)
            return True
        if p in self.done:
            return True
        if str(p) in self.ecpp:
            self.used_ecpp.add(p)
            cur = p
            while cur >= 2 ** 64:
                rows = self.ecpp[str(cur)]
                assert rows, 'empty ECPP chain'
                for row in rows:
                    assert row[0] == cur, 'ECPP subject mismatch'
                    cur = ecpp_level(*row)
            assert prime64(cur), 'ECPP terminus not 64-bit prime'
            self.done.add(p)
            return True
        assert str(p) in self.pock, ('prime with no certificate (PRP-only rejected)', p,
                                     p.bit_length())
        rec = self.pock[str(p)]
        self.used_pock.add(p)
        fac = [(int(q), int(e)) for q, e in rec['factors']]
        F = 1
        for q, e in fac:
            F *= q ** e
        assert F > 1 and (p - 1) % F == 0, 'F does not divide p-1'
        assert F * F > p, 'Pocklington F^2 <= p'
        wit = {int(q): int(a) for q, a in rec['witness'].items()}
        assert set(wit) == {q for q, _ in fac}, 'Pocklington witness roster'
        for q, _e in fac:
            self.certify(q, depth + 1)
            a = wit[q]
            assert 1 < a < p
            assert pow(a, p - 1, p) == 1, 'Pocklington Fermat witness fails'
            assert gcd(pow(a, (p - 1) // q, p) - 1, p) == 1, 'Pocklington Lucas condition fails'
        self.done.add(p)
        return True


# ---------------------------------------------------------------- exact domain kernel
@lru_cache(maxsize=None)
def exact_state(rows, bans):
    if any(p in bans for p, _ in rows):
        return None
    if len({p for p, _ in rows}) != len(rows):
        return None
    if sum(e & 1 for _, e in rows) > 1:
        return None
    if any(e & 1 and (e % 4, p % 4) != (1, 1) for p, e in rows):
        return None
    x = prod(p ** e for p, e in rows)
    spans = prod(sig(p, e) for p, e in rows)
    s = odd_part(spans)
    m = x // gcd(x, s) * s
    if m <= B and 2 * x >= spans:
        if gcd(m, prod(bans)) == 1 and gcd(m // x, x) == 1:
            return x, s, m
    return None


def split_firsts(rows, bans, q):
    st = exact_state(rows, bans)
    assert st is not None, 'prefix not viable'
    x, s, m = st
    assert x % q and s % q == 0 and q not in bans and q % 2 and q > 2
    need = vp(s, q)
    rest = s
    while rest % q == 0:
        rest //= q
    paid = x // gcd(x, rest) * rest
    frozen_euler = any(e & 1 for _, e in rows)

    def legal(f):
        return f % 2 == 0 or (not frozen_euler and q % 4 == f % 4 == 1)

    live = {}
    f = need
    while paid * q ** f <= B:
        if legal(f):
            nr = rows + ((q, f),)
            if exact_state(nr, bans) is not None:
                live[f] = nr
        f += 1
    return live, f


# ---------------------------------------------------------------- recurrence A
def recurrence_A(rows, roots, owners, head, bans=BAN):
    x, s, m = exact_state(rows, bans)
    D = m // x
    frozen_euler = any(e & 1 for _, e in rows)
    kids = {}
    for q, z in owners:
        kids.setdefault(z, []).append(q)
    pool = x * D
    for q, _ in owners:
        pool *= q
    ban = prod(bans)
    CAP = B + 1

    def combine(L, R):
        a, b = L
        c, d = R
        return min(CAP, a * c), min(CAP, a * d, b * c)

    @lru_cache(maxsize=None)
    def solve(w, need):
        plain = coupon = CAP
        for euler in (0, 1):
            if euler and (frozen_euler or w % 4 != 1 or gcd(w + 1, ban) > 1):
                continue
            leap = 4 if euler else 2
            e = need + ((euler - need) % leap)
            taken = 0
            while taken < head and w ** e < (coupon if euler else plain):
                big = w ** e
                sm = (w * big - 1) // (w - 1)
                if gcd(sm, ban) == 1:
                    taken += 1
                    sa = odd_part(sm)
                    residual = sa
                    while True:
                        g = gcd(residual, pool)
                        if g <= 1:
                            break
                        residual //= g
                    val = (min(CAP, big * residual),) * 2
                    for c in kids.get(w, ()):
                        if sa % c == 0:
                            val = combine(val, solve(c, vp(sa, c)))
                    if euler:
                        coupon = min(coupon, val[0])
                    else:
                        plain = min(plain, val[0])
                        coupon = min(coupon, val[1])
                e += leap
            tail = w ** e
            if euler:
                coupon = min(coupon, tail)
            else:
                plain = min(plain, tail)
        return plain, coupon

    hs = {p: vp(D, p) for p in roots}
    assert all(hs.values())
    acc = (1, 1)
    for p in roots:
        acc = combine(acc, solve(p, hs[p]))
    base = x * (D // prod(p ** hs[p] for p in roots))
    return base * acc[1 if not frozen_euler else 0]


# ---------------------------------------------------------------- recurrence B
def recurrence_B(rows, roots, owners, head, bans=BAN):
    x = prod(p ** e for p, e in rows)
    raw = prod(sig(p, e) for p, e in rows)
    frozen_euler = any(e & 1 for _, e in rows)
    s = odd_part(raw)
    D = s
    for p, _ in rows:
        while D % p == 0:
            D //= p
    pool = x * D
    for q, _ in owners:
        pool *= q
    ban = prod(bans)
    kids = {}
    for q, z in owners:
        kids.setdefault(z, []).append(q)
    CAP = B + 1

    @lru_cache(maxsize=None)
    def solve(w, floor_e):
        plain = coupon = CAP
        for euler in (0, 1):
            if euler and (frozen_euler or w % 4 != 1 or gcd(w + 1, ban) > 1):
                continue
            bound = coupon if euler else plain
            e = floor_e + (((1 - floor_e) % 4) if euler else (floor_e % 2))
            leap = 4 if euler else 2
            cnt = 0
            while cnt < head and w ** e < bound:
                sm = (w * w ** e - 1) // (w - 1)
                if gcd(sm, ban) == 1:
                    cnt += 1
                    sa = sm // (1 + euler)
                    residual = sa
                    while True:
                        g = gcd(residual, pool)
                        if g <= 1:
                            break
                        residual //= g
                    subs = [solve(c, vp(sa, c)) for c in kids.get(w, ()) if sa % c == 0]
                    full = w ** e * residual * prod(v for v, _ in subs)
                    if not euler:
                        plain = min(plain, full)
                    pool_choices = [coupon, full]
                    if not euler and not frozen_euler:
                        pool_choices.extend(full // v * w2 for v, w2 in subs)
                    coupon = min(pool_choices)
                    bound = coupon if euler else plain
                e += leap
            tail = w ** e
            if euler:
                coupon = min(coupon, tail)
            else:
                plain = min(plain, tail)
        return plain, (coupon if not frozen_euler else plain)

    hs = {p: vp(D, p) for p in roots}
    assert all(hs.values())
    base = x * (D // prod(p ** hs[p] for p in roots))
    vals = [solve(p, hs[p]) for p in roots]
    total = base
    for v, _ in vals:
        total *= v
    if frozen_euler:
        return total
    return min([total] + [total // v * w2 for v, w2 in vals])


# ---------------------------------------------------------------- main audit
def main():
    assert __debug__, 'run with assertions enabled'
    path = sys.argv[1]
    raw = open(path, 'rb').read()
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == PACKET_SHA, ('packet SHA mismatch', sha)
    doc = json.loads(gzip.decompress(raw))
    assert set(doc) == {'key', 'ban', 'open', 'records', 'ecpp', 'pocklington'}
    assert tuple(doc['key']) == (ROOT, E) and tuple(doc['ban']) == BAN
    assert prod(FACT) == sig(ROOT, E)
    for p in FACT:
        if p < 2 ** 64:
            assert prime64(p), ('sigma factor not prime', p)
    print('PASS packet sha + key/ban + sigma(7^34) factorisation', flush=True)
    print('PASS pivot t = %d is a certified 64-bit prime: %s' % (T, prime64(T)), flush=True)

    domain, tail = split_firsts(((ROOT, E),), BAN, T)
    assert len(domain) == 78, len(domain)
    assert tail == 217 and max(domain) == 108
    assert set(domain) == set([1, 2, 4, 5, 6, 8, 9, 10, 12, 13, 14, 16, 18, 20, 21, 22, 24, 25,
                               26, 28, 29, 30, 32, 33, 34, 36, 37, 38, 40, 41, 42, 44, 45, 46,
                               48, 49, 50, 52, 54, 56, 57, 58, 60, 61, 62, 64, 65, 66, 68, 69,
                               70, 72, 73, 74, 76, 77, 78, 80, 81, 82, 84, 85, 86, 88, 90, 92,
                               93, 94, 96, 97, 98, 100, 101, 102, 104, 105, 106, 108])
    print('PASS exact domain: 78 live firsts, strict raw tail 217, max 108', flush=True)

    book = Auth(doc['ecpp'], doc['pocklington'])
    records = doc['records']
    assert {r['f'] for r in records} == set(EXPECT_COVERED)
    open_set = set(doc['open'])
    assert open_set == set(EXPECT_OPEN), sorted(open_set)
    seen = set()
    floors = {}
    for rec in records:
        assert set(rec) == {'f', 'P', 'bad', 'tree'}
        f = rec['f']
        assert f in domain and f not in seen
        assert f not in open_set
        seen.add(f)
        rows = tuple(tuple(z) for z in rec['P'])
        assert rows[0] == (ROOT, E) and rows[1] == (T, f), 'wrong exact prefix'
        assert exact_state(rows, BAN) is not None
        assert tuple(rec['bad']) == BAN
        tree = rec['tree']
        assert set(tree) == {'type', 'roots', 'owners', 'head'} and tree['type'] == 'forest'
        roots = list(tree['roots'])
        owners = [tuple(z) for z in tree['owners']]
        hd = tree['head']
        assert type(hd) is int and 1 <= hd <= 1024
        x, s, m = exact_state(rows, BAN)
        D = m // x
        assert len(roots) == len(set(roots)) and roots
        vertices = set(roots) | {q for q, _ in owners}
        assert len(vertices) == len(roots) + len(owners), 'vertex repeated'
        assert {q for q, _ in owners} == {q for q, _ in owners}, 'duplicate owner'
        for p in vertices:
            assert p > 2 and p not in dict(rows) and p not in BAN
            book.certify(p)
        for p in roots:
            assert D % p == 0, 'root not compelled by D'
        for q, z in owners:
            assert D % q != 0, 'owner is compelled'
            assert z in vertices
        kids = {v: [] for v in vertices}
        for q, z in owners:
            kids[z].append(q)
        reached = set()
        stack = list(roots)
        while stack:
            z = stack.pop()
            assert z not in reached, 'cycle/repeated node'
            reached.add(z)
            stack.extend(kids[z])
        assert reached == vertices, 'unreachable vertex'
        a = recurrence_A(rows, roots, owners, hd, BAN)
        b = recurrence_B(rows, roots, owners, hd, BAN)
        assert a > B, ('recurrence A not strict', f, a)
        assert b > B, ('recurrence B not strict', f, b)
        floors[f] = (len(str(a)) - 1, len(str(b)) - 1)
        exp = EXPECT_FLOORS[f]
        assert floors[f] == (exp, exp), ('floor mismatch vs report', f, floors[f], exp)
        print('PASS first %2d: A=10^%d B=10^%d (both strict > 10^2400)'
              % (f, floors[f][0], floors[f][1]), flush=True)
    assert not (seen & open_set)
    assert seen | open_set == set(RESIDUAL), sorted((seen | open_set) ^ set(RESIDUAL))
    assert len(book.used_pock) == 121, ('Pocklington rows used', len(book.used_pock))
    assert len(book.used_ecpp) == 1883, ('ECPP subjects used', len(book.used_ecpp))
    mn = min(min(v) for v in floors.values())
    print('PASS PARTIAL (7,34): %d/%d residual firsts strictly excluded; covered set %s; '
          'OPEN = %s; minimum strict floor 10^%d'
          % (len(seen), len(RESIDUAL), sorted(seen), sorted(open_set), mn), flush=True)
    print('ECPP subjects used %d, Pocklington rows used %d (all exact, no PRP-only)'
          % (len(book.used_ecpp), len(book.used_pock)), flush=True)
    print('AUDIT PASS sha256', sha)


if __name__ == '__main__':
    main()
