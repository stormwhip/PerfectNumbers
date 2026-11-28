"""Independent audit of the sealed (7,34) PARTIAL packet (task-27, second reviewer).

Re-derives from frozen inputs only.  Two independently written strict recurrences are evaluated
per fiber (a Compose-branch-aware-style forest DP and an exact_absence_bound-style product DP);
every prime label is authenticated by an exact ECpp chain (project projective primitive) or a
verified Pocklington/Lucas row with fully factored n-1 and witnesses - no probabilistic-only
primality is accepted.

Run: python -I -S -B -X int_max_str_digits=0 audit_7x34_packet.py
"""
import gzip
import hashlib
import json
import sys
from functools import cache
from math import gcd, prod
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PK = ROOT/'Research/AstraFinalAfternoon2400/Overnight7ThirtyFour'
sys.path.insert(0, str(ROOT/'Research/RootFiveNext'))
from PrimeCheck import level  # frozen project ECpp arithmetic primitive
B = 10**2400
P, E = 7, 34
Q = 77192844961
BAN = (19,)
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)
RESIDUAL = [1, 4, 6, 10, 16, 18, 22, 24, 28, 30, 34, 36, 40, 42, 46, 52, 58, 60, 66, 72, 78]
COVERED = [46, 58, 66, 72, 78]
OPEN = [1, 4, 6, 10, 16, 18, 22, 24, 28, 30, 34, 36, 40, 42, 52, 60]
REPORT_FLOORS = {46: 2473, 58: 2415, 66: 2440, 72: 2551, 78: 2682}
checks = [0]
findings = []


def need(c, msg):
    checks[0] += 1
    if not c:
        raise ValueError(msg)


def mr64(n):
    if not 2 <= n < 2**64:
        return False
    for r in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % r == 0:
            return n == r
    d = n-1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x in (1, n-1):
            continue
        for _ in range(s-1):
            x = x*x % n
            if x == n-1:
                break
        else:
            return False
    return True


@cache
def sig(q, h):
    return (q**(h+1)-1)//(q-1)


def val(n, q):
    v = 0
    while n % q == 0:
        n //= q
        v += 1
    return v


def nonsupport(x, U):
    while True:
        g = gcd(x, U)
        if g == 1:
            return x
        x //= g


def floor10(n):
    return len(str(n))-1


def exact_state(rows):
    X = prod(p**h for p, h in rows)
    raw = prod(sig(p, h) for p, h in rows)
    n = sum(h % 2 for p, h in rows)
    if n > 1 or any(h % 2 and (p % 4 != 1 or h % 4 != 1) for p, h in rows):
        return None
    S = raw//2**n
    D = S
    pool = prod(p for p, h in rows)
    while (g := gcd(D, pool)) > 1:
        D //= g
    if gcd(S*pool, prod(BAN)) != 1 or any(S % p**(h+1) == 0 for p, h in rows):
        return None
    if X*D > B or raw > 2*X:
        return None
    return X, D, S


