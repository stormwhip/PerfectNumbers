"""Independent offline verifier for canonical (11,6) -> VERIFIED_CONDITIONAL (57/98 fibers closed).

Offline, stdlib-only, zero floating-point arithmetic. Independently verifies:
1. Complete first-pivot domain of canonical (11,6) (sigma(11^6) = 43 * 45319, bad = (19, 7),
   T = 45319 == 3 (mod 4), 98 even values, exact tail 514), matching frozen Residual.json.
2. Exact 21 frozen closed fibers (142..256) from FlashOvernight2400/Keys11/Residual.json.
3. All 30 newly closed single-forest fibers (f in {14, 38, ..., 228}) using an independent
   pure-integer forest recurrence, deterministic primality (<2^64 MR / ECPP / Pocklington),
   exact integer abundancy proof whenever absent=(5,) is invoked, and strict bound > 10^2400.
4. All 6 newly closed split and nested-split fibers (f in {120, 138, 180, 190, 192, 198}):
   - Rebuilds every split prime's complete legal domain (including all Euler k == 1 mod 4
     and non-Euler even k up to exact size tail).
   - Verifies every auxiliary forest bound (v0 for odd Euler k, v1 for even k) strictly > 10^2400.
   - Verifies every remaining cell by direct forest, exact 3&5 abundancy contradiction,
     exact two-way 3/5 abundancy split, or complete nested split.
5. Writes Summary11x6.json (21 -> 57/98 closed, 77 -> 41 residual, -46.8% residual).

Usage:
  python -I -S -B -X int_max_str_digits=0 Research/GeminiMorning2400/Key11x6/Verify11x6.py
"""
import gzip
import json
import sys
import time
from math import gcd, isqrt, prod
from pathlib import Path

sys.set_int_max_str_digits(0)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RES = ROOT / 'Research'
K11 = RES / 'FlashOvernight2400' / 'Keys11'
CERT1148_DIR = RES / 'DualKeyBreakthrough2400' / 'B'
CLAUDE1148 = RES / 'ClaudeOpus2400' / 'Key1148' / 'Certs'
SLIM = RES / 'UnifiedEvening2400' / 'B' / 'Slim'
CERTS = HERE / 'Certs'

B = 10 ** 2400
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)
P, E = 11, 6
BAD = (19, 7)
T = 45319


def load(p):
    return json.loads(Path(p).read_bytes())


def load_gz(p):
    return json.loads(gzip.decompress(Path(p).read_bytes()))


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


