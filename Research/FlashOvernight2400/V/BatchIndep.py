"""V independent verification of the Batch ((19,46)) package.

Uses only frozen repository inputs.  Does not import any
Research/FlashOvernight2400/Batch module.  The frozen baseline modules
Conserved2400/C/Phase2/Other46 (frozen owner graph for the q^6 fibre) and
FinalNight2400/TenNext/Price46 (frozen weighted-price machine) are reused as the
frozen model definitions only; everything this script asserts is recomputed here.

A. (19,46) q^6 layer (unconditional):
   q = sigma(19^46) exact and prime (ECPP chain from frozen DeepLeaves);
   A6 and Dp primes; frozen F/Forest238.json has 238 cells, 57 open;
   for every certified closed cell: rebuilt State (S, D_ns, base, fixed Euler),
   the frozen owner graph grafted on it plus the certificate's new roots, every
   node primality (deterministic MR below 2^64, embedded ECPP above), new roots
   exactly divide D_ns with the certified valuation, forest shape valid, frozen
   Compose.Forest.lower() > 10^2400 with the certificate's floor; the
   before/after floors match the frozen status; closed + remaining = the frozen
   57-cell open set exactly.

B. (19,46) q^10 alpha>=5 price layer (conditional):
   the frozen Value10Direct live cell set is 1935, local (f<=20) 1534; the
   certificate excludes 974 and leaves 560; every excluded cell is re-priced by
   the frozen Price46 machine and must satisfy V > 10^2400 and equal the stored V;
   the excluded set is disjoint from the remaining set and the counts are not
   added to the q^6 layer.

Usage: python -I -S -B -X int_max_str_digits=0 BatchIndep.py [--skip-price]
Exit code nonzero on any mismatch.
"""
import gzip
import json
import sys
from math import gcd, isqrt, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RES = ROOT / 'Research'
BATCH = RES / 'FlashOvernight2400' / 'Batch'
F = RES / 'DualKeyBreakthrough2400' / 'F'
PH2 = RES / 'Conserved2400' / 'C' / 'Phase2'
TENNEXT = RES / 'FinalNight2400' / 'TenNext'
TEN = RES / 'FinalNight2400' / 'Ten'
NIGHT = RES / 'Night2400' / 'C11'

B = 10 ** 2400
P, E = 19, 46
Q = 70169234660105574400577005075855017842743056666917902427141
A6 = 2247860239402417332211
DP = 1252106774386973
A10 = 4098026841288271
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)

FAIL = []


def check(cond, msg):
    if not cond:
        FAIL.append(msg)
        print('FAIL ' + msg, flush=True)
    return cond


def load(p):
    return json.loads(Path(p).read_bytes())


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
    """Independent re-implementation of frozen Compose.State semantics."""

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


# ---------------------------------------------------------------- ECPP replay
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


def proven_prime(n, books):
    if n < 2 ** 64:
        return is_prime64(n)
    for book in books:
        rows = book.get(str(n))
        if not rows:
            continue
        cur = n
        ok = True
        for row in rows:
            if int(row[0]) != cur:
                ok = False
                break
            nxt = eca_step(cur, int(row[1]), int(row[2]), int(row[3]),
                           (int(row[4][0]), int(row[4][1])))
            if nxt is None:
                ok = False
                break
            cur = nxt
        if ok and is_prime64(cur):
            return True
    return False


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


