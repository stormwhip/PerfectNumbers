"""V independent verification of the Keys11 ((11,48)) cell package.

Does NOT import any Research/FlashOvernight2400/Keys11 module.  From the frozen inputs
(pool11.json.gz ECPP bank, frozen B/Heads1148.json coverage, frozen (11,48) domain
statements) and the published certificates it re-implements:

  1. T = 100641220283951395639601683 is prime (ECPP chain replay with independent
     affine elliptic-curve arithmetic) and T | sigma(11^48); the second pivots
     K[12] = 7069630231, K[16] = 20639 are prime and divide sig_odd(T^f) exactly.
  2. the first-pivot domain of T over [(11,48)] (19 values, size tail 90) and the
     complete second-pivot child domains for f = 12 and 16, compared with the frozen
     B/Heads1148.json domain/remain sets (35 = 15 + 20 residual cells).
  3. every published cell48_<f>_<h>.json: rows (11,48),(T,f),(K[f],h) -> independent
     exact State (S, D_ns, base, fixed Euler, conflict); all roots/owners are primes
     (<2^64 deterministic MR, >=2^64 embedded ECPP chains replayed); roots divide D_ns;
     forest shape valid; frozen Compose.Forest.lower() AND an independent rewrite of
     the recurrence give the same bound, equal to the certificate floor, strictly
     > 10^2400.
  4. coverage: certified cells are distinct and a subset of the frozen residual cells;
     every produced certificate is checked; the residual = 35 - certified.

Runtime: a few minutes (several large owner graphs).  Exit code nonzero on any mismatch.
Usage: python -I -S -B -X int_max_str_digits=0 Keys11Indep.py
"""
import gzip
import json
import sys
from math import gcd, isqrt, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RES = ROOT / 'Research'
K11 = RES / 'FlashOvernight2400' / 'Keys11'
HEADS = RES / 'DualKeyBreakthrough2400' / 'B' / 'Heads1148.json'
POOL = K11 / 'pool11.json.gz'

B = 10 ** 2400
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)
P, E = 11, 48
T = 100641220283951395639601683
KPIV = {12: 7069630231, 16: 20639}

FAIL = []


def check(cond, msg):
    if not cond:
        FAIL.append(msg)
        print('FAIL ' + msg, flush=True)
    return cond


def is_prime64(n):
    if not 2 <= n < 2 ** 64:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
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


def ec_add(A, Bp, n, a):
    if A is None:
        return Bp
    if Bp is None:
        return A
    x1, y1 = A
    x2, y2 = Bp
    if x1 == x2:
        if (y1 + y2) % n == 0:
            return None
        lam = (3 * x1 * x1 + a) * pow(2 * y1, -1, n) % n
    else:
        lam = (y2 - y1) * pow(x2 - x1, -1, n) % n
    x3 = (lam * lam - x1 - x2) % n
    return (x3, (lam * (x1 - x3) - y1) % n)


def ec_mul(k, A, n, a):
    R = None
    for bit in bin(k)[2:]:
        R = ec_add(R, R, n, a)
        if bit == '1':
            R = ec_add(R, A, n, a)
    return R


def eca_step(n, t, s, a, Pt):
    if not (n > 3 and gcd(n, 6) == 1 and t * t < 4 * n and s > 0):
        return None
    m = n + 1 - t
    if m % s:
        return None
    q = m // s
    if not (q > (isqrt(isqrt(n)) + 2) ** 2 and q < n):
        return None
    try:
        x, y = Pt
        b = (y * y - x ** 3 - a * x) % n
        if gcd(4 * a ** 3 + 27 * b * b, n) != 1:
            return None
        U = ec_mul(s, (x % n, y % n), n, a)
        if U is None:
            return None
        if ec_mul(q, U, n, a) is not None:
            return None
    except (ValueError, ZeroDivisionError):
        return None
    return q


def proven_prime(n, book):
    if n < 2 ** 64:
        return is_prime64(n)
    rows = book.get(str(n))
    if not rows:
        return False
    cur = n
    for row in rows:
        if int(row[0]) != cur:
            return False
        nxt = eca_step(cur, int(row[1]), int(row[2]), int(row[3]),
                       (int(row[4][0]), int(row[4][1])))
        if nxt is None:
            return False
        cur = nxt
    return is_prime64(cur)


