"""DELTA audit of the (7,34) v2 sealed packet (task-32, second reviewer).

Reuses my own v1 audit kernels (audit_7x34_packet.py: state/domain, two independent recurrences)
and re-authenticates every prime.  Run:
  python -I -S -B -X int_max_str_digits=0 audit_7x34_v2.py
"""
import gzip
import hashlib
import json
import sys
from math import gcd, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audit_7x34_packet as A

B = A.B
P, E, Q = A.P, A.E, A.Q
RESIDUAL = A.RESIDUAL
V1_COVERED = {46, 58, 66, 72, 78}
COVERED = [34, 36, 40, 42, 46, 52, 58, 60, 66, 72, 78]
OPEN = [1, 4, 6, 10, 16, 18, 22, 24, 28, 30]
FLOORS = {34: 2477, 36: 2455, 40: 2411, 42: 2406, 46: 2473,
          52: 2417, 58: 2415, 60: 2402, 66: 2440, 72: 2551, 78: 2682}
SHA = 'aaed0fcdc5b9b2be1f149a028caafeb7626fb2add6475a7e12ef54c5e64f86a9'
PK = A.PK/'Sealed7x34v2.json.gz'
checks = [0]
findings = []


def need(c, msg):
    checks[0] += 1
    if not c:
        raise ValueError(msg)


