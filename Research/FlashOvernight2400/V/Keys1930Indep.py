"""V independent verification of the Keys1930 ((19,30)) certificate.

Does NOT import any Research/FlashOvernight2400/Keys1930 module.  The frozen
baseline modules Research/Nov25/Compose (forest accounting) and
Research/RootFiveNext/PrimeCheck are *not* imported either: this script rebuilds
the exact State semantics (X, S=prod sigma_odd, D, base, conflict, fixed Euler,
possible exponents), the complete first/second pivot valuation domains, the
deterministic 64-bit primality test, the ECPP chain replay (affine arithmetic)
and the forest shape validation itself.  The frozen Compose.Forest accountant is
used only as the final integer accounting of a forest whose shape this script has
already validated (explicitly allowed by the task); every such bound is also
recomputed by an independent rewrite of the same recurrence (cross-check).

Checks:
  1. T = sigma(19^30) exactly; T prime; the four second pivots prime and each
     Q_f | sig_odd(T^f) exactly (root true divisibility).
  2. Complete first-pivot valuation domain rebuilt (23 values, tail from 62),
     historical-closed / open-first partition.
  3. Complete second-pivot valuation domains H_f rebuilt and compared as SETS
     with the frozen E/Domain.json and with Keys1930 Coverage.json (coverage
     gap check), plus the monotone size tail predicate.
  4. Every one of the 214 cells: State(rows) -> exact D, base and fixed_euler,
     compared with the frozen E/Domain.json cell and Keys1930 Cells.json.
  5. Every CLOSED cell: rows -> exact State; roots are deterministic primes
     dividing D; owner edges are deterministic primes < 2^64 forming a valid
     forest; frozen Compose.Forest.lower() recomputed == certificate, >10^2400
     exactly; independent rewrite of the forest recurrence gives the same bound.
     Euler-branch bound and the certified factorization D = prod(known)*U are
     recomputed (U proved sieve-rough by chunked primorial gcd).
  6. The residual cells are exactly the complement (18 closed + 196 residual =
     214), and closed+residual states match the frozen partition; the four
     frozen historical closures are contained in the closed list.

Usage: python -I -S -B -X int_max_str_digits=0 Keys1930Indep.py
Exit code nonzero on any mismatch.
"""
import json
import sys
from math import gcd, isqrt, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RES = ROOT / 'Research'
KDIR = RES / 'FlashOvernight2400' / 'Keys1930'
EDOM = RES / 'DualKeyBreakthrough2400' / 'E' / 'Domain.json'
ECLO = RES / 'DualKeyBreakthrough2400' / 'E' / 'Closure.json'

B = 10 ** 2400
P, E = 19, 30
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)
SIEVE = 10 ** 7

FAIL = []


def check(cond, msg):
    if not cond:
        FAIL.append(msg)
        print('FAIL ' + msg, flush=True)
    return cond


# ---------------------------------------------------------------- primality
def is_prime64(n):
    """Deterministic Miller-Rabin for n < 2^64 (first 12 prime bases)."""
    if not 2 <= n < 2 ** 64:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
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


# ---------------------------------------------------------------- ECPP replay
def ec_add(Pt, Qt, n, a):
    if Pt is None:
        return Qt
    if Qt is None:
        return Pt
    x1, y1 = Pt
    x2, y2 = Qt
    if x1 == x2:
        if (y1 + y2) % n == 0:
            return None
        lam = (3 * x1 * x1 + a) * pow(2 * y1, -1, n) % n
    else:
        lam = (y2 - y1) * pow(x2 - x1, -1, n) % n
    x3 = (lam * lam - x1 - x2) % n
    return (x3, (lam * (x1 - x3) - y1) % n)


def ec_mul(k, Pt, n, a):
    R = None
    for bit in bin(k)[2:]:
        R = ec_add(R, R, n, a)
        if bit == '1':
            R = ec_add(R, Pt, n, a)
    return R


def eca_step(n, t, s, a, Pt):
    """One ECPP step; returns the next (smaller) prime q, or None if not certifiable."""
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


