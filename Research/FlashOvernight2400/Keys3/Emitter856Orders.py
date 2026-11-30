"""Builder of the (3,856) E3 emitter-order exclusion certificates.

Frozen inputs (read-only):
  Research/AstraFinalAfternoon2400/Overnight3856/CertificateM1M5M17.json
  Research/AstraFinalAfternoon2400/Overnight3856/CertificateMLe1001.json
Theory cited (read-only, replayed by Verify3.py):
  Research/AstraFinalAfternoon2400/Three/Proof856.md  (primitive source + ordinary 3-tariff)
  Research/AstraFinalAfternoon2400/Three/Root856.py   (primitive() finite check, tariff())

For each survivor (m,s), q = 2*m*3**s-1, the emitter of q is a primitive ordinary component:
ord_q(r) = f+1 = d, f even, 3 |/ d, d | q-1, and it supplies no 3-unit.  The k = 856-s
three-units not supplied by q come from other ordinary components, so with the tariff M[k]

    r^(d-1) <= cap = B // (3**856 * q * M[k]),   r >= 5.

For every admissible d (odd, 3 |/ d, d | q-1, 3 <= d <= 1+floor(log_5 cap)) we enumerate the
phi(d) canonical residues of exact order d modulo q.  In all 215 frozen survivor *records*
(214 distinct primes: (17,827) is listed in both the required and the optional certificate) every
residue exceeds floor(cap^(1/(d-1))), so no emitting component can exist.  The builder writes

  certs/Emitter856Orders.json       per-survivor summary (q, cap bounds, admissible d, per-d
                                    min residue / residue hash / size bound, verdict)
  certs/Emitter856Residues.json.gz  every canonical residue class (explicit, gzipped JSON)
  certs/Emitter856Key17827.json     the full detail of the required-scope survivor (17,827)

stdlib only, exact integers, no probable prime used as an exclusion.
"""
import gzip
import hashlib
import json
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CERT = ROOT / 'Research/AstraFinalAfternoon2400/Overnight3856'
B = 10 ** 2400
E = 856
X = 3 ** E
BAN = (7, 11, 13, 19, 31)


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
    """Frozen ordinary 3-unit tariff of Proof856/Root856: M[j] lower-bounds the product of any
    set of ordinary components that supplies j three-units."""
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


def floorlog(n, base):
    e, p = 0, 1
    while p * base <= n:
        p *= base
        e += 1
    return e


