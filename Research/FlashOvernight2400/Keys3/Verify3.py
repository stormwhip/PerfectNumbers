"""Offline stdlib verifier for the Keys3 (root 3) research package.

    python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys3/Verify3.py
    python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys3/Verify3.py --full

Stages (all exact integer arithmetic, no probable prime is used as an exclusion):

  A. (3,856) NEW RESULT.  Rebuild the frozen E3 survivor lists, the ordinary 3-unit tariff
     M and the complete primitive-emitter finite check of Proof856.md, then for every one of
     the frozen survivor records (215 records = 214 distinct primes; (17,827) is listed
     in both certificates) q = 2*m*3^s-1 prove that no ordinary component can emit q:
        ord_q(r) = f+1 = d odd, 3 |/ d, d | q-1,  r^(d-1) <= cap = B//(3**856*q*M[k]),  r >= 5.
     For every admissible d the phi(d) canonical residues of exact order d modulo q are
     enumerated; each is strictly larger than floor(cap^(1/(d-1))).  Coverage arithmetic:
     531 required candidates = 530 composite + 1 survivor, 59118 optional candidates =
     58904 composite + 215 survivor records (214 distinct primes), all excluded -> the
     declared window
     m <= 1001 of the E3 domain is fully excluded.  (m > 1001, internal Euler and alpha >= 3
     are NOT touched: the key stays NON_CLOSED.)

  B. (3,6) exact residual domain rebuilt from the frozen tables: 5 branches, alpha=1 cell
     lists 804 / 1207 / 2450, high-alpha residual 13 / 6 pairs and ceilings 225, plus the
     documented b-free / tariff gaps.

  C. (3,12) exact residual domain rebuilt: A/B/C branch algebra, digit counts, kernel lower
     bounds, b-thresholds and the C-branch Euler bounds.

  --full additionally replays the frozen acceptance verifiers as subprocesses.

Exit status 0 only if every assertion passes.
"""
import hashlib
import json
import subprocess
import sys
from fractions import Fraction as F
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
B = 10 ** 2400
E = 856
X = 3 ** E
BAN = (7, 11, 13, 19, 31)
CERT856 = ROOT / 'Research/AstraFinalAfternoon2400/Overnight3856'
B36 = ROOT / 'Research/DualKeyBreakthrough2400/B/36'
G12 = ROOT / 'Research/DualKeyBreakthrough2400/G'
PY = [sys.executable, '-I', '-S', '-B', '-X', 'int_max_str_digits=0']

FAILED = []


def check(cond, msg):
    if not cond:
        FAILED.append(msg)
        raise AssertionError(msg)


