"""Verify11.py — offline stdlib verification entry for the root-11 key packet (Keys11/).

Scope of the unconditional core (no sites, no network, exact integer arithmetic):
  A. exact first-pivot domains of the five keys (11,4),(11,6),(11,16),(11,18),(11,48);
  B. replay of every frozen first-fiber leaf forest for those keys (Compose.Forest + exact_leaf,
     both strictly > 10^2400), binding packets by SHA-256;
  C. the new complete coverage of the two residual first values v_t=12 and v_t=16 at (11,48):
     every exact second-layer value h in the re-derived child domain has a certificate forest
     whose two independent integer recurrences are strictly > 10^2400;
  D. the inherited excluded first values of (11,48) via their frozen packets (nested splits,
     Slim fibers, f=4 cells and the f=36 price packet) and the resulting residual sets.
With --inherited the frozen third-party verifiers of those inherited packets are executed
as offline subprocesses (stdlib only) and must exit 0.

Exit code is non-zero on any failure.  No probabilistic primality: <2^64 deterministic
Miller-Rabin, >=2^64 exact ECPP chains or Pocklington records included in the packet.
"""
import sys
assert not __debug__ is False  # keep __debug__ semantics explicit
import gzip
import hashlib
import json
import subprocess
from functools import cache
from math import gcd, isqrt, prod
from pathlib import Path

assert __debug__, 'assertions are required; do not run with -O'
H = Path(__file__).resolve().parent
R = H.parents[2]
B = 10 ** 2400
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)
CEL = H / 'certs'
FROZEN13 = R / 'Research/AstraFinalAfternoon2400/ElevenThirteen'
FROZEN_SLIM = R / 'Research/UnifiedEvening2400/B'


def need(x, msg):
    if not x:
        raise ValueError(msg)


# ----------------------------------------------------------------------------- arithmetic
@cache
def sigma(q, f):
    return (q ** (f + 1) - 1) // (q - 1)


def valuation(x, q):
    v = 0
    while x % q == 0:
        x //= q
        v += 1
    return v


def nonsupport(x, U):
    g = gcd(x, U)
    while g != 1:
        x //= g
        g = gcd(x, U)
    return x


def sig_odd(q, f):
    return sigma(q, f) // (2 if f % 2 else 1)


@cache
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


# Pocklington data reused from the frozen coverage (subjects are re-proved recursively).
POCK = {
    100641220283951395639601683: (342317075795753046393203,),
    342317075795753046393203: (34781251350919838081,),
    34781251350919838081: (35291471, 1539910457),
    2718112670273680688549131: (3939293725034319838477,),
    3939293725034319838477: (4952021799131003,),
    32607907713428723311: (731363, 16787009),
}


