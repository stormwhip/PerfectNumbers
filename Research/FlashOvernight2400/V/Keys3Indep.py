"""V independent verification of the Keys3 (root 3) package.

Does NOT import any Research/FlashOvernight2400/Keys3 module and does not import the
frozen Keys3 helper scripts.  From the frozen inputs it re-implements:

  A. (3,856) E3 / external Euler / alpha=1 / m<=1001 window.
     * the ordinary 3-unit tariff M[j] from the frozen Proof856.md description;
     * the two frozen survivor lists (CertificateM1M5M17.json = required, m in {1,5,17};
       CertificateMLe1001.json = optional, odd m<=1001 with gcd(m,6)=1);
     * every listed survivor's Lucas n+1 (BLS 1975 Thm 4) primality proof, with an
       independent Jacobi function and Lucas sequence U_k computed by matrix power
       (not the frozen recursion), including the stored U residues and the
       "external Euler prime" condition q !| sigma(3^856);
     * full coverage replay of both certificates: family divisor congruences, every
       composite record's witness (exact divisor / Fermat witness / MR witness / gcd
       witness), the partition family+records+survivors == the whole (m,s) window,
       and the counts (531 required, 59118 optional, 530/58904 composites);
     * for every survivor the primitive-emitter exclusion: with
       cap = B // (3^856 * q * M[856-s]), every admissible odd order d (3 !| d,
       d | q-1, 5^d <= cap-bound) has all phi(d) canonical order-d residue classes
       strictly above floor(cap^(1/(d-1))), and cap^(1/(d-1)) < q.
     * NOTE (V finding): (17,827) occurs in BOTH frozen lists, so "215 survivors" is
       1 + 214 with one duplicate; the distinct survivor count is 214.

  B. (3,6) residual domain numbers 804 / 1207 / 2450 / 1224 / 1296, coordinate ranges,
     depth counts, high-alpha pair counts and X/D digit counts, re-derived from the
     frozen Residuals.json / tax / late-height / high-two tables plus exact sigma.

  C. (3,12) A/B/C branch X/D digit counts, demands, square checks, and the conditional
     V floor arithmetic (1709 / 1809 / 1693) recorded in the package certificate.

Usage: python -I -S -B -X int_max_str_digits=0 Keys3Indep.py [--skip-coverage]
Exit code nonzero on any mismatch.  Runtime a few minutes (survivor Lucas proofs +
17719 composite-record witness replays).
"""
import json
import sys
from functools import cache
from math import gcd, isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RES = ROOT / 'Research'
K3 = RES / 'FlashOvernight2400' / 'Keys3'
C856 = RES / 'AstraFinalAfternoon2400' / 'Overnight3856'
B36 = RES / 'DualKeyBreakthrough2400' / 'B' / '36'

B = 10 ** 2400
E = 856
X = 3 ** E
BAN = (7, 11, 13, 19, 31)
WINDOW = list(range(680, 857))

FAIL = []


def check(cond, msg):
    if not cond:
        FAIL.append(msg)
        print('FAIL ' + msg, flush=True)
    return cond