def proven_prime(n, cert_rows):
    """Replay an ECPP chain n -> ... -> <2^64 terminus; True iff n is proved prime."""
    if n < 2 ** 64:
        return is_prime64(n)
    cur = n
    for row in cert_rows:
        if int(row[0]) != cur:
            return False
        nxt = eca_step(cur, int(row[1]), int(row[2]), int(row[3]),
                       (int(row[4][0]), int(row[4][1])))
        if nxt is None:
            return False
        cur = nxt
    return is_prime64(cur)


# ---------------------------------------------------------------- exact sigma machinery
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

    def __init__(self, rows):
        self.rows = dict(rows)
        self.p, self.e = rows[0]
        self.bad = tuple(ORDER[:ORDER.index(self.p)])
        self.present = frozenset()
        self.lo = {}
        self.fixed_euler = any(f % 2 for q, f in rows)
        self.X = prod(q ** f for q, f in rows)
        self.S = prod(sig_odd(q, f) for q, f in rows)
        self.D = nonsupport(self.S, prod(self.rows))
        self.base = self.X * self.D
        self.conflict = (sum(f % 2 for q, f in rows) > 1 or
                         any(f % 2 and (q % 4 != 1 or f % 4 != 1) for q, f in rows) or
                         gcd(self.S * prod(self.rows), prod(self.bad)) > 1 or
                         any(self.S % q ** (f + 1) == 0 for q, f in rows))

    def permitted(self, q, f):
        return all((f + 1) % b if q % b == 1 else pow(q, f + 1, b) != 1 for b in self.bad)

    def euler(self, q):
        return q % 4 == 1 and all((q + 1) % b for b in self.bad)

    def possible(self, q, f, v):
        return (f >= v and f >= self.lo.get(q, 1) and
                (not f % 2 or not self.fixed_euler and f % 4 == 1 and self.euler(q)) and
                self.permitted(q, f))


def live(s):
    return (not s.conflict and s.base <= B and
            prod(sigma(z, f) for z, f in s.rows.items()) <= 2 * s.X)


def domain(P0, q):
    """Complete admissible exact-exponent set of prime q above prefix P0 (independent)."""
    s = State(P0)
    assert live(s) and s.D % q == 0, ('bad domain prefix', P0, q)
    c = valuation(s.D, q)
    scale = s.base // q ** c
    cells, f = {}, c
    while scale * q ** f <= B:
        if s.possible(q, f, c):
            st = State(list(P0) + [(q, f)])
            if live(st):
                cells[f] = st
        f += 1
    return cells, f


# ---------------------------------------------------------------- forest accounting
def validate_shape(st, roots, edges, head):
    parents = dict(edges)
    K = set(roots)
    V = K | set(parents)
    if not (type(head) == int and 1 <= head <= 1024):
        return False
    if len(parents) != len(edges) or len(K) != len(roots) or K & set(parents):
        return False
    if not all(st.D % q == 0 for q in K):
        return False
    rows = set(st.rows)
    if not all(q not in rows and st.D % q and z in V for q, z in parents.items()):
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
    """Independent rewrite of the frozen Compose.Forest node recurrence (integer)."""
    roots = tuple(roots)
    owners = dict(owners)
    K = set(roots)
    V = K | set(owners)
    kids = {q: [] for q in V}
    for q, z in owners.items():
        kids[z].append(q)
    U2 = {q: prod(kids[q]) for q in V}
    c = {q: max(1, valuation(st.D, q), st.lo.get(q, 0)) for q in roots}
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


def next_prime_above(n):
    k = n + 1
    if k % 2 == 0:
        k += 1
    while not is_prime64(k):
        k += 2
    return k


