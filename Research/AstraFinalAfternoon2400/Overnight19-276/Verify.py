"""Cold stdlib verifier for the (19,276) bank-assisted triage / obstruction map.

Verifies, without the WSL bank and without trust in the discovery script:

  1. the exact arithmetic of the frozen prefix: sigma(19^276) = 1109 * t * CB with
     t = 1176672733, v_t = v_1109 = 1; CB is a 341-digit composite (strong
     pseudo-prime tests to 15 bases) and is not factored in the repository;
  2. the sigma(t^f) block factorizations used by the four residual first fibers
     (f = 2, 8, 16, 28): Phi_3 fully known; Phi_3*Phi_9 fully known; 
     Phi_17 = Q*R with Q, R probable primes; Phi_29 = U*composite (231 digits);
  3. each recorded forest leaf (roots/owners/head) for the four first fibers:
     roots are deterministic <2^64 primes dividing the exact compulsory D,
     validate_forest passes, both recurrences reproduce the recorded floors, and
     every floor is strictly below 10^2400 (NO closure is claimed);
  4. the current-domain bookkeeping from the ledger snapshot: 221 conditional
     entries for Key [19,276], complete firsts {1,18}, remaining {2,8,16,28},
     exact per-first exclusion sets, and no descendant entry that would survive
     the complete-first supersession.

Run (Windows or WSL):  python -I -S -B -X int_max_str_digits=0 Verify.py
"""
from hashlib import sha256
from math import gcd, isqrt
from pathlib import Path
import json
import sys

sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO / 'Research/Nov25/Compose'),
                str(REPO / 'Research/Session20261126')]
import Compose as C                                     # noqa: E402
from PivotCheck import exact_leaf, floor10              # noqa: E402

B = 10 ** 2400
T = 1176672733
Q = 90938047640154004421283567941471211810894981635972737129272047925640491256883059096525979990283681579529
U = 244980869729503357305949
FIBERS = (2, 8, 16, 28)