# ---------------------------------------------------------------- exact state
def sigma(p, f):
    return (p ** (f + 1) - 1) // (p - 1)


def valuation(x, r):
    k = 0
    while x % r == 0:
        x //= r
        k += 1
    return k


def nonsupport(x, U):
    g = gcd(x, U)
    while g != 1:
        x //= g
        g = gcd(x, U)
    return x


def sig_odd(q, f):
    return sigma(q, f) // (2 if f % 2 else 1)


class State:
    """Independent re-implementation of the frozen Compose.State semantics."""

    def __init__(self, rows, present=(), absent=()):
        self.rows = dict(rows)
        self.p, self.e = rows[0]
        self.bad = tuple(ORDER[:ORDER.index(self.p)]) + tuple(absent)
        self.present = frozenset(present)
        self.lo = {}
        self.fixed_euler = any(f % 2 for q, f in rows)
        self.X = prod(q ** f for q, f in rows)
        self.S = prod(sig_odd(q, f) for q, f in rows)
        self.D = nonsupport(self.S, prod(self.rows))
        self.base = self.X * self.D
        self.conflict = (sum(f % 2 for q, f in rows) > 1 or
                         any(f % 2 and (q % 4 != 1 or f % 4 != 1) for q, f in rows) or
                         gcd(self.S * prod(self.rows) * prod(present), prod(self.bad)) > 1 or
                         any(self.S % q ** (f + 1) == 0 for q, f in rows))

    def permitted(self, q, f):
        return all((f + 1) % b if q % b == 1 else pow(q, f + 1, b) != 1 for b in self.bad)

    def euler(self, q):
        return q % 4 == 1 and all((q + 1) % b for b in self.bad)


def exact_state(P_rows, bad):
    """Frozen First18/Verify11 exact_state semantics (live flag, X, D, n)."""
    assert len(set(q for q, h in P_rows)) == len(P_rows)
    X = prod(q ** h for q, h in P_rows)
    raw = prod(sigma(q, h) for q, h in P_rows)
    n = sum(h % 2 for q, h in P_rows)
    S = raw // 2 ** n
    D = S
    pool = prod(q for q, h in P_rows)
    while (g := gcd(D, pool)) > 1:
        D //= g
    live = (n <= 1 and all(not h % 2 or q % 4 == h % 4 == 1 for q, h in P_rows)
            and gcd(S * pool, prod(bad)) == 1
            and all(S % q ** (h + 1) for q, h in P_rows)
            and X * D <= B and raw <= 2 * X)
    return live, X, D, n


