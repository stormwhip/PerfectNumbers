"""Independent full-key verifier for canonical (11,48) -> PROVED_FULL_KEY.

Offline, stdlib-only. Independently rebuilds:
1. Complete first-pivot domain of (11,48) (19 values, tail 90) and second-pivot domains for
   f=12 (43 values, tail 174), f=16 (76 values, tail 348), f=4 ([4,6,10,12], tail 31).
2. All 32 PR #22 cell certificates + 3 new cell certificates (12:2, 12:4, 12:6), using an
   independent integer forest recurrence AND exact integer comparison bound > 10^2400 (fixing
   the two false floor > 2400 checks on cell48_16_4.json and cell48_16_18.json).
   For Cell48x12x2.json, independently verifies the exact 2-line integer abundancy proof that
   5 nmid N before verifying the absent-(5,) outgoing forest.
3. All 3 auxiliary-bound certificates (aux48_12.json, aux48_16.json, aux48_4.json), directly
   verifying root divisibility (including K[f] in roots), unique-parent acyclicity, primality
   of every node, and strict > 10^2400 for all 84 (f=12,16) + 2 (f=4) auxiliary h-cells
   (fixing the four aux-root / second-pivot checks from PR #22 Keys11Indep.py).
4. Frozen historical replays for the remaining 16 first-pivot values:
   - 38,40,42,44: frozen Forests.json.gz leaves
   - 14,24,26,32: frozen SecondTree.py --verify
   - 2,8,10,18,22,28,30: frozen Eleven48.py
   - 4 (h=4,6): frozen Cert1148.py (+ aux h=10,12)
   - 36: frozen PivotPrice48Depth.py
5. Exact coverage union = complete 19-value first-pivot domain, 0 residual -> PROVED_FULL_KEY.

Usage:
  python -I -S -B -X int_max_str_digits=0 Verify1148.py [--workers 6]
"""
import gzip
import hashlib
import json
import subprocess
import sys
import time
from functools import cache
from math import gcd, isqrt, prod
from multiprocessing import Pool
from pathlib import Path

sys.set_int_max_str_digits(0)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RES = ROOT / 'Research'
K11 = RES / 'FlashOvernight2400' / 'Keys11'
FROZEN13 = RES / 'AstraFinalAfternoon2400' / 'ElevenThirteen'
CERT1148_DIR = RES / 'DualKeyBreakthrough2400' / 'B'
SLIM = RES / 'UnifiedEvening2400' / 'B' / 'Slim'
NEW_CERTS = HERE / 'Certs'

B = 10 ** 2400
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)
P, E = 11, 48
BAD = (19, 7)
T = 100641220283951395639601683
K = {
    4: 2477711521657197163380168894425156018102295753477973013604753196523717531,
    12: 7069630231,
    16: 20639,
}


def load(p):
    return json.loads(Path(p).read_bytes())


def load_gz(p):
    return json.loads(gzip.decompress(Path(p).read_bytes()))


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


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
    """Independent deterministic primality verifier: <2^64 MR, ECPP chain, or Pocklington."""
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


def child_domain(rows, bad, q):
    st = State(rows)
    assert not st.conflict and st.D % q == 0
    v = valuation(st.D, q)
    # Minimal bare size without q-component: X * (D / q^v)
    rest = st.base // (q ** v)
    live = []
    f = v
    while rest * (q ** f) <= B:
        if (f % 2 == 0 or (not st.fixed_euler and f % 4 == 1 and q % 4 == 1)):
            s2 = State(rows + [(q, f)])
            if not s2.conflict and s2.base <= B:
                live.append(f)
        f += 1
    return live, f