def order_d_element(q, d):
    fs = factor_small(d)
    assert d > 1 and (q - 1) % d == 0
    for a in range(2, 100000):
        if gcd(a, q) != 1:
            continue
        b = pow(a, (q - 1) // d, q)
        if b == 1:
            continue
        if all(pow(b, d // p, q) != 1 for p in fs):
            assert pow(b, d, q) == 1
            return b
    raise AssertionError('no order element found')


def residues_of_order(q, d):
    """The phi(d) canonical residues (in [2,q)) of exact multiplicative order d modulo q."""
    b = order_d_element(q, d)
    out = []
    x = 1
    for k in range(1, d):
        x = x * b % q
        if gcd(k, d) == 1:
            out.append(x)
    assert len(out) == sum(1 for k in range(1, d) if gcd(k, d) == 1)
    assert all(2 <= v < q for v in out) and len(set(out)) == len(out)
    return b, out


def hash_residues(res):
    h = hashlib.sha256()
    for v in res:
        h.update(str(v).encode())
        h.update(b',')
    return h.hexdigest()


def analyse(m, s, A, M):
    q = 2 * m * 3 ** s - 1
    k = E - s
    assert k >= 0 and q % 4 == 1
    cap = B // (X * q * M[k])
    dmax = 1 + floorlog(cap, 5)
    adm = [d for d in range(3, dmax + 1, 2) if d % 3 and (q - 1) % d == 0]
    rec = {'m': m, 's': s, 'k': k, 'q': str(q), 'q_digits': len(str(q)),
           'q_bits': q.bit_length(), 'cap_digits': len(str(cap)),
           'cap_bits': cap.bit_length(), 'd_max': dmax, 'admissible': adm, 'orders': []}
    reason = 'no_admissible_order' if not adm else None
    detail = {}
    for d in adm:
        rmax = iroot(cap, d - 1)
        b, res = residues_of_order(q, d)
        detail[d] = res
        mn = min(res)
        assert rmax < q, (m, s, d, 'range beyond q')
        if mn <= rmax:
            # a possible emitter: report it (never silently excluded)
            in_range = [v for v in res if 5 <= v <= rmax and v not in BAN and v != 3]
            rec['orders'].append({'d': d, 'phi': len(res), 'rmax_digits': len(str(rmax)),
                                  'rmax_bits': rmax.bit_length(),
                                  'min_residue': str(mn), 'min_residue_bits': mn.bit_length(),
                                  'sha256': hash_residues(res),
                                  'reason': 'POSSIBLE_EMITTER',
                                  'in_range': [str(v) for v in in_range]})
            reason = 'possible_emitter'
        else:
            rec['orders'].append({'d': d, 'phi': len(res), 'rmax_digits': len(str(rmax)),
                                  'rmax_bits': rmax.bit_length(),
                                  'min_residue': str(mn), 'min_residue_bits': mn.bit_length(),
                                  'sha256': hash_residues(res),
                                  'reason': 'all_residues_above_size_bound'})
    rec['reason'] = reason or 'all_admissible_orders_die_by_size'
    rec['status'] = 'EXCLUDED' if reason is None else ('OPEN' if reason == 'possible_emitter' else 'EXCLUDED')
    return rec, detail


def load_survivors():
    out = []
    req_p = CERT / 'CertificateM1M5M17.json'
    opt_p = CERT / 'CertificateMLe1001.json'
    req = json.loads(req_p.read_text(encoding='utf-8'))
    for row in req['survivors']:
        out.append((row['m'], row['s'], 'required'))
    opt = json.loads(opt_p.read_text(encoding='utf-8'))
    for row in opt['survivors']:
        out.append((row['m'], row['s'], 'optional'))
    return out, {'CertificateM1M5M17.json': hashlib.sha256(req_p.read_bytes()).hexdigest(),
                 'CertificateMLe1001.json': hashlib.sha256(opt_p.read_bytes()).hexdigest()}


def main():
    A = (3 ** 857 - 1) // 2
    M = tariff()
    survivors, digests = load_survivors()
    rows = []
    all_detail = {}
    residue_records = 0
    residue_distinct = 0
    for m, s, scope in sorted(survivors):
        rec, detail = analyse(m, s, A, M)
        rec['scope'] = scope
        rows.append(rec)
        rec_res = sum(len(res) for res in detail.values())
        residue_records += rec_res
        if '%d,%d' % (m, s) not in all_detail:
            residue_distinct += rec_res
        all_detail['%d,%d' % (m, s)] = {str(d): [str(v) for v in res] for d, res in detail.items()}
        if rec['status'] != 'EXCLUDED':
            print('NOT EXCLUDED (m,s)=%s reason=%s' % ((m, s), rec['reason']), flush=True)
    from collections import Counter
    counts = Counter(r['status'] for r in rows)
    reasons = Counter(r['reason'] for r in rows)
    distinct_pairs = {(r['m'], r['s']) for r in rows}
    distinct_excluded = {(r['m'], r['s']) for r in rows if r['status'] == 'EXCLUDED'}
    distinct_no_order = {(r['m'], r['s']) for r in rows if r['reason'] == 'no_admissible_order'}
    distinct_all_die = {(r['m'], r['s']) for r in rows
                        if r['reason'] == 'all_admissible_orders_die_by_size'}
    print('survivor records', len(rows), 'distinct primes', len(distinct_pairs),
          'status', dict(counts), 'reasons', dict(reasons))
    cert = {
        'statement': ('For every prime Euler-prime candidate q = 2*m*3**s-1 of the frozen E3 '
                      '(external Euler, alpha=1) survivor lists (m in {1,5,17} required; odd '
                      'm <= 1001, gcd(m,6)=1 optional), no primitive ordinary component can emit '
                      'q; hence each is excluded as an Euler prime of an odd perfect N <= 10**2400 '
                      'with 3**856 || N, 7,11,13,19,31 not dividing N.'),
        'scope': {'domain': 'E3: Euler prime external (q does not divide sigma(3**856)), alpha = 1',
                  'window': '680 <= s = v3(q+1) <= 856 (complete E3 window)',
                  'multipliers': 'm in {1,5,17} (required) and odd m <= 1001, gcd(m,6)=1 (optional)',
                  'boundary': ('Only this declared window is excluded. m > 1001, internal Euler '
                               '(q | sigma(3**856)), alpha >= 3 and non-alpha=1 Euler exponents '
                               'remain open; the exact key (3,856) stays NON_CLOSED.')},
        'inputs': digests,
        'tariff': {'definition': 'Proof856.md ordinary 3-unit tariff',
                   'M_k_digits': {str(r['k']): len(str(M[r['k']])) for r in rows}},
        'B': '10**2400', 'X': '3**856',
        'counts': {
            'survivor_records': len(rows),
            'distinct_primes': len(distinct_pairs),
            'duplicate_records': len(rows) - len(distinct_pairs),
            'required_survivors': sum(1 for r in rows if r['scope'] == 'required'),
            'optional_survivors': sum(1 for r in rows if r['scope'] == 'optional'),
            'excluded_records': sum(1 for r in rows if r['status'] == 'EXCLUDED'),
            'excluded_distinct_primes': len(distinct_excluded),
            'open_records': sum(1 for r in rows if r['status'] != 'EXCLUDED'),
            'no_admissible_order_records': sum(
                1 for r in rows if r['reason'] == 'no_admissible_order'),
            'no_admissible_order_distinct': len(distinct_no_order),
            'all_orders_die_records': sum(
                1 for r in rows if r['reason'] == 'all_admissible_orders_die_by_size'),
            'all_orders_die_distinct': len(distinct_all_die),
            'residue_count_records': residue_records,
            'residue_count_distinct': residue_distinct,
            'residue_count_note': ('sum of phi(d) over the 215 survivor records is 131484; the '
                                   'duplicate pair (17,827) contributes 6 order-7 residues twice, '
                                   'so the 214 distinct primes carry 131478 canonical residues'),
            'duplicate_pair': [17, 827],
            'duplicate_note': ('(17,827) is a survivor in both the required (m in {1,5,17}) and '
                               'the optional (m <= 1001) frozen certificates, so it contributes '
                               '2 records but 1 distinct prime; rows are excluded twice, counting '
                               'distinct primes gives 47 + 167 = 214.')},
        'rows': rows}
    (HERE / 'certs').mkdir(exist_ok=True)
    (HERE / 'certs' / 'Emitter856Orders.json').write_text(
        json.dumps(cert, separators=(',', ':')), encoding='utf-8')
    raw = gzip.compress(json.dumps(all_detail, separators=(',', ':')).encode(), 9, mtime=0)
    (HERE / 'certs' / 'Emitter856Residues.json.gz').write_bytes(raw)
    # full detail for the required-scope survivor
    key = [r for r in rows if (r['m'], r['s']) == (17, 827)]
    assert key
    qkey = 2 * 17 * 3 ** 827 - 1
    cap = B // (X * qkey * M[E - 827])
    rmax7 = iroot(cap, 6)
    b, res = residues_of_order(qkey, 7)
    keycert = {
        'target': 'required-scope survivor (m,s) = (17,827)',
        'q': str(qkey), 'q_digits': len(str(qkey)), 'q_bits': qkey.bit_length(),
        'k': 29, 'cap': str(cap), 'cap_digits': len(str(cap)), 'cap_bits': cap.bit_length(),
        'd_max': 1 + floorlog(cap, 5), 'admissible_orders': [7],
        'order7_element_b': str(b),
        'six_order7_residues': [str(v) for v in res],
        'six_order7_residue_bits': [v.bit_length() for v in res],
        'rmax_order7': str(rmax7), 'rmax_order7_digits': len(str(rmax7)),
        'rmax_order7_bits': rmax7.bit_length(),
        'all_six_residues_above_rmax': all(v > rmax7 for v in res),
        'reason': ('the unique ordinary component emitting q would need ord_q(r) = f+1 = 7, but '
                   'every order-7 residue mod q is a ~396-digit integer while the necessary size '
                   'bound forces r <= rmax (266 digits); no emitter exists'),
        'note': ('m is at most 1001 in the declared optional scope; m > 1001 is NOT excluded here.')}
    (HERE / 'certs' / 'Emitter856Key17827.json').write_text(
        json.dumps(keycert, separators=(',', ':')), encoding='utf-8')
    print('key (17,827): admissible orders', keycert['admissible_orders'],
          'all six residues above rmax =', keycert['all_six_residues_above_rmax'])
    print('wrote certs/Emitter856Orders.json, certs/Emitter856Residues.json.gz, '
          'certs/Emitter856Key17827.json')


if __name__ == '__main__':
    main()
