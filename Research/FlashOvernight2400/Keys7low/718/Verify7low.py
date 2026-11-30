"""Offline stdlib verifier for the Keys7low (7,18) package.

    python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys7low/Verify7low.py
    python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys7low/Verify7low.py --full

Stages:
  A. Exact first-pivot domain: frozen packet Low18 (p=7,e=18,pivot=4534166740403, 30 closed
     first values) + frozen Gemini results entry ((7,18) excludes h=66) + the 13 remaining
     first values.
  B. D(h) factorizations: recompute D(h)=nonsupport(odd sigma(7^18 P^h), 7P) exactly; check the
     recorded factorization multiplies to D; prove each recorded factor prime (deterministic
     64-bit Miller-Rabin, or replay the frozen ECPP chain down to a 64-bit prime); for the
     incomplete h give an explicit Miller-Rabin compositeness witness for the residual cofactor.
  C. New first-value exclusions: replay every certs/Closed718_h*.json forest with the frozen
     Compose.validate_forest, Compose.Forest.lower and PivotCheck.exact_leaf, all node primes
     certified, and require both bounds > 10^2400.
  D. Honest residual: every still-open first value carries a validated forest whose frozen
     lower bound is strictly below 10^2400 (recorded bits re-derived, never asserted closed).

--full additionally replays the frozen Night2400/VerifyFibers.py on Low18.  The Gemini entry is
checked structurally in stage A; its ReviewVerify.py currently aborts on a pinned sha256 of the
submitted verifier that no longer matches the working tree (hash-pin drift outside this package,
recorded in Summary.json boundaries), so it is not chained into this verifier.
"""
import gzip
import json
import subprocess
import sys
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[2] / 'Research'
sys.path.insert(0, str(R / 'Session20261126'))
sys.path.insert(0, str(R / 'Nov25/Compose'))
sys.path.insert(0, str(R / 'NightSevenForest/Release'))
from Compose import State, Forest, validate_forest  # noqa: E402
from PivotCheck import exact_leaf, floor10  # noqa: E402
import PrimeCheck as pc  # noqa: E402

B = 10 ** 2400
E, P = 18, 4534166740403
OPEN = [2, 4, 6, 8, 12, 22, 28, 30, 36, 40, 42, 46, 58]
PY = [sys.executable, '-I', '-S', '-B', '-X', 'int_max_str_digits=0']
FAILED = []


def check(cond, msg):
    if not cond:
        FAILED.append(msg)
        raise AssertionError(msg)


def load(p, gz=False):
    p = Path(p)
    b = p.read_bytes()
    if gz:
        b = gzip.decompress(b)
    return json.loads(b)