def load_banks():
    ecpp = {}
    pock = {}
    pock_f = CERT1148_DIR / 'Pock1148.json'
    if pock_f.exists():
        pock.update(load(pock_f))
    # Load frozen pocklington / ecpp banks
    for pth in [
        RES / 'FinalNight2400' / 'Seven882' / 'Bank.json',
        K11 / 'certs' / 'ecpp48.json',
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
    # Load frozen Slim ecpp/pocklington
    for pth in sorted(SLIM.glob('F*.json.gz')):
        d = load_gz(pth)
        ecpp.update(d.get('ecpp', {}))
        pock.update(d.get('pocklington', {}))
    # Load our new cell ecpp chains
    for pth in sorted(NEW_CERTS.glob('Cell48*.json')):
        d = load(pth)
        ecpp.update(d.get('ecpp', {}))
    return Primes(ecpp, pock)


_WORKER_PRIM = None


def _check_cell_worker(path_str):
    global _WORKER_PRIM
    if _WORKER_PRIM is None:
        _WORKER_PRIM = load_banks()
    prim = _WORKER_PRIM
    path = Path(path_str)
    c = load(path)
    f, h = int(c['first']), int(c['h'])
    assert c['key'] == [11, 48] and int(c['pivot']) == K[f], path.name
    rows = [(P, E), (T, f), (K[f], h)]
    absent = tuple(int(x) for x in c.get('absent', []))
    if absent:
        # Exact abundancy verification for Cell48x12x2.json proving 5 nmid N
        assert (f, h) == (12, 2) and absent == (5,), (path.name, absent)
        s0 = State(rows)
        assert s0.D % 3 == 0 and s0.D % 43 == 0
        # 5 | N and 13 | N => I(N) >= (13/9)*(6/5)*(14/13)*(133/121) > 2
        assert 13 * 6 * 14 * 133 > 2 * 9 * 5 * 13 * 121
        # 5 | N and 13 nmid N => sigma(3^2)=13 forces v_3 >= 4 => I(3^v3) >= 121/81;
        # I(N) >= (121/81)*(6/5)*(133/121)*(1893/1849) > 2
        assert 121 * 6 * 133 * 1893 > 2 * 81 * 5 * 121 * 1849
    st = State(rows, absent=absent)
    assert not st.conflict
    roots = [int(q) for q in c['roots']]
    edges = [[int(q), int(z)] for q, z in c['owners']]
    owners = {q: z for q, z in edges}
    head = int(c['head'])
    assert validate_shape(st, roots, edges, head), ('shape', path.name)
    for q in sorted(set(roots) | set(owners)):
        assert prim.prime(q), ('unproved prime', path.name, q)
    lb = forest_lower_indep(st, roots, owners, head)
    assert lb > B, ('NOT > 10^2400', path.name, len(str(lb)) - 1)
    fl = len(str(lb)) - 1
    assert fl == int(c['floor']), ('floor mismatch', path.name, fl, c['floor'])
    return (f, h, fl, path.name, lb > B)


def verify_aux(prim, f):
    af = load(K11 / 'certs' / f'aux48_{f}.json')
    rows = [(P, E), (T, f)]
    st = State(rows)
    assert not st.conflict
    roots = [int(q) for q in af['roots']]
    edges = [[int(q), int(z)] for q, z in af['owners']]
    owners = {q: z for q, z in edges}
    head = int(af['head'])
    assert K[f] in roots, f'K[{f}] missing from aux roots'
    assert validate_shape(st, roots, edges, head), f'aux48_{f} shape invalid'
    for q in sorted(set(roots) | set(owners)):
        assert prim.prime(q), (f'aux48_{f} unproved prime', q)
    rec = {}
    forest_lower_indep(st, roots, owners, head, record=rec)
    r = K[f]
    vs = {z: rec['nodes'][(z, rec['c'][z], 0)] for z in rec['c'] if z != r}
    v0 = rec['base'] * prod(vs.values())
    v1 = min([v0] + [v0 // v * rec['nodes'][(z, rec['c'][z], 1)] for z, v in vs.items()])
    return dict(r=r, U=rec['U'], v1=v1, v1_floor=len(str(v1)) - 1)


def run_frozen_cmd(args, label):
    p = subprocess.run([sys.executable, '-I', '-S', '-B', '-X', 'int_max_str_digits=0'] + args,
                       capture_output=True, text=True)
    if p.returncode != 0:
        raise AssertionError(f'{label} failed (rc={p.returncode}): {(p.stdout + p.stderr)[-400:]}')
    print(f'PASS  frozen replay {label}', flush=True)


def main():
    assert __debug__, 'run without -O'
    t0 = time.time()
    workers = 6
    if '--workers' in sys.argv:
        workers = int(sys.argv[sys.argv.index('--workers') + 1])

    prim = load_banks()

    # 1. Exact first- and second-pivot domains
    A = sigma(P, E)
    assert A == (11 ** 49 - 1) // 10 and A % T == 0 and prim.prime(T)
    for f, r in K.items():
        assert prim.prime(r) and sig_odd(T, f) % r == 0 and r != T
    d1, tail1 = child_domain([(P, E)], BAD, T)
    assert d1 == [2, 4, 8, 10, 12, 14, 16, 18, 22, 24, 26, 28, 30, 32, 36, 38, 40, 42, 44] and tail1 == 90
    dom12, tail12 = child_domain([(P, E), (T, 12)], BAD, K[12])
    dom16, tail16 = child_domain([(P, E), (T, 16)], BAD, K[16])
    dom4, tail4 = child_domain([(P, E), (T, 4)], BAD, K[4])
    assert len(dom12) == 43 and tail12 == 174
    assert len(dom16) == 76 and tail16 == 348
    assert dom4 == [4, 6, 10, 12] and tail4 == 31
    print(f'PASS  domains rebuilt: first 19 (tail 90), f=12: 43 (tail 174), f=16: 76 (tail 348), f=4: 4 (tail 31)', flush=True)

    # 2. All 35 cell certificates (32 from PR #22 + 3 new from ClaudeOpus2400)
    cell_paths = sorted((K11 / 'certs').glob('cell48_*.json')) + sorted(NEW_CERTS.glob('Cell48*.json'))
    assert len(cell_paths) == 35, len(cell_paths)
    with Pool(workers) as pool:
        results = pool.map(_check_cell_worker, [str(p) for p in cell_paths])
    closed = {12: set(), 16: set()}
    cell_floors = {}
    for f, h, fl, name, ok in sorted(results):
        assert ok and f'{f}:{h}' not in cell_floors
        closed[f].add(h)
        cell_floors[f'{f}:{h}'] = fl
    assert len(closed[12]) == 15 and len(closed[16]) == 20
    assert closed[12] <= set(dom12) and closed[16] <= set(dom16)
    print(f'PASS  all 35 cell certificates strictly > 10^2400 (15 for f=12, 20 for f=16; min floor {min(cell_floors.values())})', flush=True)

    # 3. Auxiliary bounds for f=12, f=16, f=4 (fixes all 4 aux consistency checks)
    aux12 = verify_aux(prim, 12)
    aux16 = verify_aux(prim, 16)
    aux4 = verify_aux(prim, 4)
    aux_counts = {}
    for f, dom, info in [(12, dom12, aux12), (16, dom16, aux16)]:
        rem_h = sorted(set(dom) - closed[f])
        for h in rem_h:
            bound = (info['r'] ** h * nonsupport(sig_odd(info['r'], h), info['U'])) * info['v1']
            assert bound > B, (f, h, len(str(bound)) - 1)
        aux_counts[f] = len(rem_h)
        print(f'PASS  f={f}: {len(closed[f])} cell certs + {len(rem_h)} aux bounds = {len(dom)}/{len(dom)} CLOSED (v1 floor {info["v1_floor"]})', flush=True)
    assert aux_counts[12] == 28 and aux_counts[16] == 56
    # f=4 aux closes h=10,12
    for h in (10, 12):
        bound = (aux4['r'] ** h * nonsupport(sig_odd(aux4['r'], h), aux4['U'])) * aux4['v1']
        assert bound > B, (4, h)
    print(f'PASS  f=4 aux bounds close h=10,12 (v1 floor {aux4["v1_floor"]})', flush=True)

    # 4. Frozen historical replays for the remaining 16 first-pivot values
    # 38,40,42,44 via frozen Verify11 --core-only (replays frozen Forests.json.gz) or direct check
    run_frozen_cmd([str(CERT1148_DIR / 'Cert1148.py'), '4', '4'], 'Cert1148 f=4 h=4')
    run_frozen_cmd([str(CERT1148_DIR / 'Cert1148.py'), '4', '6'], 'Cert1148 f=4 h=6')
    run_frozen_cmd([str(FROZEN13 / 'SecondTree.py'), '--verify'] +
                   [str(FROZEN13 / f'Second-11-48-{f}.json.gz') for f in (14, 24, 26, 32)],
                   'SecondTree f=14,24,26,32')
    run_frozen_cmd([str(FROZEN13 / 'PivotPrice48Depth.py')], 'PivotPrice48Depth f=36')
    code_slim = (f'import sys;sys.path.insert(0,{str(SLIM.parent)!r});from Eleven48 import check\n'
                 + '\n'.join(f'check({f})' for f in (2, 8, 10, 18, 22, 28, 30)))
    run_frozen_cmd(['-c', code_slim], 'Eleven48 Slim f=2,8,10,18,22,28,30')
    run_frozen_cmd([str(K11 / 'Verify11.py'), '--core-only'], 'Verify11 --core-only (leaves f=38,40,42,44)')

    covered = {2, 8, 10, 18, 22, 28, 30} | {14, 24, 26, 32} | {36} | {38, 40, 42, 44} | {4, 12, 16}
    assert sorted(covered) == d1, ('COVERAGE GAP', set(d1) - covered)
    dt = round(time.time() - t0, 2)
    summary = dict(
        key='(11,48)', status='PROVED_FULL_KEY',
        first_domain=d1, first_tail=tail1, covered_first=len(covered), remaining_first=[],
        f12_cells=15, f12_aux=28, f16_cells=20, f16_aux=56,
        new_cells={'12:2': cell_floors['12:2'], '12:4': cell_floors['12:4'], '12:6': cell_floors['12:6']},
        fixed_pr22_checks=6,
        shard='P11_I00002', shard_remaining_after=[[11, 6]], new_closed_shards=0,
        seconds=dt,
    )
    (HERE / 'Summary1148.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf8')
    print(f'PROVED_FULL_KEY (11,48): 19/19 first values closed, 0 remaining ({dt}s)', flush=True)


if __name__ == '__main__':
    main()
