"""Decisive emitter-order test for the frozen (3,856) E3 survivor list.

Survivor (m,s): q = 2*m*3**s - 1 is a prime Euler-prime candidate in the E3 domain
(external Euler prime, alpha = 1, v3(q+1) = s, 680 <= s <= 856, gcd(m,6)=1).

Frozen theory (Research/AstraFinalAfternoon2400/Three/Proof856.md, machine-checked by
Root856.py primitive(); replayed locally): the unique ordinary component r^f || N that
emits q (q | sigma(r^f), f even) is PRIMITIVE:

    ord_q(r) = f+1 =: d,   f even,  3 does not divide d,   d | q-1,
    this component supplies no 3-unit.

The k = 856-s three-units are therefore supplied by *other* ordinary components, whose
product is at least the frozen tariff M[k]; together with 3^856, q and r^f these are
pairwise coprime divisors of N, hence

    r^(d-1) = r^f <= cap := B // (3**856 * q * M[k]),      r >= 5.

If cap^(1/(d-1)) < q then any r > q already violates the bound, so the emitter must be one
of the phi(d) canonical residues x in [2,q) with ord_q(x) = d; representatives x + t*q,
t >= 1, are impossible.  We enumerate those residues exactly, keep only 5 <= x <= cap^(1/(d-1))
outside the forbidden roots and certify each remaining candidate composite (small divisor or
Miller-Rabin witness).  If all admissible orders die, the survivor is an EXCLUDED Euler-prime
branch.  If some order range still extends beyond q (only possible for d = 5) the survivor is
reported unresolved, never excluded.

stdlib only; exact integers; no probable-prime is used as an exclusion.
"""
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
MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[:2] = b'\0\0'
    for p in range(2, int(n ** 0.5) + 1):
        if s[p]:
            s[p * p::p] = b'\0' * ((n - p * p) // p + 1)
    return [p for p in range(2, n + 1) if s[p]]


SMALL = primes_upto(2000)


def geom(r, h):
    return (r ** (h + 1) - 1) // (r - 1)


def tariff():
    """Frozen (3,856) ordinary 3-unit tariff: M[j] = lower bound on the mass of any set of
    ordinary components supplying j three-units (Proof856.md, Root856.tariff)."""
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


def mr_composite_witness(r):
    """Rigorous compositeness certificate for odd r>1, or None."""
    if r < 2:
        return 'unit'
    for p in SMALL:
        if r % p == 0:
            return 'divisor %d' % p if r != p else None
    m = r - 1
    s2 = 0
    while m % 2 == 0:
        m //= 2
        s2 += 1
    for a in MR_BASES:
        if a % r == 0:
            continue
        x = pow(a, m, r)
        if x == 1 or x == r - 1:
            continue
        for _ in range(s2 - 1):
            x = x * x % r
            if x == r - 1:
                break
        else:
            return 'miller-rabin base %d' % a
    return None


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


def classify(m, s, A, M):
    q = 2 * m * 3 ** s - 1
    k = E - s
    assert k >= 0 and q % 4 == 1
    cap = B // (X * q * M[k])
    dmax = 1 + floorlog(cap, 5)
    adm = []
    d = 3
    while d <= dmax:
        if d % 3 and (q - 1) % d == 0:
            adm.append(d)
        d += 2
    rec = {'m': m, 's': s, 'k': k, 'q': str(q), 'q_digits': len(str(q)),
           'cap_digits': len(str(cap)), 'd_max': dmax, 'admissible': adm,
           'orders': [], 'status': None}
    if not adm:
        rec['status'] = 'EXCLUDED_no_order'
        return rec
    unresolved = False
    live_all = []
    for d in adm:
        rmax = iroot(cap, d - 1)
        if rmax >= q:
            # Only d = 5 can reach here; the class becomes r0 + t*q and is not enumerated.
            unresolved = True
            rec['orders'].append({'d': d, 'rmax_digits': len(str(rmax)),
                                  'note': 'size range extends beyond q'})
            continue
        b = order_d_element(q, d)
        kept = []
        live = []
        x = 1
        for kk in range(1, d):
            x = x * b % q
            if gcd(kk, d) != 1:
                continue
            r0 = x
            if not (5 <= r0 <= rmax) or r0 in BAN or r0 == 3:
                continue
            w = mr_composite_witness(r0)
            entry = {'k': kk, 'r': str(r0), 'digits': len(str(r0))}
            if w is None:
                entry['role'] = 'interior' if A % r0 == 0 else 'exterior'
                live.append(entry)
            else:
                entry['composite'] = w
            kept.append(entry)
        rec['orders'].append({'d': d, 'rmax_digits': len(str(rmax)),
                              'in_range': len(kept), 'live': live})
        live_all.extend(live)
    if live_all:
        rec['status'] = 'OPEN'
        rec['live'] = live_all
    elif unresolved:
        rec['status'] = 'UNRESOLVED_d5'
    else:
        rec['status'] = 'EXCLUDED_all_orders'
    return rec


def load_survivors():
    out = []
    req = json.loads((CERT / 'CertificateM1M5M17.json').read_text(encoding='utf-8'))
    for row in req['survivors']:
        out.append((row['m'], row['s'], 'required'))
    opt = json.loads((CERT / 'CertificateMLe1001.json').read_text(encoding='utf-8'))
    for row in opt['survivors']:
        out.append((row['m'], row['s'], 'optional'))
    return out


def main():
    A = (3 ** 857 - 1) // 2
    M = tariff()
    rows = []
    for m, s, scope in sorted(load_survivors()):
        rec = classify(m, s, A, M)
        rec['scope'] = scope
        rows.append(rec)
        if rec['status'] != 'EXCLUDED_all_orders':
            print('(m,s)=%s %-8s %s admissible=%s' %
                  ((m, s), scope, rec['status'], rec['admissible']), flush=True)
        for o in rec['orders']:
            for z in o.get('live', []):
                print('    OPEN d=%d r=%s digits=%d role=%s' %
                      (o['d'], z['r'], z['digits'], z['role']), flush=True)
    from collections import Counter
    c = Counter(r['status'] for r in rows)
    print('SUMMARY', dict(c))
    cert = {'statement': 'primitive emitter-order test on frozen (3,856) E3 survivors',
            'inputs': {'CertificateM1M5M17.json': 'frozen survivor list (m in {1,5,17})',
                       'CertificateMLe1001.json': 'frozen survivor list (m <= 1001)',
                       'Proof856.md': 'primitive-source theorem + tariff',
                       'Root856.py': 'primitive() finite check replayed'},
            'B': '10**2400', 'X': '3**856', 'counts': dict(c), 'rows': rows}
    out = HERE / 'certs' / 'Emitter856Orders.json'
    out.write_text(json.dumps(cert, separators=(',', ':')), encoding='utf-8')
    print('wrote', out)


if __name__ == '__main__':
    main()
