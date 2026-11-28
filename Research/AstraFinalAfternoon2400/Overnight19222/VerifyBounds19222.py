"""Acceptance verifier for the five open canonical (19,222) branches.

Reconstructs every exact state and every immediate pivot domain from the frozen constants by
geometric sums + lcm + Euler legality + strict monotone size tails (no frozen-domain trust),
then validates each bundled forest certificate with the accepted Compose recurrence and the
independent PivotCheck leaf recurrence, re-verifies every bundled prime certificate, and checks
the exact integer comparison of each lower bound against B = 10^2400.

Run:  python -I -S -B -X int_max_str_digits=0 VerifyBounds19222.py [packet]
Exit 0 iff every check passes.  Prints PASS lines and the final verdict.
"""
import gzip
import json
import sys
from functools import cache
from math import gcd, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT/'Research/Nov25/Compose'))
sys.path.insert(0, str(ROOT/'Research/Session20261126'))
import Compose as C
from PivotCheck import floor10, exact_leaf

B = 10**2400
FROZEN = '495c59f55456a70994ce7848487e0c4e262c1984'
T, R, U, V = 7579985624053, 3705121363, 3789992812027, 108501737266216818637411


def need(cond, msg):
    if not cond:
        raise ValueError(msg)


@cache
def sig(q, h):
    return (q**(h+1)-1)//(q-1)


def val(n, q):
    v = 0
    while n % q == 0:
        n //= q; v += 1
    return v