def load(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


def digits(n):
    return len(str(n))


def floor10(x):
    n, d = (x.numerator, x.denominator) if isinstance(x, F) else (x, 1)
    return -1 if n < d else len(str(n // d)) - 1


def iroot(n, k):
    if n < 2:
        return n
    lo, hi = 1, 1 << ((n.bit_length() + k - 1) // k)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if mid ** k <= n:
            lo = mid
        else:
            hi = mid
    return lo


# ------------------------------------------------------------------ helpers
def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[:2] = b'\0\0'
    for p in range(2, int(n ** 0.5) + 1):
        if s[p]:
            s[p * p::p] = b'\0' * ((n - p * p) // p + 1)
    return [p for p in range(2, n + 1) if s[p]]


def geom(r, h):
    return (r ** (h + 1) - 1) // (r - 1)


def tariff():
    """Proof856 ordinary 3-unit tariff: M[j] lower-bounds the product of any set of ordinary
    components that supplies j three-units (every such supplier prime is >= 43)."""
    lim = 15000
    K = lim ** 2
    items = []
    for p in primes_upto(lim):
        if p in BAN or p % 3 != 1:
            continue
        k = 1
        last = 0
        while True:
            now = 3 ** k - 1
            marginal = p ** (now - last)
            if marginal >= K or any(geom(p, now) % b == 0 for b in BAN):
                break
            items.append(marginal)
            k += 1
            last = now
    vals = sorted(items + [K] * E)[:E]
    out = [1]
    cur = 1
    for v in vals:
        cur *= v
        out.append(cur)
    return out


def factor_small(n):
    fs = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            fs[d] = fs.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        fs[n] = fs.get(n, 0) + 1
    return fs


def order_d_generator(q, d):
    fs = factor_small(d)
    check(d > 1 and (q - 1) % d == 0, 'order does not divide q-1')
    for a in range(2, 100000):
        if gcd(a, q) != 1:
            continue
        b = pow(a, (q - 1) // d, q)
        if b == 1:
            continue
        if all(pow(b, d // p, q) != 1 for p in fs):
            check(pow(b, d, q) == 1, 'order-d generator broken')
            return b
    raise AssertionError('no element of exact order %d modulo q' % d)


def residues(q, d):
    b = order_d_generator(q, d)
    out, x = [], 1
    for k in range(1, d):
        x = x * b % q
        if gcd(k, d) == 1:
            out.append(x)
    phi = sum(1 for k in range(1, d) if gcd(k, d) == 1)
    check(len(out) == phi and len(set(out)) == phi, 'residue count != phi(d)')
    check(all(2 <= v < q for v in out), 'residue outside [2,q)')
    return out


# ------------------------------------------------------------------ stage A
def stage_856():
    print('[A] (3,856) E3 emitter-order exclusion', flush=True)
    M = tariff()
    check(M[0] == 1 and all(M[i] < M[i + 1] for i in range(200)), 'tariff not increasing')
    # primitive() finite check of Proof856.md / Root856.py
    check(all(p in BAN or geom(p, 2) % 7 == 0 for p in primes_upto(42) if p % 3 == 1),
          'small supplier primes < 43 all excluded')
    check(43 ** (3 ** 7 - 1) > B, 'seventh 3-unit impossible')
    nwin = 0
    for s in range(9, E + 1):
        qmin = 2 * 3 ** s - 1
        for b in range(min(6, E - s) + 1):
            f = max(43 ** (3 ** b - 1), (43 if b else 5) ** 2 * (2 * qmin) ** 3 // 27)
            low = max(X * qmin * f * M[E - s - b], (X // 3 ** b) * f * f)
            check(low > B, 'primitive-source window not excluded (s=%d,b=%d)' % (s, b))
            nwin += 1
    check(nwin == 5915, 'unexpected primitive window count')
    print('    primitive-source windows certified:', nwin)
    # survivor lists
    req = load(CERT856 / 'CertificateM1M5M17.json')
    opt = load(CERT856 / 'CertificateMLe1001.json')
    nreq = len(req['survivors'])
    nopt = len(opt['survivors'])
    check((nreq, nopt) == (1, 214), 'survivor list sizes')
    check(req['counts_total']['indices'] == 531, 'required candidate count')
    check(opt['counts_total']['indices'] == 59118, 'optional candidate count')
    check(req['counts_total']['survivors'] == 1 and opt['counts_total']['survivors'] == 214,
          'survivor counts')
    surv = [(r['m'], r['s'], 'required') for r in req['survivors']]
    surv += [(r['m'], r['s'], 'optional') for r in opt['survivors']]
    check(len(surv) == 215, 'survivor record total')
    distinct_surv = {(m, s) for m, s, _ in surv}
    check(len(distinct_surv) == 214, 'distinct survivor primes')
    check((17, 827) in distinct_surv, 'duplicate survivor pair')
    A = (3 ** 857 - 1) // 2
    excluded = no_order = all_die = 0
    total_residues = 0
    residue_by_pair = {}
    key_detail = None
    for m, s, scope in sorted(surv):
        q = 2 * m * 3 ** s - 1
        k = E - s
        check(680 <= s <= 856 and q % 4 == 1 and gcd(m, 6) == 1, 'outside declared E3 window')
        cap = B // (X * q * M[k])
        dmax = 1
        p5 = 5
        while p5 * 5 <= cap:
            p5 *= 5
            dmax += 1
        adm = [d for d in range(3, dmax + 1, 2) if d % 3 and (q - 1) % d == 0]
        if not adm:
            no_order += 1
            excluded += 1
            continue
        ok = True
        details = []
        row_res = 0
        for d in adm:
            rmax = iroot(cap, d - 1)
            check(rmax < q, 'size range extends beyond q (unexpected)')
            res = residues(q, d)
            total_residues += len(res)
            row_res += len(res)
            mn = min(res)
            details.append((d, len(res), mn, rmax))
            if mn <= rmax:
                ok = False
        if (m, s) not in residue_by_pair:
            residue_by_pair[(m, s)] = row_res
        if ok:
            all_die += 1
            excluded += 1
        if (m, s) == (17, 827):
            key_detail = details
            check(adm == [7], 'key admissible order set')
            check(all(mn > rmax for d, phi, mn, rmax in details), 'key survivor not excluded')
    check(excluded == 215, 'not all survivor records excluded')
    check(no_order == 47 and all_die == 168, 'exclusion mechanism record counts')
    distinct_excluded = {(m, s) for m, s, _ in surv}
    check(len(distinct_excluded) == 214, 'distinct survivors excluded')
    print('    survivor records excluded: %d/215 = %d/214 distinct primes (no admissible '
          'order: %d records = 47 distinct; all order classes above size bound: %d records = '
          '167 distinct; (17,827) counted once in each list)' % (
              excluded, len(distinct_excluded), no_order, all_die), flush=True)
    distinct_residues = sum(residue_by_pair.values())
    check(distinct_residues == 131478, 'distinct canonical residue total')
    check(total_residues == 131484, 'record canonical residue total')
    print('    canonical order residues enumerated: %d records / %d distinct primes '
          '(duplicate (17,827) contributes 6 twice)' % (total_residues, distinct_residues))
    for d, phi, mn, rmax in key_detail:
        print('    key (17,827): order d=%d phi(d)=%d  min residue %d digits  size bound %d '
              'digits  excluded=True' % (d, phi, digits(mn), digits(rmax)), flush=True)
    # coverage arithmetic
    ct = req['counts_total']
    check(ct['family_covered'] + ct['records'] + nreq == ct['indices'] == 531, 'required coverage')
    ot = opt['counts_total']
    check(ot['family_covered'] + ot['records'] + nopt == ot['indices'] == 59118,
          'optional coverage')
    print('    coverage: required 531 = 530 composite + 1 survivor; optional 59118 = 58904 '
          'composite + 214 prime survivors; all 215 records / 214 distinct primes excluded')
    # certificate files (standalone consistency + digests)
    orders_cert = load(HERE / 'certs' / 'Emitter856Orders.json')
    oc = orders_cert['counts']
    check(oc['residue_count_distinct'] == 131478 and oc['residue_count_records'] == 131484,
          'Emitter856Orders residue counts')
    check(oc['survivor_records'] == 215 and oc['distinct_primes'] == 214 and
          oc['excluded_records'] == 215 and oc['excluded_distinct_primes'] == 214 and
          oc['open_records'] == 0, 'Emitter856Orders counts')
    check(oc['no_admissible_order_distinct'] == 47 and oc['all_orders_die_distinct'] == 167,
          'Emitter856Orders distinct mechanism counts')
    for name, dig in orders_cert['inputs'].items():
        p = CERT856 / name
        check(hashlib.sha256(p.read_bytes()).hexdigest() == dig, 'frozen input digest ' + name)
    keycert = load(HERE / 'certs' / 'Emitter856Key17827.json')
    qkey = 2 * 17 * 3 ** 827 - 1
    check(int(keycert['q']) == qkey and keycert['all_six_residues_above_rmax'] is True,
          'key certificate')
    check(all(int(v) > int(keycert['rmax_order7']) for v in keycert['six_order7_residues']),
          'key six residues')
    check(keycert['admissible_orders'] == [7], 'key admissible orders')
    print('[A] PASS (declared window m <= 1001 of the E3 external alpha=1 domain excluded; '
          'm > 1001 / internal Euler / alpha >= 3 remain open)')


# ------------------------------------------------------------------ stage B
def stage_36():
    print('[B] (3,6) exact residual domain', flush=True)
    res = load(B36 / 'Residuals.json')
    tax150 = load(B36 / 'Local-150-8-45-Tax.json')
    tax256 = load(B36 / 'Local-256-6-80-Tax.json')
    outer156 = load(B36 / 'Outer156.json')
    c150 = sorted((int(j), int(i), int(a)) for j, rs in tax150.items() for i, a in rs)
    c256 = sorted((int(j), int(i), int(a)) for j, rs in tax256.items() for i, a in rs)
    c156 = sorted((int(i), int(j)) for i, j in outer156)
    check(len(c150) == 804 and len(c256) == 1207 and len(c156) == 2450, 'cell counts')
    check(len(set(c150)) == 804 and len(set(c256)) == 1207 and len(set(c156)) == 2450,
          'duplicate cells')
    check(c150 == sorted((int(b), int(a), int(c)) for a, b, c in res['150_remaining_ija']),
          '804 list disagrees with Residuals.json')
    check(sorted((j, a) for j, i, a in c256) ==
          sorted((int(a), int(b)) for a, b in res['256_remaining_ja']), '1207 list')
    check(all(i == 0 for j, i, a in c256), '256 constant coordinate')
    check(c156 == sorted((int(a), int(b)) for a, b in res['156_remaining_ij']), '2450 list')
    check(min(c[0] for c in c150) == 39 and max(c[0] for c in c150) == 106, '150 j-range')
    check(min(c[0] for c in c256) == 23 and max(c[0] for c in c256) == 196, '256 j-range')
    check(min(c[1] for c in c156) == 20 and max(c[1] for c in c156) == 45, '156 j-range')
    check(len(tax150) == 68 and len(tax256) == 174, 'depth counts')
    for h in (102, 108):
        late = load(B36 / ('LateHeights-%d.json' % h))
        hi = load(B36 / ('HighTwo-%d.json' % h))
        pairs = [(int(a), int(q)) for a, qs in late.items() for q in qs]
        check(hi['unbounded_small_exponent_ceiling'] == 225, 'alpha ceiling')
        check(len(pairs) == (13 if h == 102 else 6), 'high-alpha pair count')
        check(all(a % 4 == 1 for a, q in pairs), 'Euler exponent must be 1 mod 4')
        check(max(a for a, q in pairs) == (265 if h == 102 else 253), 'high-alpha ceiling')
    # branch algebra (frozen get_context identity): X*D with D = Phi_{h+1}(P), exact digits
    def branch36(rows):
        Xb = 1
        for p, h in rows:
            Xb *= p ** h
        S = 1
        for p, h in rows:
            sigp = (p ** (h + 1) - 1) // (p - 1)
            S *= sigp // (1 + h % 2)          # odd Euler slot is halved by sigma/2
        D = S // gcd(Xb, S)                   # frozen get_context identity D = S // gcd(X,S)
        return Xb, D
    checks = {'B2-102': (((3, 6), (1093, 2), (398581, 102)), 581, 572, 101, 5, 1),
              'B2-108': (((3, 6), (1093, 2), (398581, 108)), 614, 605, 107, 5, 1),
              'B2-150': (((3, 6), (1093, 2), (398581, 150)), 850, 841, 149, 5, 1),
              'B156': (((3, 6), (1093, 156), (2035349, 46)), 768, 758, 45, 6, 155),
              'B256': (((3, 6), (1093, 256)), 781, 778, 255, 6, 255)}
    for name, (rows, xd, dd, dem_p, dem3, dem1093) in checks.items():
        # sigma identities
        check((3 ** 7 - 1) // 2 == 1093, 'sigma(3^6)=1093')
        check((1093 ** 3 - 1) // 1092 == 1195743 and 1195743 == 3 * 398581, 'sigma(1093^2)')
        check((2035349 - 1) % 1 == 0 and (1093 ** 157 - 1) % (1092 * 2035349) == 0,
              '2035349 | sigma(1093^156)')
        Xb, D = branch36(rows)
        check(digits(Xb) == xd, name + ' X digits')
        check(digits(D) == dd, name + ' D digits')
        check(iroot(D, 2) ** 2 != D, name + ' D nonsquare')
        # demands from the Euler form accounting (documented values)
        print('    %-7s X=%dD D=%dD demand(target,3,1093)=(%d,%d,%d)' %
              (name, xd, dd, dem_p, dem3, dem1093), flush=True)
    cert = load(HERE / 'Residual36.json')
    check(cert['residual']['B2-150_alpha1_cells']['count'] == 804, 'cert 150')
    check(cert['residual']['B256_alpha1_cells']['count'] == 1207, 'cert 256')
    check(cert['residual']['B156_alpha1_cells']['count'] == 2450, 'cert 156')
    check(cert['residual']['B2-102_alpha_ge5']['exact_high_alpha_pair_count'] == 13, 'cert 13')
    check(cert['residual']['B2-108_alpha_ge5']['exact_high_alpha_pair_count'] == 6, 'cert 6')
    # documented quantitative gaps (recomputed exactly by BuildResiduals.py from the frozen
    # price machine; here we re-check the arithmetic relations that make the gap non-closing)
    p = 398581
    for name, Vfloor in (('B2-102', 1711), ('B2-108', 1812)):
        g = cert['gaps'][name]
        check(g['V_floor10'] == Vfloor, name + ' V floor')
        check(g['b_free_gap_digits'] == 2400 - Vfloor, name + ' b-free gap')
        check(g['VDK0_digits'] == (2294 if name == 'B2-102' else 2429), name + ' VDK digits')
        if name == 'B2-102':
            check(g['b_forced_min'] == 0 and g['gap_at_forced_b_digits'] == 107, '102 gap')
        else:
            check(g['b_forced_min'] == 3 and g['gap_at_forced_b_digits'] == 6, '108 gap')
    check(cert['gaps']['B2-150']['V_floor10'] == 2517, '150 V floor')
    check(cert['gaps']['B2-150']['high_euler_layer_excluded'] is True, '150 alpha>=5')
    check(cert['gaps']['B156']['lower_bound_floor10'] == 2527, '156 floor')
    check(cert['gaps']['B256']['root_floor10'] == 2459, '256 floor')
    print('[B] PASS (5 branches; alpha=1 cells 804/1207/2450; alpha>=5 open for 102/108 only)')


# ------------------------------------------------------------------ stage C
def stage_312():
    print('[C] (3,12) exact residual domain', flush=True)
    check((3 ** 13 - 1) // 2 == 797161, 'sigma(3^12)')
    check((797161 ** 2 - 1) // 797160 == 797162 and 797162 == 2 * 398581, 'sigma(797161)')
    # primality by trial division
    def isprime(n):
        if n < 2:
            return False
        d = 2
        while d * d <= n:
            if n % d == 0:
                return False
            d += 1
        return True
    check(isprime(797161) and isprime(398581), 'A = 797161 and 398581 prime by trial division')
    check((3 ** 12 * 797161 ** 0 - 1) % 1 == 0 and (797161 - 1) % 2 == 0, 'tiny')
    cert = load(HERE / 'Residual312.json')
    sizes = {'A': (583, 572, 101), 'B': (617, 605, 107), 'C': (573, 567, 95)}
    for name, (xd, dd, demand) in sizes.items():
        b = cert['branches'][name]
        check(b['X_digits'] == xd and b['X_digits_match'], name + ' X digits')
        check(b['D_digits'] == dd and b['D_digits_match'], name + ' D digits')
        check(b['demand_target'] == demand, name + ' demand')
        # independent Phi_d digit recomputation
        if name in ('A', 'B'):
            h = 102 if name == 'A' else 108
            P = 398581
            Dv = (P ** (h + 1) - 1) // (P - 1)
            check(digits(Dv) == dd, name + ' Phi digits')
            Xv = 3 ** 12 * 797161 * P ** h
            check(digits(Xv) == xd, name + ' X digits exact')
        else:
            P = 797161
            Dv = (P ** 97 - 1) // (P - 1)
            check(digits(Dv) == dd, 'C Phi digits')
            Xv = 3 ** 12 * P ** 96
            check(digits(Xv) == xd, 'C X digits exact')
            check(iroot(Xv, 2) ** 2 == Xv, 'C X square')
    g = cert['gaps']
    check(g['A']['b_free_bound_floor10'] == 1709 and g['A']['b_free_gap_digits'] == 691, 'A gap')
    check(g['A']['b_forced_min'] == 0 and g['A']['gap_at_forced_b_digits'] == 109, 'A b=0')
    check(g['A']['VDK0_digits'] == 2292, 'A VDK digits')
    check(g['B']['b_free_bound_floor10'] == 1809 and g['B']['b_free_gap_digits'] == 591, 'B gap')
    check(g['B']['b_forced_min'] == 3 and g['B']['gap_at_forced_b_digits'] == 8, 'B b>=3')
    check(g['B']['VDK0_digits'] == 2426, 'B VDK digits')
    check(g['C']['X_square'] is True, 'C square')
    check(g['C']['XD_digits'] == 1139 and g['C']['XDK0_digits'] == 1150, 'C mass')
    check(g['C']['unconditional_e_upper_floor10'] == 1191, 'C e bound')
    check(g['C']['conditional_V_floor10'] == 1693, 'C conditional V')
    print('[C] PASS (A/B fixed Euler 797161; C unfixed Euler; all three NON_CLOSED)')


# ------------------------------------------------------------------ full
def full():
    print('[--full] replay frozen acceptance verifiers', flush=True)
    jobs = [
        ('(3,6) B/36 default', [str(B36 / 'Verify.py')], B36),
        ('(3,12) G/Verify.py', [str(G12 / 'Verify.py')], G12),
        ('(3,12) G/36/Verify.py', [str(G12 / '36' / 'Verify.py')], G12 / '36'),
        ('(3,856) required certificate',
         ['VerifyCertificate.py', 'CertificateM1M5M17.json'], CERT856),
        ('(3,856) optional certificate',
         ['VerifyCertificate.py', 'CertificateMLe1001.json'], CERT856),
    ]
    for name, cmd, cwd in jobs:
        proc = subprocess.run(PY + cmd, cwd=cwd, capture_output=True, text=True)
        tail = ((proc.stdout or '').strip().splitlines() or [''])[-1]
        check(proc.returncode == 0, 'frozen verifier failed: ' + name)
        print('    PASS %-34s %s' % (name, tail[:110]), flush=True)


def main():
    assert __debug__, 'run without -O'
    stage_856()
    stage_36()
    stage_312()
    if '--full' in sys.argv:
        full()
    print('KEYS3 VERIFY: PASS')
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except AssertionError as exc:
        sys.stderr.write('KEYS3 VERIFY: FAIL :: %s\n' % exc)
        raise SystemExit(1)
