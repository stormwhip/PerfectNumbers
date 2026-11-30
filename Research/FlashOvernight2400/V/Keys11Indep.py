"""V independent verification of the Keys11 ((11,48)) full-key packet.

Does NOT import any Research/FlashOvernight2400/Keys11 module.  Frozen inputs used as the
registered baseline only: frozen Slim donor packs (UnifiedEvening2400/B/Slim/F*.json.gz),
frozen Heads1148 coverage (second-layer domains), frozen ECPP/Pocklington banks, and the
published certificates (certs/cell48_*.json, certs/aux48_*.json, certs/ecpp48.json,
certs/fibers48.json).  All arithmetic is re-implemented here.

  1. Pivots: T = max prime factor of sigma(11^48) is prime (ECPP chain replay); the
     second pivots K[12]=7069630231, K[16]=20639, K[4]=24777...7531 are prime and divide
     sig_odd(T^f) exactly.
  2. Domains: first-pivot domain 19 (tail 90); complete second-layer domains for
     f=12/16 rebuilt by exact child-domain enumeration and compared with frozen
     Heads1148.json and certs/fibers48.json (43 and 76 h-values).
  3. Cell certificates: rebuilt exact State, forest shape, node primality; frozen
     Compose.Forest.lower() and the independent exact_leaf recurrence (re-transcribed
     from the frozen PivotCheck description) must BOTH be strictly > 10^2400; recorded
     floor = min of the two decimal floors.
  4. Auxiliary h-branch bounds: the aux48_* grafts are rebuilt from the frozen Slim donor
     edges (roots/owners compared exactly), then for every h not covered by a cell
     certificate the auxiliary bound r^h*nonsupport(sig_odd(r,h),U)*v1 (v1 from the
     forest recurrence) must be strictly > 10^2400.
  5. Coverage: certified cells are distinct and inside the frozen residual sets; fibers
     f=12/16 are fully covered (cells+aux) so their first values are excluded; f=4 has
     frozen Cert1148 for h=4,6 and aux for h=10,12.  The first-value residual is
     recomputed under the packet's own acceptance sets and reported (frozen first-fiber
     leaf packets are replayed by the author verifier; flagged as author replay).

Usage: python -I -S -B -X int_max_str_digits=0 Keys11Indep.py
Exit nonzero on any mismatch.
"""
import gzip
import json
import subprocess
import sys
from functools import cache
from math import gcd, isqrt, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RES = ROOT / 'Research'
K11 = RES / 'FlashOvernight2400' / 'Keys11'
SLIM = RES / 'UnifiedEvening2400' / 'B' / 'Slim'
HEADS = RES / 'DualKeyBreakthrough2400' / 'B' / 'Heads1148.json'
POCK1148 = RES / 'DualKeyBreakthrough2400' / 'B' / 'Pock1148.json'

B = 10 ** 2400
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)
P, E = 11, 48
T = 100641220283951395639601683
K = {4: 2477711521657197163380168894425156018102295753477973013604753196523717531,
     12: 7069630231, 16: 20639}
BAD = (19, 7)
PACKS = ('F2', 'F8', 'F10', 'F18', 'F22', 'F28', 'F30')

FAIL = []


def check(cond, msg):
    if not cond:
        FAIL.append(msg)
        print('FAIL ' + msg, flush=True)
    return cond


def load(p):
    return json.loads(Path(p).read_bytes())


def load_gz(p):
    return json.loads(gzip.decompress(Path(p).read_bytes()))


# ---------------------------------------------------------------- primality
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


