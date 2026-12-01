"""Independent dual-engine offline verifier for Research/GeminiMorning2400/Key7x12.

Starts from PR #23 Research/ClaudeOpus2400/Key712/Residual3.json (58 parents, 304 exact cells),
and independently verifies 128 newly closed exact cells, completely closing 3 parent prefixes
(12,2,78, 42,10,88, and 42,2,88):
  - Shared42x10h22.json   : 1 shared forest -> 7 exact cells (42,10,{2,6,10,12,18,22,36}|22)
  - Shared42x10h12.json   : 1 shared forest -> 15 exact cells (42,10,{2..66}|12)
  - Shared42x10h6.json    : 1 shared forest -> 14 exact cells (42,10,{6..66}|6)
  - Shared42x10h8.json    : 1 shared forest + exact abundancy absent=(5,11,13) -> 14 exact cells (42,10,{6..66}|8)
  - Accepted42x10x2x8.json: exact abundancy absent=(5,11,17,29,31,37,41) -> 1 exact cell (42,10,2|8)
  - Accepted12x2x78x4.json: direct forest -> 1 exact cell (12,2,78|4)
  - Split12x2x78x10.json  : exact abundancy absent=(5,11,17) + split on 7889257 (3 aux + 7 direct incl. 83d
                            Pocklington-certified prime s12 + 3 nested splits k=2,4,10) -> closes 12,2,78|10
                            and COMPLETELY CLOSES parent prefix 12,2,78!
  - BatchSweep7x12.json   : 75 exact cells across 19 open parent prefixes using automatic 1-line exact
                            integer abundancy bans + compact witnesses -> COMPLETELY CLOSES parents
                            42,10,88 (6/6) and 42,2,88 (9/9), and slashes 42,10,60 (5/6), 42,2,60 (7/8),
                            42,10,96 (5/6), 42,2,52 (7/11), 42,2,58 (6/10), 42,2,70 (5/9), etc.!

Verification properties (addressing PR #23 review feedback):
1. Offline, stdlib-only, zero floating-point arithmetic, strict bound > 10^2400.
2. Dual-engine replay: EVERY cell forest is verified by BOTH frozen Compose.Forest AND an independent
   stdlib pure-integer forest recurrence (asserting exact equality lb_frozen == lb_indep > 10^2400).
3. Shared-subtree root-promotion transfer is executed and independently verified on EVERY individual
   target prefix (never trusting core-only bounds).
4. Every abundancy ban is proved by exact integer cross-multiplication on each target prefix.
5. Every prime node is deterministically verified (<2^64 MR / frozen K712 bank / PrimeBank7x12.json
   via independent ECPP + Pocklington verification).
6. Writes updated Residual4.json (58 -> 55 parents, 304 -> 176 exact cells, -128 cells).

Usage:
  python -I -S -B -X int_max_str_digits=0 Research/GeminiMorning2400/Key7x12/Verify7x12.py
"""
import json
import sys
import time
from math import gcd, isqrt, prod
from pathlib import Path

sys.set_int_max_str_digits(0)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RES = ROOT / 'Research'
FL712 = RES / 'FlashOvernight2400' / '712'
NB = RES / 'DualKeyBreakthrough2400' / 'A' / 'Next712'
CLAUDE712 = RES / 'ClaudeOpus2400' / 'Key712'
CERTS = HERE / 'Certs'

sys.path.insert(0, str(FL712))
sys.path.insert(0, str(NB))
from Domain import space
from Local import A
import K712

C = A.C
B = 10 ** 2400
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)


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


def ec_add(p1, p2, a, n):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2:
        if (y1 + y2) % n == 0:
            return None
        num = (3 * x1 * x1 + a) % n
        den = (2 * y1) % n
    else:
        num = (y2 - y1) % n
        den = (x2 - x1) % n
    if gcd(den, n) != 1:
        raise ValueError('singular EC step')
    lam = num * pow(den, -1, n) % n
    x3 = (lam * lam - x1 - x2) % n
    y3 = (lam * (x1 - x3) - y1) % n
    return (x3, y3)


def ec_mul(k, pt, a, n):
    res = None
    cur = pt
    while k > 0:
        if k & 1:
            res = ec_add(res, cur, a, n)
        cur = ec_add(cur, cur, a, n)
        k >>= 1
    return res