class Primes:
    """Deterministic primality verifier: <2^64 deterministic MR, ECPP chain, or Pocklington."""
    def __init__(self, ecpp, pock):
        self.ecpp = {int(k): v for k, v in ecpp.items()}
        self.pock = {int(k): v for k, v in pock.items()}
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
        if isinstance(rec, dict) and 'factors' in rec:
            fac = [(int(q), int(e)) for q, e in rec['factors']]
            stored_wit = {int(q): int(a) for q, a in rec.get('witness', {}).items()}
        elif isinstance(rec, dict):
            fac = [(int(q), int(e)) for q, e in rec.items()]
            stored_wit = {}
        else:
            return False
        F = 1
        used = []
        for q, e in sorted(fac, reverse=True):
            if (n - 1) % (q ** e) != 0:
                return False
            if not self.prime(q):
                return False
            F *= q ** e
            used.append(q)
            if F * F > n:
                break
        if F * F <= n:
            return False
        for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47):
            if pow(a, n - 1, n) != 1:
                continue
            if all(gcd(pow(a, (n - 1) // q, n) - 1, n) == 1 for q in used):
                return True
        if stored_wit:
            for q in used:
                a = stored_wit.get(q)
                if not a or pow(a, n - 1, n) != 1 or gcd(pow(a, (n - 1) // q, n) - 1, n) != 1:
                    return False
            return True
        return False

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


class State:
    def __init__(self, rows, present=(), absent=()):
        self.rows = dict(rows)
        self.p, self.e = rows[0]
        self.bad = tuple(ORDER[:ORDER.index(self.p)]) + tuple(absent)
        self.present = frozenset(present)
        self.fixed_euler = any(f % 2 for _, f in rows)
        self.X = prod(q ** f for q, f in rows)
        self.S = prod(sig_odd(q, f) for q, f in rows)
        self.D = nonsupport(self.S, prod(self.rows))
        self.base = self.X * self.D
        self.conflict = (
            sum(f % 2 for _, f in rows) > 1 or
            any(f % 2 and (q % 4 != 1 or f % 4 != 1) for q, f in rows) or
            gcd(self.S * prod(self.rows) * prod(present), prod(self.bad)) > 1 or
            any(self.S % (q ** (f + 1)) == 0 for q, f in rows)
        )

    def permitted(self, q, f):
        return all((f + 1) % b if q % b == 1 else pow(q, f + 1, b) != 1 for b in self.bad)

    def euler(self, q):
        return q % 4 == 1 and all((q + 1) % b for b in self.bad)


def validate_shape(st, roots, edges, head):
    if type(head) is not int or not (1 <= head <= 1024):
        return False
    parents = dict(edges)
    Kset = set(roots)
    V = Kset | set(parents)
    if len(parents) != len(edges) or len(Kset) != len(roots) or (Kset & set(parents)):
        return False
    if any(q in st.rows or q in st.bad for q in V):
        return False
    if not all(st.D % q == 0 or q in st.present for q in Kset):
        return False
    if not all(st.D % q != 0 and q not in st.present and z in V for q, z in edges):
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
    U = st.X * st.D * prod(owners) * prod(set(st.present) - st.rows.keys())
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


def assert_abundancy_ban5(rows, present=()):
    """Exact 2-line integer abundancy proof that 11^6 | N, 43 | N (even), 3 | N (even) => 5 nmid N."""
    assert rows[0] == (11, 6)
    s0 = State(rows, present=present)
    assert s0.D % 43 == 0, '43 must divide D'
    assert s0.D % 3 == 0 or 3 in present, '3 must divide D or be in present'
    # Case A (13 | N): I(3^2)*I(5^1)*I(13^1)*I(11^2) = (13/9)*(6/5)*(14/13)*(133/121) > 2
    assert 13 * 6 * 14 * 133 > 2 * 9 * 5 * 13 * 121
    # Case B (13 nmid N => v_3 >= 4): I(3^4)*I(5^1)*I(11^2)*I(43^2) = (121/81)*(6/5)*(133/121)*(1893/1849) > 2
    assert 121 * 6 * 133 * 1893 > 2 * 81 * 5 * 121 * 1849


def child_domain(rows, q, absent=(), present=()):
    st = State(rows, present=present, absent=absent)
    assert not st.conflict and st.D % q == 0
    v = valuation(st.D, q)
    rest = st.base // (q ** v)
    live = []
    f = v
    while rest * (q ** f) <= B:
        if f % 2 == 0 or (not st.fixed_euler and f % 4 == 1 and q % 4 == 1):
            s2 = State(rows + [(q, f)], present=present, absent=absent)
            if not s2.conflict and s2.base <= B:
                live.append(f)
        f += 1
    assert rest * (q ** f) > B
    return live, f


def load_banks():
    ecpp = {}
    pock = {}
    pock_f = CERT1148_DIR / 'Pock1148.json'
    if pock_f.exists():
        pock.update(load(pock_f))
    for pth in [
        RES / 'FinalNight2400' / 'Seven882' / 'Bank.json',
        K11 / 'certs' / 'ecpp48.json',
        CERTS / 'PrimeBank11x6.json',
    ]:
        if pth.exists():
            d = load(pth)
            if 'ecpp' in d:
                ecpp.update(d['ecpp'])
            else:
                ecpp.update({k: v for k, v in d.items() if k.isdigit()})
            if 'pocklington' in d:
                pock.update(d['pocklington'])
    pool11 = load_gz(K11 / 'pool11.json.gz')
    ecpp.update(pool11.get('ecpp', {}))
    pock.update(pool11.get('pocklington', {}))
    for pth in sorted(SLIM.glob('F*.json.gz')):
        d = load_gz(pth)
        ecpp.update(d.get('ecpp', {}))
        pock.update(d.get('pocklington', {}))
    for pth in sorted(CLAUDE1148.glob('Cell48*.json')):
        d = load(pth)
        ecpp.update(d.get('ecpp', {}))
    return Primes(ecpp, pock)


def verify_forest_cert(prim, rows, cert, present=(), label=''):
    absent = tuple(int(x) for x in cert.get('absent', []))
    pres = tuple(int(x) for x in cert.get('present', present))
    if absent:
        assert absent in ((5,), (3,)), (label, absent)
        if absent == (5,):
            assert_abundancy_ban5(rows, present=pres)
    st = State(rows, present=pres, absent=absent)
    assert not st.conflict, (label, 'conflict')
    roots = [int(x) for x in cert['roots']]
    edges = [[int(q), int(z)] for q, z in cert['owners']]
    owners = {q: z for q, z in edges}
    head = int(cert['head'])
    assert validate_shape(st, roots, edges, head), (label, 'invalid shape')
    for q in sorted(set(roots) | set(owners)):
        assert prim.prime(q), (label, 'unproved prime', q)
    lb = forest_lower_indep(st, roots, owners, head)
    assert lb > B, (label, 'bound <= 10^2400', len(str(lb)) - 1)
    fl = len(str(lb)) - 1
    assert fl == int(cert['floor']), (label, 'floor mismatch', fl, cert['floor'])
    return fl, len(roots), len(owners)


def verify_cell_node(prim, rows, c, expected_absent=None, expected_present=None, label=''):
    m = c.get('method', 'forest')
    if expected_absent is not None:
        assert tuple(int(x) for x in c.get('absent', [])) == expected_absent, (label, c.get('absent'), expected_absent)
    if expected_present is not None:
        assert tuple(int(x) for x in c.get('present', [])) == expected_present, (label, c.get('present'), expected_present)
    if m == 'exact_abundancy_3_5_contradiction':
        pres = tuple(int(x) for x in c.get('present', expected_present or ()))
        assert_abundancy_ban5(rows, present=pres)
        sk = State(rows, present=pres)
        assert sk.D % 5 == 0, (label, '5 does not divide D')
        return 9999
    if m == 'forest':
        fl, _, _ = verify_forest_cert(prim, rows, c, label=label)
        return fl
    if m == 'exact_3_5_abundancy_split':
        b_no3 = c['branch_no3']
        b_has3 = c['branch_has3_no5']
        fl1 = verify_cell_node(prim, rows, b_no3, expected_absent=(3,), expected_present=(), label=f'{label}|no3')
        fl2 = verify_cell_node(prim, rows, b_has3, expected_absent=(5,), expected_present=(3,), label=f'{label}|has3_no5')
        return min(fl1, fl2)
    if m == 'nested_split':
        return verify_split_node(prim, rows, c, 'r2', 'subcells', label)
    raise AssertionError(f'Unknown method {m} in {label}')


def verify_split_node(prim, rows, node, pivot_key, sub_key, label):
    r = int(node[pivot_key])
    assert prim.prime(r), (label, 'pivot not prime', r)
    absent = tuple(int(x) for x in node.get('absent', []))
    present = tuple(int(x) for x in node.get('present', []))
    if absent:
        assert absent in ((5,), (3,)), (label, absent)
        if absent == (5,):
            assert_abundancy_ban5(rows, present=present)
    dom, tail = child_domain(rows, r, absent=absent, present=present)
    assert dom == node['dom'] and tail == node['tail'], (label, 'domain mismatch', dom, node['dom'], tail, node['tail'])

    # Verify auxiliary forest pricing for every k in aux_win
    st_aux = State(rows, present=present, absent=absent)
    aux_roots = [int(x) for x in node['aux_roots']]
    aux_edges = [[int(q), int(z)] for q, z in node['aux_owners']]
    aux_owners = {q: z for q, z in aux_edges}
    aux_head = int(node['aux_head'])
    assert r in aux_roots, (label, 'pivot missing from aux_roots')
    assert validate_shape(st_aux, aux_roots, aux_edges, aux_head), (label, 'aux shape invalid')
    for q in sorted(set(aux_roots) | set(aux_owners)):
        assert prim.prime(q), (label, 'aux unproved prime', q)
    rec = {}
    forest_lower_indep(st_aux, aux_roots, aux_owners, aux_head, record=rec)
    vs = {z: rec['nodes'][(z, rec['c'][z], 0)] for z in rec['c'] if z != r}
    v0 = rec['base'] * prod(vs.values())
    v1 = v0 if st_aux.fixed_euler else min([v0] + [v0 // v * rec['nodes'][(z, rec['c'][z], 1)] for z, v in vs.items()])
    U_aux = rec['U']

    aux_win = [int(k) for k in node['aux_win']]
    need = [int(k) for k in node['need']]
    assert sorted(aux_win + need) == sorted(dom) and not (set(aux_win) & set(need)), (label, 'partition mismatch')
    for k in aux_win:
        # k odd (Euler) consumes Euler slot => remaining roots use v0; k even => v1
        base_v = v0 if (k % 2 == 1) else v1
        lb_k = base_v * (r ** k) * nonsupport(sig_odd(r, k), U_aux)
        assert lb_k > B, (label, f'aux fail k={k}', len(str(lb_k)) - 1)

    # Verify every remaining k in need
    sub_map = node[sub_key]
    assert sorted(int(k) for k in sub_map) == sorted(need), (label, 'need keys mismatch')
    min_fl = 999999
    for k in need:
        fl_k = verify_cell_node(prim, rows + [(r, k)], sub_map[str(k)], label=f'{label}|k={k}')
        min_fl = min(min_fl, fl_k)
    return min_fl


def main():
    assert __debug__, 'run without -O'
    t0 = time.time()
    prim = load_banks()

    # 1. Exact (11,6) first-pivot domain
    A = sigma(P, E)
    assert A == 43 * T and prim.prime(43) and prim.prime(T) and T % 4 == 3
    dom, tail = child_domain([(P, E)], T)
    assert len(dom) == 98 and tail == 514, (len(dom), tail)

    # Cross-check against frozen FlashOvernight2400/Keys11/Residual.json
    res_frozen = load(K11 / 'Residual.json')['keys']['11:6']
    assert res_frozen['domain_size'] == 98 and res_frozen['residual_count'] == 77
    frozen_rem = res_frozen['residual']
    frozen_closed = sorted(res_frozen['accepted'])
    assert sorted(frozen_closed + frozen_rem) == dom
    assert len(frozen_closed) == 21 and len(frozen_rem) == 77

    # 2. Verify all 30 new single-forest fibers
    singles = load(CERTS / 'SingleFibers11x6.json')
    single_summary = {}
    for fs in sorted(singles, key=int):
        f = int(fs)
        assert f in frozen_rem, f'f={f} not in frozen residual'
        fl, nr, no = verify_forest_cert(prim, [(P, E), (T, f)], singles[fs], label=f'(11,6) f={f}')
        single_summary[fs] = dict(floor=fl, roots=nr, owners=no, absent=singles[fs]['absent'])
    print(f'PASS  (11,6) {len(single_summary)} single-forest fibers verified (all > 10^2400)', flush=True)

    # 3. Verify all 4 new split / nested-split fibers
    splits = load(CERTS / 'SplitFibers11x6.json')
    split_summary = {}
    for fs in sorted(splits, key=int):
        f = int(fs)
        assert f in frozen_rem and fs not in singles
        min_fl = verify_split_node(prim, [(P, E), (T, f)], splits[fs], 'r', 'cells', f'(11,6) split f={f}')
        split_summary[fs] = dict(pivot=splits[fs]['r'], dom_size=len(splits[fs]['dom']),
                                 aux_closed=len(splits[fs]['aux_win']), explicit_cells=len(splits[fs]['need']),
                                 min_cell_floor=min_fl)
        print(f'PASS  (11,6) split f={f}: pivot={splits[fs]["r"]}, dom={len(splits[fs]["dom"])}, '
              f'aux={len(splits[fs]["aux_win"])}, explicit={len(splits[fs]["need"])} CLOSED', flush=True)

    new_closed = sorted([int(k) for k in single_summary] + [int(k) for k in split_summary])
    assert len(new_closed) == 36 and len(set(new_closed) & set(frozen_closed)) == 0
    rem_after = sorted(set(frozen_rem) - set(new_closed))
    assert len(frozen_closed) + len(new_closed) + len(rem_after) == 98
    assert len(rem_after) == 41

    summary = dict(
        key=[11, 6],
        status='VERIFIED_CONDITIONAL',
        pivot=T,
        domain_size=98,
        tail=514,
        frozen_closed_count=len(frozen_closed),
        new_closed_count=len(new_closed),
        total_closed_count=len(frozen_closed) + len(new_closed),
        remaining_count=len(rem_after),
        new_single_fibers=sorted(int(k) for k in single_summary),
        new_split_fibers=sorted(int(k) for k in split_summary),
        remaining_fibers=rem_after,
        single_details=single_summary,
        split_details=split_summary,
        seconds=round(time.time() - t0, 2),
    )
    (HERE / 'Summary11x6.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf8')
    print(f'ALL (11,6) CHECKS PASSED: {len(frozen_closed)} -> {summary["total_closed_count"]}/98 closed, '
          f'residual {len(frozen_rem)} -> {len(rem_after)} ({summary["seconds"]}s)', flush=True)


if __name__ == '__main__':
    main()