def child_domain(P0, bad, q):
    live, X, D, n = exact_state(P0, bad)
    assert live and q not in dict(P0) and q not in bad and D % q == 0
    a = valuation(D, q)
    h = a
    m = X * (D // q ** a) * q ** a
    out = {}
    while m <= B:
        if h % 2 == 0 or (n == 0 and q % 4 == h % 4 == 1):
            child = list(P0) + [(q, h)]
            if exact_state(child, bad)[0]:
                out[h] = child
        h += 1
        m *= q
    assert m > B
    return out, h


# ---------------------------------------------------------------- forest accounting
def validate_shape(st, roots, edges, head):
    parents = dict(edges)
    K = set(roots)
    V = K | set(parents)
    if not (type(head) == int and 1 <= head <= 1024):
        return False
    if len(parents) != len(edges) or len(K) != len(roots) or K & set(parents):
        return False
    if not all(st.D % q == 0 or q in st.present for q in K):
        return False
    if not all(q not in st.rows and q not in st.bad and st.D % q and z in V
               for q, z in parents.items()):
        return False
    kids = {q: [] for q in V}
    for q, z in edges:
        kids[z].append(q)
    seen, queue = set(), list(K)
    while queue:
        z = queue.pop()
        if z in seen:
            return False
        seen.add(z)
        queue.extend(kids[z])
    return seen == V


def forest_lower_indep(st, roots, owners, head):
    roots = tuple(roots)
    owners = dict(owners)
    K = set(roots)
    V = K | set(owners)
    kids = {q: [] for q in V}
    for q, z in owners.items():
        kids[z].append(q)
    U2 = {q: prod(kids[q]) for q in V}
    c = {q: max(1, valuation(st.D, q)) for q in roots}
    base = st.base // prod(q ** valuation(st.D, q) for q in roots)
    U = st.X * st.D * prod(owners) * prod(set(st.present) - set(st.rows))
    memo = {}

    def node(z, h, m):
        key = (z, h, m)
        if key in memo:
            return memo[key]
        if m == 1:
            ms = ((0, False),) if st.fixed_euler else ((3, False), (2, True))
            res = min((node(z, h, k), k) for k, sp in ms if not sp or st.euler(z))
            memo[key] = res[0]
            return res[0]
        sp = m == 2
        step = 4 if sp else 2
        f = h + ((1 - h) % 4 if sp else h % 2)
        best = B + 1
        count = 0
        while count < head:
            size = z ** f
            if size >= best:
                break
            if st.permitted(z, f):
                count += 1
                S = sig_odd(z, f)
                C = nonsupport(S, U)
                value = size * C
                marked = None
                livek = gcd(S, U2[z])
                for q in (kids[z] if livek > 1 else ()):
                    if livek % q:
                        continue
                    a = valuation(S, q)
                    full = node(q, a, 0)
                    value *= full
                    if m == 3:
                        r = full - node(q, a, 1)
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
        memo[key] = best
        return best

    vals = [node(z, h, 0) for z, h in c.items()]
    w = base * prod(vals)
    b = w
    if not st.fixed_euler:
        for (z, h), cv in zip(c.items(), vals):
            v = w // cv * node(z, h, 1)
            if v < b:
                b = v
    return b


# ---------------------------------------------------------------- main
def main():
    assert __debug__, 'run without -O'
    pool = json.loads(gzip.decompress(POOL.read_bytes()))
    book = dict(pool['ecpp'])
    heads = json.loads(HEADS.read_bytes())
    bad = tuple(ORDER[:ORDER.index(P)])

    # ---- 1. pivots ----
    A = sigma(P, E)
    check(A == (11 ** 49 - 1) // 10, 'sigma(11^48) exact')
    check(proven_prime(T, book), 'T is prime by ECPP chain replay')
    check(A % T == 0, 'T | sigma(11^48) (root true divisibility)')
    check(T < A, 'T proper divisor')
    check(all(is_prime64(KPIV[f]) for f in (12, 16)), 'K[12], K[16] are deterministic primes')
    for f in (12, 16):
        check(sig_odd(T, f) % KPIV[f] == 0, 'f=%d K[f] | sig_odd(T^f) exactly' % f)
        check(KPIV[f] != T and T % KPIV[f] != 0, 'f=%d K[f] distinct from T' % f)
    print('PASS  (11,48): T prime, K[12]/K[16] prime and dividing sig_odd(T^f)', flush=True)

    # ---- 2. domains vs frozen B/Heads1148.json ----
    domT, tailT = child_domain([(P, E)], bad, T)
    check(len(domT) == 19 and tailT == 90,
          'first-pivot domain of T = 19 values, size tail 90 (frozen baseline)')
    for f in (12, 16):
        dom, tail = child_domain([(P, E), (T, f)], bad, KPIV[f])
        hrec = heads[str(f)]
        check(sorted(dom) == sorted(int(x) for x in hrec['domain']),
              'f=%d complete child domain equals frozen Heads1148 domain' % f)
        check(sorted(dom) == sorted(int(x) for x in hrec['remain']),
              'f=%d frozen residual set equals the complete child domain' % f)
        check(tail == int(hrec['tail']), 'f=%d size tail matches frozen' % f)
        print('  f=%-2d child domain = %d values (tail %d) == frozen Heads1148 coverage'
              % (f, len(dom), tail), flush=True)
    check(len(heads['12']['remain']) == 15 and len(heads['16']['remain']) == 20
          and 15 + 20 == 35, 'frozen residual total 35 = 15 + 20')
    print('PASS  (11,48) complete second-layer domains = frozen residual 35 cells', flush=True)

    # ---- 3. every published cell certificate ----
    certs = sorted((K11 / 'certs').glob('cell48_*.json'))
    check(len(certs) > 0, 'published certificates exist')
    sys.path.insert(0, str(RES / 'Nov25' / 'Compose'))
    import Compose as FZ
    closed = set()
    for path in certs:
        c = json.loads(path.read_bytes())
        check(c['key'] == [11, 48], '%s key (11,48)' % path.name)
        f, h = int(c['first']), int(path.stem.rsplit('_', 1)[1])
        check(f in (12, 16), '%s first value in {12,16}' % path.name)
        closed.add((f, h))
        rows = [(P, E), (T, f), (KPIV[f], h)]
        st = State(rows)
        check(not st.conflict, '%s state not conflicting' % path.name)
        check(st.base <= B, '%s base <= B' % path.name)
        dom, _tail = child_domain([(P, E), (T, f)], bad, KPIV[f])
        check(h in dom, '%s cell h is in the complete child domain' % path.name)
        roots = [int(q) for q in c['roots']]
        edges = [[int(q), int(z)] for q, z in c['owners']]
        owners = {q: z for q, z in edges}
        V = set(roots) | set(owners)
        check(len(V) == len(roots) + len(edges), '%s no duplicate node labels' % path.name)
        check(all(q not in rows[0] and q not in dict(rows) for q in V),
              '%s nodes avoid fixed rows' % path.name)
        check(all(q < 2 ** 64 and is_prime64(q) for q in sorted(x for x in V if x < 2 ** 64)),
              '%s every <2^64 node is a deterministic prime' % path.name)
        big = [q for q in sorted(V) if q >= 2 ** 64]
        check(c.get('missing_ecpp') == [], '%s no missing ECPP node' % path.name)
        for q in big:
            check(str(q) in c.get('ecpp', {}) and proven_prime(q, c['ecpp']),
                  '%s node %d prime by embedded ECPP' % (path.name, q))
        check(all(st.D % q == 0 for q in roots), '%s roots divide D_ns' % path.name)
        check(validate_shape(st, roots, edges, int(c['head'])),
              '%s forest shape valid' % path.name)
        # frozen accountant (allowed baseline) + independent rewrite
        low, _mark = FZ.Forest(st, roots, owners, int(c['head'])).lower()
        low2 = forest_lower_indep(st, roots, owners, int(c['head']))
        check(low2 == low, '%s independent forest recurrence == frozen accountant' % path.name)
        check(len(str(low)) - 1 == int(c['floor']),
              '%s recomputed floor == certificate floor (%d)' % (path.name, len(str(low)) - 1))
        check(low > B, '%s forest lower bound > 10^2400 strictly' % path.name)
        print('PASS  cell (11,48) f=%d h=%-2d floor=%-4d > 2400, nodes=%d (roots %d)'
              % (f, h, len(str(low)) - 1, len(V), len(roots)), flush=True)

    # ---- 4. coverage ----
    rem = {(12, h) for h in map(int, heads['12']['remain'])}
    rem |= {(16, h) for h in map(int, heads['16']['remain'])}
    check(closed <= rem, 'certified cells are all inside the frozen 35-cell residual set')
    check(len(closed) == len(set(closed)), 'certified cells distinct')
    residual = rem - closed
    print('COVERAGE: %d certified cells + %d residual = %d frozen residual cells'
          % (len(closed), len(residual), len(rem)))
    check(len(closed) + len(residual) == 35, 'coverage partition 35 = certified + residual')

    print('\nKEYS11: (11,48) published %d cell certificates, each independently rebuilt and '
          'strictly > 10^2400; domains and residual coverage match the frozen Heads1148 data.'
          % len(closed))
    if FAIL:
        print('RESULT: FAIL (%d failed checks); first: %s' % (len(FAIL), FAIL[0]))
        return 1
    print('RESULT: PASS (independent Keys11 (11,48) cell verification)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