class IndepPrimes:
    """Independent deterministic primality verifier (<2^64 MR / ECPP / Pocklington / frozen K712 bank)."""
    def __init__(self, ecpp, pock, frozen_ck):
        self.ecpp = {int(k): v for k, v in ecpp.items()}
        self.pock = {int(k): v for k, v in pock.items()}
        self.frozen_ck = frozen_ck
        self.ok = set()

    def verify_ecpp(self, n):
        rows = self.ecpp.get(n)
        if not rows:
            return False
        cur = n
        for row in rows:
            rn, t, s, ra = int(row[0]), int(row[1]), int(row[2]), int(row[3])
            rx, ry = int(row[4][0]), int(row[4][1])
            if rn != cur or rn <= 3 or gcd(rn, 6) != 1 or t * t >= 4 * rn or s <= 0:
                return False
            m = rn + 1 - t
            if m % s != 0:
                return False
            rq = m // s
            if not (rq > (isqrt(isqrt(rn)) + 2) ** 2 and rq < rn):
                return False
            rb = (ry * ry - rx ** 3 - ra * rx) % rn
            if gcd(4 * ra ** 3 + 27 * rb * rb, rn) != 1:
                return False
            try:
                U = ec_mul(s, (rx % rn, ry % rn), ra, rn)
                if U is None:
                    return False
                if ec_mul(rq, U, ra, rn) is not None:
                    return False
            except ValueError:
                return False
            cur = rq
        return self.prime(cur)

    def verify_pock(self, n):
        rec = self.pock.get(n)
        if not rec:
            return False
        fac = [(int(q), int(e)) for q, e in rec['factors']]
        wit = {int(q): int(a) for q, a in rec.get('witness', {}).items()}
        F = 1
        used = []
        for q, e in sorted(fac, reverse=True):
            if (n - 1) % (q ** e) != 0 or not self.prime(q):
                return False
            F *= q ** e
            used.append(q)
            if F * F > n:
                break
        if F * F <= n:
            return False
        for q in used:
            a = wit.get(q)
            if not a or pow(a, n - 1, n) != 1 or gcd(pow(a, (n - 1) // q, n) - 1, n) != 1:
                return False
        return True

    def prime(self, n):
        n = int(n)
        if n in self.ok:
            return True
        if n < 2 ** 64:
            if is_prime64(n):
                self.ok.add(n)
                return True
            return False
        if self.verify_ecpp(n) or self.verify_pock(n):
            self.ok.add(n)
            return True
        try:
            if self.frozen_ck(n):
                self.ok.add(n)
                return True
        except Exception:
            pass
        return False


def sigma(p, f):
    return (p ** (f + 1) - 1) // (p - 1)


def sig_odd(q, f):
    return sigma(q, f) // (2 if f % 2 else 1)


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


class IndepState:
    """Independent pure-stdlib state matching canonical (7,12) prefix semantics."""
    def __init__(self, rows, absent=()):
        self.rows = dict(rows)
        self.p, self.e = rows[0]
        assert self.p == 7 and self.e == 12
        self.bad = (19,) + tuple(absent)
        self.fixed_euler = any(f % 2 for _, f in rows)
        self.X = prod(q ** f for q, f in rows)
        self.S = prod(sig_odd(q, f) for q, f in rows)
        self.D = nonsupport(self.S, prod(self.rows))
        self.base = self.X * self.D
        self.conflict = (
            sum(f % 2 for _, f in rows) > 1 or
            any(f % 2 and (q % 4 != 1 or f % 4 != 1) for q, f in rows) or
            gcd(self.S * prod(self.rows), prod(self.bad)) > 1 or
            any(self.S % (q ** (f + 1)) == 0 for q, f in rows)
        )

    def permitted(self, q, f):
        return all((f + 1) % b if q % b == 1 else pow(q, f + 1, b) != 1 for b in self.bad)

    def euler(self, q):
        return q % 4 == 1 and all((q + 1) % b for b in self.bad)


def validate_shape_indep(st, roots, edges, head):
    if type(head) is not int or not (1 <= head <= 1024):
        return False
    parents = dict(edges)
    Kset = set(roots)
    V = Kset | set(parents)
    if len(parents) != len(edges) or len(Kset) != len(roots) or (Kset & set(parents)):
        return False
    if any(q in st.rows or q in st.bad for q in V):
        return False
    if not all(st.D % q == 0 for q in Kset):
        return False
    if not all(st.D % q != 0 and z in V for q, z in edges):
        return False
    kids = {q: [] for q in V}
    for q, z in edges:
        kids[z].append(q)
    seen = set()
    stack = list(Kset)
    while stack:
        z = stack.pop()
        if z in seen:
            return False
        seen.add(z)
        stack.extend(kids[z])
    return seen == V


def forest_lower_indep(st, roots, owners, head, record=None):
    Kset = set(roots)
    V = Kset | set(owners)
    c = {q: max(1, valuation(st.D, q)) for q in roots}
    base = st.base // prod(q ** valuation(st.D, q) for q in roots)
    U = st.X * st.D * prod(owners)
    kids = {q: [] for q in V}
    for q, z in owners.items():
        kids[z].append(q)
    U2 = {q: prod(kids[q]) for q in V}
    memo = {}

    def node(z, h, m):
        key = (z, h, m)
        if key in memo:
            return memo[key]
        if m == 1:
            ms = ((0, False),) if st.fixed_euler else ((3, False), (2, True))
            val = min(node(z, h, k) for k, sp in ms if not sp or st.euler(z))
            memo[key] = val
            return val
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
                C_val = nonsupport(S, U)
                value = size * C_val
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
                        if r > 0 and (marked is None or r * marked[2] > marked[3] * full):
                            marked = (q, a, full, r)
                if marked is not None:
                    value = value // marked[2] * (marked[2] - marked[3])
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
    if record is not None:
        record['base'] = base
        record['U'] = U
        record['c'] = c
        record['nodes'] = memo
    return b


def assert_abundancy_ban712(rows, absent):
    """Exact pure-integer abundancy proof that every prime b in absent cannot divide N.

    Uses only fixed prefix powers q^e in rows (exact I(q^e) = sigma(q^e)/q^e) and
    small primes r in (3, 5, 11, 13, 17, 23, 29, 31, 37, 41, 43) dividing D (not in rows):
      - r == 3 (mod 4) => non-Euler => v_r(N) >= 2 => I(r^v) >= (r^2 + r + 1)/r^2;
      - r == 1 (mod 4) => v_r(N) >= 1 => I(r^v) >= (r + 1)/r.
    If num/den * (b + 1)/b > 2 by exact integer cross-multiplication, then b nmid N unconditionally.
    """
    if not absent:
        return
    st0 = IndepState(rows)
    assert not st0.conflict
    num, den = 1, 1
    used = set()
    for q, e in rows:
        num *= sigma(q, e)
        den *= q ** e
        used.add(q)
    for r in (3, 5, 11, 13, 17, 23, 29, 31, 37, 41, 43):
        if r not in used and st0.D % r == 0:
            if r % 4 == 3:
                num *= (r * r + r + 1)
                den *= (r * r)
            else:
                num *= (r + 1)
                den *= r
            used.add(r)
    g = gcd(num, den)
    num //= g
    den //= g
    for b in absent:
        assert is_prime64(b) and b not in used and st0.D % b != 0, ('invalid ban', b)
        assert num * (b + 1) > 2 * den * b, f'Abundancy ban failed for b={b}: {num/den} * {(b+1)/b} <= 2'


def transfer_shared_forest(st, base_roots, base_edges):
    """Apply Shared-Subtree Root-Promotion & Reachability Transfer to target state st.

    If any internal owner q in base_edges divides st.D, promote q from owner to root
    (drop incoming edge (q, par(q)) and add q to roots), preserving acyclicity and zero double-pricing.
    Any root/owner colliding with st.rows or st.bad is pruned (with unreachable descendants dropped).
    """
    roots = [r for r in base_roots if r not in st.rows and r not in st.bad and st.D % r == 0]
    root_set = set(roots)
    promoted = []
    edges = []
    for q, z in base_edges:
        if q in st.rows or q in st.bad:
            continue
        if st.D % q == 0:
            if q not in root_set:
                roots.append(q)
                root_set.add(q)
                promoted.append(q)
            continue
        edges.append((q, z))
    # Keep only edges reachable from roots
    reach = set(roots)
    changed = True
    while changed:
        changed = False
        for q, z in edges:
            if z in reach and q not in reach:
                reach.add(q)
                changed = True
    edges = [(q, z) for q, z in edges if q in reach and z in reach]
    return sorted(roots), edges, sorted(promoted)


def verify_dual_forest(prim, rows, roots, edges, head, absent, label):
    """Dual-engine verification: BOTH frozen Compose.Forest AND independent IndepState/forest_lower_indep."""
    assert_abundancy_ban712(rows, absent)
    st_indep = IndepState(rows, absent=absent)
    assert not st_indep.conflict, (label, 'indep conflict')
    assert validate_shape_indep(st_indep, roots, edges, head), (label, 'indep shape invalid')
    for q in sorted(set(roots) | {q for q, _ in edges}):
        assert prim.prime(q), (label, 'unproved prime', q)
    lb_indep = forest_lower_indep(st_indep, roots, dict(edges), head)
    assert lb_indep > B, (label, 'indep bound <= 10^2400', len(str(lb_indep)) - 1)

    # Second engine: frozen Compose.Forest
    st_frz = C.State(rows, absent=absent)
    assert not st_frz.conflict and st_frz.base == st_indep.base and st_frz.D == st_indep.D
    C.validate_forest(st_frz, roots, edges, head, prim.prime)
    lb_frz = C.Forest(st_frz, roots, edges, head).lower()[0]
    assert lb_frz == lb_indep, (label, 'dual-engine mismatch', len(str(lb_frz)), len(str(lb_indep)))
    return len(str(lb_indep)) - 1, lb_indep.bit_length()


def child_domain_712(rows, q, absent=()):
    st = IndepState(rows, absent=absent)
    assert not st.conflict and st.D % q == 0
    v = valuation(st.D, q)
    rest = st.base // (q ** v)
    live = []
    f = v
    while rest * (q ** f) <= B:
        if f % 2 == 0 or (not st.fixed_euler and f % 4 == 1 and q % 4 == 1):
            s2 = IndepState(rows + [(q, f)], absent=absent)
            if not s2.conflict and s2.base <= B:
                live.append(f)
        f += 1
    assert rest * (q ** f) > B
    return live, f


def verify_split_712(prim, rows, node, pivot_key, sub_key, label):
    r = int(node[pivot_key])
    assert prim.prime(r), (label, 'pivot not prime', r)
    absent = tuple(int(x) for x in node.get('absent', []))
    assert_abundancy_ban712(rows, absent)
    dom, tail = child_domain_712(rows, r, absent=absent)
    assert dom == node['dom'] and tail == node['tail'], (label, 'domain mismatch', dom, node['dom'], tail, node['tail'])

    # Auxiliary forest bound via independent recurrence
    st_aux = IndepState(rows, absent=absent)
    aux_roots = [int(x) for x in node['aux_roots']]
    aux_edges = [(int(q), int(z)) for q, z in node['aux_owners']]
    aux_head = int(node['aux_head'])
    assert r in aux_roots and validate_shape_indep(st_aux, aux_roots, aux_edges, aux_head)
    for q in sorted(set(aux_roots) | {q for q, _ in aux_edges}):
        assert prim.prime(q), (label, 'aux unproved prime', q)
    # Cross-check aux forest shape with frozen Compose as well
    st_aux_f = C.State(rows, absent=absent)
    C.validate_forest(st_aux_f, aux_roots, aux_edges, aux_head, prim.prime)
    rec = {}
    lb_aux_i = forest_lower_indep(st_aux, aux_roots, dict(aux_edges), aux_head, record=rec)
    lb_aux_f = C.Forest(st_aux_f, aux_roots, aux_edges, aux_head).lower()[0]
    assert lb_aux_i == lb_aux_f, (label, 'aux dual-engine mismatch')

    vs = {z: rec['nodes'][(z, rec['c'][z], 0)] for z in rec['c'] if z != r}
    v0 = rec['base'] * prod(vs.values())
    v1 = v0 if st_aux.fixed_euler else min([v0] + [v0 // v * rec['nodes'][(z, rec['c'][z], 1)] for z, v in vs.items()])
    U_aux = rec['U']

    aux_win = [int(k) for k in node['aux_win']]
    need = [int(k) for k in node['need']]
    assert sorted(aux_win + need) == sorted(dom) and not (set(aux_win) & set(need))
    for k in aux_win:
        base_v = v0 if (k % 2 == 1) else v1
        lb_k = base_v * (r ** k) * nonsupport(sig_odd(r, k), U_aux)
        assert lb_k > B, (label, f'aux fail k={k}', len(str(lb_k)) - 1)

    sub_map = node[sub_key]
    assert sorted(int(k) for k in sub_map) == sorted(need)
    min_fl = 999999
    for k in need:
        c = sub_map[str(k)]
        rows_k = rows + [(r, k)]
        if c['method'] == 'forest':
            c_abs = tuple(int(x) for x in c.get('absent', absent))
            fl, _ = verify_dual_forest(
                prim, rows_k,
                [int(x) for x in c['roots']],
                [(int(q), int(z)) for q, z in c['owners']],
                int(c['head']), c_abs, f'{label}|k={k}'
            )
            assert fl == int(c['floor']), (label, k, fl, c['floor'])
            min_fl = min(min_fl, fl)
        elif c['method'] == 'nested_split':
            nfl = verify_split_712(prim, rows_k, c, 'r2', 'subcells', f'{label}|k={k}')
            min_fl = min(min_fl, nfl)
        else:
            raise AssertionError(f'Unknown method {c["method"]}')
    return min_fl


def main():
    assert __debug__, 'run without -O'
    t0 = time.time()
    cells = space()
    res3 = json.loads((CLAUDE712 / 'Residual3.json').read_bytes())
    assert res3['parent_remaining'] == 58 and res3['cells_remaining'] == 304
    rem = json.loads(json.dumps(res3['remaining']))

    bank = json.loads((CERTS / 'PrimeBank7x12.json').read_bytes())
    prim = IndepPrimes(bank['ecpp'], bank['pocklington'], K712.prime_checker())

    closed_records = []

    # 1. Verify the 4 shared forests + 2 direct forests (52 exact cells!)
    forest_files = [
        'Shared42x10h22.json',
        'Shared42x10h12.json',
        'Shared42x10h6.json',
        'Shared42x10h8.json',
        'Accepted42x10x2x8.json',
        'Accepted12x2x78x4.json',
    ]
    for fn in forest_files:
        cert = json.loads((CERTS / fn).read_bytes())
        h = int(cert['h'])
        piv = int(cert['pivot'])
        absent_default = tuple(int(x) for x in cert.get('absent', []))
        target_absent = cert.get('target_absent', {})
        base_roots = [int(x) for x in cert['roots']]
        base_edges = [(int(q), int(z)) for q, z in cert['owners']]
        head = int(cert['head'])
        targets = cert['targets']
        fl_min, fl_max = 999999, 0
        prom_total = 0
        for tag in targets:
            assert tag in cells and tag in rem and rem[tag] is not None
            assert rem[tag]['pivot'] == piv and h in rem[tag]['exponents'], (fn, tag, h)
            absent = tuple(int(x) for x in target_absent.get(tag, absent_default))
            pk = cells[tag] + [(piv, h)]
            st_t = IndepState(pk, absent=absent)
            roots_t, edges_t, promoted = transfer_shared_forest(st_t, base_roots, base_edges)
            fl, bits = verify_dual_forest(prim, pk, roots_t, edges_t, head, absent, f'{fn}:{tag}|{h}')
            fl_min, fl_max = min(fl_min, fl), max(fl_max, fl)
            prom_total += len(promoted)
            rem[tag]['exponents'].remove(h)
            closed_records.append(dict(
                tag=tag, h=h, pivot=piv, floor=fl, bound_bits=bits,
                roots=len(roots_t), owners=len(edges_t), promoted=len(promoted),
                absent=list(absent), file=fn,
            ))
        print(f'PASS  {fn}: {len(targets):2d} exact cells dual-verified (floors {fl_min}..{fl_max}, promoted={prom_total})', flush=True)

    # 2. Verify Split12x2x78x10.json (closes 12,2,78|10 and COMPLETELY CLOSES parent 12,2,78!)
    sp = json.loads((CERTS / 'Split12x2x78x10.json').read_bytes())
    tag, h, piv = sp['tag'], int(sp['h']), int(sp['pivot'])
    assert tag == '12,2,78' and h == 10 and rem[tag]['pivot'] == piv and h in rem[tag]['exponents']
    pk78 = cells[tag] + [(piv, h)]
    # Explicitly verify s12 = (7889257^13 - 1)//7889256 is Pocklington-certified!
    s12 = (7889257 ** 13 - 1) // 7889256
    assert prim.prime(s12), 's12 83-digit prime failed Pocklington verification'
    min_fl_78 = verify_split_712(prim, pk78, sp, 'r', 'cells', 'Split12x2x78x10')
    rem[tag]['exponents'].remove(h)
    closed_records.append(dict(
        tag=tag, h=h, pivot=piv, method='split_nested_pocklington',
        split_pivot=int(sp['r']), min_cell_floor=min_fl_78,
        absent=sp['absent'], file='Split12x2x78x10.json',
    ))
    print(f'PASS  Split12x2x78x10.json: 12,2,78|10 CLOSED (min cell floor={min_fl_78}, 83d s12 Pocklington OK) -> PARENT 12,2,78 CLOSED!', flush=True)

    # 3. Verify all 75 cells in BatchSweep7x12.json (dual-engine + exact integer abundancy!)
    sweep_cells = json.loads((CERTS / 'BatchSweep7x12.json').read_bytes())
    fl_min_s, fl_max_s = 999999, 0
    for c in sweep_cells:
        tag = c['tag']
        h = int(c['h'])
        piv = int(c['pivot'])
        absent = tuple(int(x) for x in c.get('absent', []))
        assert tag in cells and tag in rem and rem[tag] is not None
        assert rem[tag]['pivot'] == piv and h in rem[tag]['exponents'], ('sweep', tag, h)
        pk = cells[tag] + [(piv, h)]
        roots = [int(x) for x in c['roots']]
        edges = [(int(q), int(z)) for q, z in c['owners']]
        head = int(c['head'])
        fl, bits = verify_dual_forest(prim, pk, roots, edges, head, absent, f'BatchSweep:{tag}|{h}')
        assert fl == int(c['floor']), ('sweep floor mismatch', tag, h, fl, c['floor'])
        fl_min_s, fl_max_s = min(fl_min_s, fl), max(fl_max_s, fl)
        rem[tag]['exponents'].remove(h)
        closed_records.append(dict(
            tag=tag, h=h, pivot=piv, floor=fl, bound_bits=bits,
            roots=len(roots), owners=len(edges), promoted=0,
            absent=list(absent), file='BatchSweep7x12.json',
        ))
    print(f'PASS  BatchSweep7x12.json: {len(sweep_cells):2d} exact cells dual-verified (floors {fl_min_s}..{fl_max_s})', flush=True)

    newly_closed_parents = sorted(t for t, v in list(rem.items()) if v is not None and len(v['exponents']) == 0)
    assert newly_closed_parents == ['12,2,78', '42,10,88', '42,2,88'], newly_closed_parents
    for t in newly_closed_parents:
        del rem[t]

    cells_left = sum(1 if v is None else len(v['exponents']) for v in rem.values())
    assert len(closed_records) == 128
    assert len(rem) == 55 and cells_left == 176, (len(rem), cells_left)

    res4 = dict(
        status='NON_CLOSED',
        origin=514,
        parent_before=58,
        parent_remaining=len(rem),
        parent_closed=514 - len(rem),
        newly_closed_parents=newly_closed_parents,
        net_new_exact_cells=len(closed_records),
        cells_before=304,
        cells_remaining=cells_left,
        closed_new=closed_records,
        remaining=rem,
        seconds=round(time.time() - t0, 2),
    )
    (HERE / 'Residual4.json').write_text(json.dumps(res4, indent=2) + '\n', encoding='utf8')
    print(f'ALL (7,12) DUAL-ENGINE CHECKS PASSED: 58 -> {len(rem)} parents (closed {newly_closed_parents}), '
          f'304 -> {cells_left} exact cells (-{len(closed_records)} cells, {res4["seconds"]}s)', flush=True)


if __name__ == '__main__':
    main()