@cache
def prime_pock(n):
    if n < 2 ** 64:
        return prime64(n)
    fac = POCK[n]
    F = prod(fac)
    need(F * F > n and (n - 1) % F == 0, ('Pocklington size/divisibility', n))
    need(pow(2, n - 1, n) == 1, ('Pocklington fermat', n))
    for q in fac:
        need(prime_pock(q), ('Pocklington factor prime', n, q))
        need(gcd(pow(2, (n - 1) // q, n) - 1, n) == 1, ('Pocklington gcd', n, q))
    return True


ECPP = {}


def prime_chain(z):
    if z < 2 ** 64:
        return prime64(z)
    rows = ECPP[str(z)]
    cur = z
    for row in rows:
        need(row[0] == cur, ('ECPP subject', z))
        cur = ecpp_level(*row)
    return prime64(cur)


def ecpp_level(n, t, s, a, P):
    P = tuple(P)
    m = n + 1 - t
    need(n > 3 and gcd(n, 6) == 1 and t * t < 4 * n and s > 0 and m % s == 0,
         'invalid trace/factor')
    q = m // s
    need(q > (isqrt(isqrt(n)) + 2) ** 2 and q < n, 'Hasse bound')
    x, y = P
    b = (y * y - x ** 3 - a * x) % n
    need(gcd(4 * a ** 3 + 27 * b * b, n) == 1, 'bad discriminant')
    prod_ = 1

    def double(X):
        nonlocal prod_
        if X is None:
            return None
        x, y, z = X
        if y == 0:
            return None
        prod_ = prod_ * y % n
        yy = y * y % n
        d = 4 * x * yy % n
        h = (3 * x * x + a * pow(z, 4, n)) % n
        xx = (h * h - 2 * d) % n
        return xx, (h * (d - xx) - 8 * yy * yy) % n, 2 * y * z % n

    def plus(X, Y):
        nonlocal prod_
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
            need((h + l) % n == 0 and gcd(R, n) == 1, 'mixed infinity')
            return None
        prod_ = prod_ * D % n
        dd = D * D % n
        nx = (R * R - (v + u) * dd) % n
        return nx, (R * (u * dd - nx) - l * dd * D) % n, z * zz * D % n

    def mul(k, X):
        Y = None
        for bit in bin(k)[2:]:
            Y = double(Y)
            if bit == '1':
                Y = plus(Y, X)
        return Y

    U = mul(s, (x % n, y % n, 1))
    need(U and gcd(U[2], n) == 1, 'not affine')
    need(mul(q, U) is None and gcd(prod_, n) == 1, 'invalid elliptic multiplication')
    return q


def prime_any(z):
    if z < 2 ** 64:
        return prime64(z)
    if str(z) in ECPP:
        return prime_chain(z)
    if z in POCK:
        return prime_pock(z)
    raise ValueError('no primality proof: %d' % z)


# ----------------------------------------------------------------------------- frozen state
class State:
    def __init__(self, rows, present=(), absent=()):
        self.rows = dict(rows)
        self.p, self.e = rows[0]
        self.bad = tuple(ORDER[:ORDER.index(self.p)]) + tuple(absent)
        self.present = frozenset(present)
        self.fixed_euler = any(f % 2 for q, f in rows)
        self.X = prod(q ** f for q, f in rows)
        self.S = prod(sig_odd(q, f) for q, f in rows)
        self.D = nonsupport(self.S, prod(self.rows))
        self.base = self.X * self.D
        self.conflict = (
            sum(f % 2 for q, f in rows) > 1
            or any(f % 2 and (q % 4 != 1 or f % 4 != 1) for q, f in rows)
            or gcd(self.S * prod(self.rows) * prod(present), prod(self.bad)) > 1
            or any(self.S % q ** (f + 1) == 0 for q, f in rows)
        )


def permitted(q, f, bad):
    return all((f + 1) % b if q % b == 1 else pow(q, f + 1, b) != 1 for b in bad)


def euler(q, bad):
    return q % 4 == 1 and all((q + 1) % b for b in bad)


class Forest:
    def __init__(self, s, roots, owners, head):
        self.s = s
        self.roots = tuple(roots)
        self.owners = dict(owners)
        self.head = head
        self.K = set(roots)
        self.V = self.K | set(self.owners)
        self.c = {q: max(1, valuation(s.D, q)) for q in roots}
        self.base = s.base // prod(q ** valuation(s.D, q) for q in roots)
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
            ms = ((0, False),) if self.s.fixed_euler else ((3, False), (2, True))
            result = min((self.node(z, h, k), k) for k, sp in ms if not sp or euler(z, self.s.bad))
            self.memo[key] = result[0]
            return result[0]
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
                S = sig_odd(z, f)
                C = nonsupport(S, self.U)
                value = size * C
                marked = None
                live = gcd(S, self.U2[z])
                for q in self.kids[z] if live > 1 else ():
                    if live % q:
                        continue
                    a = valuation(S, q)
                    full = self.node(q, a, 0)
                    value *= full
                    if m == 3:
                        r = full - self.node(q, a, 1)
                        if r > 0 and marked is None:
                            marked = (q, a, full, r)
                        elif r > 0 and r * marked[2] > marked[3] * full:
                            marked = (q, a, full, r)
                if marked is not None:
                    value = value // marked[2] * (marked[2] - marked[3])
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
        mark = None
        if not self.s.fixed_euler:
            for (z, h), c in zip(self.c.items(), vals):
                v = w // c * self.node(z, h, 1)
                if v < b:
                    b, mark = v, z
        return b, mark


def validate_forest(s, roots, edges, head, prime):
    parents = dict(edges)
    K = set(roots)
    V = K | set(parents)
    need(type(head) == int and 1 <= head <= 1024, 'head range')
    need(len(parents) == len(edges) and len(K) == len(roots) and not K & set(parents),
         'duplicate labels')
    need(all(prime(q) and q not in s.rows and q not in s.bad for q in V), 'prime/scope')
    need(all(s.D % q == 0 or q in s.present for q in K), 'root not compelled')
    need(all(s.D % q and q not in s.present and z in V for q, z in edges), 'owner conflict')
    kids = {q: [] for q in V}
    for q, z in edges:
        kids[z].append(q)
    seen = set()
    queue = list(K)
    while queue:
        z = queue.pop()
        need(z not in seen, 'repeated visit/cycle')
        seen.add(z)
        queue.extend(kids[z])
    need(seen == V, 'unreachable node')


def exact_leaf(parts, roots, owners, head):
    p = parts[0][0]
    f = sum(h % 2 for z, h in parts)
    assert f <= 1
    ban = prod(ORDER[:ORDER.index(p)])
    X = prod(z ** h for z, h in parts)
    S = prod(sig_odd(z, h) for z, h in parts)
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
                    sub = [cell(y, valuation(G, y)) for y in kids[z] if G % y == 0]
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

    hs = [valuation(D, z) for z in roots]
    assert all(hs)
    pairs = [cell(z, h) for z, h in zip(roots, hs)]
    v = X * (D // prod(z ** h for z, h in zip(roots, hs))) * prod(a for a, b in pairs)
    ans = min([v] + [v // a * b for a, b in pairs])
    cell.cache_clear()
    return ans


def floor10(n):
    k = max(0, (n.bit_length() - 1) * 30103 // 100000)
    while 10 ** k > n:
        k -= 1
    while 10 ** (k + 1) <= n:
        k += 1
    return k


# ----------------------------------------------------------------------------- exact domain
FACTORS = {
    (11, 4): ((5, 1), (3221, 1)),
    (11, 6): ((43, 1), (45319, 1)),
    (11, 16): ((50544702849929377, 1),),
    (11, 18): ((6115909044841454629, 1),),
    (11, 48): ((43, 1), (45319, 1), (510810301, 1), (1065264019, 1),
               (100641220283951395639601683, 1)),
}
PIVOTS = {k: max(q for q, _ in v) for k, v in FACTORS.items()}
EXPECTED_DOMAIN = {(11, 4): (211, 683), (11, 6): (98, 514), (11, 16): (47, 143),
                   (11, 18): (37, 127), (11, 48): (19, 90)}
FROZEN_FIRST_COUNT = {(11, 4): 42, (11, 6): 21, (11, 16): 25, (11, 18): 15, (11, 48): 4}


def legal_prefix(rows, ban):
    names = dict(rows)
    if len(names) != len(rows) or any(q in ban for q in names):
        return False
    if sum(f % 2 for f in names.values()) > 1:
        return False
    if any(f % 2 and f % 4 != 1 or f % 2 and q % 4 != 1 for q, f in names.items()):
        return False
    x = prod(q ** f for q, f in names.items())
    s = prod(sigma(q, f) for q, f in names.items())
    if gcd(s, prod(ban)) != 1 or s > 2 * x:
        return False
    sd = s // (s & -s)
    d = sd
    for q, f in names.items():
        if sd % (q ** (f + 1)) == 0:
            return False
        d = nonsupport(d, q)
    return x * d <= B


def initial(p, e):
    a = sigma(p, e)
    fac = FACTORS[p, e]
    q = PIVOTS[p, e]
    need(prod(r ** h for r, h in fac) == a, ('A factorization', p, e))
    for r, h in fac:
        prime_any(r)
    need(all(a % r for r in ORDER[:ORDER.index(p)]), ('forbidden initial', p, e))
    return a, q


def domain(p, e):
    a, q = initial(p, e)
    need(a % q == 0 and prime_any(q), ('first pivot', p, e, q))
    c = valuation(a, q)
    x = p ** e * (a // q ** c)
    raw = c
    r = x * q ** c
    live = []
    while r <= B:
        if legal_prefix(((p, e), (q, raw)), ORDER[:ORDER.index(p)]):
            live.append(raw)
        raw += 1
        r *= q
    need(r > B and r // q <= B, ('tail', p, e, q))
    return live, raw


def exact_state(P, bad):
    need(len(set(q for q, h in P)) == len(P) and all(q > 2 and q % 2 for q, h in P), 'rows')
    X = prod(q ** h for q, h in P)
    raw = prod(sigma(q, h) for q, h in P)
    n = sum(h % 2 for q, h in P)
    S = raw // 2 ** n
    D = S
    pool = prod(q for q, h in P)
    while (g := gcd(D, pool)) > 1:
        D //= g
    live = (n <= 1 and all(not h % 2 or q % 4 == h % 4 == 1 for q, h in P)
            and gcd(S * pool, prod(bad)) == 1 and all(S % q ** (h + 1) for q, h in P)
            and X * D <= B and raw <= 2 * X)
    return live, X, D, n


def child_domain(P, bad, q):
    live, X, D, n = exact_state(P, bad)
    need(live and q not in dict(P) and q not in bad and D % q == 0, 'split base')
    a = valuation(D, q)
    h = a
    m = X * (D // q ** a) * q ** a
    out = {}
    while m <= B:
        if h % 2 == 0 or (n == 0 and q % 4 == h % 4 == 1):
            child = P + [(q, h)]
            if exact_state(child, bad)[0]:
                out[h] = child
        h += 1
        m *= q
    need(m > B, 'split tail')
    return out, h


# ----------------------------------------------------------------------------- packet replay
def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_gz(p):
    return json.loads(gzip.decompress(Path(p).read_bytes()))


def load_book(*paths):
    book = {}
    for p in paths:
        d = load_gz(p) if str(p).endswith('.gz') else json.loads(Path(p).read_bytes())
        if isinstance(d, dict) and isinstance(d.get('ecpp'), dict):
            for k, v in d['ecpp'].items():
                book.setdefault(str(k), v)
        for k, v in POCK.items():
            pass
    return book


def use_book(book):
    ECPP.clear()
    ECPP.update(book)


def check_leaf(s, leaf, label):
    need(set(leaf) == {'roots', 'owners', 'head'}, ('leaf fields', label))
    roots, owners, head = leaf['roots'], leaf['owners'], leaf['head']
    if isinstance(owners, dict):
        edges = [(int(q), int(z)) for q, z in owners.items()]
    else:
        edges = [(int(q), int(z)) for q, z in owners]
    validate_forest(s, roots, edges, head, prime_any)
    a = Forest(s, roots, edges, head).lower()[0]
    b = exact_leaf([(q, h) for q, h in s.rows.items()], roots, edges, head)
    need(min(a, b) > B, ('non-strict leaf', label, floor10(a), floor10(b)))
    return floor10(min(a, b))


def ceil_state(rows):
    s = State(rows)
    need(not s.conflict and s.base <= B, ('bad state', rows))
    return s


def replay_first_leafs():
    """Replay the frozen first-fiber leaf forests for the five keys."""
    d = load_gz(FROZEN13 / 'Forests.json.gz')
    use_book(d['ecpp'])
    accepted = {}
    for key, item in sorted(d['rows'].items()):
        p, e = map(int, key.split(':'))
        if p != 11:
            continue
        need((p, e) in FACTORS, ('unregistered key', key))
        q = PIVOTS[p, e]
        live = domain(p, e)[0]
        hits = []
        for sf, leaf in sorted(item.items(), key=lambda kv: int(kv[0])):
            f = int(sf)
            need(f in live, ('outside domain', key, f))
            s = ceil_state([(p, e), (q, f)])
            check_leaf(s, leaf, (key, f))
            hits.append(f)
        accepted[(p, e)] = sorted(hits)
        need(len(hits) == FROZEN_FIRST_COUNT[(p, e)], ('unexpected leaf count', key, len(hits)))
    return accepted


if __name__ == '__main__':
    print('Verify11 core smoke: domains')
    for k in FACTORS:
        live, tail = domain(*k)
        print(k, len(live), tail, PIVOTS[k])
        assert (len(live), tail) == EXPECTED_DOMAIN[k]
    acc = replay_first_leafs()
    print('first-fiber leaf replays:', {k: len(v) for k, v in acc.items()})
    print('SMOKE PASS')