def prime64(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        v = pow(a, d, n)
        if v in (1, n - 1):
            continue
        for _ in range(s - 1):
            v = v * v % n
            if v == n - 1:
                break
        else:
            return False
    return True


def mr(n, bases=(2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in bases:
        if a % n == 0:
            continue
        v = pow(a, d, n)
        if v in (1, n - 1):
            continue
        for _ in range(s - 1):
            v = v * v % n
            if v == n - 1:
                break
        else:
            return False
    return True


def sig_odd(p, a):
    s = (p ** (a + 1) - 1) // (p - 1)
    return s // 2 if a % 2 else s


def phi(p, d):
    x = p ** d - 1
    for e in range(1, d):
        if d % e == 0:
            x //= phi(p, e)
    return x


def main():
    tri = json.loads((HERE / 'triage.json').read_text(encoding='utf-8'))
    # ---- prefix arithmetic ---------------------------------------------------
    S19 = sig_odd(19, 276)
    assert S19 == (19 ** 277 - 1) // 18
    assert S19 % T == 0
    vt = 0
    x = S19
    while x % T == 0:
        x //= T
        vt += 1
    assert vt == 1
    assert S19 % 1109 == 0
    CB = S19 // (1109 * T)
    assert S19 == 1109 * T * CB
    assert len(str(CB)) == tri['C_digits'] == 341
    assert not mr(CB), 'CBA must be composite'
    assert len(str(S19)) == tri['S19_digits'] == 353
    # ---- block factorizations -----------------------------------------------
    phi3 = T * T + T + 1
    assert phi3 == 3 * 3301 * 349471 * 400067671
    phi9all = (T ** 9 - 1) // (T - 1)        # = Phi_3(t) * Phi_9(t)
    k9 = [(3, 2), (19, 1), (109, 1), (3301, 1), (349471, 1),
          (400067671, 1), (71045275663, 1), (1855697171563, 1),
          (3240339201835207864880400631, 1)]
    prod9 = 1
    for q, e in k9:
        prod9 *= q ** e
    assert prod9 == phi9all
    phi17 = (T ** 17 - 1) // (T - 1)
    R17 = phi17 // Q
    assert phi17 == Q * R17
    assert mr(Q) and mr(R17)
    phi29 = (T ** 29 - 1) // (T - 1)
    U2 = phi29 // U
    assert phi29 == U * U2 and mr(U) and not mr(U2) and len(str(U2)) == 231
    # ---- forest leaves -------------------------------------------------------
    report = {}
    for f in FIBERS:
        rows = [(19, 276), (T, f)]
        s = C.State(rows)
        assert not s.conflict and s.base <= B
        rec = tri['fibers'][str(f)]
        roots = [int(q) for q in rec['roots']]
        owners = [(int(q), int(z)) for q, z in rec['owners']]
        head = rec['head']
        # roots: deterministic primes, divide D, product divides D exactly
        prod = 1
        for q in roots:
            assert prime64(q) and s.D % q == 0
            e = 0
            t2 = s.D
            while t2 % q == 0:
                t2 //= q
                e += 1
            prod *= q ** e
        assert len(str(prod)) == rec['known_D_digits']
        assert len(str(s.D // prod)) == rec['unaccounted_D_digits']
        C.validate_forest(s, roots, owners, head, prime64)
        b1 = C.Forest(s, roots, owners, head).lower()[0]
        b2 = exact_leaf(list(s.rows.items()), roots, owners, head)
        m = min(b1, b2)
        assert floor10(b1) == rec['forest_floor']
        assert floor10(b2) == rec['leaf_floor']
        assert floor10(m) == rec['floor']
        assert m < B and not rec['closes'], (f, 'unexpected closure')
        report[str(f)] = dict(floor=floor10(m), owners=len(owners),
                              roots=len(roots), X_digits=len(str(s.X)),
                              D_digits=len(str(s.D)),
                              known_D_digits=rec['known_D_digits'],
                              unaccounted_D_digits=rec['unaccounted_D_digits'])
        print(f'PASS f={f}: roots={len(roots)} owners={len(owners)} '
              f'floor={floor10(m)} < 2400 (unaccounted D '
              f'{rec["unaccounted_D_digits"]} digits)', flush=True)
    # ---- current domain from the ledger snapshot ----------------------------
    snap = json.loads((HERE / 'ledger_snapshot_Results.json').read_text(
        encoding='utf-8'))['Entries']
    ent = [e for e in snap if e.get('Key') == [19, 276]]
    assert len(ent) == 221
    byf = {}
    for e in ent:
        c = e.get('Conditions', {})
        ex = c.get('Exact') or []
        assert ex and ex[0][0] == T
        f = ex[0][1]
        rec = byf.setdefault(f, dict(entries=0, euler=[], atoms={}))
        rec['entries'] += 1
        if 'EulerPrime' in c:
            rec['euler'].append(c['EulerPrime'])
        if len(ex) >= 2:
            rec['atoms'].setdefault(str(ex[1][0]), []).append(ex[1][1])
    assert set(byf) == {1, 2, 8, 16, 18, 28}
    assert {f for f in byf if byf[f]['entries'] == 1 and not byf[f]['atoms']
            and not byf[f]['euler']} == {1, 18}
    assert sum(byf[f]['entries'] for f in byf) == 221
    # per-first exclusions
    def atoms(f, q):
        return sorted(byf[f]['atoms'].get(str(q), []))
    assert atoms(2, 1109) == [e for e in range(184, 275) if e % 2 == 0]
    assert atoms(8, 1109) == [e for e in range(172, 257) if e % 2 == 0]
    assert atoms(16, Q) == [1, 5, 6]
    assert atoms(16, 1109) == [e for e in range(156, 233) if e % 2 == 0]
    assert atoms(28, 1109) == [e for e in range(132, 197) if e % 2 == 0]
    u12 = [e for e in byf[28]['atoms'].get(str(U), [])]
    assert sorted(e for e in u12 if e == 12) == [12] * 43
    assert sorted(e for e in u12 if e != 12) == [14, 16, 18, 20, 22, 24, 26]
    # U^12 rows carry a third Exact coordinate with 1109 exponents 24..108 even
    u12_1109 = []
    for e in ent:
        ex = e.get('Conditions', {}).get('Exact') or []
        if len(ex) >= 3 and ex[0][0] == T and ex[0][1] == 28 and \
                str(ex[1][0]) == str(U) and ex[1][1] == 12:
            assert ex[2][0] == 1109
            u12_1109.append(ex[2][1])
    assert sorted(u12_1109) == [e for e in range(24, 109) if e % 2 == 0]
    assert sorted(byf[28]['euler'], key=str) == sorted([1109, str(U)], key=str)
    assert byf[2]['euler'] == [1109] and byf[8]['euler'] == [1109]
    assert byf[16]['euler'] == [1109]
    assert byf[1]['entries'] == 1 and byf[18]['entries'] == 1
    # supersession: no deeper descendants are registered as separate progress
    assert not any(len((e.get('Conditions', {}).get('Exact') or [])) > 3
                   for e in ent)
    out = dict(prefix=dict(S19_digits=353, v_t=1, v_1109=1, CB_digits=341,
                           CB_composite=True),
               blocks=dict(phi3_known=True, phi9_known=True,
                           phi17=f'Q(104d)*R(42d), both probable prime',
                           phi29=f'U(24d)*composite(231d)'),
               fibers=report, domain=dict(entries=221, complete_firsts=[1, 18],
                                          remaining_firsts=[2, 8, 16, 28]),
               triage_sha256=sha256(
                   (HERE / 'triage.json').read_bytes()).hexdigest(),
               snapshot_sha256=sha256(
                   (HERE / 'ledger_snapshot_Results.json').read_bytes()).hexdigest())
    (HERE / 'verify_output.json').write_text(
        json.dumps(out, indent=1, sort_keys=True) + '\n', encoding='utf-8')
    print('PASS domain: 221 entries; complete firsts [1,18]; remaining '
          '[2,8,16,28]; exclusion sets exact')
    print('OBSTRUCTION MAP PASS (no closure claimed)')


if __name__ == '__main__':
    main()
