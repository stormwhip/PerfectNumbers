import sys
sys.setrecursionlimit(300000)
"""Independent stdlib-only verifier for the Overnight7ThirtyFour covering
certificate of canonical key (7,34).

Run:
  python -I -S -B -X int_max_str_digits=0 Verify.py <sealed.json>

It reconstructs the exact first-valuation domain of t=77192844961 from the
frozen inputs (N odd perfect, N<=10^2400, 19 not dividing N, v_7(N)=34), then
for every residual first exponent f checks the strict forest certificate with
two *independent* arithmetic recurrences (both must give a lower bound strictly
above 10^2400), and authenticates every prime: deterministic Miller-Rabin below
2^64 and either a projective ECPP chain or a Pocklington certificate above.
Nothing here imports the discovery code.
"""
import gzip
import json
import sys
from functools import lru_cache
from math import gcd, isqrt, prod

B = 10 ** 2400
ROOT = 7
E = 34
T = 77192844961
BANS = (19,)
FACT = (29, 2801, 4733, 2127431041, T)
RESIDUAL = (1, 4, 6, 10, 16, 18, 22, 24, 28, 30, 34, 36, 40, 42, 46, 52, 58,
            60, 66, 72, 78)


# ---------------------------------------------------------------- arithmetic
def sig(p, e):
    """sigma(p^e) as an exact Horner sum; no geometric shortcut."""
    a = 0
    for _ in range(e + 1):
        a = a * p + 1
    return a


def vp(n, p):
    assert n > 0 and p > 1
    a = 0
    while n % p == 0:
        n //= p
        a += 1
    return a


def odd(x):
    return x >> vp(x, 2)


def prime64(n):
    if not 2 <= n < 2 ** 64:
        return False
    for r in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % r == 0:
            return n == r
    d = n - 1
    s = 0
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


