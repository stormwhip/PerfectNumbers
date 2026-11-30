"""V independent verification of the 712 ((7,12)) package.

Does NOT import any Research/FlashOvernight2400/712 module.  Frozen inputs are used as the
registered baseline only: the frozen parent-prefix space (DualKeyBreakthrough2400/A/
Next712 Domain.space), the frozen 59-parent Residual.json, the frozen ECPP/Pocklington
banks (Conserved2400/E + Next712).  All mathematics below is re-implemented here.

A. Every accepted certificate (11 exact sub-prefixes):
   - tag/h -> expected prefix from the frozen 514-parent space + frozen residual pivot
     exponent; exact integer prefix equality;
   - independent exact State (S = prod odd(sigma), D = nonsupport(S, X), base = X D,
     bad = (19,) + certificate extras, conflict, fixed Euler);
   - every node prime: <2^64 deterministic Miller-Rabin; >=2^64 frozen ECPP chain replay
     with independent affine elliptic-curve arithmetic, or Pocklington n-1 replay
     (F > sqrt(n), exact (n-1) divisibility, Fermat witness and per-factor gcds);
   - roots divide D, owner edges valid, forest shape valid (single parent/acyclic/rooted);
   - frozen Compose.Forest.lower() AND an independent rewrite of the recurrence agree,
     are strictly > 10^2400, and match the certificate bound bits/digits.
B. Coverage / residual:
   - 514 frozen parent prefixes, 59 frozen residual parents, 319 residual cells
     (whole-row None counts as one cell); 11 certified cells are inside their frozen
     domain, distinct, and their own parents are not whole-row-closed;
   - Residual2.json is recomputed exactly (frozen residual minus certified cells) and
     compared field by field; status NON_CLOSED, 59 parents remain, 308 cells remain;
   - Summary.json numbers/certificate list/closed cells agree with the recomputation.

Usage: python -I -S -B -X int_max_str_digits=0 Keys712Indep.py
Exit nonzero on any mismatch.
"""
import json
import sys
from math import gcd, isqrt, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RES = ROOT / 'Research'
K712 = RES / 'FlashOvernight2400' / '712'
NB = RES / 'DualKeyBreakthrough2400' / 'A' / 'Next712'
E = RES / 'Conserved2400' / 'E'

B = 10 ** 2400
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