def exact(rows):
    """Exact legal state: X, odd sigma S, forced coprime part D; None if illegal."""
    X = prod(q**h for q, h in rows)
    A = prod(sig(q, h) for q, h in rows)
    odds = sum(h % 2 for q, h in rows)
    if odds > 1 or any(h % 2 and (q % 4 != 1 or h % 4 != 1) for q, h in rows):
        return None
    S = prod(sig(q, h)//(2 if h % 2 else 1) for q, h in rows)
    if A > 2*X or any(S % q**(h+1) == 0 for q, h in rows):
        return None
    D = S//gcd(X, S)
    if gcd(X, D) != 1 or X*D > B:
        return None
    return X, A, S, D


def pivot_domain(rows, q):
    """All admissible exact exponents of compulsory prime q below the strict raw tail."""
    X, A, S, D = exact(rows)
    need(D % q == 0, 'pivot not compulsory')
    need(q not in dict(rows), 'pivot already assigned')
    v = val(D, q)
    size = X*D
    ok = []
    while size <= B:
        if exact(rows + ((q, v),)) is not None:
            ok.append(v)
        size *= q
        v += 1
    return ok, v


def main():
    need(__debug__, 'assertions required')
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE/'Overnight19222.json.gz'
    raw = path.read_bytes()
    packet = json.loads(gzip.decompress(raw))
    need(packet['frozen'] == FROZEN and packet['B_power10'] == 2400, 'packet scope')
    need((packet['constants']['T'], packet['constants']['R'],
          packet['constants']['U'], packet['constants']['V']) == (T, R, U, V), 'constants')
    book = packet['ecpp']
    used = set()

    @cache
    def prime(q):
        need(type(q) == int and q > 2 and q % 2, 'odd integer prime base')
        n = q
        if n < 2**64:
            need(C.pc.prime64(n), 'small prime failed')
            return True
        need(str(q) in book, 'missing prime certificate')
        used.add(str(q))
        for step in book[str(q)]:
            need(step[0] == n, 'broken certificate sequence')
            n = C.pc.level(*step)
        need(C.pc.prime64(n), 'certificate terminus not prime')
        return True

    # ---------------- first pivot domain (53 values, raw tail 144)
    first, first_tail = pivot_domain(((19, 222),), T)
    need(prime(T) and sig(19, 222) % T == 0, 'first pivot compelled')
    need(len(first) == 53 and first_tail == 144 and (1 in first and 2 in first and 18 in first),
         'first exact domain mismatch %r %r' % (len(first), first_tail))
    print('PASS first pivot v_T in %d values, strict raw tail %d' % (len(first), first_tail), flush=True)

    # ---------------- second pivot domains for the open firsts 1 and 18
    need(prime(R) and sig(19, 222) % R == 0, 'second pivot divides sigma(19^222)')
    second = {}
    for f in (1, 18):
        dom, tail = pivot_domain(((19, 222), (T, f)), R)
        second[f] = (dom, tail)
        print('PASS first f=%d: second pivot domain %d values, strict raw tail %d'
              % (f, len(dom), tail), flush=True)

    # ---------------- third pivot domains for the three open second prefixes
    third = {}
    for f, g, qq in ((1, 22, U), (18, 2, V), (18, 22, V)):
        need(f in second and g in second[f][0], 'second prefix not live')
        need(prime(qq) and sig(T, f) % qq == 0, 'third pivot compelled by sigma(t^f)')
        need(qq not in dict(((19, 222), (T, f), (R, g))), 'third pivot already fixed')
        dom, tail = pivot_domain(((19, 222), (T, f), (R, g)), qq)
        third[(f, g)] = (qq, dom, tail)
        print('PASS second prefix (%d,%d): pivot domain %d values, strict raw tail %d'
              % (f, g, len(dom), tail), flush=True)

    # ---------------- sealed-artifact coverage: the recomputed live third domains, split by the
    # SHA-bound frozen tertiary partition and the accepted overlay packs, leave exactly the five
    # branches below.
    import hashlib
    cover = packet['sealed_cover']
    parsed = {}
    for rec in cover:
        art = Path(rec['path'])
        if not art.is_absolute():
            art = ROOT/art
        raw_art = art.read_bytes()
        need(hashlib.sha256(raw_art).hexdigest() == rec['sha256'], 'sealed artifact changed: '+rec['path'])
        parsed[rec['role']] = json.loads(gzip.decompress(raw_art))
    frozen_thirds = parsed['thirds']['cases']
    excluded = {k: set() for k in third}
    frozen_children = {k: set() for k in third}
    frozen_left = {k: set() for k in third}
    for (f, g), (qq, dom, tail) in third.items():
        row = frozen_thirds['%d:%d' % (f, g)]
        need(row['q'] == qq, 'frozen tertiary pivot mismatch')
        ch = {int(z) for z in row['children']}
        lf = {int(z) for z in row['left']}
        need(not ch & lf and ch | lf == set(dom), 'frozen tertiary partition mismatch')
        frozen_children[(f, g)] = ch
        frozen_left[(f, g)] = lf
        excluded[(f, g)] = set(ch)
    for role in ('forest1', 'forest2', 'last12', 'extra18', 'minor1'):
        for case in parsed[role]['cases']:
            P4 = tuple(tuple(x) for x in case['prefix'])
            if len(P4) == 4 and P4[0] == (19, 222) and P4[1][0] == T and P4[2][0] == R:
                key = (P4[1][1], P4[2][1])
                if key in excluded and P4[3][0] == third[key][0]:
                    excluded[key].add(P4[3][1])
            elif len(P4) == 3 and P4[0] == (19, 222) and P4[1][0] == T and P4[2][0] == R and case.get('children'):
                key = (P4[1][1], P4[2][1])
                if key in excluded:
                    for c in case['children']:
                        excluded[key].add(int(c))
    targets = {(1, 22): {2, 16}, (18, 2): {10}, (18, 22): {6, 10}}
    for (f, g), (qq, dom, tail) in third.items():
        need(targets[(f, g)] <= set(dom), 'target not in live domain')
        need(not (excluded[(f, g)] & targets[(f, g)]), 'target already excluded')
        rest = set(dom) - excluded[(f, g)]
        need(rest == targets[(f, g)],
             'remaining set mismatch for (%d,%d): %r' % (f, g, sorted(rest)))
        print('REDUCTION (%d,%d): domain %d = frozen split %d + %d; accepted overlays cover %d; '
              'remaining exact set %r' % (f, g, len(dom), len(frozen_children[(f, g)]),
                                          len(frozen_left[(f, g)]), len(excluded[(f, g)] - frozen_children[(f, g)]),
                                          sorted(rest)), flush=True)

    # ---------------- branch forests
    verdicts = []
    for br in packet['branches']:
        P = tuple(tuple(x) for x in br['prefix'])
        need(len(P) == 4 and P[0] == (19, 222), 'prefix depth')
        f, g = P[1][1], P[2][1]
        qq, jj = P[3]
        need((f, g) in third and third[(f, g)][0] == qq and jj in third[(f, g)][1],
             'branch is not in the re-derived live third domain')
        st = exact(P)
        need(st is not None, 'branch prefix not an exact legal state')
        X, A, S, D = st
        need(gcd(X, D) == 1 and X*D <= B and A <= 2*X, 'state invariants')
        need(D % qq and qq not in dict(P[:-1]), 'third pivot not in D of parent (already assigned)')
        s = C.State(P)
        need((s.X, s.D) == (X, D) and not s.conflict, 'Compose state mismatch')

        roots = [int(z) for z in br['roots']]
        owners = [(int(a), int(b)) for a, b in br['owners']]
        head = int(br['head'])
        need(type(head) == int and 1 <= head <= 1024, 'head range')
        K = set(roots)
        par = dict(owners)
        V_ = K | set(par)
        need(len(K) == len(roots) and len(par) == len(owners) and not K & set(par), 'forest shape')
        need(all(prime(z) and z not in dict(P) for z in V_), 'forest node not prime/in scope')
        need(all(D % z == 0 for z in K), 'root not compulsory')
        need(all(D % ch and ch not in dict(P) and pa in V_ for ch, pa in owners), 'owner in scope')
        kids = {z: [] for z in V_}
        for ch, pa in owners:
            kids[pa].append(ch)
        seen = set()
        todo = list(K)
        while todo:
            z = todo.pop()
            need(z not in seen, 'forest cycle/revisit')
            seen.add(z)
            todo.extend(kids[z])
        need(seen == V_, 'forest unreachable node')
        C.validate_forest(s, roots, owners, head, prime)
        a, mark = C.Forest(s, roots, owners, head).lower()
        b = exact_leaf(list(P), roots, owners, head)
        need(floor10(a) == int(br['floor10']) and floor10(b) == int(br['floor2_floor10']),
             'lower bound changed')
        need(a <= B and b <= B, 'unexpected closure: branch bound exceeds B')
        verdicts.append(((f, g, jj), floor10(a), floor10(b), 2400 - floor10(a)))
        print('BRANCH (%d,%d;%d): strict lower bounds 10^%d and 10^%d (< 10^2400), gap %d digits'
              % (f, g, jj, floor10(a), floor10(b), 2400 - floor10(a)), flush=True)

    need(used == set(book), 'unreferenced or missing prime certificate')
    need(len(verdicts) == 5, 'expected five open branches')
    got_branches = {((f, g, jj)) for (f, g, jj), a, b, c2 in verdicts}
    want_branches = {(1, 22, 2), (1, 22, 16), (18, 2, 10), (18, 22, 6), (18, 22, 10)}
    need(got_branches == want_branches, 'branch set is not the reduction remaining set')
    print('PASS five branches remain open; %d prime certificates exactly consumed' % len(used), flush=True)

    # ---------------- conditional parity-amplification arithmetic (necessary conditions)
    for (f, g, jj), G in (((18, 22, 6), 10**51), ((18, 22, 10), 10**189)):
        P = ((19, 222), (T, f), (R, g), (V, jj))
        X, A, S, D = exact(P)
        need(X*D*D > B*G*G, 'parity amplification inequality failed')
        print('CONDITIONAL (%d,%d;%d): if the square-part root of D is <= 10^%d and the Euler '
              'prime does not divide D, then N > 10^2400 (X*D^2 > B*G^2 verified)'
              % (f, g, jj, len(str(G))-1), flush=True)
    print('VERDICT NON_CLOSED: five exact branches remain; no closure claimed.', flush=True)


if __name__ == '__main__':
    main()
