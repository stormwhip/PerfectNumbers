"""Bank-assisted (19,276) triage: exact D status and best certifiable forest floors.

For each residual first f in {2,8,16,28}: rows = [(19,276),(t,f)] with
t = 1176672733 = the forced pivot of sigma(19^276).  D is reconstructed exactly;
its known prime divisors come from
  * S19 = sigma(19^276) = 1109 * t * C  (C = 341-digit composite, common),
  * sigma(t^f) = Phi_{f+1}(t) for f+1 prime (f=2,16,28) or Phi_3*Phi_9 (f=8),
  * the bank keys '<base> <d>' (d prime) and trial/rho factorization.
Roots of the forest are only certified primes (deterministic MR < 2^64, in-repo
ECPP chain, or in-repo Pocklington data); bank values without a certificate are
listed as unusable.  Owners are discovered from the bank where the recurrence
charges (exact divisibility; discovery only).  The bound is
min(Compose.Forest.lower, PivotCheck.exact_leaf).

WSL only.  Writes triage.json.  No key/first closure is claimed.
"""
from functools import cache
from hashlib import sha256
from math import gcd, isqrt
from pathlib import Path
import gzip
import json
import sys

sys.set_int_max_str_digits(0)
R = Path('/mnt/e/PerfectNumbers')
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(R / 'Research/Nov25/Compose'),
                str(R / 'Research/Session20261126'),
                str(R / 'Research/AstraFinalAfternoon2400/ElevenThirteen'),
                str(R / 'Research/AstraFinalAfternoon2400/OvernightEvidenceAudit/bank')]
import Compose as C                                     # noqa: E402
from PivotCheck import exact_leaf, floor10              # noqa: E402
import Coverage                                         # noqa: E402
import bank_query as BQ                                 # noqa: E402

B = 10 ** 2400
T = 1176672733
U = 244980869729503357305949
Q = 90938047640154004421283567941471211810894981635972737129272047925640491256883059096525979990283681579529
ECPP = R / 'Research/NightOrder/ECPP'
POCK = Coverage.POCK
BANK = BQ.Bank()
SMALL = [p for p in range(2, 100000) if all(p % q for q in range(2, isqrt(p) + 1))]
HEAD = 75
ITERS = 200
HCAP = 3000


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


def mr_strong(n, bases=(2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)):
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


def rho(n, tries=6, rounds=600000):
    if n % 2 == 0:
        return 2
    for c0 in range(1, tries + 1):
        x = y = 2
        d = 1
        c = c0
        r = 0
        while d == 1 and r < rounds:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = gcd(abs(x - y), n)
            r += 1
        if 1 < d < n:
            return d
    return None