class Primes:
    """Independent primality: MR(<2^64), ECPP chain replay, Pocklington n-1 replay."""

    def __init__(self, ecpp, pock):
        self.ecpp = ecpp
        self.pock = pock
        self.done = set()

    def prime(self, p):
        if p < 2 ** 64:
            return is_prime64(p)
        if p in self.done:
            return True
        if str(p) in self.ecpp:
            cur = p
            for row in self.ecpp[str(p)]:
                if int(row[0]) != cur:
                    return False
                cur = eca_step(cur, int(row[1]), int(row[2]), int(row[3]),
                               (int(row[4][0]), int(row[4][1])))
                if cur is None:
                    return False
            if not is_prime64(cur):
                return False
            self.done.add(p)
            return True
        if str(p) in self.pock:
            rec = self.pock[str(p)]
            fac = [(int(q), int(e)) for q, e in rec['factors']]
            F = prod(q ** e for q, e in fac)
            if not ((p - 1) % F == 0 and F * F > p):
                return False
            for q, _e in fac:
                if not self.prime(q):
                    return False
            wit = {int(q): int(a) for q, a in rec['witness'].items()}
            if set(wit) != {q for q, _e in fac}:
                return False
            for q, _e in fac:
                a = wit[q]
                if pow(a, p - 1, p) != 1:
                    return False
                if gcd(pow(a, (p - 1) // q, p) - 1, p) != 1:
                    return False
            self.done.add(p)
            return True
        return False


# ---------------------------------------------------------------- forest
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


def main():
    assert __debug__, 'run without -O'
    # ---- frozen baseline inputs ----
    sys.path.insert(0, str(NB))
    from Domain import space          # frozen 514-parent prefix space
    from Local import A               # frozen banks (A.old)
    frozen_res = load(NB / 'Residual.json')
    old = A.old
    ecpp = {str(k): v for k, v in old['ecpp'].items()}
    pock = dict(old['pocklington'])
    for pth in sorted(NB.glob('*.json')):
        d = load(pth)
        if isinstance(d, dict) and isinstance(d.get('ecpp'), dict):
            ecpp.update({str(k): v for k, v in d['ecpp'].items()})
    # merge every certificate's embedded ECPP chains into the frozen primality bank
    certs = sorted((K712 / 'certs').glob('accepted_*.json'))
    for path in certs:
        c_ecpp = load(path).get('ecpp', {})
        ecpp.update({str(k): v for k, v in c_ecpp.items()})
    space_map = space()
    check(len(space_map) == 514, 'frozen parent-prefix space has 514 rows')
    check(frozen_res['origin'] == 514 and len(frozen_res['remaining']) == 59,
          'frozen residual origin 514, 59 remaining parents')
    rem = frozen_res['remaining']
    total_cells = sum(1 if v is None else len(v['exponents']) for v in rem.values())
    check(total_cells == 319, 'frozen residual domain has 319 cells (got %d)' % total_cells)
    whole_rows = {k for k, v in rem.items() if v is None}
    check(len(whole_rows) == 22, 'frozen residual has 22 whole-row (None) parents')

    # ---- A. certificates ----
    check(len(certs) > 0, 'accepted certificates exist')
    P = Primes(ecpp, pock)
    closed = {}
    seen = set()
    for path in certs:
        c = load(path)
        tag, h = c['tag'], c.get('h')
        check(c['prefix'] is not None and tag in space_map, '%s tag in frozen space' % path.name)
        P0 = [tuple(map(int, row)) for row in space_map[tag]]
        if h is None:
            check(rem[tag] is None, '%s whole-row certificate only on a None parent' % path.name)
            prefix = P0
        else:
            check(rem[tag] is not None and h in rem[tag]['exponents'],
                  '%s h inside the frozen residual domain' % path.name)
            prefix = P0 + [(int(rem[tag]['pivot']), int(h))]
        cert_prefix = [tuple(map(int, row)) for row in c['prefix']]
        check(cert_prefix == prefix, '%s certificate prefix == frozen expected prefix' % path.name)
        bad_extra = tuple(b for b in c.get('bad', []) if b != 19)
        st = State(prefix, absent=bad_extra)
        check(st.bad == (19,) + bad_extra, '%s bad set = (19,)+extras' % path.name)
        check(not st.conflict, '%s exact state not conflicting' % path.name)
        roots = [int(q) for q in c['roots']]
        edges = [[int(q), int(z)] for q, z in c['owners']]
        owners = {q: z for q, z in edges}
        V = set(roots) | set(owners)
        check(len(V) == len(roots) + len(edges), '%s distinct node labels' % path.name)
        check(all(q not in st.rows and q not in st.bad for q in V),
              '%s nodes avoid fixed rows and banned primes' % path.name)
        check(all(P.prime(q) for q in sorted(V)),
              '%s every forest node is a proved prime' % path.name)
        check(all(st.D % q == 0 for q in roots), '%s roots divide D' % path.name)
        check(all(st.D % q for q in owners), '%s owner primes not compelled by D' % path.name)
        check(validate_shape(st, roots, edges, int(c['head'])),
              '%s forest shape valid' % path.name)
        # frozen accountant + independent rewrite
        sys.path.insert(0, str(RES / 'Nov25' / 'Compose'))
        import Compose as FZ
        low, _mark = FZ.Forest(st, roots, owners, int(c['head'])).lower()
        low2 = forest_lower_indep(st, roots, owners, int(c['head']))
        check(low2 == low, '%s independent forest recurrence == frozen accountant' % path.name)
        check(low > B, '%s bound strictly > 10^2400' % path.name)
        check(low.bit_length() == int(c['bound_bits']),
              '%s bound bits == certificate' % path.name)
        # the certificate's bound_digits is int((bits-1)*log10(2)) (an estimate);
        # the exact decimal floor may be one larger.
        check(abs((len(str(low)) - 1) - int(c['bound_digits'])) <= 1,
              '%s bound_digits estimate within 1 of the exact decimal floor' % path.name)
        check((tag, h) not in seen, '%s unique certificate (tag,h)' % path.name)
        seen.add((tag, h))
        closed.setdefault(tag, []).append(h)
        print('PASS  %-10s h=%-3s bound=10^%d > 10^2400 (roots %d, edges %d)'
              % (tag, h, len(str(low)) - 1, len(roots), len(edges)), flush=True)
    check(len(seen) == 11, '11 accepted exact-cell certificates (got %d)' % len(seen))

    # ---- B. coverage and residual ----
    check(set(closed) <= set(rem), 'every closed tag is a frozen residual parent')
    check(not (set(closed) & whole_rows), 'no mixed whole-row/cell closure')
    parent_closed = 0
    new_rem = {}
    for tag, v in rem.items():
        if v is None:
            # whole-row domain: no whole-row (h=None) certificate exists
            new_rem[tag] = None
            continue
        left = set(v['exponents']) - set(closed.get(tag, []))
        if not left:
            parent_closed += 1
            continue
        new_rem[tag] = {'pivot': v['pivot'], 'exponents': sorted(left)}
    recomputed = dict(
        status='PROVED_FULL_KEY' if not new_rem else 'NON_CLOSED',
        origin=frozen_res['origin'],
        parent_remaining=len(new_rem),
        parent_closed=parent_closed,
        net_new_exact_cells=len(seen),
        frozen_files=frozen_res['files'],
        new_files=[p.name for p in certs],
        closed={t: v for t, v in closed.items() if v},
        remaining=new_rem,
    )
    author = load(K712 / 'Residual2.json')
    check(author == recomputed, 'Residual2.json equals the independent residual recomputation')
    left_cells = sum(len(v['exponents']) if isinstance(v, dict) else 1
                     for v in new_rem.values())
    parent_none = sum(1 for v in new_rem.values() if v is None)
    check(len(new_rem) == 59 and left_cells == 308,
          '59 parents / 308 residual cells remain (got %d/%d)' % (len(new_rem), left_cells))
    check(recomputed['status'] == 'NON_CLOSED', 'status NON_CLOSED (not a full key)')

    # ---- Summary.json agreement ----
    s = load(K712 / 'Summary.json')
    check(s['status'] == 'NON_CLOSED' and s['key'] == '(7,12)',
          'Summary status/key')
    check(s['origin_parent_prefixes'] == 514 and s['parent_rows_total'] == 59,
          'Summary parent counts')
    check(s['new_certificates'] == 11, 'Summary: 11 new certificates')
    check(s['parent_rows_fully_closed'] == 0 and s['parent_rows_remaining'] == 59,
          'Summary: no parent row fully closed, 59 remain')
    check(s['cells_total_in_residual_domain'] == 319 and s['cells_still_remaining'] == 308,
          'Summary: 319 -> 308 residual cells')
    check(sorted(map(tuple, s['closed_exact_cells'])) ==
          sorted((t, h) for t, hs in closed.items() for h in hs if h is not None),
          'Summary closed_exact_cells matches certificates')
    print('\nKEYS712: 11 exact sub-prefix certificates independently rebuilt (>10^2400),'
          ' coverage 319 = 11 + 308, 59 parents remain, status NON_CLOSED.')
    if FAIL:
        print('RESULT: FAIL (%d failed checks); first: %s' % (len(FAIL), FAIL[0]))
        return 1
    print('RESULT: PASS (independent (7,12) exact-cell verification)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
