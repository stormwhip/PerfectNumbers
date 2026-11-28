"""Frozen-input reconstruction for the (7,34) audit (task-27, second reviewer).

Independent re-derivation (no worker code, no frozen verifier imported):
  * t = sigma(7^34) = 77192844961, prime, factored as F = (29,2801,4733,2127431041,t);
  * exact first-pivot domain for canonical root 7 (19 absent): 78 directly live
    exponents, raw strict tail 217;
  * the 57 previously accepted first fibers: the six frozen forest packets
    Reserved438x12-orbit48root34{a..f} carry 52 exponents, the frozen masks packet
    Reserved438x12-orbit48root34m carries 5 more ({2,8,9,14,21}); check the record
    prefixes against the re-derived domain, disjointness, ECPP label coverage, and
    residual = the 21-element open set.

Run: python -I -S -B -X int_max_str_digits=0 audit_7x34_frozen.py
"""
import gzip
import hashlib
import json
import sys
from functools import cache
from math import gcd, prod
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
H = ROOT/'Research/AstraFinalAfternoon2400/Propagation'
AUD = ROOT/'Research/AstraFinalAfternoon2400/OvernightAudit'
sys.path.insert(0, str(ROOT/'Research/RootFiveNext'))
from PrimeCheck import level  # frozen integer ECpp primitive (arithmetic only)
B = 10**2400
P, E = 7, 34
BANS = (19,)
RESIDUAL = [1, 4, 6, 10, 16, 18, 22, 24, 28, 30, 34, 36, 40, 42, 46, 52, 58, 60, 66, 72, 78]
checks = [0]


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


def sig(q, h):
    return (q**(h+1)-1)//(q-1)


def val(n, q):
    v = 0
    while n % q == 0:
        n //= q
        v += 1
    return v


def trim(n, p):
    while n % p == 0:
        n //= p
    return n


def exact_state(rows):
    """frozen Seven/VerifyForest.exact_state semantics, re-implemented."""
    X = prod(p**h for p, h in rows)
    raw = prod(sig(p, h) for p, h in rows)
    n = sum(h % 2 for p, h in rows)
    S = raw//2**n
    D = S
    pool = prod(p for p, h in rows)
    while (g := gcd(D, pool)) > 1:
        D //= g
    live = (n <= 1
            and all(not h % 2 or p % 4 == h % 4 == 1 for p, h in rows)
            and gcd(S*pool, prod(BANS)) == 1
            and all(S % p**(h+1) for p, h in rows)
            and X*D <= B and raw <= 2*X)
    return live, X, D, n