def factor(n, maxbits=200, maxdepth=8):
    """best-effort: returns (primes dict, composites dict)."""
    known = {}
    for p in SMALL:
        if p * p > n:
            break
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            known[p] = e
    comp = {}
    stack = [(n, 0)]
    while stack:
        m, d = stack.pop()
        if m == 1:
            continue
        if prime64(m):
            known[m] = known.get(m, 0) + 1
            continue
        if m.bit_length() > maxbits or d > maxdepth:
            comp[m] = comp.get(m, 0) + 1
            continue
        f = rho(m)
        if f is None:
            comp[m] = comp.get(m, 0) + 1
            continue
        stack.append((f, d + 1))
        stack.append((m // f, d + 1))
    return known, comp


def ecpp_steps(z):
    path = ECPP / (sha256(str(z).encode()).hexdigest()[:24] + '.json.gz')
    if not path.is_file():
        return None
    return json.loads(gzip.decompress(path.read_bytes()))


@cache
def cert_kind(z):
    """Returns (usable: bool, kind: str, detail)."""
    if z < 2 ** 64:
        return (prime64(z), 'prime64', 'deterministic <2^64')
    steps = ecpp_steps(z)
    if steps is not None:
        q = z
        ok = True
        for step in steps:
            if step[0] != q:
                ok = False
                break
            q = C.pc.level(*step)
        if ok and prime64(q):
            return (True, 'ecpp', f'{len(steps)} steps')
        return (False, 'ecpp-broken', 'chain replay failed')
    if z in POCK:
        fs = POCK[z]
        f = 1
        for x in fs:
            f *= x
        if f * f > z and (z - 1) % f == 0 and pow(2, z - 1, z) == 1 and \
                all(cert_kind(x)[0] and gcd(pow(2, (z - 1) // x, z) - 1, z) == 1
                    for x in fs):
            return (True, 'pocklington', 'in-repo POCK data')
        return (False, 'pock-broken', 'in-repo POCK replay failed')
    return (False, 'no-certificate', 'large label without in-repo proof')


def sig_odd(p, a):
    s = (p ** (a + 1) - 1) // (p - 1)
    return s // 2 if a % 2 else s


def divisors_gt1(n):
    out = {n}
    for d in range(2, isqrt(n) + 1):
        if n % d == 0:
            out.add(d)
            out.add(n // d)
    return sorted(x for x in out if x > 1)


def sigma_factors(z, f):
    S = sig_odd(z, f)
    found = {}
    for d in divisors_gt1(f + 1):
        if d > 1000 or not all(d % p for p in SMALL if p * p <= d):
            continue
        for q in set(BANK.lookup(f'{z} {d}')):
            if q > 2 and S % q == 0 and cert_kind(q)[0]:
                e = 0
                while S % q == 0:
                    S //= q
                    e += 1
                found[q] = max(found.get(q, 0), e)
    return found


def target_owners(s, roots, head=HEAD, iters=ITERS):
    roots = list(roots)
    V = set(roots)
    edges = {}
    for _ in range(iters):
        forest = C.Forest(s, roots, list(edges.items()), head, record=True)
        forest.lower()
        mark = forest.lower()[1]
        added = 0
        for (z, ff, _c) in forest.witness(mark):
            if ff == 0:
                continue
            for q in sigma_factors(z, ff):
                if q in V or q in s.rows or q in s.bad or s.D % q == 0:
                    continue
                if not cert_kind(q)[0]:
                    continue
                edges[q] = z
                V.add(q)
                added += 1
                if len(edges) > HCAP:
                    break
            if len(edges) > HCAP:
                break
        if not added:
            break
    forest = C.Forest(s, roots, list(edges.items()), head)
    b1 = forest.lower()[0]
    b2 = exact_leaf(list(s.rows.items()), roots, list(edges.items()), head)
    return min(b1, b2), b1, b2, list(edges.items())


def main():
    S19 = sig_odd(19, 276)
    v_t = 0
    x = S19
    while x % T == 0:
        x //= T
        v_t += 1
    v_1109 = 0
    y = S19
    while y % 1109 == 0:
        y //= 1109
        v_1109 += 1
    CB = S19 // (1109 * T)
    assert S19 == 1109 * T * CB and v_t == 1 and v_1109 == 1
    C_known, C_comp = factor(CB, maxbits=160)
    c_prod = 1
    for p, e in C_known.items():
        c_prod *= p ** e
    out = dict(
        t=T, t_prime=prime64(T), S19_digits=len(str(S19)), v_t_S19=v_t,
        v_1109_S19=v_1109, C_digits=len(str(CB)), C_composite=not mr_strong(CB),
        C_known=[str(p) for p in sorted(C_known)],
        C_known_digits=len(str(c_prod)),
        C_unknown_digits=len(str(CB // c_prod)),
        C_unknown_composites=[str(m) for m in sorted(C_comp)],
        Q_digits=len(str(Q)), Q_prime=mr_strong(Q), U_digits=len(str(U)),
        U_prime=mr_strong(U), fibers={}, block_factors={},
    )
    for f, idx in ((2, 3), (8, 9), (16, 17), (28, 29)):
        phi = (T ** idx - 1) // (T - 1)      # sigma(t^f); for f=8, = Phi_3*Phi_9
        known, comp = {}, {}
        documented = []
        if idx == 9:
            # sigma(t^8) = Phi_3(t) * Phi_9(t); complete factorization found by
            # exact trial division + Pollard rho and checked as a product below:
            # 3^2 * 19 * 109 * 3301 * 349471 * 400067671 * 71045275663
            # * 1855697171563 * 3240339201835207864880400631
            known = {3: 2, 19: 1, 109: 1, 3301: 1, 349471: 1, 400067671: 1,
                     71045275663: 1, 1855697171563: 1,
                     3240339201835207864880400631: 1}
            prod9 = 1
            for p, e in known.items():
                prod9 *= p ** e
            assert prod9 == phi, 'Phi_3*Phi_9 factorization mismatch'
            comp = {}
        elif idx in (17, 29):
            rem = phi
            if idx == 17 and phi % Q == 0:
                documented.append(Q)
                rem = phi // Q
            if idx == 29 and phi % U == 0:
                documented.append(U)
                rem = phi // U
            kr, cr = factor(rem)
            for p, e in kr.items():
                known[p] = known.get(p, 0) + e
            for m, e in cr.items():
                comp[m] = comp.get(m, 0) + e
            for q in documented:
                known[q] = known.get(q, 0) + 1
        else:                                   # idx == 3 (f = 2)
            known, comp = factor(phi)
        prod = 1
        for p, e in known.items():
            prod *= p ** e
        out['block_factors'][str(f)] = dict(
            idx=idx, phi_digits=len(str(phi)),
            known=[dict(f=str(p), e=known[p], cert=list(cert_kind(p)),
                        divides=phi % (p ** known[p]) == 0) for p in sorted(known)],
            known_digits=len(str(prod)),
            unknown_composites=[str(m) for m in sorted(comp)],
            unknown_digits=len(str(phi // prod)) if phi != prod else 0,
            documented_extra=[str(q) for q in documented])
        # state + D
        rows = [(19, 276), (T, f)]
        s = C.State(rows)
        assert not s.conflict
        assert s.D % 1109 == 0
        D = s.D
        # exact multiplicative content of D from the known certified factors
        facs = {1109: 1}
        for q in known:
            if D % q == 0:
                e = 0
                t2 = D
                while t2 % q == 0:
                    t2 //= q
                    e += 1
                facs[q] = e
        roots = [q for q in facs if cert_kind(q)[0]]
        unusable = [dict(f=str(q), e=facs[q], cert=list(cert_kind(q)))
                    for q in facs if not cert_kind(q)[0]]
        known_prod = 1
        for q in roots:
            known_prod *= q ** facs[q]
        base_digits = len(str(s.base))
        entry = dict(f=f, X_digits=len(str(s.X)), D_digits=len(str(D)),
                     base_digits=base_digits,
                     known_D_factorization={str(q): facs[q] for q in roots},
                     known_D_digits=len(str(known_prod)),
                     unaccounted_D_digits=len(str(D // known_prod)),
                     unusable_factors=unusable,
                     required_gain_digits=2400 - floor10(s.base))
        if roots:
            m, b1, b2, owners = target_owners(s, roots)
            entry.update(roots=[str(q) for q in roots],
                         owners=[[str(q), str(z)] for q, z in owners],
                         head=HEAD, owners_count=len(owners),
                         floor=floor10(m),
                         forest_floor=floor10(b1), leaf_floor=floor10(b2),
                         closes=m > B)
            print(f'f={f}: base {base_digits}d; certifiable roots {len(roots)}; '
                  f'owners {len(owners)}; floor {floor10(m)}; closes {m > B}',
                  flush=True)
        else:
            entry.update(roots=[str(q) for q in roots], owners=[], head=HEAD,
                         owners_count=0, floor=floor10(s.base), closes=False)
            print(f'f={f}: no certifiable roots; floor=base {base_digits}d',
                  flush=True)
        out['fibers'][str(f)] = entry
    # ---- current domain from the ledger snapshot (read-only) -----------------
    snap = json.loads((HERE / 'ledger_snapshot_Results.json').read_text(
        encoding='utf-8'))['Entries']
    ent = [e for e in snap if e.get('Key') == [19, 276]]
    byf = {}
    for e in ent:
        c = e.get('Conditions', {})
        ex = c.get('Exact') or []
        if not ex or ex[0][0] != T:
            continue
        f = ex[0][1]
        rec = byf.setdefault(f, dict(entries=0, euler_primes=[], atoms={}))
        rec['entries'] += 1
        if 'EulerPrime' in c:
            rec['euler_primes'].append(c['EulerPrime'])
        if len(ex) >= 2:
            q = ex[1][0]
            rec['atoms'].setdefault(str(q), []).append(ex[1][1])
    for f, rec in byf.items():
        for q in rec['atoms']:
            rec['atoms'][q] = sorted(rec['atoms'][q])
    complete = sorted(f for f, rec in byf.items()
                      if rec['entries'] == 1 and not rec['atoms']
                      and not rec['euler_primes'])
    out['domain'] = dict(
        snapshot_entries=len(ent), snapshot_sha256=sha256(
            (HERE / 'ledger_snapshot_Results.json').read_bytes()).hexdigest(),
        first_level=byf, complete_firsts=complete,
        remaining_firsts=[2, 8, 16, 28],
        supersession=("The complete-first proofs for t^1 and t^18 subsume every "
                      "descendant claim under those firsts (E18Upper, Even276 "
                      "f18 half, Join276T1/1109 children, Hard13 chain); no "
                      "descendant of first 1/18 is counted as progress here."),
        first_domain_evidence=("Nineteen/VerifyFirst18.py exits 0 and prints "
                               "'First raw live 70 tail 188 remaining [1, 2, 8, "
                               "16, 28]'; adding the complete first t^1 (and "
                               "t^18) leaves exactly 2, 8, 16, 28."))
    (HERE / 'triage.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    print('WROTE triage.json')


if __name__ == '__main__':
    main()