def main():
    raw = PK.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == SHA, 'v2 SHA-256')
    cert = json.loads(gzip.decompress(raw))
    need(set(cert) == {'key', 'ban', 'open', 'records', 'ecpp', 'pocklington'}, 'v2 schema')
    need(cert['key'] == [P, E] and cert['ban'] == [19], 'v2 scope')
    need(sorted(cert['open']) == OPEN, 'v2 open set')
    need([int(r['f']) for r in cert['records']] == COVERED, 'v2 covered fiber list')

    # frozen reconstruction
    dom, tail = A.child_domain([(P, E)], Q)
    need(len(dom) == 78 and tail == 217, 'frozen domain 78/217')
    need(set(COVERED) | set(OPEN) == set(RESIDUAL), 'partition of 21 residual')
    need(not (set(COVERED) & set(OPEN)), 'covered/open disjoint')
    need(set(V1_COVERED) <= set(COVERED), 'v2 covers a strict superset of v1 fibers')
    need(len(COVERED) == 11 and len(OPEN) == 10, '11/21 counts')

    # prime evidence
    book = {int(k): v for k, v in cert['ecpp'].items()}
    pock = {int(k): v for k, v in cert['pocklington'].items()}
    need(all(k >= 2**64 for k in book) and all(k >= 2**64 for k in pock), 'evidence sizes')
    need(not (set(book) & set(pock)), 'disjoint stores')
    used_ecpp, used_pock, stack = set(), set(), []

    def auth(z):
        if z < 2**64:
            need(A.mr64(z), 'small prime %d' % z)
            return
        if z in book:
            used_ecpp.add(z)
            n = z
            for row in book[z]:
                need(row[0] == n, 'ECpp chain link')
                n = A.level(*row)
            need(A.mr64(n), 'ECpp terminus')
            return
        need(z in pock, 'no in-repo certificate for %d' % z)
        need(z not in stack, 'Pocklington cycle')
        used_pock.add(z)
        stack.append(z)
        row = pock[z]
        need(set(row) == {'factors', 'witness'}, 'Pocklington schema')
        prime_facs, F = [], 1
        for p_, e_ in row['factors']:
            p_, e_ = int(p_), int(e_)
            need(e_ >= 1, 'factor exponent')
            auth(p_)
            prime_facs.append(p_)
            F *= p_**e_
        need((z-1) % F == 0, 'Pocklington F | n-1')
        need(len(prime_facs) == len(set(prime_facs)), 'duplicate factor')
        wit = row['witness']
        need(set(map(int, wit)) == set(prime_facs), 'witness coverage')
        for p_ in prime_facs:
            g = int(wit[str(p_)]) if str(p_) in wit else int(wit[p_])
            need(1 < g < z, 'witness range')
            need(pow(g, z-1, z) == 1, 'Fermat witness')
            need(gcd(pow(g, (z-1)//p_, z)-1, z) == 1, 'Pocklington gcd')
        need(F*F > z, 'Pocklington F^2 > n')
        stack.pop()

    # per-fiber re-evaluation with both of my recurrences
    covered = set()
    heads = set()
    root_sets = {}
    for rec in cert['records']:
        need(set(rec) == {'f', 'P', 'bad', 'tree'}, 'record schema')
        f = int(rec['f'])
        rows = [tuple(x) for x in rec['P']]
        need(rows == [tuple(x) for x in dom[f]], 'prefix equals re-derived exact state')
        need(rec['bad'] == [19] and f in COVERED and f not in covered, 'record scope')
        covered.add(f)
        st = A.exact_state(rows)
        need(st is not None, 'state exact-legal')
        X, D, S = st
        tree = rec['tree']
        need(set(tree) == {'type', 'roots', 'owners', 'head'} and tree['type'] == 'forest', 'tree')
        roots = [int(z) for z in tree['roots']]
        owners = [(int(a), int(b)) for a, b in tree['owners']]
        head = int(tree['head'])
        heads.add(head)
        need(head in (64, 96), 'head 64/96')
        own = dict(owners)
        need(len(own) == len(owners), 'unique parent')
        V = set(roots) | set(own)
        need(len(set(roots)) == len(roots) and not set(roots) & set(own), 'root shape')
        need(all(z not in dict(rows) for z in V), 'node in rows')
        for z in V:
            auth(z)
        need(all(D % z == 0 for z in roots), 'root compelled')
        need(all(D % a and a != Q and a != P for a in own), 'owner scope')
        kids = {z: [] for z in V}
        for a, b in own.items():
            need(b in V, 'parent missing')
            kids[b].append(a)
        seen, todo = set(), list(roots)
        while todo:
            z = todo.pop()
            need(z not in seen, 'cycle')
            seen.add(z)
            todo.extend(kids[z])
        need(seen == V, 'unreachable')
        b1 = A.forest_dp(rows, roots, owners, head)
        b2 = A.absence_dp(rows, roots, owners, head)
        need(b1 > B and b2 > B, 'fiber %d not strict' % f)
        f1, f2 = A.floor10(b1), A.floor10(b2)
        need(f1 == f2 == FLOORS[f], 'fiber %d floors %d/%d vs expected %d' % (f, f1, f2, FLOORS[f]))
        print('PASS fiber %d head %d: own recurrences 10^%d / 10^%d (>10^2400)'
              % (f, head, f1, f2), flush=True)
        root_sets[f] = tuple(sorted(roots))

    need(covered == set(COVERED), 'all 11 fibers present')
    # delta: old fibers keep strict bounds; no regression
    need(set(COVERED) - set(V1_COVERED) == {34, 36, 40, 42, 52, 60}, 'delta fiber set')
    for f in V1_COVERED:
        need(FLOORS[f] > 2400, 'v1 fiber regression')
    # per-row legitimacy: no cross-row multiplication; note shared roots if any
    if len(set(root_sets.values())) != len(root_sets):
        findings.append('some root sets appear in more than one fiber; bounds are still '
                        're-evaluated per row by both recurrences (verified above)')
    print('PASS delta: 6 new fibers {34,36,40,42,52,60} covered; v1 fibers {46,58,66,72,78} '
          'retained strictly; open 10 = %r' % OPEN, flush=True)

    # evidence consumption
    need(used_ecpp <= set(book) and used_pock <= set(pock), 'unreferenced evidence')
    unconsumed_pock = sorted(set(pock) - used_pock)
    print('PASS evidence: %d ECpp chains + %d Pocklington rows verified; shipped pock %d, '
          'consumed %d, unconsumed %d'
          % (len(used_ecpp), len(used_pock), len(pock), len(used_pock), len(unconsumed_pock)), flush=True)
    if unconsumed_pock:
        findings.append('%d shipped Pocklington rows are surplus (not reached from used primes)'
                        % len(unconsumed_pock))
    partial = [z for z in used_pock
               if prod(int(p_)**int(e_) for p_, e_ in pock[z]['factors']) != z-1]
    print('PASS Pocklington detail: %d used rows (%d complete n-1, %d partial-factor rows with '
          'F|n-1, F^2>n, per-factor witnesses), all prime factors recursively certified'
          % (len(used_pock), len(used_pock)-len(partial), len(partial)), flush=True)
    # f=18 pruning probe: it must be open and no used label may be uncertified (guaranteed by auth)
    need(18 in OPEN and 18 not in covered, 'f=18 left open')
    print('PASS honesty: f=18 left OPEN; every label in every sealed tree is certified; '
          'detailed pruning narrative (584-bit compelled prime) is prose, not re-derivable', flush=True)
    for x in findings:
        print('FINDING:', x, flush=True)
    print('AUDIT PASS (%d checks): v2 VERIFIED_CONDITIONAL 11/21 covered strictly; '
          'exact residual/open set %r' % (checks[0], OPEN), flush=True)


if __name__ == '__main__':
    main()