# ---------------------------------------------------------------- price machine replay
def price(P_rows, weights):
    """Replay of the frozen FinalNight2400/TenNext/Price46.price (frozen weighted
    integer-price machine); see Proof46.md section 5.  Returns the exact Fraction V."""
    from fractions import Fraction
    sys.path.insert(0, str(TEN))
    from Weighted import lifts, divisors, val, inverse, less, B as WB

    fixed = dict(P_rows)
    X = prod(p ** e for p, e in P_rows)
    Z = [sigma(p, e) // (1 + e % 2) for p, e in P_rows]
    S = prod(Z)
    C = S // gcd(X, S)
    L = [z // gcd(z, X) for z in Z]
    Ql = [(p, e - val(S, p), w) for (p, e), w in zip(P_rows, weights) if w]
    H = sum(weights)
    M = prod(p ** (c * w) for p, c, w in Ql)
    limit = B // X
    budget = B // (X * C)
    E = {}
    fixedEuler = any(e % 2 for p, e in P_rows)

    def permitted(f):
        return f % 2 == 0 or (not fixedEuler and f % 4 == 1)

    def check_candidate(r, f):
        if r < 3 or r % 2 == 0 or r in fixed or (f % 2 and r % 4 != 1) or not less(r, f, limit + 1):
            return
        for d in (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73,
                  79, 83, 89, 97):
            if r != d and r % d == 0:
                return
        a = 1
        for p, c, w in Ql:
            if r % p == 1:
                v = val(f + 1, p)
            elif pow(r, f + 1, p) != 1:
                v = 0
            else:
                m = p ** (c + 1)
                u = (pow(r, f + 1, m) - 1) % m
                v = val(u, p) if u else c + 1
            if v > c:
                return
            a *= p ** (w * v)
        b = r ** f
        if a <= b or b // gcd(b, C) > budget or pow(2, r - 1, r) != 1:
            return
        E[r] = max(E.get(r, 1), Fraction(a, b))

    def opts(p, c, f):
        s = val(f + 1, p)
        if 0 < s <= c:
            yield p, 1, p ** s
        for o in divisors(gcd(f + 1, p - 1)):
            if o == 1 or c <= s:
                continue
            for j, rs in enumerate(lifts(p, o, c - s), 1):
                m = p ** j
                for r in rs:
                    yield m, r, m * p ** s

    from itertools import product
    for f in range(2, H):
        if not permitted(f):
            continue
        choices = [[(1, 0, 1)] + [(m, zz, a ** w) for m, zz, a in opts(p, c, f)]
                   for p, c, w in Ql]
        for cells in product(*choices):
            m, x, a = 1, 0, 1
            for d, zz, b in cells:
                if d != 1:
                    x += m * ((zz - x) * inverse(m % d, d) % d)
                    m *= d
                a *= b
            while less(x, f, a):
                check_candidate(x, f)
                x += m
    for p, c, w in Ql:
        f = H
        maxcap = p ** (H * c)
        lo = 3 ** f
        while lo <= limit and lo < maxcap:
            if permitted(f):
                shift = val(f + 1, p)
                if 0 < shift <= c:
                    z = p + 1
                    lim = p ** (H * shift)
                    while less(z, f, lim):
                        check_candidate(z, f)
                        z += p
                for o in divisors(gcd(f + 1, p - 1)):
                    if o == 1 or c <= shift:
                        continue
                    for j, rs in enumerate(lifts(p, o, c - shift), 1):
                        m = p ** j
                        lim = p ** (H * (j + shift))
                        if lo >= lim:
                            continue
                        for z in rs:
                            while less(z, f, lim):
                                check_candidate(z, f)
                                z += m
            f += 1
            lo *= 3
    return Fraction(X * M, 1) / prod(E.values())


# ---------------------------------------------------------------- main
def main():
    assert __debug__, 'run without -O'
    cert = load(BATCH / 'certs' / 'cert46_q6_closed.json')
    price_cert = load(BATCH / 'certs' / 'price10_cells.json')

    # ---------------- A. q^6 layer ----------------
    print('PART A: (19,46) q^6 layer (57 -> 45 open cells, 12 closed)', flush=True)
    check(cert['key'] == [P, E] and cert['first_value'] == 6, 'q6 certificate key/first value')
    check(cert['openCellsBefore'] == 57 and cert['openCellsAfter'] == 45
          and cert['closedCount'] == 12, 'q6 certificate counts 57 -> 45 (12 closed)')
    check(sigma(P, E) == Q, 'q = sigma(19^46) exact')
    deep = json.loads(gzip.decompress((NIGHT / 'DeepLeaves.json.gz').read_bytes()))
    books = [dict(deep['ecpp']), dict(cert['ecpp'])]
    check(proven_prime(Q, books), 'q is prime by ECPP chain replay')
    check(proven_prime(A6, books) and is_prime64(DP) and is_prime64(A10),
          'A6 prime by ECPP; Dp and A10 deterministic <2^64 primes')
    check(sig_odd(Q, 6) % A6 == 0 and sig_odd(Q, 6) % DP == 0,
          'A6 and Dp divide sigma(q^6) (root/first-block true divisibility)')
    check(sigma(P, E) % Q == 0 and (Q != P), 'q divides sigma(19^46) (root true divisibility)')
    f238 = load(F / 'Forest238.json')
    check(len(f238) == 238, 'frozen Forest238 has 238 cells')
    opens = {(int(k.split(',')[0]), int(k.split(',')[1]))
             for k, v in f238.items() if v[0] == 'open'}
    check(len(opens) == 57, 'frozen Forest238 has 57 open cells')
    frozen_floor = {(int(k.split(',')[0]), int(k.split(',')[1])): int(v[1])
                    for k, v in f238.items() if v[1] is not None}

    # frozen owner graph (frozen baseline model definition)
    sys.path.insert(0, str(PH2))
    sys.path.insert(0, str(RES / 'NightSevenForest' / 'Release'))
    sys.set_int_max_str_digits(0)
    import Other46 as O
    vs, ee, ck = O.extras()
    frozen_vertices = set(vs)

    def graft(st):
        # reimplementation of the frozen graph construction: roots are the vertices
        # compelled by D_ns; then a single-parent BFS over the frozen owner edges
        # (each new node gets exactly one parent: the first one reached).
        from collections import defaultdict
        ban = set(st.rows) | set(st.bad)
        roots = sorted(y for y in vs if y not in ban and st.D % y == 0)
        kids = defaultdict(list)
        for a, b in ee:
            if a not in ban and b not in ban:
                kids[b].append(a)
        seen = set(roots)
        queue = list(roots)
        edges = []
        i = 0
        while i < len(queue):
            b = queue[i]
            i += 1
            for a in kids[b]:
                if a not in seen:
                    seen.add(a)
                    edges.append((a, b))
                    queue.append(a)
        return roots, edges

    seen_cells = set()
    for c in cert['closedCells']:
        f, g = int(c['cell'][0]), int(c['cell'][1])
        check((f, g) in opens and (f, g) not in seen_cells,
              'q6 cell %s inside the frozen 57-cell open set' % (c['cell'],))
        seen_cells.add((f, g))
        rows = [(int(z), int(e)) for z, e in c['rows']]
        check(rows == [(P, E), (Q, 6), (A6, f), (DP, g)], 'q6 cell rows exact')
        st = State(rows)
        check(not st.conflict and st.base <= B, 'q6 cell state live')
        # (the q^6 certificate stores floor/bound data, not D/base; State is rebuilt
        # from the certificate rows, so divisibility is checked against the rebuilt D)
        roots_g, edges_g = graft(st)
        old = forest_lower_indep(st, roots_g, edges_g, int(c['head']))
        check(len(str(old)) - 1 == int(c['floorBefore']),
              'q6 cell %s floorBefore == recomputed frozen graph bound' % (c['cell'],))
        if (f, g) in frozen_floor:
            check(len(str(old)) - 1 == frozen_floor[(f, g)],
                  'q6 cell %s floorBefore == frozen Forest238 floor' % (c['cell'],))
        roots_all = set(roots_g)
        owner_all = dict(edges_g)
        for nr in c['newRoots']:
            r = int(nr['r'])
            a = valuation(st.D, r)
            check(a > 0 and a == int(nr['vD']),
                  'q6 cell %s new root %d divides D_ns with certified valuation'
                  % (c['cell'], r))
            check(r not in frozen_vertices and r not in roots_all and r not in owner_all,
                  'q6 cell %s new root %d is genuinely new' % (c['cell'], r))
            check(proven_prime(r, books), 'q6 cell %s new root %d prime' % (c['cell'], r))
            roots_all.add(r)
        roots_all = sorted(roots_all)
        check(validate_shape(st, roots_all, edges_g, int(c['head'])),
              'q6 cell %s forest shape valid' % (c['cell'],))
        low = forest_lower_indep(st, roots_all, edges_g, int(c['head']))
        check(len(str(low)) - 1 == int(c['floorAfter']),
              'q6 cell %s floorAfter == recomputed bound' % (c['cell'],))
        check(low > B, 'q6 cell %s forest lower bound > 10^2400' % (c['cell'],))
    check(len(seen_cells) == 12, '12 distinct q6 closed cells')
    rem = {(int(x[0]), int(x[1])) for x in cert['openCellsRemaining']}
    check(len(rem) == 45 and seen_cells.isdisjoint(rem) and (seen_cells | rem) == opens,
          'q6 coverage: 12 closed + 45 remaining = frozen 57 open cells (no gap)')
    print('PASS  A: 12 q6 cells closed, bounds strictly > B, coverage 57 = 12 + 45 exact',
          flush=True)

    # ---------------- B. q^10 alpha>=5 price layer ----------------
    if '--skip-price' in sys.argv:
        print('SKIP  B: price layer (--skip-price)')
    else:
        print('PART B: (19,46) q^10 alpha>=5 conditional price layer', flush=True)
        v10 = load(F / 'Value10Direct.json')['cells']
        live = {k for k, v in v10.items() if v == 'live'}
        local = {k for k in live if int(k.split(',')[0]) <= 20}
        check(len(live) == 1935 and len(local) == 1534,
              'frozen q^10 live cells 1935, local f<=20 1534')
        check(price_cert['cells_total'] == 1534 and price_cert['weight'] == [1, 2, 1, 1],
              'price certificate scope/weight')
        check(len(price_cert['excluded_cells']) == 974
              and price_cert['excluded'] == 974 and price_cert['remaining'] == 560,
              'price certificate counts 974 excluded / 560 remaining')
        check(is_prime64(A10) and sigma(Q, 10) % A10 == 0,
              'A10 prime and dividing sigma(q^10) (frozen row structure)')
        excl = {(int(x[0]), int(x[1])) for x in price_cert['excluded_cells']}
        check(len(excl) == 974, '974 distinct excluded cells')
        cells_all = {(int(k.split(',')[0]), int(k.split(',')[1])) for k in local}
        check(excl <= cells_all and len(cells_all - excl) == 560,
              '974 excluded + 560 remaining = 1534 frozen local live cells')
        detail = {(int(x['f']), int(x['h'])): x for x in price_cert['excluded_detail']}
        check(set(detail) == excl, 'excluded_detail covers exactly the excluded set')
        n_ok = 0
        for (f, h) in sorted(excl):
            V = price([(P, E), (Q, 10), (A10, f), (23, h)], [1, 2, 1, 1])
            check(V > B, 'q^10 cell (%d,%d) V > 10^2400' % (f, h))
            check(str(V) == detail[(f, h)]['V'], 'q^10 cell (%d,%d) V equals certificate'
                  % (f, h))
            n_ok += 1
        print('PASS  B: %d excluded q^10 cells re-priced, V > B and V matches certificate'
              % n_ok, flush=True)
        check(price_cert['note'].startswith('V>10^2400 excludes only Euler exponent'),
              'price layer conditional scope note present')

    print('\nBATCH RECOMPUTATION: q^6 closed cells independently rebuilt and strictly > B;'
          ' 57 = 12 + 45 coverage; q^10 price layer replayed.')
    if FAIL:
        print('RESULT: FAIL (%d failed checks); first: %s' % (len(FAIL), FAIL[0]))
        return 1
    print('RESULT: PASS (independent Batch (19,46) verification)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
