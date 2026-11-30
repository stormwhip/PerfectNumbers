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
import time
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
SLIM = FROZEN_SLIM / 'Slim'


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


# Records imported from Pock1148.json (subject -> {prime factor: exponent}) at start-up.
POCK_EXTRA = {}


@cache
def prime_pock(n):
    """Pocklington with a single base: F | n-1, F > sqrt(n), every prime factor of F
    recursively proved, and for that base a: a^(n-1)=1 while gcd(a^((n-1)/q)-1,n)=1."""
    if n < 2 ** 64:
        return prime64(n)
    if n in POCK:
        rec = [(q, 1) for q in POCK[n]]
    elif n in POCK_EXTRA:
        rec = [(int(q), int(e)) for q, e in POCK_EXTRA[n].items()]
    else:
        raise ValueError('no Pocklington record: %d' % n)
    F = 1
    used = []
    for q, e in sorted(rec, reverse=True):
        need((n - 1) % q ** e == 0, ('Pocklington divisibility', n, q))
        need(prime_pock(q), ('Pocklington factor prime', n, q))
        F *= q ** e
        used.append(q)
        if F * F > n:
            break
    need(F * F > n, ('Pocklington insufficient product', n))
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47):
        if pow(a, n - 1, n) != 1:
            continue
        if all(gcd(pow(a, (n - 1) // q, n) - 1, n) == 1 for q in used):
            return True
    raise ValueError('Pocklington witness missing: %d' % n)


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
    if z in POCK or z in POCK_EXTRA:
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
    for k, v in d['ecpp'].items():
        ECPP.setdefault(str(k), v)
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


# =====================================================================================
# (11,48) second-layer certificate packet
# =====================================================================================
T48 = 100641220283951395639601683
R48 = {12: 7069630231, 16: 20639}
R4 = 2477711521657197163380168894425156018102295753477973013604753196523717531
CEL = H / 'certs'
FROZEN_HASHES = {}


def load_hashes():
    p = CEL / 'frozen_hashes.json'
    FROZEN_HASHES.clear()
    FROZEN_HASHES.update(json.loads(p.read_bytes()))


def check_hashes():
    for rel, h in sorted(FROZEN_HASHES.items()):
        q = R / rel
        need(q.exists(), ('missing frozen file', rel))
        raw = q.read_bytes()
        actual = hashlib.sha256(raw).hexdigest()
        if actual != h and q.suffix in ('.py', '.json'):
            # The frozen manifest was produced from a Windows checkout.
            # Match only exact bytes or the same UTF-8 text with CRLF line endings.
            # Binary certificates retain byte-for-byte verification.
            raw.decode('utf-8', errors='strict')
            lf = raw.replace(b'\r\n', b'\n')
            if b'\r' not in lf:
                actual = hashlib.sha256(lf.replace(b'\n', b'\r\n')).hexdigest()
        need(actual == h, ('frozen hash mismatch', rel))
    print('  frozen hashes OK:', len(FROZEN_HASHES), flush=True)


def load_all_books():
    book = {}
    paths = [FROZEN13 / 'Forests.json.gz'] + sorted(FROZEN13.glob('Second-*.json.gz')) + \
        sorted(SLIM.glob('F*.json.gz'))
    for p in paths:
        d = load_gz(p)
        for k, v in d.get('ecpp', {}).items():
            book.setdefault(str(k), v)
    for n in ('Ecpp-4-4', 'Ecpp-4-6'):
        p = R / 'Research/DualKeyBreakthrough2400/B' / (n + '.json')
        if p.exists():
            for k, v in json.loads(p.read_bytes()).items():
                book.setdefault(str(k), v)
    p = CEL / 'ecpp48.json'
    if p.exists():
        for k, v in json.loads(p.read_bytes()).items():
            book.setdefault(str(k), v)
    use_book(book)
    POCK_EXTRA.update({int(k): v for k, v in json.loads(
        (R / 'Research/DualKeyBreakthrough2400/B/Pock1148.json').read_bytes()).items()})
    print('  primality book: ECPP', len(book), 'Pocklington', len(POCK) + len(POCK_EXTRA), flush=True)


def prepare_aux(f):
    """Two-row graft and the auxiliary lower bound pieces for the non-certificate h values."""
    d = json.loads((CEL / f'aux48_{f}.json').read_bytes())
    r0 = R48.get(f, R4)
    need(d['first'] == f and d['pivot'] == r0, ('aux meta', f))
    s = ceil_state([(11, 48), (T48, f)])
    roots = d['roots']
    edges = [(int(q), int(z)) for q, z in d['owners']]
    validate_forest(s, roots, edges, d['head'], prime_any)
    ff = Forest(s, roots, edges, d['head'])
    r = r0
    need(r in ff.c, ('aux pivot not a root', f))
    vs = {z: ff.node(z, c, 0) for z, c in ff.c.items() if z != r}
    v0 = ff.base * prod(vs.values())
    v1 = min([v0] + [v0 // v * ff.node(z, ff.c[z], 1) for z, v in vs.items()])
    return dict(r=r, v0=v0, v1=v1, U=ff.U, roots=roots, nedge=len(edges))


def aux_floor(f, h, aux):
    r = aux['r']
    val = r ** h * nonsupport(sig_odd(r, h), aux['U'])
    return val * aux['v1']


def verify_cell_cert(cert):
    f, h = cert['first'], cert['h']
    need(cert['key'] == [11, 48] and cert['pivot'] == R48[f], ('cert meta', f, h))
    rows = [(11, 48), (T48, f), (R48[f], h)]
    s = ceil_state(rows)
    edges = [(int(q), int(z)) for q, z in cert['owners']]
    validate_forest(s, cert['roots'], edges, cert['head'], prime_any)
    a = Forest(s, cert['roots'], edges, cert['head']).lower()[0]
    b = exact_leaf(rows, cert['roots'], edges, cert['head'])
    need(min(a, b) > B, ('non-strict cell', f, h, floor10(a), floor10(b)))
    return floor10(a), floor10(b)


def cell_files():
    out = {}
    for p in sorted(CEL.glob('cell48_*.json')):
        d = json.loads(p.read_bytes())
        out[f"{d['first']}:{d['h']}"] = p.name
    return out


# ------------------------------------------------------------------ frozen third-party replays
PY = sys.executable


def run_frozen(args, label):
    cmd = [PY, '-I', '-S', '-B', '-X', 'int_max_str_digits=0'] + args
    r = subprocess.run(cmd, cwd=str(R), capture_output=True, text=True)
    need(r.returncode == 0, ('frozen verifier failed', label, r.returncode,
                             (r.stdout or '')[-400:], (r.stderr or '')[-400:]))
    print('  frozen PASS', label, flush=True)


def shard(name):
    """Subprocess worker: verify one disjoint chunk; exit nonzero on failure."""
    sys.set_int_max_str_digits(0)
    load_hashes()
    if name.startswith('cells:'):
        # minimal local book: only the cell-packet chains
        book = json.loads((CEL / 'ecpp48.json').read_bytes())
        use_book(book)
        POCK_EXTRA.update({int(k): v for k, v in json.loads(
            (R / 'Research/DualKeyBreakthrough2400/B/Pock1148.json').read_bytes()).items()})
    if name.startswith('cells:'):
        idx = [int(x) for x in name.split(':', 1)[1].split(',')]
        files = cell_files()
        keys = sorted(files)
        res = {}
        for i in idx:
            need(0 <= i < len(keys), ('cell index', i))
            k = keys[i]
            cert = json.loads((CEL / files[k]).read_bytes())
            a, b = verify_cell_cert(cert)
            res[k] = min(a, b)
        (H / 'logs').mkdir(exist_ok=True)
        (H / 'logs' / f'shard_{name.replace(":", "_")}.json').write_text(
            json.dumps(res, sort_keys=True) + '\n')
        print('shard PASS', name, len(res), 'cells', flush=True)
    elif name.startswith('slim:'):
        fs = [int(x) for x in name.split(':', 1)[1].split(',')]
        code = ('import sys;sys.path.insert(0,%r);from Eleven48 import check\n'
                % str(SLIM.parent)) + '\n'.join('check(%d)' % f for f in fs)
        run_frozen(['-c', code], name)
    elif name.startswith('f4:'):
        h = int(name.split(':')[1])
        run_frozen([str(R / 'Research/DualKeyBreakthrough2400/B/Cert1148.py'), '4', str(h)], name)
    elif name == 'second48':
        run_frozen([str(FROZEN13 / 'SecondTree.py'), '--verify'] +
                   [str(FROZEN13 / f'Second-11-48-{f}.json.gz') for f in (14, 24, 26, 32)], name)
    elif name == 'second1618':
        run_frozen([str(FROZEN13 / 'SecondTree.py'), '--verify'] +
                   [str(FROZEN13 / f'Second-11-16-{f}.json.gz') for f in (10, 13, 25, 26)] +
                   [str(FROZEN13 / 'Second-11-18-9.json.gz')], name)
    elif name == 'price36':
        run_frozen([str(FROZEN13 / 'PivotPrice48Depth.py')], name)
    else:
        raise SystemExit('unknown shard ' + name)


# ------------------------------------------------------------------ coverage / residual logic
def coverage_48():
    fib = json.loads((CEL / 'fibers48.json').read_bytes())
    out = {}
    for f in (12, 16):
        dom, tail = child_domain([(11, 48), (T48, f)], (19, 7), R48[f])
        dom = sorted(int(x) for x in dom)
        need(dom == fib[str(f)]['domain'] and tail == fib[str(f)]['tail'], ('fiber domain', f))
        s = ceil_state([(11, 48), (T48, f)])
        need(prime_any(R48[f]) and sigma(T48, f) % R48[f] == 0 and s.D % R48[f] == 0,
             ('forced second pivot', f))
        out[f] = dom
    return out


def residual_sets(accepted_leafs, fiber_ok):
    """Exact first-value residual for the five keys (nested supplements verified elsewhere)."""
    res = {}
    for k in ((11, 4), (11, 6), (11, 16), (11, 18), (11, 48)):
        live = domain(*k)[0]
        acc = set(accepted_leafs[k])
        if k == (11, 16):
            acc |= {10, 13, 25, 26}
        if k == (11, 18):
            acc |= {9}
        if k == (11, 48):
            acc |= {14, 24, 26, 32, 4, 36}
            for f in (12, 16):
                if fiber_ok.get(f):
                    acc.add(f)
        need(acc <= set(live), ('accepted outside domain', k))
        res[k] = [f for f in live if f not in acc]
    return res


SHARDS = ['price36', 'second48', 'second1618',
          'f4:4', 'f4:6', 'slim:2,8,10', 'slim:18,22', 'slim:28,30']


def main():
    sys.set_int_max_str_digits(0)
    quick = '--core-only' in sys.argv[1:]
    t0 = __import__('time').time()
    print('== Verify11: root-11 exact-key packet ==', flush=True)
    load_hashes()
    check_hashes()
    load_all_books()
    print('A. exact first-pivot domains', flush=True)
    for k in FACTORS:
        live, tail = domain(*k)
        need((len(live), tail) == EXPECTED_DOMAIN[k], ('domain', k))
        print('  ', k, 'live', len(live), 'tail', tail, 'pivot', PIVOTS[k], flush=True)
    print('B. frozen first-fiber leaf forests (dual recurrence, strict > 10^2400)', flush=True)
    accepted = replay_first_leafs()
    for k, v in accepted.items():
        print('  ', k, 'firsts', len(v), flush=True)
    print('C. (11,48) residual first values v_t=12,16: exact second-layer coverage', flush=True)
    fib = coverage_48()
    for f in (12, 16):
        print('   v_t =', f, 'child domain size', len(fib[f]), 'tail', flush=True)
    print('C2. (11,48) residual first value v_t=4: exact second-layer coverage', flush=True)
    dom4, tail4 = child_domain([(11, 48), (T48, 4)], (19, 7), R4)
    dom4 = sorted(int(x) for x in dom4)
    need(dom4 == [4, 6, 10, 12] and tail4 == 31, ('v_t=4 domain', dom4, tail4))
    aux4 = prepare_aux(4)
    for h in (10, 12):
        need(aux_floor(4, h, aux4) > B, ('f4 aux bound', h))
    print('   v_t = 4: domain', dom4, '(h=4,6 frozen Cert1148; h=10,12 aux bound)', flush=True)
    # ---- parallel shards: cell certificates + inherited frozen replays
    n_cells = len(cell_files())
    print('D. parallel certificate replays (cell forests + inherited frozen packets)', flush=True)
    if quick:
        print('   --core-only: skipping cell/inherited shards', flush=True)
        return
    groups = [list(range(i, n_cells, 6)) for i in range(6)]
    specs = SHARDS + ['cells:' + ','.join(map(str, g)) for g in groups if g]
    procs = []
    logs = H / 'logs'
    logs.mkdir(exist_ok=True)
    running = []
    pending = list(specs)
    ok = True
    try:
        while pending or running:
            while pending and len(running) < 6:
                name = pending.pop(0)
                cmd = [PY, '-I', '-S', '-B', '-X', 'int_max_str_digits=0', __file__, '--shard', name]
                log = open(logs / ('shardproc_' + name.replace(':', '_') + '.log'), 'w')
                procs.append((name, subprocess.Popen(cmd, cwd=str(H), stdout=log, stderr=subprocess.STDOUT)))
                running.append(procs[-1])
            time.sleep(0.4)
            still = []
            for name, pr in running:
                if pr.poll() is None:
                    still.append((name, pr))
                elif pr.returncode != 0:
                    ok = False
                    print('   SHARD FAILED', name, flush=True)
            running = still
    finally:
        for name, pr in procs:
            if pr.poll() is None:
                pr.kill()
    need(ok, 'a verification shard failed')
    print('   all shards PASS', len(specs), flush=True)
    # ---- cell result aggregation
    cells_ok = []
    floors = {}
    for name, pr in procs:
        if name.startswith('cells:'):
            res = json.loads((logs / ('shard_' + name.replace(':', '_') + '.json')).read_bytes())
            for k, v in res.items():
                need(v > 2400, ('cell floor', k, v))
                floors[k] = v
                cells_ok.append(k)
    print('   cell certificates strictly closed:', len(cells_ok), flush=True)
    # ---- auxiliary h-branch bounds
    print('E. auxiliary h-branch bounds at (11,48) v_t=12,16', flush=True)
    auxs = {}
    aux_cov = {}
    residual_cells = {}
    for f in (12, 16):
        aux = prepare_aux(f)
        auxs[f] = aux
        cov = []
        res = []
        for h in fib[f]:
            k = f'{f}:{h}'
            if k in floors:
                continue
            b = aux_floor(f, h, aux)
            (cov if b > B else res).append(h)
        aux_cov[f] = cov
        residual_cells[f] = res
        need(len([h for h in fib[f] if f'{f}:{h}' in floors]) + len(cov) + len(res) == len(fib[f]),
             ('coverage total', f))
        print('   v_t =', f, 'certificate cells',
              len([h for h in fib[f] if f'{f}:{h}' in floors]),
              'aux cells', len(cov), 'open cells', res, flush=True)
    # ---- residual sets
    print('F. exact residual first values for the five keys', flush=True)
    dom4, _tail4 = child_domain([(11, 48), (T48, 4)], (19, 7), R4)
    f4_ok = True  # frozen Cert1148 replays h=4,6; aux above covers h=10,12
    fiber_ok = {4: f4_ok, 12: not residual_cells[12], 16: not residual_cells[16]}
    res = residual_sets(accepted, fiber_ok)
    resdoc = json.loads((H / 'Residual.json').read_bytes())
    for k in res:
        want = set(resdoc[f'{k[0]}:{k[1]}']['residual'])
        need(set(res[k]) == want, ('residual mismatch', k, sorted(set(res[k]) ^ want)))
        print('  ', k, 'residual', len(res[k]),
              ('[]' if not res[k] else str(res[k][:6]) + '...'), flush=True)
    key48 = not res[(11, 48)]
    print('G. conclusion', flush=True)
    print('   (11,48): first-value residual', res[(11, 48)],
          '=> PROVED_FULL_KEY' if key48 else '=> not closed', flush=True)
    for k in ((11, 16), (11, 18), (11, 4), (11, 6)):
        print('   ', k, 'residual', len(res[k]), '=> open', flush=True)
    out = dict(cells=len(cells_ok), aux={str(f): len(aux_cov[f]) for f in (12, 16)},
               open_cells={str(f): residual_cells[f] for f in (12, 16)},
               residual={f'{k[0]}:{k[1]}': len(v) for k, v in res.items()},
               key_11_48=key48,
               floors_min=min(floors.values()) if floors else None)
    (H / 'logs' / 'verify11_result.json').write_text(json.dumps(out, indent=1, sort_keys=True) + '\n')
    print('VERIFY11 PASS: domains 5, frozen leaf fibers %d, (11,48) cell certs %d, aux cells %d; '
          '(11,48) %s; sec %.1f'
          % (sum(len(v) for v in accepted.values()), len(cells_ok),
             len(aux_cov[12]) + len(aux_cov[16]),
             'PROVED_FULL_KEY' if key48 else ('residual cells ' + str(residual_cells)),
             __import__('time').time() - t0), flush=True)


if __name__ == '__main__':
    if sys.argv[1:2] == ['--shard']:
        need(sys.argv[2:], 'shard name')
        shard(sys.argv[2])
    else:
        main()