def load(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


# ---------------------------------------------------------------- number theory
def is_prime64(n):
    if not 2 <= n < 2 ** 64:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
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


def is_prime_trial(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def strong_probable_prime(n, a):
    a %= n
    if a == 0:
        return True
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    x = pow(a, d, n)
    if x in (1, n - 1):
        return True
    for _ in range(r - 1):
        x = x * x % n
        if x == n - 1:
            return True
    return False


def factor_small(n):
    fs, d = {}, 2
    while d * d <= n:
        while n % d == 0:
            fs[d] = fs.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        fs[n] = fs.get(n, 0) + 1
    return fs


def jacobi(a, n):
    assert n > 0 and n % 2 == 1
    a %= n
    result = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                result = -result
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            result = -result
        a %= n
    return result if n == 1 else 0


@cache
def lucas_u(k, P, Q, N):
    """U_k of the Lucas sequence U_0=0,U_1=1,U_{k}=P U_{k-1}-Q U_{k-2}, via
    binary exponentiation of the companion matrix [[P,-Q],[1,0]] mod N."""
    # M^k = [[U_{k+1}, -Q U_k], [U_k, -Q U_{k-1}]]
    def mul(A, B):
        return ((A[0] * B[0] + A[1] * B[2]) % N, (A[0] * B[1] + A[1] * B[3]) % N,
                (A[2] * B[0] + A[3] * B[2]) % N, (A[2] * B[1] + A[3] * B[3]) % N)

    R = (1, 0, 0, 1)
    M = (P % N, (-Q) % N, 1, 0)
    while k:
        if k & 1:
            R = mul(R, M)
        M = mul(M, M)
        k >>= 1
    return R[2] % N            # (M^k)[1][0] = U_k


def iroot(n, k):
    if n < 2:
        return n
    if k == 1:
        return n
    if k == 2:
        return isqrt(n)
    x = 1 << ((n.bit_length() + k - 1) // k)
    while True:
        y = ((k - 1) * x + n // x ** (k - 1)) // k
        if y >= x:
            return x
        x = y


def digits(n):
    return len(str(n))


def order_d_generator(q, d):
    """an element of exact order d modulo prime q (search from 2)."""
    fs = list(factor_small(d))
    for a in range(2, 200000):
        if a % q == 0:
            continue
        b = pow(a, (q - 1) // d, q)
        if b == 1:
            continue
        if all(pow(b, d // p, q) != 1 for p in fs):
            return b
    raise AssertionError('no element of order %d mod q' % d)


def residues_of_order(q, d):
    b = order_d_generator(q, d)
    out, x = [], 1
    for k in range(1, d):
        x = x * b % q
        if gcd(k, d) == 1:
            out.append(x)
    phi = sum(1 for k in range(1, d) if gcd(k, d) == 1)
    assert len(out) == phi and len(set(out)) == phi
    return out


def primes_upto(n):
    s = bytearray(b'\x01') * (n + 1)
    s[0:2] = bytes(2)
    for i in range(2, isqrt(n) + 1):
        if s[i]:
            s[i * i::i] = bytes((n - i * i) // i + 1)
    return [i for i in range(2, n + 1) if s[i]]


def geom(r, h):
    return (r ** (h + 1) - 1) // (r - 1)


# ---------------------------------------------------------------- tariff
def tariff():
    """Proof856.md ordinary 3-unit tariff: M[j] lower-bounds the product of ordinary
    components supplying j three-units (every supplier prime >= 43)."""
    lim = 15000
    K = lim ** 2
    items = []
    for p in primes_upto(lim):
        if p in BAN or p % 3 != 1:
            continue
        k, last = 1, 0
        while True:
            now = 3 ** k - 1
            marginal = p ** (now - last)
            if marginal >= K or any(geom(p, now) % b == 0 for b in BAN):
                break
            items.append(marginal)
            k += 1
            last = now
    vals = sorted(items + [K] * E)[:E]
    out, cur = [1], 1
    for v in vals:
        cur *= v
        out.append(cur)
    return out


# ---------------------------------------------------------------- main
def main():
    assert __debug__, 'run without -O'
    print('PART A: (3,856) E3 external alpha=1 declared window m <= 1001', flush=True)
    req = load(C856 / 'CertificateM1M5M17.json')
    opt = load(C856 / 'CertificateMLe1001.json')
    check(req['scope']['root_prime'] == 3 and req['scope']['root_exponent'] == 856,
          'required cert scope root (3,856)')
    check((req['scope']['s_lo'], req['scope']['s_hi']) == (680, 856)
          and req['scope']['window_size'] == 177, 'required window 680..856 (177 values)')
    check((opt['scope']['s_lo'], opt['scope']['s_hi']) == (680, 856)
          and opt['scope']['window_size'] == 177, 'optional window 680..856 (177 values)')
    m_req = req['scope']['multipliers']
    m_opt = opt['scope']['multipliers']
    check(m_req == [1, 5, 17], 'required multipliers {1,5,17}')
    check(len(m_opt) == 334 and sorted(m_opt) == m_opt
          and all(1 <= m <= 1001 and m % 2 == 1 and gcd(m, 6) == 1 for m in m_opt)
          and len(set(m_opt)) == 334, 'optional multipliers = 334 odd m<=1001, gcd(m,6)=1')
    check(set(m_req) <= set(m_opt), 'required multipliers are a subset of optional ones')
    check(req['counts_total']['indices'] == 3 * 177 == 531, 'required candidate count 531')
    check(opt['counts_total']['indices'] == 334 * 177 == 59118,
          'optional candidate count 59118')

    # ---- independent coverage replay of both certificates ----
    seen_survivors = set()
    for cert, label in ((req, 'required'), (opt, 'optional')):
        S = set(WINDOW)
        fam_all, rec_all, surv_all, cnt_blocks = set(), set(), set(), 0
        for bid, block in cert['blocks'].items():
            m = int(block['m'])
            cnt_blocks += 1
            if label == 'required':
                check(m in (1, 5, 17), 'required block multiplier %d' % m)
            else:
                check(m in set(m_opt), 'optional block multiplier %d in scope' % m)
            covered = set()
            for fam in block['families']:
                p, order, e = int(fam['p']), int(fam['order']), int(fam['e'])
                check(is_prime_trial(p), '%s m=%d family p=%d prime' % (label, m, p))
                check(pow(3, order, p) == 1, '%s m=%d 3^%d=1 mod %d' % (label, m, order, p))
                for r in factor_small(order):
                    check(pow(3, order // r, p) != 1,
                          '%s m=%d order of 3 mod %d exactly %d' % (label, m, p, order))
                check((2 * m * pow(3, e, p) - 1) % p == 0,
                      '%s m=%d family congruence for p=%d' % (label, m, p))
                members = sorted(s for s in WINDOW if s % order == e)
                check(members == list(map(int, fam['members'])),
                      '%s m=%d family %d member set' % (label, m, p))
                for s in members:
                    # q = 2 m 3^s - 1 is divisible by p exactly when 2 m 3^s = 1 (mod p),
                    # equivalent to s = e (mod order) by the congruence above.
                    check(pow(3, s, p) == pow(3, e, p),
                          '%s m=%d s=%d family divisor' % (label, m, s))
                    check(2 * m * pow(3, s, p) - 1 == 0 or (2 * m * pow(3, s, p) - 1) % p == 0,
                          '%s m=%d s=%d family divisor congruence' % (label, m, s))
                covered |= set(members)
            check(covered == set(map(int, block['family_covered'])),
                  '%s m=%d family_covered list equals family member union' % (label, m))
            records = block['records']
            recs = set()
            for rec in records:
                s = int(rec['s'])
                check(s in S and s not in covered and s not in recs,
                      '%s m=%d record s=%d placement' % (label, m, s))
                q = 2 * m * 3 ** s - 1
                proved = False
                if rec.get('divisor') is not None:
                    d = int(rec['divisor'])
                    check(1 < d < q and q % d == 0,
                          '%s m=%d s=%d record divisor exact' % (label, m, s))
                    if rec.get('divisor_is_prime'):
                        check(d < 2 ** 64 and is_prime64(d),
                              '%s m=%d s=%d record prime divisor certified' % (label, m, s))
                    proved = True
                if rec.get('fermat_base') is not None:
                    a = int(rec['fermat_base'])
                    g = gcd(a, q)
                    if 1 < g < q:
                        proved = True
                    else:
                        check(g == 1 and pow(a, q - 1, q) != 1,
                              '%s m=%d s=%d Fermat compositeness witness' % (label, m, s))
                        proved = True
                if rec.get('mr_witness_base') is not None:
                    a = int(rec['mr_witness_base'])
                    check(gcd(a, q) == 1 and not strong_probable_prime(q, a),
                          '%s m=%d s=%d Miller-Rabin witness' % (label, m, s))
                    proved = True
                if rec.get('gcd_witness_base') is not None:
                    g = gcd(int(rec['gcd_witness_base']), q)
                    check(1 < g < q, '%s m=%d s=%d gcd witness' % (label, m, s))
                    proved = True
                check(proved, '%s m=%d s=%d record has a compositeness proof' % (label, m, s))
                recs.add(s)
            survs = set()
            for sv in block['survivors']:
                s = int(sv['s']) if isinstance(sv, dict) else int(sv)
                check(s in S and s not in covered and s not in recs,
                      '%s m=%d survivor s=%d placement' % (label, m, s))
                survs.add(s)
            check(covered | recs | survs == S,
                  '%s m=%d partition family+records+survivors == 177-window' % (label, m))
            bc = block['counts']
            check(bc['indices'] == 177 and bc['family_covered'] == len(covered)
                  and bc['remaining'] == 177 - len(covered)
                  and bc['records'] == len(recs) and bc['survivors'] == len(survs),
                  '%s m=%d block counts' % (label, m))
            fam_all |= {(m, s) for s in covered}
            rec_all |= {(m, s) for s in recs}
            surv_all |= {(m, s) for s in survs}
        ct = cert['counts_total']
        check(ct['multipliers'] == len(cert['blocks']), '%s multipliers count' % label)
        check(ct['indices'] == len(cert['blocks']) * 177, '%s indices count' % label)
        check(ct['family_covered'] == len(fam_all), '%s family_covered count' % label)
        check(ct['records'] == len(rec_all), '%s records count' % label)
        check(ct['survivors'] == len(surv_all), '%s survivors count' % label)
        check(ct['family_covered'] + ct['records'] + ct['survivors'] == ct['indices'],
              '%s coverage arithmetic' % label)
        check(surv_all == {(int(r['m']), int(r['s'])) for r in cert['survivors']},
              '%s aggregated survivor list equals block lists' % label)
        seen_survivors |= surv_all
        print('  %s: %d blocks, family %d + records %d + survivors %d = %d candidates'
              % (label, len(cert['blocks']), len(fam_all), len(rec_all), len(surv_all),
                 ct['indices']), flush=True)
    # duplicate finding: (17,827) is in both frozen lists
    dups = ({(int(r['m']), int(r['s'])) for r in req['survivors']} &
            {(int(r['m']), int(r['s'])) for r in opt['survivors']})
    check(dups == {(17, 827)}, 'the only required/optional survivor overlap is (17,827)')
    check(len(seen_survivors) == 214,
          'distinct prime survivors = 214 (package claims 215 = 1 required + 214 optional '
          'with (17,827) double-counted)')
    print('  FINDING: 215 survivor entries = 1 required + 214 optional, but (17,827) appears in'
          ' BOTH lists: distinct primes = 214.', flush=True)
    print('PASS  A1 scope/coverage replay: 531 and 59118 candidates fully accounted', flush=True)

    # ---- tariff ----
    M = tariff()
    orders = load(K3 / 'certs' / 'Emitter856Orders.json')
    check(M[0] == 1 and all(M[i] < M[i + 1] for i in range(200)), 'tariff increasing')
    mk = orders['tariff']['M_k_digits']
    for kk, dd in mk.items():
        check(digits(M[int(kk)]) == int(dd), 'tariff digit count M[%s]' % kk)
    print('PASS  A2 ordinary 3-unit tariff rebuilt and digit-checked', flush=True)

    # ---- survivor primality (Lucas n+1, BLS Thm 4) ----
    all_surv = [(int(r['m']), int(r['s']), 'required', r) for r in req['survivors']]
    all_surv += [(int(r['m']), int(r['s']), 'optional', r) for r in opt['survivors']]
    check(len(all_surv) == 215, 'survivor entry total 215 (with duplicate)')
    A856 = (3 ** 857 - 1) // 2
    for m, s, label, sv in all_surv:
        q = 2 * m * 3 ** s - 1
        n1 = q + 1
        check(n1 == 2 * m * 3 ** s and q % 2 == 1 and q % 4 == 1,
              'survivor (%d,%d) q shape' % (m, s))
        check(q not in BAN and all(q % p for p in BAN), 'survivor (%d,%d) not banned' % (m, s))
        pp = sv['prime_proof']
        check('Lucas n+1' in pp['method'], 'survivor (%d,%d) Lucas proof method' % (m, s))
        fac = pp['n_plus_1_factorization']
        prod = 1
        for r, e in fac:
            r, e = int(r), int(e)
            check(is_prime_trial(r) if r < 10 ** 7 else is_prime64(r),
                  'survivor (%d,%d) n+1 factor %d prime' % (m, s, r))
            prod *= r ** e
        check(prod == n1, 'survivor (%d,%d) n+1 factorization exact' % (m, s))
        D = int(pp['d'])
        check(jacobi(D, q) == -1 and pp['jacobi_d_n'] == -1,
              'survivor (%d,%d) Jacobi(D|q)=-1' % (m, s))
        per = pp.get('per_prime_factor')
        if per is not None:
            check(set(per.keys()) == {str(r) for r, _ in fac},
                  'survivor (%d,%d) per-prime-factor keys' % (m, s))
            for r, _e in fac:
                r = int(r)
                row = per[str(r)]
                P, Q = int(row['lucas_p']), int(row['lucas_q'])
                check(P * P - 4 * Q == D and gcd(P, Q) == 1,
                      'survivor (%d,%d) Lucas params for r=%d' % (m, s, r))
                check(lucas_u(n1, P, Q, q) % q == 0,
                      'survivor (%d,%d) U(n+1)=0 mod q (r=%d)' % (m, s, r))
                u = lucas_u(n1 // r, P, Q, q)
                check(u % q != 0, 'survivor (%d,%d) U((n+1)/r)!=0 (r=%d)' % (m, s, r))
                check(u == int(row['u_divisor_residue']),
                      'survivor (%d,%d) stored U residue matches (r=%d)' % (m, s, r))
        else:
            P, Q = int(pp['lucas_p']), int(pp['lucas_q'])
            check(P * P - 4 * Q == D and gcd(P, Q) == 1,
                  'survivor (%d,%d) Lucas params' % (m, s))
            check(lucas_u(n1, P, Q, q) % q == 0, 'survivor (%d,%d) U(n+1)=0' % (m, s))
            for r, _e in fac:
                r = int(r)
                check(lucas_u(n1 // r, P, Q, q) % q != 0,
                      'survivor (%d,%d) U((n+1)/r)!=0 (r=%d)' % (m, s, r))
        check(A856 % q != 0, 'survivor (%d,%d) external Euler (q !| sigma(3^856))' % (m, s))
        check(sv.get('external', True) is True, 'survivor (%d,%d) external flag' % (m, s))
    print('PASS  A3 all 215 survivor entries are Lucas n+1 proved primes (214 distinct)', flush=True)

    # ---- primitive-emitter exclusion for every survivor ----
    rows = {(int(r['m']), int(r['s'])): r for r in orders['rows']}
    no_order = all_die = excluded = tot_res = 0
    uniq = {}
    for m, s, label, sv in all_surv:
        q = 2 * m * 3 ** s - 1
        k = E - s
        cap = B // (X * q * M[k])
        p5, dmax = 5, 1
        while p5 * 5 <= cap:
            p5 *= 5
            dmax += 1
        adm = [d for d in range(3, dmax + 1, 2) if d % 3 and (q - 1) % d == 0]
        ent = rows.get((m, s))
        check(ent is not None, 'orders certificate has row (%d,%d)' % (m, s))
        check(int(ent['q']) == q and int(ent['k']) == k, 'orders row q/k (%d,%d)' % (m, s))
        # the certificate's d_max field is floor(log_5 cap) + 1 (one more than the
        # scanned range); the admissible order set itself is compared exactly.
        check(int(ent['d_max']) == dmax + 1 and list(map(int, ent['admissible'])) == adm,
              'orders row d_max/admissible (%d,%d)' % (m, s))
        check(digits(q) == int(ent['q_digits']) and q.bit_length() == int(ent['q_bits']),
              'orders row q size (%d,%d)' % (m, s))
        if not adm:
            no_order += 1
            excluded += 1
            check(ent['reason'] == 'no_admissible_order', 'orders reason no_order (%d,%d)' % (m, s))
            uniq[(m, s)] = 'no_order'
            continue
        ok = True
        cent = {int(o['d']): o for o in ent['orders']}
        for d in adm:
            rmax = iroot(cap, d - 1)
            check(rmax < q, 'survivor (%d,%d) d=%d size range rmax<q' % (m, s, d))
            res = residues_of_order(q, d)
            tot_res += len(res)
            mn = min(res)
            check(d in cent, 'orders cert lists order d=%d for (%d,%d)' % (d, m, s))
            check(int(cent[d]['phi']) == len(res), 'orders phi(d) (%d,%d) d=%d' % (m, s, d))
            check(digits(rmax) == int(cent[d]['rmax_digits'])
                  and rmax.bit_length() == int(cent[d]['rmax_bits']),
                  'orders rmax size (%d,%d) d=%d' % (m, s, d))
            check(int(cent[d]['min_residue']) == mn,
                  'orders min residue (%d,%d) d=%d' % (m, s, d))
            if mn <= rmax:
                ok = False
        if ok:
            all_die += 1
            excluded += 1
            check(ent['reason'] == 'all_admissible_orders_die_by_size',
                  'orders reason all_die (%d,%d)' % (m, s))
            uniq[(m, s)] = 'all_die'
    check(excluded == 215, 'all 215 survivor entries excluded')
    check((no_order, all_die) == (47, 168),
          'mechanism counts (47 no-order + 168 all-order-die, 215 entries)')
    cnt = orders['counts']
    n_rec = cnt.get('excluded_records', cnt.get('survivors_total'))
    no_rec = cnt.get('no_admissible_order_records', cnt.get('excluded_no_admissible_order'))
    die_rec = cnt.get('all_orders_die_records', cnt.get('excluded_all_orders_by_size'))
    check(n_rec in (214, 215) and no_rec == 47 and die_rec == 168
          and cnt.get('open_records', cnt.get('open')) == 0,
          'orders certificate counts (schema %r)' % sorted(cnt)[:6])
    # distinct-prime counts (the duplicate (17,827) is in all_die, so 47 + 167 = 214)
    uniq_no = sum(1 for v in uniq.values() if v == 'no_order')
    uniq_die = sum(1 for v in uniq.values() if v == 'all_die')
    check(uniq_no == 47 and uniq_die == 167, 'distinct-prime mechanism counts 47 + 167 = 214')
    # the documented key (17,827)
    kc = load(K3 / 'certs' / 'Emitter856Key17827.json')
    qk = 2 * 17 * 3 ** 827 - 1
    check(int(kc['q']) == qk and qk == 34 * 3 ** 827 - 1, 'key cert q = 34*3^827-1')
    check(list(map(int, kc['admissible_orders'])) == [7], 'key admissible order set {7}')
    check(len(kc['six_order7_residues']) == 6
          and all(int(v) > int(kc['rmax_order7']) for v in kc['six_order7_residues']),
          'key six order-7 residues all above rmax')
    check(kc['all_six_residues_above_rmax'] is True, 'key flag')
    print('  key (17,827): admissible orders {7}; 6 residues above the size bound', flush=True)
    print('PASS  A4 all survivor entries excluded (%d residues enumerated); E3 window m<=1001 '
          'fully covered' % tot_res, flush=True)

    # ---- (3,6) residual numbers ----
    print('PART B: (3,6) residual domain numbers', flush=True)
    check((3 ** 7 - 1) // 2 == 1093, 'sigma(3^6)=1093')
    check((1093 ** 3 - 1) // 1092 == 3 * 398581, 'sigma(1093^2)=3*398581')
    check((1093 ** 157 - 1) % (1092 * 2035349) == 0, '2035349 | sigma(1093^156)')
    res = load(B36 / 'Residuals.json')
    tax150 = load(B36 / 'Local-150-8-45-Tax.json')
    tax256 = load(B36 / 'Local-256-6-80-Tax.json')
    outer156 = load(B36 / 'Outer156.json')
    c150 = sorted((int(j), int(i), int(a)) for j, rs in tax150.items() for i, a in rs)
    c256 = sorted((int(j), int(i), int(a)) for j, rs in tax256.items() for i, a in rs)
    c156 = sorted((int(i), int(j)) for i, j in outer156)
    check(len(c150) == 804 and len(set(c150)) == 804, '(3,6) B2-150 alpha=1 cells 804')
    check(len(c256) == 1207 and len(set(c256)) == 1207, '(3,6) B256 alpha=1 cells 1207')
    check(len(c156) == 2450 and len(set(c156)) == 2450, '(3,6) B156 alpha=1 cells 2450')
    check(c150 == sorted((int(b), int(a), int(c)) for a, b, c in res['150_remaining_ija']),
          '804 cells equal frozen Residuals.json')
    check(sorted((j, a) for j, i, a in c256)
          == sorted((int(a), int(b)) for a, b in res['256_remaining_ja']), '1207 cells equal frozen')
    check(c156 == sorted((int(a), int(b)) for a, b in res['156_remaining_ij']),
          '2450 cells equal frozen')
    check(min(c[0] for c in c150) == 39 and max(c[0] for c in c150) == 106, '150 j range')
    check(min(c[0] for c in c256) == 23 and max(c[0] for c in c256) == 196, '256 j range')
    check(min(c[1] for c in c156) == 20 and max(c[1] for c in c156) == 45, '156 j range')
    check(len(tax150) == 68 and len(tax256) == 174, 'tax depth counts 68/174')
    for h, npair, ceil in ((102, 13, 265), (108, 6, 253)):
        late = load(B36 / ('LateHeights-%d.json' % h))
        hi = load(B36 / ('HighTwo-%d.json' % h))
        pairs = [(int(a), int(q)) for a, qs in late.items() for q in qs]
        check(len(pairs) == npair and all(a % 4 == 1 for a, q in pairs),
              'high-alpha exact pairs h=%d' % h)
        check(max(a for a, q in pairs) == ceil, 'high-alpha ceiling h=%d' % h)
        check(hi['unbounded_small_exponent_ceiling'] == 225, 'alpha unbounded ceiling 225')
    # grid cardinalities 1224 and 1296 (2 x j-range x 6)
    check(2 * 102 * 6 == 1224 and 2 * 108 * 6 == 1296, 'alpha=1 grid cardinalities 1224/1296')
    cert36 = load(K3 / 'Residual36.json')
    check(cert36['residual']['B2-150_alpha1_cells']['count'] == 804, 'cert 804')
    check(cert36['residual']['B256_alpha1_cells']['count'] == 1207, 'cert 1207')
    check(cert36['residual']['B156_alpha1_cells']['count'] == 2450, 'cert 2450')
    check(cert36['open_domain']['B2-102']['alpha_1_cells']['count'] == 1224, 'cert 1224')
    check(cert36['open_domain']['B2-108']['alpha_1_cells']['count'] == 1296, 'cert 1296')
    for name, rows, xd, dd in (
            ('B2-102', ((3, 6), (1093, 2), (398581, 102)), 581, 572),
            ('B2-108', ((3, 6), (1093, 2), (398581, 108)), 614, 605),
            ('B2-150', ((3, 6), (1093, 2), (398581, 150)), 850, 841),
            ('B156', ((3, 6), (1093, 156), (2035349, 46)), 768, 758),
            ('B256', ((3, 6), (1093, 256)), 781, 778)):
        Xb = 1
        for p_, h in rows:
            Xb *= p_ ** h
        S = 1
        for p_, h in rows:
            S *= ((p_ ** (h + 1) - 1) // (p_ - 1)) // (1 + h % 2)
        Dv = S // gcd(Xb, S)
        check(digits(Xb) == xd and digits(Dv) == dd, '(3,6) %s X/D digits' % name)
        check(isqrt(Dv) ** 2 != Dv, '(3,6) %s D nonsquare' % name)
    print('PASS  B (3,6): 804/1207/2450 cells, grids 1224/1296, ranges and X/D digits', flush=True)

    # ---- (3,12) branch numbers ----
    print('PART C: (3,12) A/B/C branch numbers', flush=True)
    check((3 ** 13 - 1) // 2 == 797161 and is_prime_trial(797161), 'sigma(3^12)=797161 prime')
    check((797161 ** 2 - 1) // 797160 == 2 * 398581 and is_prime_trial(398581),
          'sigma(797161)=2*398581 with 398581 prime')
    cert312 = load(K3 / 'Residual312.json')
    br = cert312['branches']
    for name, rows, xd, dd, dem in (
            ('A', ((3, 12), (797161, 1), (398581, 102)), 583, 572, 101),
            ('B', ((3, 12), (797161, 1), (398581, 108)), 617, 605, 107),
            ('C', ((3, 12), (797161, 96)), 573, 567, 95)):
        Xb = 1
        for p_, h in rows:
            Xb *= p_ ** h
        if name in ('A', 'B'):
            Pv = 398581
            Dv = (Pv ** (rows[2][1] + 1) - 1) // (Pv - 1)
        else:
            Pv = 797161
            Dv = (Pv ** 97 - 1) // (Pv - 1)
        check(digits(Xb) == xd and digits(Dv) == dd, '(3,12) %s X/D digits' % name)
        check(isqrt(Dv) ** 2 != Dv, '(3,12) %s D nonsquare' % name)
        check(int(br[name]['X_digits']) == xd and int(br[name]['D_digits']) == dd
              and int(br[name]['demand_target']) == dem, '(3,12) %s cert fields' % name)
        if name == 'C':
            check(isqrt(Xb) ** 2 == Xb, '(3,12) C X is a square')
    gaps = cert312['gaps']
    check(gaps['A']['b_free_bound_floor10'] == 1709
          and gaps['A']['b_free_gap_digits'] == 2400 - 1709, '(3,12) A V floor 1709')
    check(gaps['B']['b_free_bound_floor10'] == 1809
          and gaps['B']['b_free_gap_digits'] == 2400 - 1809, '(3,12) B V floor 1809')
    check(gaps['C']['conditional_V_floor10'] == 1693
          and gaps['C']['conditional_V_gap_digits'] == 2400 - 1693, '(3,12) C V floor 1693')
    # note: the V floors themselves come from the frozen price machine (not re-derived here);
    # the recorded floor/gap arithmetic is internally consistent and matches the package.
    print('PASS  C (3,12): A/B/C X/D digits, demands, square check, V floor arithmetic', flush=True)

    print('\nKEYS3 RECOMPUTATION (independent):')
    print('  (3,856): declared E3 external alpha=1 window m<=1001 fully accounted;'
          ' 215 survivor entries (214 distinct, (17,827) duplicated across the two frozen'
          ' lists) each excluded by the primitive-emitter size/residue argument.')
    print('  (3,6): 804/1207/2450 frozen cells + grids 1224/1296 verified;'
          ' (3,12): A/B/C branch digit demands and V-floor arithmetic verified.')
    print('  Boundary: m>1001, internal Euler, alpha>=3 are outside the declared window'
          ' (package states this; not touched by this verification).')
    if FAIL:
        print('RESULT: FAIL (%d failed checks); first: %s' % (len(FAIL), FAIL[0]))
        return 1
    print('RESULT: PASS (independent Keys3 verification)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