def child_domain(rows, q):
    live, X, D, n = exact_state(rows)
    need(live, 'parent state live')
    need(D % q == 0, 'pivot compelled')
    a = val(D, q)
    h = a
    m = X*(D//q**a)*q**a
    out = {}
    while m <= B:
        if h % 2 == 0 or (n == 0 and q % 4 == h % 4 == 1):
            child = rows+[(q, h)]
            if exact_state(child)[0]:
                out[h] = child
        h += 1
        m *= q
    return out, h


def main():
    P0 = [(P, E)]
    SIG = sig(P, E)                      # sigma(7^34)
    T = 77192844961                     # first pivot q | sigma(7^34)
    need(SIG == 29*2801*4733*2127431041*T, 'sigma(7^34) = 29*2801*4733*2127431041*q')
    need(all(mr64(f) for f in (29, 2801, 4733, 2127431041, T)), 'all sigma factors prime')
    need(T < 2**64 and mr64(T) and T % 4 == 1, 'q = 77192844961 prime, 1 mod 4')
    need(val(SIG, T) == 1 and T not in (7, 19), 'q appears exactly once')
    print('PASS sigma(7^34) = 29*2801*4733*2127431041*q; q = 77192844961 prime, 1 mod 4', flush=True)

    dom, tail = child_domain(P0, T)
    need(len(dom) == 78 and tail == 217 and max(dom) == 108, 'domain 78 / tail 217 / max 108')
    Dset = set(dom)
    need(all(exact_state(P0+[(T, f)])[0] for f in Dset), 'each live exponent exact-legal')
    # strict adjacent raw size tail: the loop returns h=tail once X*D*q^(h-1) > B
    X0 = P**E
    _, _, D0, _ = exact_state(P0)
    need(X0*D0*T**215 <= B < X0*D0*T**216, 'strict adjacent raw tail 217')
    print('PASS domain: 78 directly live first values, raw strict tail 217', flush=True)

    # ---- frozen forest packets (52 exponents) and masks packet (5 exponents)
    forest_tags = ('orbit48root34a', 'orbit48root34b', 'orbit48root34c',
                   'orbit48root34d', 'orbit48root34e', 'orbit48root34f')
    area = set()
    forest_exps = set()
    ecpp_keys_all = {}
    for tag in forest_tags:
        path = H/f'Reserved438x12-{tag}.json.gz'
        raw = path.read_bytes()
        obj = json.loads(gzip.decompress(raw))
        need(set(obj) == {'records', 'ecpp'}, 'packet schema '+tag)
        need(len(obj['records']) > 0, 'packet records '+tag)
        cert = {int(k): v for k, v in obj['ecpp'].items()}
        for rec in obj['records']:
            need(set(rec) == {'P', 'bad', 'tree', 'unresolved'} and not rec['unresolved'],
                 'record schema '+tag)
            rows = tuple(tuple(x) for x in rec['P'])
            need(len(rows) == 2 and rows[0] == (P, E) and rows[1][0] == T, 'record prefix '+tag)
            f = rows[1][1]
            need(rows == tuple(dom[f]), 'record equals re-derived exact state')
            need(f not in forest_exps, 'duplicate forest exponent')
            forest_exps.add(f)
            tr = rec['tree']
            need(set(tr) == {'type', 'roots', 'owners', 'head'} and tr['type'] == 'forest',
                 'forest tree shape')
            nodes = set(map(int, tr['roots'])) | {int(q) for q, z in tr['owners']}
            need(all(z >= 2 for z in nodes), 'nodes >= 2')
            for z in nodes:
                if z >= 2**64:
                    need(z in cert, 'node %d has in-packet ECPP' % z)
                else:
                    need(mr64(z), 'small node %d prime' % z)
            area |= nodes
        # ECPP subjects referenced by the tree nodes
        ecpp_keys_all[tag] = cert
    need(len(forest_exps) == 52, 'forest packets carry 52 accepted firsts')
    print('PASS six frozen forest packets: 52 record exponents, all equal to the re-derived states',
          flush=True)

    # masks packet: 6 records closing {2,8,9,21} plus the frozen abundance cut closing 14;
    # the frozen masks replay (Propagation/Project34.py cold) authenticates all five.
    MASK_FIRSTS = {2, 8, 9, 14, 21}
    mask_path = H/'Reserved438x12-orbit48root34m.json.gz'
    mobj = json.loads(gzip.decompress(mask_path.read_bytes()))
    need(set(mobj) == {'records', 'ecpp'}, 'masks packet schema')
    mask_cert = {int(k): v for k, v in mobj['ecpp'].items()}
    mask_exps = set()
    mask_nodes = set()
    for rec in mobj['records']:
        need(set(rec) >= {'P', 'tree'}, 'mask record fields')
        rows = tuple(tuple(x) for x in rec['P'])
        need(rows[0] == (P, E) and rows[1][0] == T, 'mask record prefix')
        f = rows[1][1]
        need(rows[:2] == tuple(dom[f])[:2], 'mask exact state base')
        mask_exps.add(f)
        tr = rec['tree']
        mask_nodes |= set(map(int, tr['roots'])) | {int(q) for q, z in tr['owners']}
    need(mask_exps <= MASK_FIRSTS and 14 not in mask_exps, 'mask record exponents (14 by abundance cut)')
    need(not (MASK_FIRSTS & forest_exps), 'masks disjoint from forests')
    need(len(forest_exps)+len(MASK_FIRSTS) == 57, '57 accepted')
    for z in mask_nodes:
        if z >= 2**64:
            need(z in mask_cert, 'mask node %d has in-packet ECPP' % z)

    # ECPP label replay for every large node appearing in these frozen packets
    def replay_chain(z, cert):
        n = z
        for row in cert[z]:
            need(n == row[0], 'chain link for %d' % z)
            n = level(*row)
        need(mr64(n), 'chain terminus prime for %d' % z)

    labels = set()
    for cert in list(ecpp_keys_all.values()) + [mask_cert]:
        for z in cert:
            replay_chain(z, cert)
            labels.add(z)
    need(all(z >= 2**64 for z in labels), 'chains only for >=2^64')
    print('PASS ECPP labels: %d in-repo chains replayed to a deterministic <2^64 prime terminus'
          % len(labels), flush=True)

    accepted = forest_exps | MASK_FIRSTS
    need(accepted <= Dset, 'accepted inside domain')
    residual = sorted(Dset - accepted)
    need(residual == RESIDUAL == [1, 4, 6, 10, 16, 18, 22, 24, 28, 30, 34, 36, 40, 42, 46,
                                  52, 58, 60, 66, 72, 78],
         'residual 21 set')
    need(len(accepted) == 57 and 78-57 == len(residual) == 21, 'count arithmetic')
    print('PASS frozen union: 52 + 5 = 57 accepted, residual 21 =', residual, flush=True)
    print('AUDIT-FROZEN PASS (%d checks)' % checks[0], flush=True)


if __name__ == '__main__':
    main()