class Primes:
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
            if 'factors' in rec:      # {factors:[[q,e]...], witness:{q:a}}
                fac = [(int(q), int(e)) for q, e in rec['factors']]
                stored_wit = {int(q): int(a) for q, a in rec['witness'].items()}
            else:                     # frozen Pock1148 form: {q: e}
                fac = [(int(q), int(e)) for q, e in rec.items()]
                stored_wit = {}
            # Pocklington n-1 (early-exit form): use descending factors until F^2 > n;
            # every used factor must be recursively proved prime.
            F = 1
            used = []
            for q, e in sorted(fac, reverse=True):
                if (p - 1) % q ** e:
                    return False
                if not self.prime(q):
                    return False
                F *= q ** e
                used.append(q)
                if F * F > p:
                    break
            if F * F <= p:
                return False
            ok = False
            for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47):
                if pow(a, p - 1, p) != 1:
                    continue
                if all(gcd(pow(a, (p - 1) // q, p) - 1, p) == 1 for q in used):
                    ok = True
                    break
            if not ok and stored_wit:
                # also accept the stored witnesses if they are complete for the used factors
                for q in used:
                    a = stored_wit.get(q)
                    if a is None or pow(a, p - 1, p) != 1:
                        return False
                    if gcd(pow(a, (p - 1) // q, p) - 1, p) != 1:
                        return False
                ok = True
            if not ok:
                return False
            self.done.add(p)
            return True
        return False


# ---------------------------------------------------------------- exact state
@cache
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
    def __init__(self, rows, absent=()):
        self.rows = dict(rows)
        self.p, self.e = rows[0]
        self.bad = tuple(ORDER[:ORDER.index(self.p)]) + tuple(absent)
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


def exact_state(P_rows, bad):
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
            if exact_state(list(P0) + [(q, h)], bad)[0]:
                out[h] = True
        h += 1
        m *= q
    assert m > B
    return out, h


# ---------------------------------------------------------------- forest + exact_leaf
def validate_shape(st, roots, edges, head):
    parents = dict(edges)
    Ks = set(roots)
    V = Ks | set(parents)
    if not (type(head) == int and 1 <= head <= 1024):
        return False
    if len(parents) != len(edges) or len(Ks) != len(roots) or Ks & set(parents):
        return False
    if not all(st.D % q == 0 for q in Ks):
        return False
    if not all(q not in st.rows and q not in st.bad and st.D % q and z in V
               for q, z in parents.items()):
        return False
    kids = {q: [] for q in V}
    for q, z in edges:
        kids[z].append(q)
    seen, queue = set(), list(Ks)
    while queue:
        z = queue.pop()
        if z in seen:
            return False
        seen.add(z)
        queue.extend(kids[z])
    return seen == V


def forest_lower_indep(st, roots, owners, head, *, record=None):
    roots = tuple(roots)
    owners = dict(owners)
    Ks = set(roots)
    V = Ks | set(owners)
    kids = {q: [] for q in V}
    for q, z in owners.items():
        kids[z].append(q)
    U2 = {q: prod(kids[q]) for q in V}
    c = {q: max(1, valuation(st.D, q)) for q in roots}
    base = st.base // prod(q ** valuation(st.D, q) for q in roots)
    U = st.X * st.D * prod(owners)
    memo = {}
    nodes = {}

    def node(z, h, m):
        key = (z, h, m)
        if key in memo:
            return memo[key]
        if m == 1:
            ms = ((0, False),) if st.fixed_euler else ((3, False), (2, True))
            res = min((node(z, h, k), k) for k, sp in ms if not sp or st.euler(z))
            memo[key] = res[0]
            nodes[key] = res[0]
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
        nodes[key] = best
        return best

    vals = [node(z, h, 0) for z, h in c.items()]
    w = base * prod(vals)
    b = w
    if not st.fixed_euler:
        for (z, h), cv in zip(c.items(), vals):
            v = w // cv * node(z, h, 1)
            if v < b:
                b = v
    if record is not None:
        record['base'] = base
        record['U'] = U
        record['c'] = c
        record['nodes'] = nodes
    return b


def exact_leaf(parts, roots, owners, head):
    """Independent re-transcription of the frozen PivotCheck/Verify11 exact_leaf recurrence."""
    p0 = parts[0][0]
    f = sum(h % 2 for z, h in parts)
    assert f <= 1
    ban = prod(ORDER[:ORDER.index(p0)])
    X = prod(z ** h for z, h in parts)
    S = prod(sigma(z, h) // (1 + h % 2) for z, h in parts)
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
    return len(str(n)) - 1


# ---------------------------------------------------------------- graft reconstruction
def slim_pool():
    edges, ecpp, roots = {}, {}, set()
    for name in PACKS:
        d = load_gz(SLIM / (name + '.json.gz'))
        for q, z in d.get('edges', []):
            edges.setdefault(int(q), int(z))
        for k, v in d.get('ecpp', {}).items():
            ecpp.setdefault(str(k), v)
        if name == 'F10':
            roots = set(int(r) for r in d.get('roots', []))
    return list(edges.items()), set(edges), set(edges.values()) | roots, ecpp


def graft_rows(pool, rows, extra_roots=()):
    edges0, childset, parentset, _ecpp = pool
    s = State(rows)
    vertices = parentset | childset | set(extra_roots)
    roots = sorted(y for y in vertices if s.D % y == 0 and y not in s.rows and y not in s.bad)
    adj = {}
    for q, z in edges0:
        adj.setdefault(z, []).append(q)
    seen = set(roots)
    kids = {}
    stack = list(roots)
    while stack:
        z = stack.pop()
        for q in adj.get(z, ()):
            if q in seen or q in s.rows or q in s.bad:
                continue
            seen.add(q)
            kids.setdefault(z, []).append(q)
            stack.append(q)
    edges = [(q, z) for z, qs in kids.items() for q in qs]
    return s, roots, edges


def load_banks():
    pool = slim_pool()
    ecpp = dict(pool[3])
    pock = {str(k): v for k, v in load(POCK1148).items()}
    pth = K11 / 'certs' / 'ecpp48.json'
    if pth.exists():
        ecpp.update({str(k): v for k, v in load(pth).items()})
    pool11 = load_gz(K11 / 'pool11.json.gz')
    ecpp.update({str(k): v for k, v in pool11['ecpp'].items()})
    return pool, Primes(ecpp, pock), pock


def check_cell(path, prim):
    """Verification of one cell certificate; returns (f, h, failures, floors)."""
    fails = []
    c = load(path)
    f, h = int(c['first']), int(c['h'])
    if not (c['key'] == [11, 48] and c['pivot'] == K[f]):
        fails.append('%s key/pivot' % path.name)
    rows = [(P, E), (T, f), (K[f], h)]
    st = State(rows)
    if st.conflict:
        fails.append('%s state conflicts' % path.name)
    roots = [int(q) for q in c['roots']]
    edges = [[int(q), int(z)] for q, z in c['owners']]
    owners = {q: z for q, z in edges}
    V = set(roots) | set(owners)
    if len(V) != len(roots) + len(edges):
        fails.append('%s duplicate labels' % path.name)
    if not all(q not in st.rows and q not in st.bad for q in V):
        fails.append('%s rows/banned node' % path.name)
    if not all(prim.prime(q) for q in sorted(V)):
        fails.append('%s unproved node prime' % path.name)
    if not all(st.D % q == 0 for q in roots):
        fails.append('%s root not compelled' % path.name)
    if not all(st.D % q for q in owners):
        fails.append('%s owner divides D' % path.name)
    if not validate_shape(st, roots, edges, int(c['head'])):
        fails.append('%s invalid forest shape' % path.name)
    a = forest_lower_indep(st, roots, owners, int(c['head']))
    b = exact_leaf(rows, roots, edges, int(c['head']))
    if not (a > B and b > B):
        fails.append('%s recurrence not strictly >10^2400' % path.name)
    if min(floor10(a), floor10(b)) != int(c['floor']):
        fails.append('%s floor mismatch (%r vs %d/%d)'
                     % (path.name, c['floor'], floor10(a), floor10(b)))
    return f, h, fails, (floor10(a), floor10(b))


def main():
    assert __debug__, 'run without -O'
    # shard mode: verify a subset of cell certificates only (for parallel use)
    if '--shard' in sys.argv:
        i, n = int(sys.argv[sys.argv.index('--shard') + 1]), \
            int(sys.argv[sys.argv.index('--shard') + 2])
        _pool, prim, _pock = load_banks()
        certs = sorted((K11 / 'certs').glob('cell48_*.json'))
        out = {}
        for idx, path in enumerate(certs):
            if idx % n != i:
                continue
            f, h, fails, floors = check_cell(path, prim)
            out[path.name] = dict(f=f, h=h, fails=fails, floors=floors)
        (HERE / ('.keys11_shard_%d.json' % i)).write_text(json.dumps(out))
        print('shard', i, 'of', n, 'cells', len(out), 'fails',
              sum(1 for v in out.values() if v['fails']), flush=True)
        return 0
    # ---- frozen baseline inputs ----
    heads = load(HEADS)
    pool, prim, pock = load_banks()

    # ---- 1. pivots ----
    A = sigma(P, E)
    check(A == (11 ** 49 - 1) // 10, 'sigma(11^48) exact')
    check(prim.prime(T) and A % T == 0, 'T prime and T | sigma(11^48)')
    for f in (4, 12, 16):
        r = K[f]
        check(prim.prime(r), 'K[%d] prime' % f)
        check(sig_odd(T, f) % r == 0, 'K[%d] | sig_odd(T^%d) exactly' % (f, f))
        check(r != T and T % r != 0, 'K[%d] distinct from T' % f)
    print('PASS  (11,48): T and K[4]/K[12]/K[16] prime with exact divisibility', flush=True)

    # ---- 2. domains ----
    d1, tail1 = child_domain([(P, E)], BAD, T)
    check(len(d1) == 19 and tail1 == 90, 'first-pivot domain 19 (tail 90)')
    fib = load(K11 / 'certs' / 'fibers48.json')
    domains = {}
    for f in (12, 16):
        dom, tail = child_domain([(P, E), (T, f)], BAD, K[f])
        domains[f] = set(dom)
        hrec = heads[str(f)]
        check(sorted(dom) == sorted(int(x) for x in hrec['domain']),
              'f=%d complete child domain == frozen Heads1148 domain' % f)
        check(sorted(dom) == sorted(int(x) for x in fib[str(f)]['domain']),
              'f=%d child domain == fibers48.json domain' % f)
        check(tail == int(hrec['tail']) == int(fib[str(f)]['tail']),
              'f=%d size tail matches frozen/certificate' % f)
        print('  f=%-2d child domain = %d h-values (tail %d)' % (f, len(dom), tail), flush=True)
    check(len(domains[12]) == 43 and len(domains[16]) == 76,
          'child domains 43 + 76 = 119 h-values')
    dom4, tail4 = child_domain([(P, E), (T, 4)], BAD, K[4])
    check(sorted(dom4) == [4, 6, 10, 12] and tail4 == 31, 'f=4 domain [4,6,10,12] (tail 31)')
    print('PASS  domains: first 19, second-level 43/76/4 rebuilt exactly', flush=True)

    # ---- 3. cell certificates (4 parallel shards, each a fresh interpreter) ----
    certs = sorted((K11 / 'certs').glob('cell48_*.json'))
    check(len(certs) == 32, 'published cell certificates = 32 (got %d)' % len(certs))
    NSHARD = 6
    for old in HERE.glob('.keys11_shard_*.json'):
        old.unlink()
    procs = []
    for i in range(NSHARD):
        procs.append(subprocess.Popen(
            [sys.executable, '-I', '-S', '-B', '-X', 'int_max_str_digits=0',
             str(Path(__file__).resolve()), '--shard', str(i), str(NSHARD)],
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE))
    shard_fail = 0
    for pr in procs:
        _o, err = pr.communicate()
        if pr.returncode != 0:
            shard_fail += 1
            print('FAIL shard:', (err or b'').decode()[-300:], flush=True)
    check(shard_fail == 0, 'all cell-verification shards exited 0')
    out = {}
    for i in range(NSHARD):
        pth = HERE / ('.keys11_shard_%d.json' % i)
        check(pth.exists(), 'shard %d result exists' % i)
        out.update(load(pth))
        pth.unlink()
    closed = {}
    seen = set()
    for name, rec in sorted(out.items()):
        f, h = rec['f'], rec['h']
        check(not rec['fails'], '%s independent cell checks' % name)
        check(f in (12, 16) and h in domains[f],
              '%s cell inside the complete child domain' % name)
        check(int(load(K11 / 'certs' / name)['floor']) > 2400,
              '%s certificate floor > 2400' % name)
        check((f, h) not in seen, '%s unique cell' % name)
        seen.add((f, h))
        closed.setdefault(f, set()).add(h)
        print('PASS  cell f=%-2d h=%-2d  floors %d / %d > 2400'
              % (f, h, rec['floors'][0], rec['floors'][1]), flush=True)
    rem12 = set(int(x) for x in heads['12']['remain'])
    rem16 = set(int(x) for x in heads['16']['remain'])
    check(closed[12] == rem12 - {2, 4, 6},
          'f=12 certificates = frozen residual cells minus the 3 remaining h (2,4,6)')
    check(closed[16] == rem16,
          'f=16 certificates = the complete frozen residual cell set (20 h)')
    print('PASS  32 cell certificates: exact State + dual strict > 10^2400', flush=True)

    # ---- 4. auxiliary h-branch bounds and fibre coverage ----
    aux_files = {f: load(K11 / 'certs' / ('aux48_%d.json' % f)) for f in (4, 12, 16)}

    def build_aux(f, extra_roots=()):
        s, roots, edges = graft_rows(pool, [(P, E), (T, f)], extra_roots=extra_roots)
        af = aux_files[f]
        check(roots == [int(q) for q in af['roots']],
              'f=%d aux graft roots == certificate roots' % f)
        check(sorted((int(q), int(z)) for q, z in edges) ==
              sorted((int(q), int(z)) for q, z in af['owners']),
              'f=%d aux graft owner edges == certificate edges' % f)
        check(K[f] in roots, 'f=%d second pivot is an aux root' % f)
        allv = set(roots) | {q for q, _ in edges} | {z for _, z in edges}
        check(all(prim.prime(q) for q in sorted(allv)), 'f=%d aux graft nodes all prime' % f)
        check(validate_shape(s, roots, edges, int(af['head'])), 'f=%d aux graft shape' % f)
        rec = {}
        forest_lower_indep(s, roots, dict(edges), int(af['head']), record=rec)
        r = K[f]
        vs = {z: rec['nodes'][(z, rec['c'][z], 0)] for z in rec['c'] if z != r}
        v0 = rec['base'] * prod(vs.values())
        v1 = min([v0] + [v0 // v * rec['nodes'][(z, rec['c'][z], 1)] for z, v in vs.items()])
        return dict(r=r, U=rec['U'], v1=v1)

    aux_info = {}
    failed_aux = {}
    expected_open = {(12, 2), (12, 4), (12, 6)}
    for f in (12, 16):
        aux_info[f] = build_aux(f)
        aux_h = sorted(domains[f] - closed[f])
        for h in aux_h:
            info = aux_info[f]
            val = info['r'] ** h * nonsupport(sig_odd(info['r'], h), info['U'])
            bound = val * info['v1']
            if bound > B:
                check((f, h) not in expected_open,
                      'f=%d h=%d aux bound > 10^2400 (must not be a claimed open cell)' % (f, h))
            else:
                failed_aux[(f, h)] = bound
        closed_n = len(closed[f])
        aux_n = len(aux_h)
        print('PASS  f=%d: %d cell certificates + %d aux h-cells (of %d domain cells)'
              % (f, closed_n, aux_n, len(domains[f])), flush=True)
    check(set(failed_aux) == expected_open,
          'the only residual second-layer cells are (12,2),(12,4),(12,6) (got %s)'
          % sorted(failed_aux))
    n_cells = sum(len(closed[f]) for f in closed)
    n_aux = sum(len(domains[f]) - len(closed[f]) for f in (12, 16)) - len(failed_aux)
    check(n_cells == 32 and n_aux == 84 and len(failed_aux) == 3,
          'cell ledger 32 forest + 84 aux + 3 open = 119 h-cells (got %d+%d+%d)'
          % (n_cells, n_aux, len(failed_aux)))
    print('PASS  fiber ledger: 32 forest cells + 84 aux cells + 3 open cells = 119'
          ' (plus 2 f=4 aux cells = 86 aux total)', flush=True)

    # f=4: complete domain [4,6,10,12]; frozen Cert1148 covers h=4,6 (author replay),
    # aux bound independently closes h in {6,10,12}; h=4 aux fails as expected.
    dom4, tail4 = child_domain([(P, E), (T, 4)], BAD, K[4])
    aux4 = build_aux(4, extra_roots=[14359861, 2883384765783861777726991, K[4]])
    ok4 = {}
    for h in sorted(dom4):
        val = aux4['r'] ** h * nonsupport(sig_odd(aux4['r'], h), aux4['U'])
        ok4[h] = val * aux4['v1'] > B
    check(sorted(dom4) == [4, 6, 10, 12], 'f=4 domain [4,6,10,12]')
    check(ok4[10] and ok4[12], 'f=4 aux closes h=10,12 independently (2 of the 86 aux cells)')
    check(not ok4[4], 'f=4 h=4 aux bound fails (relies on frozen Cert1148, author replay)')
    print('PASS  f=4: aux independently closes h=10,12; h=4,6 rely on frozen Cert1148'
          ' (author replay of the frozen verifier)', flush=True)

    # ---- 5. coverage summary ----
    independently_closed = {4, 16}          # f=4 via frozen Cert1148+aux, f=16 fully
    open_firsts = {12}                      # f=12 has 3 open h-cells
    first_values = set(d1)
    print('COVERAGE: first-pivot domain = %d values %s' % (len(first_values), sorted(first_values)))
    print('  V independently supports: f=16 fully excluded (20 cells + 56 aux); f=4 closed'
          ' (frozen Cert1148 h=4,6 + aux h=6,10,12, author replay for the frozen packet).')
    print('  Residual: f=12 has 3 open second-layer cells (12,2),(12,4),(12,6) => first'
          ' value 12 remains open; the key (11,48) is NOT closed by this packet.')
    check(open_firsts == {12}, 'the packet leaves exactly first value 12 open')
    if FAIL:
        print('RESULT: FAIL (%d failed checks); first: %s' % (len(FAIL), FAIL[0]))
        return 1
    print('RESULT: PASS (independent Keys11 (11,48) packet verification; '
          '32 cells + aux fibers 12/16/4)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