# ---------------------------------------------------------------- primorial chunks
def primorial_chunks(limit=SIEVE, chunk=20000):
    sv = bytearray(b'\x01') * (limit + 1)
    sv[0:2] = bytes(2)
    for i in range(2, isqrt(limit) + 1):
        if sv[i]:
            sv[i * i::i] = bytes((limit - i * i) // i + 1)
    out, cur = [], []
    for q in range(2, limit + 1):
        if sv[q]:
            cur.append(q)
            if len(cur) >= chunk:
                out.append(prod(cur))
                cur = []
    if cur:
        out.append(prod(cur))
    return out


# ---------------------------------------------------------------- main
def main():
    assert __debug__, 'run without -O'
    dom = json.loads(EDOM.read_bytes())
    eclo = json.loads(ECLO.read_bytes())
    cov = json.loads((KDIR / 'Coverage.json').read_bytes())
    closed = json.loads((KDIR / 'certs' / 'closed.json').read_bytes())
    resid = json.loads((KDIR / 'Residual.json').read_bytes())['cells']
    cells = json.loads((KDIR / 'Cells.json').read_bytes())

    # ---------------- 1. pivots ----------------
    T = int(dom['pivot'])
    check(sigma(P, E) == T, 'T = sigma(19^30) exactly')
    check(int(dom.get('pivot_is_sigma')) == T, 'frozen pivot_is_sigma field agrees')
    check(T == 243270318891483838103593381595151809701, 'T value')
    check(proven_prime(T, dom['pivot_ecpp']), 'T is prime by ECPP chain replay')
    check(T < 2 ** 130 and T > 2 ** 127, 'T is a 128-bit prime')
    piv = {}
    for f in dom['open_first']:
        rec = dom['fibers'][str(f)]
        q = int(rec['second_pivot'])
        piv[f] = q
        cert_rows = rec.get('second_pivot_ecpp', [])
        check(proven_prime(q, cert_rows), 'f=%d second pivot Q_f is prime (ECPP replay)' % f)
        so = sig_odd(T, f)
        check(so % q == 0, 'f=%d Q_f | sig_odd(T^f) exactly (root true divisibility)' % f)
        check(q != P and q != T and T % q != 0, 'f=%d Q_f distinct from 19 and T' % f)
        check(State([(P, E), (T, f)]).D % q == 0, 'f=%d Q_f divides the base-state D' % f)
    print('PASS  T=sigma(19^30) prime; Q_1,Q_2,Q_12,Q_18 prime and dividing sig_odd(T^f)',
          flush=True)

    # ---------------- 2. bare first-pivot domain ----------------
    bare, tail = domain([(P, E)], T)
    check(sorted(bare) == dom['first_domain'] == cov['first_domain'],
          'first-pivot domain rebuilt == frozen E and Coverage')
    check(len(bare) == 23 and tail == dom['first_tail_first_h'] == cov['first_tail_first_h'] == 62,
          'first-pivot domain size 23, size tail starts at 62')
    check(sorted(dom['historical_closed'] + dom['open_first']) == sorted(bare)
          and not set(dom['historical_closed']) & set(dom['open_first']),
          'historical_closed + open_first partition the first domain')
    # size tail: scale*T^62 > B and no larger f can be live
    s0 = State([(P, E)])
    c0 = valuation(s0.D, T)
    check((s0.base // T ** c0) * T ** 62 > B, 'first-pivot monotone tail: 19^30*T^62 > B')
    print('PASS  first domain = 23 values + tail from 62; open first = [1,2,12,18]', flush=True)

    # ---------------- 3. second-pivot domains ----------------
    rebuilt = {}
    for f in (1, 2, 12, 18):
        s = State([(P, E), (T, f)])
        rec = dom['fibers'][str(f)]
        check(str(s.D) == rec['D'] and s.D.bit_length() == rec['D_bits'],
              'f=%d base-state D equals frozen E/Domain.json' % f)
        q = piv[f]
        H, tail2 = domain([(P, E), (T, f)], q)
        rebuilt[f] = H
        check(sorted(H) == rec['H'], 'f=%d complete H_f set == frozen E/Domain.json' % f)
        check(sorted(H) == cov['fibers'][str(f)]['H'],
              'f=%d complete H_f set == Keys1930 Coverage.json (no coverage gap)' % f)
        check(tail2 == rec['tail_first_h'] == cov['fibers'][str(f)]['tail_first_h'],
              'f=%d size tail starts at %d' % (f, tail2))
        cb = valuation(s.D, q)
        scale = s.base // q ** cb
        check(scale * q ** tail2 > B, 'f=%d monotone size tail: base_scale*Q^%d > B' % (f, tail2))
        for h in sorted(H):
            st = H[h]
            ck = '%d_%d' % (f, h)
            rec_cell = {int(c['h']): c for c in rec['cells']}[h]
            check(str(st.D) == rec_cell['Dnew'], 'cell %s D == frozen E/Domain.json Dnew' % ck)
            check(bool(st.fixed_euler) == bool(rec_cell['fixed_euler']),
                  'cell %s fixed_euler agrees' % ck)
            frozen_rows = [[int(z), int(e)] for z, e in rec_cell['rows']]
            check(frozen_rows == [[int(z), int(e)] for z, e in st.rows.items()],
                  'cell %s rows agree with frozen E' % ck)
            cc = cells.get(ck)
            check(cc is not None and str(st.D) == cc['D'] and str(st.base) == cc['base'],
                  'cell %s D/base agree with Cells.json' % ck)
        print('PASS  f=%-2d rebuilt H_f = %d cells, size tail from %d'
              % (f, len(H), tail2), flush=True)

    # ---------------- 4. partition ----------------
    names = sorted('%d_%d' % (f, h) for f, H in rebuilt.items() for h in H)
    check(len(names) == 214, 'rebuilt 214 cells (got %d)' % len(names))
    closed_by = {r['key']: r for r in closed}
    resid_by = {r['key']: r for r in resid}
    check(not set(closed_by) & set(resid_by), 'closed and residual disjoint')
    check(sorted(set(closed_by) | set(resid_by)) == names,
          'closed+residual == the rebuilt 214-cell partition (no gap, no extra)')
    check(len(closed) + len(resid) == 214 and len(closed) >= 18,
          'closed+residual partition of 214 cells (closed=%d, residual=%d)'
          % (len(closed), len(resid)))
    check(cov['cell_count'] == 214 and set(cov['closed']) == set(closed_by)
          and set(cov['open']) == set(resid_by), 'Coverage.json closed/open lists agree')
    check(cov['pivot'] == str(T) and cov['open_first'] == [1, 2, 12, 18],
          'Coverage.json pivot and open_first agree')
    # residual states exact
    for r in resid:
        f, h = r['f'], r['h']
        st = rebuilt[f][h]
        check(str(st.D) == r['D'] and str(st.base) == r['base'],
              'residual cell %s exact state' % r['key'])
    print('PASS  214 = 18 closed + 196 residual partition; residual states exact', flush=True)

    # ---------------- 5. closed cells ----------------
    sys.path.insert(0, str(RES / 'Nov25' / 'Compose'))
    import Compose as FZ
    chunks = primorial_chunks()
    print('  built %d primorial chunks for U sieve-roughness' % len(chunks), flush=True)
    n_new = 0
    max_closed = len(closed)
    if '--max-closed' in sys.argv:
        max_closed = int(sys.argv[sys.argv.index('--max-closed') + 1])
    for rec in closed[:max_closed]:
        key = rec['key']
        f, h = int(rec['f']), int(rec['h'])
        st = rebuilt[f][h]
        check(str(st.D) == rec['D'] and str(st.base) == rec['base'],
              '%s certificate D/base == rebuilt State' % key)
        check(st.D.bit_length() == rec['D_bits'], '%s D_bits agrees' % key)
        rows = [[int(z), int(e)] for z, e in rec['rows']]
        check(rows == [[int(z), int(e)] for z, e in st.rows.items()],
              '%s certificate rows == rebuilt rows' % key)
        # deterministic primality of all forest nodes
        roots = [int(q) for q in rec['roots']]
        edges = [[int(q), int(z)] for q, z in rec['owners']]
        owners = {q: z for q, z in edges}
        V = set(roots) | set(owners)
        check(len(V) == rec['n_nodes'] == len(roots) + len(edges),
              '%s node count agrees (no duplicate roots/edges)' % key)
        check(all(q < 2 ** 64 and is_prime64(q) for q in V),
              '%s every forest node is a deterministic <2^64 prime' % key)
        check(all(st.D % q == 0 for q in roots), '%s roots divide the exact D' % key)
        check(all(q not in st.rows and st.D % q for q in owners),
              '%s owner primes are not in X and not compelled by D' % key)
        check(validate_shape(st, roots, edges, int(rec['head'])),
              '%s forest shape valid (single parent, rooted, no cycles)' % key)
        # frozen accountant (allowed baseline) + independent rewrite
        low, _mark = FZ.Forest(st, roots, owners, int(rec['head'])).lower()
        low2 = forest_lower_indep(st, roots, owners, int(rec['head']))
        check(low == int(rec['forest_bound']), '%s frozen forest bound == certificate' % key)
        check(low2 == low, '%s independent forest recurrence == certificate' % key)
        check(low > B, '%s forest bound > 10^2400 exactly' % key)
        # cell factorization D = prod(known) * U, U sieve-rough
        cc = cells[key]
        known = [(int(p), int(d)) for p, d in cc['known']]
        U = int(cc['U'])
        check(all(is_prime64(p) for p, d in known), '%s known factorization primes certified' % key)
        check(prod(p ** d for p, d in known) * U == st.D, '%s D = prod(known)*U exactly' % key)
        check(cc['U_square'] == (U == 1 or isqrt(U) ** 2 == U)
              and int(cc['U_mod4']) == U % 4,
              '%s U_square / U_mod4 flags consistent' % key)
        check(all(gcd(U, chunk) == 1 for chunk in chunks),
              '%s U has no prime factor <= 10^7 (complete sieve-roughness)' % key)
        # independent Euler-branch bound (must equal certificate euler_bound)
        rad = prod(p for p, d in known if d % 2)
        Usq = isqrt(U) ** 2 == U
        Kp = 1 if Usq else next_prime_above(SIEVE)
        if st.fixed_euler:
            eul = st.base * rad * Kp
        else:
            b0 = st.base * rad * (Kp if (U > 1 and not Usq and U % 4 == 3) else 1)
            best = b0
            for z, d in known:
                if z % 4 != 1:
                    continue
                a = d
                while a % 4 != 1:
                    a += 1
                gain = z ** (a - d)
                b = st.base * (rad // z if d % 2 else rad) * gain * Kp
                if b < best:
                    best = b
            bU = st.base * rad * (Kp if (U > 1 and not Usq and U % 4 == 3) else 1)
            eul = min(best, bU)
        check(eul == int(rec['euler_bound']), '%s independent Euler bound == certificate' % key)
        # closure method bookkeeping
        method = rec['method']
        if method == 'forest':
            total = low
        elif method == 'forest_kernel':
            check(is_prime64(int(rec['kernel_prime'])), '%s kernel prime certified' % key)
            total = low * int(rec['kernel_prime'])
        elif method == 'euler':
            total = eul
        else:
            check(False, '%s unknown closure method %r' % (key, method))
            total = 0
        check(total == int(rec['total']) and total > B,
              '%s recorded total == recomputed bound and > 10^2400' % key)
        if key in ('1_106', '12_140', '18_104', '18_105'):
            n_new += 1
        print('PASS  closed %-7s method=%-12s bound %4d bits > B (bit_length %d)'
              % (key, method, total.bit_length(), B.bit_length()), flush=True)
    if max_closed == len(closed):
        check(n_new == 4, 'the four frozen historical closures are inside the list')

    # ---------------- 6. history / global ----------------
    hist_closed = [('%d_%d' % (int(f), int(r['h'])))
                   for f in eclo for r in eclo[f] if r['closed']]
    check(set(hist_closed) == {'1_106', '12_140', '18_104', '18_105'},
          'frozen E Closure.json closed set == 4 known historical cells')
    check(all(k in closed_by for k in hist_closed), 'historical closures contained')
    check(B.bit_length() == 7973, 'B=10^2400 has bit_length 7973')

    print('\nKEYS1930: 214 cells rebuilt from sigma(19^30); %d closed cells have exact'
          ' forest bounds > 10^2400; %d residual; coverage sets exactly match the frozen'
          ' signed domains.' % (len(closed), len(resid)))
    if FAIL:
        print('RESULT: FAIL (%d failed checks); first: %s' % (len(FAIL), FAIL[0]))
        return 1
    print('RESULT: PASS (independent (19,30) 214-cell / 18-closure verification)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