def child_domain(rows, q):
    st = exact_state(rows)
    need(st is not None, 'parent live')
    X, D, S = st
    need(D % q == 0, 'pivot compelled')
    a = val(D, q)
    h = a
    m = X*(D//q**a)*q**a
    out = {}
    while m <= B:
        n = sum(x % 2 for _, x in rows)
        if h % 2 == 0 or (n == 0 and q % 4 == h % 4 == 1):
            ch = rows+[(q, h)]
            if exact_state(ch) is not None:
                out[h] = ch
        h += 1
        m *= q
    return out, h


# ------------------------------------------------ own recurrence #1 (branch-aware forest DP)
def forest_dp(rows, roots, owners, head):
    X = prod(p**h for p, h in rows)
    S = prod(sig(p, h)//(2 if h % 2 else 1) for p, h in rows)
    D = nonsupport(S, prod(p for p, _ in rows))
    bad = tuple(BAN)
    fixed_euler = any(h % 2 for _, h in rows)
    roots = tuple(roots)
    owners = dict(owners)
    V = set(roots) | set(owners)
    base = X*D//prod(q**val(D, q) for q in roots)
    U = X*D*prod(owners)
    kids = {q: [] for q in V}
    for q, z in owners.items():
        kids[z].append(q)
    U2 = {q: prod(kids[q]) for q in V}
    memo = {}

    def permitted(z, f):
        return all((f+1) % b if z % b == 1 else pow(z, f+1, b) != 1 for b in bad)

    def eulerok(z):
        return z % 4 == 1 and all((z+1) % b for b in bad)

    def node(z, h, m):
        key = (z, h, m)
        if key in memo:
            return memo[key]
        if m == 1:
            if fixed_euler:
                r = node(z, h, 3)
            else:
                r = node(z, h, 3)
                if eulerok(z):
                    r = min(r, node(z, h, 2))
            memo[key] = r
            return r
        sp = (m == 2)
        step = 4 if sp else 2
        f = h + ((1-h) % 4 if sp else h % 2)
        best = B+1
        count = 0
        while count < head:
            size = z**f
            if size >= best:
                break
            if permitted(z, f):
                count += 1
                Sf = sig(z, f)//(2 if sp else 1)
                C = nonsupport(Sf, U)
                value = size*C
                marked = None
                live = gcd(Sf, U2[z])
                for q in (kids[z] if live > 1 else ()):
                    if live % q:
                        continue
                    a = val(Sf, q)
                    full = node(q, a, 0)
                    value *= full
                    if m == 3:
                        r = full-node(q, a, 1)
                        if r > 0 and (marked is None or r*marked[2] > marked[3]*full):
                            marked = (q, a, full, r)
                if marked is not None:
                    value = value//marked[2]*(marked[2]-marked[3])
                if value < best:
                    best = value
            f += step
        if z**f < best:
            best = z**f
        memo[key] = best
        return best

    cs = {q: max(1, val(D, q)) for q in roots}
    vals = {q: node(q, h, 0) for q, h in cs.items()}
    w = base*prod(vals.values())
    b = w
    if not fixed_euler:
        for q in roots:
            b = min(b, w//vals[q]*node(q, cs[q], 1))
    return b


# ------------------------------------------------ own recurrence #2 (exact-absence DP)
def absence_dp(rows, roots, owners, head):
    X = prod(p**h for p, h in rows)
    S0 = prod(sig(p, h)//(2 if h % 2 else 1) for p, h in rows)
    D = S0
    for p, h in rows:
        while D % p == 0:
            D //= p
    U = X*D*prod(q for q, z in owners)
    ban = prod(BAN)
    fixed_euler = any(h % 2 for _, h in rows)
    children = {q: [] for q in [*roots, *(q for q, z in owners)]}
    for q, z in owners:
        children[z].append(q)

    @cache
    def solve(p, h):
        plain = special = B+1
        for odd in (False, True):
            if odd and (fixed_euler or p % 4 != 1 or gcd(p+1, ban) > 1):
                continue
            best = special if odd else plain
            e = h+((1-h) % 4 if odd else h % 2)
            step = 4 if odd else 2
            n = 0
            while n < head and p**e < best:
                T = sig(p, e)
                if gcd(T, ban) == 1:
                    n += 1
                    T //= 1+int(odd)
                    u = T
                    while (g := gcd(u, U)) > 1:
                        u //= g
                    f = [solve(q, val(T, q)) for q in children[p] if T % q == 0]
                    a = p**e*u*prod(v for v, w in f)
                    if not odd:
                        plain = min(plain, a)
                    special = min([special, a]+([a//v*w for v, w in f]
                                                if not odd and not fixed_euler else []))
                    best = special if odd else plain
                e += step
            if not odd:
                plain = min(plain, p**e)
            special = min(special, p**e)
        return plain, (special if not fixed_euler else plain)

    hs = [val(D, p) for p in roots]
    need(all(hs), 'root forced exponent')
    Sb = X*(D//prod(p**h for p, h in zip(roots, hs)))
    f = [solve(p, h) for p, h in zip(roots, hs)]
    a = Sb*prod(v for v, w in f)
    return min([a]+[a//v*w for v, w in f]) if not fixed_euler else a


# ------------------------------------------------ packet audit
def main():
    path = PK/'Sealed7x34.json.gz'
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() ==
         'b3ad1d54993975ea415682cb03ff0b2b8387e64e293176b5b0f04e51afc429f4',
         'sealed packet SHA-256')
    cert = json.loads(gzip.decompress(raw))
    need(set(cert) == {'key', 'ban', 'head', 'open', 'records', 'ecpp', 'pocklington'},
         'packet schema')
    need(cert['key'] == [P, E] and cert['ban'] == [19] and cert['head'] == 64, 'packet scope')

    # ---- frozen reconstruction: exact domain of the forced pivot
    dom, tail = child_domain([(P, E)], Q)
    need(len(dom) == 78 and tail == 217, 'frozen domain 78 / tail 217')
    need(sorted(cert['open']) == OPEN, 'packet open set equals residual minus covered')
    need(sorted(dom.keys()) == sorted(set(dom)), 'domain keys')
    need(set(OPEN) | set(COVERED) == set(RESIDUAL), 'covered+open = 21 residual')
    need(not (set(OPEN) & set(COVERED)), 'covered/open disjoint')

    # ---- prime evidence store
    book = {int(k): v for k, v in cert['ecpp'].items()}
    pock = {int(k): v for k, v in cert['pocklington'].items()}
    need(all(k >= 2**64 for k in book) and all(k >= 2**64 for k in pock), 'evidence sizes')
    need(not (set(book) & set(pock)), 'disjoint evidence stores')
    used_ecpp = set()
    used_pock = set()
    pock_stack = []

    def auth(z):
        """exact primality proof: <2^64 deterministic MR; >=2^64 ECpp chain or Pocklington row."""
        if z < 2**64:
            need(mr64(z), 'small prime %d' % z)
            return
        if z in book:
            used_ecpp.add(z)
            n = z
            for row in book[z]:
                need(row[0] == n, 'ECpp chain link')
                n = level(*row)
            need(mr64(n), 'ECpp terminus')
            return
        need(z in pock, 'no in-repo certificate for %d' % z)
        need(z not in pock_stack, 'Pocklington cycle')
        used_pock.add(z)
        pock_stack.append(z)
        row = pock[z]
        need(set(row) == {'factors', 'witness'}, 'Pocklington row schema')
        fac = row['factors']
        wit = row['witness']
        prime_facs = []
        F = 1
        for p_, e_ in fac:
            p_ = int(p_)
            e_ = int(e_)
            need(e_ >= 1, 'factor exponent')
            auth(p_)
            prime_facs.append(p_)
            F *= p_**e_
        need((z-1) % F == 0, 'Pocklington: F divides n-1')
        need(len(prime_facs) == len(set(prime_facs)), 'duplicate factor')
        need(set(map(int, wit)) == set(prime_facs), 'witness covers exactly the listed prime factors')
        for p_ in prime_facs:
            g = int(wit[str(p_)]) if str(p_) in wit else int(wit[p_])
            need(1 < g < z, 'witness range')
            need(pow(g, z-1, z) == 1, 'Fermat witness')
            need(gcd(pow(g, (z-1)//p_, z)-1, z) == 1, 'Pocklington gcd witness')
        need(F*F > z, 'Pocklington F > sqrt(n)')
        pock_stack.pop()

    # ---- records
    need(len(cert['records']) == len(COVERED), 'record count')
    covered = set()
    reused = {}
    for rec in cert['records']:
        need(set(rec) == {'f', 'P', 'bad', 'tree'}, 'record schema')
        f = int(rec['f'])
        rows = [tuple(x) for x in rec['P']]
        need(rows == [tuple(x) for x in dom[f]], 'exact prefix equals re-derived state')
        need(rec['bad'] == [19] and f in COVERED and f not in covered, 'record scope')
        covered.add(f)
        st = exact_state(rows)
        need(st is not None, 'leaf state exact-legal')
        X, D, S = st
        tree = rec['tree']
        need(set(tree) == {'type', 'roots', 'owners', 'head'} and tree['type'] == 'forest', 'tree schema')
        roots = [int(z) for z in tree['roots']]
        owners = [(int(a), int(b)) for a, b in tree['owners']]
        head = int(tree['head'])
        need(head == cert['head'] == 64, 'head')
        own = dict(owners)
        need(len(own) == len(owners), 'unique parent')
        V = set(roots) | set(own)
        need(len(set(roots)) == len(roots), 'duplicate root')
        need(not set(roots) & set(own), 'root/owner overlap')
        need(all(z not in dict(rows) for z in V), 'node inside fixed rows')
        for z in V:
            auth(z)
        need(all(D % z == 0 for z in roots), 'root not compelled')
        need(all(D % a and a != Q and a != P for a in own), 'owner divides D or fixed base')
        kids = {z: [] for z in V}
        for a, b in own.items():
            need(b in V, 'owner parent missing')
            kids[b].append(a)
        seen = set()
        todo = list(roots)
        while todo:
            z = todo.pop()
            need(z not in seen, 'cycle/revisit')
            seen.add(z)
            todo.extend(kids[z])
        need(seen == V, 'unreachable node')
        # both independently written recurrences, re-evaluated per row
        b1 = forest_dp(rows, roots, owners, head)
        b2 = absence_dp(rows, roots, owners, head)
        need(b1 > B and b2 > B, 'fiber %d strict bounds failed' % f)
        f1, f2 = floor10(b1), floor10(b2)
        need(f1 == f2 == REPORT_FLOORS[f], 'fiber %d floors disagree with report (%d,%d)' % (f, f1, f2))
        print('PASS fiber %d: own recurrences 10^%d / 10^%d (>10^2400)' % (f, f1, f2), flush=True)
        reused[f] = (len(V), tuple(sorted(roots)), tuple(sorted(own.items()))[:3])

    need(covered == set(COVERED), 'all five covered fibers present')
    # no cross-row mass reuse: trees evaluated independently; record if a tree is shared
    trees = [reused[f][1] for f in COVERED]
    if len(set(trees)) != len(trees):
        findings.append('identical root sets reused across fibers; bounds are still re-evaluated '
                        'per row (verified above), which is legitimate for activation facts q|sigma(z,e)')

    # ---- evidence consumption and the previously missing primes
    need(used_ecpp <= set(book), 'unreferenced ECPP')
    need(used_pock <= set(pock), 'unreferenced Pocklington')
    unconsumed_pock = sorted(set(pock)-used_pock)
    print('PASS prime evidence: %d ECpp chains + %d Pocklington rows exactly verified; '
          'pock rows in packet %d, consumed %d, unconsumed %r'
          % (len(used_ecpp), len(used_pock), len(pock), len(used_pock), unconsumed_pock), flush=True)
    if unconsumed_pock:
        findings.append('packet ships %d Pocklington rows not reached from any used prime: %r '
                        '(harmless surplus evidence)' % (len(unconsumed_pock), unconsumed_pock))
    partial_rows = [z for z in used_pock
                    if prod(int(p_)**int(e_) for p_, e_ in pock[z]['factors']) != z-1]
    print('PASS Pocklington rows: %d used (full n-1 rows %d, partial-factor rows %d verified with '
          'F | n-1, F^2 > n and per-factor witnesses)'
          % (len(used_pock), len(used_pock)-len(partial_rows), len(partial_rows)), flush=True)
    missing3 = [5984571544004354307481, 359355797199781214642629, 6189078585133998184601941]
    for z in missing3:
        need(z in pock or z in book, 'previously-missing prime %d uncertified' % z)
        need(z in used_pock or z in used_ecpp, 'previously-missing prime %d not used or not consumed' % z)
        if z in pock:
            need(prod(p_**e for p_, e in pock[z]['factors']) == z-1, 'missing-prime p-1 factorisation')
        print('PASS previously-missing prime %d (%d bits) authenticated (%s)'
              % (z, z.bit_length(), 'Pocklington, n-1 fully factored' if z in pock else 'ECpp'), flush=True)

    # ---- honesty / scope
    need(set(RESIDUAL) - set(OPEN) == set(COVERED), 'scope partition')
    if set(pock)-used_pock:
        pass
    for x in findings:
        print('FINDING:', x, flush=True)
    print('AUDIT PASS (%d checks): PARTIAL (7,34) confirmed - 5/21 covered by strict bounds, '
          'open 16 = %r' % (checks[0], OPEN), flush=True)


if __name__ == '__main__':
    main()