def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[:2] = b'\0\0'
    for p in range(2, int(n ** 0.5) + 1):
        if s[p]:
            s[p * p::p] = b'\0' * ((n - p * p) // p + 1)
    return [p for p in range(2, n + 1) if s[p]]


PS = primes_upto(10 ** 6)


def sig(z, h):
    return (z ** (h + 1) - 1) // (z - 1)


def nonsupport(x, U):
    g = gcd(x, U)
    while g != 1:
        x //= g
        g = gcd(x, U)
    return x


def mr_witness(n):
    """Return a Miller-Rabin compositeness witness for odd n>1, or None if n is a 64-bit prime
    (false is impossible for real primes)."""
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % a == 0:
            return None if n == a else 'small divisor %d' % a
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return 'miller-rabin base %d' % a
    return None


def prime_proof(q, ecpp):
    """Deterministic primality: 64-bit MR, or replay a frozen ECPP chain to a 64-bit prime."""
    if q < 2 ** 64:
        return pc.prime64(q)
    rows = ecpp.get(str(q))
    if rows is None:
        return False
    cur = q
    for row in rows:
        if row[0] != cur:
            return False
        cur = pc.level(*row)
    return pc.prime64(cur)


def stage_domain():
    print('[A] (7,18) exact first-pivot domain', flush=True)
    pkt = load(R / 'FinalNight2400/LowSeven/Low18.json.gz', gz=True)
    check(pkt['p'] == 7 and pkt['e'] == E and pkt['pivot'] == P, 'Low18 identity')
    check(len(pkt['cases']) == 30, 'frozen closed first values')
    gem = load(R / 'GeminiFrontier/November28/Results.json')
    entry = next(e for e in gem['Entries'] if e['Key'] == [7, 18])
    check(int(entry['Pivot']) == P and entry['Excluded'] == [66], 'Gemini h=66 exclusion')
    check(entry['Remaining'] == OPEN, 'Gemini remaining first values')
    check(len(entry['Remaining']) == 13, 'remaining count')
    return pkt


def stage_factorizations():
    print('[B] D(h) exact factorizations', flush=True)
    ecpp = dict(load(HERE / 'certs' / 'ecpp718_subset.json.gz', gz=True))
    newp = HERE / 'certs' / 'ecpp718_new.json'
    if newp.exists():
        ecpp.update(load(newp))
    fact = load(HERE / 'certs' / 'Residual718.json')
    for h in OPEN:
        rec = fact['rows'][str(h)]
        s = State([(7, E), (P, h)])
        D = s.D
        check(rec['D_bits'] == D.bit_length() and rec['D_digits'] == len(str(D)),
              'D recomputation h=%d' % h)
        prod_ = 1
        for qs, c in rec['factors']:
            q = int(qs)
            check(prime_proof(q, ecpp), 'factor not proved prime h=%d q=%s' % (h, str(q)[:12]))
            prod_ *= q ** int(c)
        if rec['residual'] is None:
            check(prod_ == D, 'complete factorization h=%d' % h)
            check(rec['complete'] is True, 'complete flag h=%d' % h)
        else:
            rem = int(rec['residual'])
            check(prod_ * rem == D, 'partial factorization product h=%d' % h)
            check(rec['complete'] is False and len(str(rem)) == rec['residual_digits'],
                  'partial flags h=%d' % h)
            w = mr_witness(rem)
            check(w is not None, 'residual is composite (witness) h=%d' % h)
            print('    h=%2d D=%4d bits complete=%-5s residual %d digits (%s)' % (
                h, D.bit_length(), rec['complete'], len(str(rem)), w[:26]), flush=True)
    print('    complete D factorizations:', [h for h in OPEN
                                             if fact['rows'][str(h)]['complete']], flush=True)


def load_closed():
    out = {}
    for p in sorted(HERE.glob('certs/Closed718_h*.json')):
        rec = load(p)
        out[int(rec['h'])] = rec
    return out


def stage_closed(closed):
    print('[C] new first-value exclusions', flush=True)
    if not closed:
        print('    none recorded', flush=True)
        return
    for h, rec in sorted(closed.items()):
        s = State([(7, E), (P, h)])
        roots = [int(q) for q in rec['roots']]
        owners = [(int(q), int(z)) for q, z in rec['owners']]
        ecpp = rec.get('ecpp', {})
        validate_forest(s, roots, owners, rec['head'],
                        lambda q: prime_proof(q, ecpp))
        v1 = Forest(s, roots, owners, rec['head']).lower()[0]
        v2 = exact_leaf([(7, E), (P, h)], roots, owners, rec['head'])
        check(v1.bit_length() == rec['bound_compose_bits'] and
              v2.bit_length() == rec['bound_exact_leaf_bits'], 'closed bound mismatch h=%d' % h)
        check(min(v1, v2) > B, 'closed bound not above B h=%d' % h)
        print('    h=%2d EXCLUDED: Compose.Forest %d bits, exact_leaf %d bits (floor %d)' % (
            h, v1.bit_length(), v2.bit_length(), floor10(min(v1, v2))), flush=True)


def stage_open(closed):
    print('[D] honest residual first values', flush=True)
    fact = load(HERE / 'certs' / 'Residual718.json')
    ecpp = dict(load(HERE / 'certs' / 'ecpp718_subset.json.gz', gz=True))
    newp = HERE / 'certs' / 'ecpp718_new.json'
    if newp.exists():
        ecpp.update(load(newp))
    remaining = []
    for h in OPEN:
        if h in closed:
            continue
        remaining.append(h)
        rec = fact['rows'][str(h)].get('best_forest')
        check(rec is not None, 'open h=%d lacks a best forest record' % h)
        s = State([(7, E), (P, h)])
        roots = [int(q) for q in rec['roots']]
        owners = [(int(q), int(z)) for q, z in rec['owners']]
        validate_forest(s, roots, owners, rec['head'], lambda q: prime_proof(q, ecpp))
        v1 = Forest(s, roots, owners, rec['head']).lower()[0]
        v2 = exact_leaf([(7, E), (P, h)], roots, owners, rec['head'])
        check(v1.bit_length() == rec['bound_compose_bits'] and
              v2.bit_length() == rec['bound_exact_leaf_bits'], 'open bound mismatch h=%d' % h)
        check(min(v1, v2) < B, 'open h=%d not honestly below B' % h)
        print('    h=%2d OPEN: best certified forest %d bits (gap %d bits to B)' % (
            h, min(v1, v2).bit_length(), B.bit_length() - min(v1, v2).bit_length()), flush=True)
    covered = 30 + 1 + len(closed)
    print('    coverage: 44 = 30 frozen forests + 1 Gemini h=66 + %d new + %d open -> %s' % (
        len(closed), len(remaining),
        'PROVED_FULL_KEY' if covered + len(remaining) == 44 and not remaining else 'NON_CLOSED'),
        flush=True)
    check(covered + len(remaining) == 44, 'domain partition')
    return remaining


def stage_full():
    print('[--full] replay frozen verifiers', flush=True)
    jobs = [
        ('Night2400/VerifyFibers.py Low18',
         [str(R / 'Night2400' / 'VerifyFibers.py'),
          str(R / 'FinalNight2400' / 'LowSeven' / 'Low18.json.gz')]),
    ]
    for name, cmd in jobs:
        proc = subprocess.run(PY + cmd, cwd=str(R), capture_output=True, text=True)
        tail = ((proc.stdout or '').strip().splitlines() or [''])[-1]
        check(proc.returncode == 0, 'frozen verifier failed: ' + name)
        print('    PASS %-46s %s' % (name, tail[:90]), flush=True)


def main():
    assert __debug__, 'run without -O'
    stage_domain()
    stage_factorizations()
    closed = load_closed()
    stage_closed(closed)
    stage_open(closed)
    if '--full' in sys.argv:
        stage_full()
    print('KEYS7LOW VERIFY: PASS')
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except AssertionError as exc:
        sys.stderr.write('KEYS7LOW VERIFY: FAIL :: %s\n' % exc)
        raise SystemExit(1)