def level(n, t, s, a, P):
    """Frozen projective ECPP level (Atkin-Goldwasser-Kilian style step)."""
    def need(c, msg):
        if not c:
            raise ValueError(msg)
    m = n + 1 - t
    need(n > 3 and gcd(n, 6) == 1 and t * t < 4 * n and s > 0 and m % s == 0,
         'invalid trace/factor')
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
    """Authenticate primes from the sealed chain pools."""

    def __init__(self, ecpp, pock):
        self.ecpp = ecpp
        self.pock = pock
        self.seen = set()
        self.used_ecpp = set()
        self.used_pock = set()

    def certify(self, p, depth=0):
        assert type(p) is int and p > 1 and depth < 64, (
            'bad prime/depth', p, type(p), depth)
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
                assert rows, 'empty chain'
                for row in rows:
                    assert row[0] == n, 'chain subject mismatch'
                    n = level(*row)
            assert prime64(n), 'chain terminus not a 64-bit prime'
            self.seen.add(p)
            return True
        assert str(p) in self.pock, ('uncertified prime', p, p.bit_length())
        rec = self.pock[str(p)]
        self.used_pock.add(p)
        fac = [(int(q), int(e)) for q, e in rec['factors']]
        F = prod(q ** e for q, e in fac)
        assert (p - 1) % F == 0, 'F does not divide p-1'
        assert F * F > p, 'Pocklington fraction too small'
        wit = {int(q): int(a) for q, a in rec['witness'].items()}
        assert set(wit) == {q for q, e in fac}, 'witness roster'
        for q, e in fac:
            self.certify(q, depth + 1)
            a = wit[q]
            assert 1 < a < p
            assert pow(a, p - 1, p) == 1, 'Fermat failure'
            assert gcd(pow(a, (p - 1) // q, p) - 1, p) == 1, 'Lucas failure'
        self.seen.add(p)
        return True


# ------------------------------------------------------- exact domain kernel
@lru_cache(maxsize=None)
def exact_state(rows, bans):
    """Rows is a tuple ((p,e),...).  Returns (x, s, m) with m=lcm(x,s), or None."""
    if any(p in bans for p, _ in rows):
        return None
    if len({p for p, _ in rows}) != len(rows):
        return None
    if sum(e % 2 for _, e in rows) > 1:
        return None
    if any(e % 2 and (e % 4, p % 4) != (1, 1) for p, e in rows):
        return None
    x = prod(p ** e for p, e in rows)
    s = odd(prod(sig(p, e) for p, e in rows))
    m = x // gcd(x, s) * s
    if m <= B and 2 * x >= prod(sig(p, e) for p, e in rows):
        if gcd(m, prod(bans)) == 1 and gcd(m // x, x) == 1:
            return (x, s, m)
    return None


def split(rows, bans, q):
    """All directly live exact first exponents of compelled prime q."""
    st = exact_state(rows, bans)
    assert st is not None, 'prefix not viable'
    x, s, m = st
    assert x % q and s % q == 0 and q not in bans and q > 2 and q % 2
    required = vp(s, q)
    n = s
    while n % q == 0:
        n //= q
    paid = x // gcd(x, n) * n
    fixed_odd = any(e % 2 for _, e in rows)

    def legal(f):
        return f % 2 == 0 or (not fixed_odd and q % 4 == f % 4 == 1)

    live = {}
    f = required
    while paid * q ** f <= B:
        if legal(f):
            nr = rows + ((q, f),)
            if exact_state(nr, bans) is not None:
                live[f] = nr
        f += 1
    return live, f


# -------------------------------------------------- strict forest recurrence A
def forest_capacity(rows, roots, owners, head, bans=(19,)):
    """Parity-capacity DP: one Euler coupon, exact activations, size tail."""
    st = exact_state(rows, bans)
    assert st is not None
    x, s, m = st
    D = m // x
    fixed_euler = any(e % 2 for _, e in rows)
    children = {q: [] for q in [*roots, *(q for q, _ in owners)]}
    for q, z in owners:
        children[z].append(q)
    pool = x * D * prod(q for q, _ in owners)
    ban = prod(bans)
    sentinel = B + 1

    def join(left, right):
        a, b = left
        c, d = right
        return min(sentinel, a * c), min(sentinel, a * d, b * c)

    @lru_cache(maxsize=None)
    def lower(p, required):
        ordinary = either = sentinel
        for parity in (0, 1):
            if parity and (fixed_euler or p % 4 != 1 or gcd(p + 1, ban) > 1):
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
                        ordinary = min(ordinary, value[0])
                        either = min(either, value[1])
                e += step
            tail = p ** e
            if not parity:
                ordinary = min(ordinary, tail)
            either = min(either, tail)
        return ordinary, either

    hs = {p: vp(D, p) for p in roots}
    assert all(hs.values())
    value = (1, 1)
    for p in roots:
        value = join(value, lower(p, hs[p]))
    factor = x * (D // prod(p ** hs[p] for p in roots))
    return factor * value[int(not fixed_euler)]


# ------------------------------------------------ strict forest recurrence B
def forest_absence(rows, roots, owners, head, bans=(19,)):
    """Second, differently written two-state recurrence; must also exceed B."""
    x = prod(p ** e for p, e in rows)
    raw = prod(sig(p, e) for p, e in rows)
    fixed_euler = any(e % 2 for _, e in rows)
    s = odd(raw)
    D = s
    for p, _ in rows:
        while D % p == 0:
            D //= p
    pool = x * D * prod(q for q, _ in owners)
    ban = prod(bans)
    children = {q: [] for q in [*roots, *(q for q, _ in owners)]}
    for q, z in owners:
        children[z].append(q)

    @lru_cache(maxsize=None)
    def solve(p, h):
        plain = special = B + 1
        for is_euler in (False, True):
            if is_euler and (fixed_euler or p % 4 != 1 or gcd(p + 1, ban) > 1):
                continue
            best = special if is_euler else plain
            e = h + ((1 - h) % 4 if is_euler else h % 2)
            step = 4 if is_euler else 2
            n = 0
            while n < head and p ** e < best:
                ss = (p * p ** e - 1) // (p - 1)
                if gcd(ss, ban) == 1:
                    n += 1
                    ss //= 1 + is_euler
                    other = ss
                    while (g := gcd(other, pool)) > 1:
                        other //= g
                    full = [solve(q, vp(ss, q)) for q in children[p]
                            if ss % q == 0]
                    a = p ** e * other * prod(v for v, _ in full)
                    if not is_euler:
                        plain = min(plain, a)
                    cand = [special, a]
                    if not is_euler and not fixed_euler:
                        cand.extend(a // v * w for v, w in full)
                    special = min(cand)
                    best = special if is_euler else plain
                e += step
            if not is_euler:
                plain = min(plain, p ** e)
            special = min(special, p ** e)
        return plain, (special if not fixed_euler else plain)

    hs = {p: vp(D, p) for p in roots}
    assert all(hs.values())
    base = x * (D // prod(p ** hs[p] for p in roots))
    vals = [solve(p, hs[p]) for p in roots]
    total = base * prod(v for v, _ in vals)
    return min([total] + [total // v * w for v, w in vals]) if not fixed_euler else total


# ------------------------------------------------------------- forest checks
def check_forest(rows, node, head, book):
    assert set(node) == {'type', 'roots', 'owners', 'head'} and node['type'] == 'forest'
    roots = node['roots']
    owners = [tuple(z) for z in node['owners']]
    hd = node['head']
    assert type(hd) is int and 1 <= hd <= 1024 and hd == head
    assert len(roots) == len(set(roots)) and roots
    st = exact_state(rows, BANS)
    assert st is not None
    x, s, m = st
    D = m // x
    V = set(roots) | {q for q, _ in owners}
    assert len(V) == len(roots) + len(owners), 'prime appears twice'
    ban = set(BANS)
    for p in V:
        assert p > 2 and p not in dict(rows) and p not in ban
        book.certify(p)
    for p in roots:
        assert D % p == 0, 'root not compelled'
    for q, z in owners:
        assert D % q != 0, 'owner is compelled'
        assert z in V
    kids = {q: [] for q in V}
    for q, z in owners:
        kids[z].append(q)
    seen = set()
    stack = list(roots)
    while stack:
        z = stack.pop()
        assert z not in seen, 'cycle / repeated'
        seen.add(z)
        stack.extend(kids[z])
    assert seen == V, 'unreachable node'
    a = forest_capacity(rows, roots, owners, hd, BANS)
    b = forest_absence(rows, roots, owners, hd, BANS)
    return a, b


def main():
    assert __debug__, 'assertions must be enabled'
    if len(sys.argv) != 2:
        raise SystemExit('usage: Verify.py <sealed.json>')
    path = sys.argv[1]
    raw = open(path, 'rb').read()
    doc = json.loads(gzip.decompress(raw))
    assert set(doc) == {'key', 'ban', 'open', 'records', 'ecpp',
                        'pocklington'}, 'packet schema'
    assert tuple(doc['key']) == (ROOT, E) and tuple(doc['ban']) == BANS
    assert prod(FACT) == sig(ROOT, E), 'frozen sigma factorisation'
    # -- exact domain reconstruction ------------------------------------
    assert sig(ROOT, E) == prod(FACT)
    domain, tail = split(((ROOT, E),), BANS, T)
    assert len(domain) == 78 and tail == 217 and max(domain) == 108
    assert sorted(domain) == sorted(
        [1, 2, 4, 5, 6, 8, 9, 10, 12, 13, 14, 16, 18, 20, 21, 22, 24, 25, 26,
         28, 29, 30, 32, 33, 34, 36, 37, 38, 40, 41, 42, 44, 45, 46, 48, 49,
         50, 52, 54, 56, 57, 58, 60, 61, 62, 64, 65, 66, 68, 69, 70, 72, 73,
         74, 76, 77, 78, 80, 81, 82, 84, 85, 86, 88, 90, 92, 93, 94, 96, 97,
         98, 100, 101, 102, 104, 105, 106, 108])
    book = PrimeBook(doc['ecpp'], doc['pocklington'])
    open_firsts = set(doc['open'])
    assert open_firsts <= set(domain), 'open first not in exact domain'
    done = set()
    floors = []
    for rec in doc['records']:
        assert set(rec) == {'f', 'P', 'bad', 'tree'}
        f = rec['f']
        assert f in domain and f not in done, 'duplicate/undefined first'
        assert f not in open_firsts, 'first both covered and open'
        done.add(f)
        rows = tuple(tuple(x) for x in rec['P'])
        assert rows[0] == (ROOT, E) and rows[1] == (T, f), 'wrong exact prefix'
        assert exact_state(rows, BANS) is not None
        assert tuple(rec['bad']) == BANS
        a, b = check_forest(rows, rec['tree'], rec['tree']['head'], book)
        assert a > B, ('recurrence A not strict', f, a)
        assert b > B, ('recurrence B not strict', f, b)
        floors.append(min(len(str(a)), len(str(b))) - 1)
        print('PASS first %2d  recurrenceA 10^%d  recurrenceB 10^%d'
              % (f, len(str(a)) - 1, len(str(b)) - 1), flush=True)
    assert not (done & open_firsts)
    assert done | open_firsts == set(RESIDUAL), (
        'residual partition mismatch', sorted((done | open_firsts) ^ set(RESIDUAL)))
    if not open_firsts:
        print('PASS COMPLETE key (7,34): all %d residual first exponents '
              'strictly excluded; minimum strict floor 10^%d'
              % (len(done), min(floors)), flush=True)
    else:
        print('PASS PARTIAL key (7,34): %d/%d residual firsts strictly '
              'excluded; OPEN = %s; minimum strict floor 10^%d'
              % (len(done), len(RESIDUAL), sorted(open_firsts), min(floors)),
              flush=True)
    print('ECPP subjects used %d, Pocklington subjects used %d'
          % (len(book.used_ecpp), len(book.used_pock)), flush=True)


if __name__ == '__main__':
    main()

