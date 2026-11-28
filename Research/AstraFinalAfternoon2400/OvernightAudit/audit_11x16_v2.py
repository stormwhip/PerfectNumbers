"""Independent audit of the REVISED (11,16) v2 packet (task-25, auditor root19-222).

Re-derives from the frozen definitions: pivot, first-pivot domain, frozen coverage arithmetic,
the corrected external-Euler i-branch (Q(i), alpha=1 / alpha>=5, boundaries), the weight-two
loss factor F by the audited (11,48) enumeration semantics, retraction accuracy, and the residual
map.  Applicant builder code is not read; the applicant verifier is run separately as a
cross-check only.  stdlib only.
Run: python -I -S -B -X int_max_str_digits=0 audit_11x16_v2.py
"""
import gzip
import hashlib
import json
import sys
from fractions import Fraction
from functools import cache
from math import gcd, isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EL = ROOT/'Research/AstraFinalAfternoon2400/ElevenThirteen'
PK = ROOT/'Research/AstraFinalAfternoon2400/Overnight11-16'
B = 10**2400
P, E = 11, 16
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)
BANS = (19, 7)
SMALL = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71,
         73, 79, 83, 89, 97)
checks = [0]
findings = []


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


def rho(n):
    if n % 2 == 0:
        return 2
    for c in (1, 2, 3, 5, 7, 11, 13, 17):
        x = y = 2
        for _ in range(200000):
            x = (x*x+c) % n
            y = (y*y+c) % n
            y = (y*y+c) % n
            g = gcd(abs(x-y), n)
            if 1 < g < n:
                return g
        if g == n:
            continue
    return None


def factor(n):
    out = {}
    d = 2
    while d*d <= n and d < 10**7:
        while n % d == 0:
            out[d] = out.get(d, 0)+1
            n //= d
        d += 1
    stack = [n] if n > 1 else []
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if mr64(m):
            out[m] = out.get(m, 0)+1
            continue
        f = rho(m)
        if f is None:
            raise ValueError('factorisation failed')
        stack.extend([f, m//f])
    return dict(sorted(out.items()))


def sig(q, h):
    return (q**(h+1)-1)//(q-1)


def floor10_int(n):
    return len(str(n))-1


def floor10_frac(fr):
    return floor10_int(fr.numerator//fr.denominator)


def ge_pow(r, e, num):
    """exact r**e >= num, cheap when bit lengths decide."""
    if e <= 0:
        return 1 >= num
    br, bn = r.bit_length(), num.bit_length()
    if e*(br-1) >= bn:
        return True
    if e*br <= bn-1:
        return False
    return r**e >= num


# --------------------------------------------------------------------------
def main():
    cert = json.loads((PK/'certificate_11x16.json').read_bytes())

    # A. frozen hashes
    for rel, digest in cert['frozen_inputs'].items():
        raw = (ROOT/'Research/AstraFinalAfternoon2400'/rel).read_bytes()
        need(hashlib.sha256(raw).hexdigest() == digest, 'frozen hash '+rel)
    print('PASS frozen input hashes (%d files)' % len(cert['frozen_inputs']), flush=True)

    # B. pivot
    T = sig(P, E)
    need(T == 50544702849929377 == int(cert['scope']['forced_first_pivot']), 't = sigma(11^16)')
    need(T < 2**64 and mr64(T), 't prime by deterministic 64-bit MR (<2^64)')
    need(T % 4 == 1, 't = 1 mod 4')
    fac = factor(T-1)
    need(fac == {2: 5, 3: 1, 11: 1, 17: 1, 61: 1, 7321: 1, 6304673: 1}, 't-1 factorisation')
    certfac = sorted((p, e) for p, e, w in cert['t_pratt']['T_minus_1_factors'])
    need(certfac == sorted(fac.items()), 't-1 factorisation matches certificate record')
    need(all(mr64(p) for p in fac), 't-1 factors prime')
    odd_divs = [d for d in range(3, 5101, 2) if (T-1) % d == 0]
    orders = tuple(odd_divs)
    need(orders == (3, 11, 17, 33, 51, 61, 183, 187, 561, 671, 1037, 2013, 3111),
         'odd order domain')
    print('PASS pivot t=50544702849929377 prime, t=1 mod 4; 13 odd orders', flush=True)

    # C. loss factor F by the audited (11,48) exact-depth enumeration semantics
    def primitive_root():
        primes = list(fac)
        for g in range(2, 1000):
            if all(pow(g, (T-1)//q, T) != 1 for q in primes):
                return g
        raise ValueError('no primitive root')

    def lifts(order):
        x = pow(primitive_root(), (T-1)//order, T)
        # exact order check (x has order `order`)
        oprimes = [q for q in factor(order)]
        assert all(pow(x, order//q, T) != 1 for q in oprimes)
        roots = [pow(x, j, T) for j in range(1, order) if gcd(j, order) == 1]
        table = []
        m = T
        bound_d = T**(2*maxd//(order-1)+1)   # bounds are nondecreasing in level
        for level in range(1, maxd+1):
            table.append(tuple(roots))
            # representatives never decrease when lifted, and bounds never exceed
            # bound_d, so roots above bound_d can never pass any later size filter.
            roots = [z + m*(((-(pow(z, order, m*T)-1)//m) * pow(order*pow(z, order-1, T), -1, T)) % T)
                     for z in roots if z <= bound_d]
            m *= T
        return tuple(table)

    def loss(d):
        U = {}
        for o in orders:
            for j, zs in enumerate(lifts(o), 1):
                m = T**j
                num = m*m
                bound = T**(2*j//(o-1)+1)
                for r in zs:
                    if not (3 <= r <= bound) or r % 2 == 0 or r in (*BANS, P, T):
                        continue
                    if any(r % s == 0 and r not in (s, s*s) for s in SMALL):
                        continue
                    if ge_pow(r, o-1, num):
                        continue
                    if pow(r, o, m*T) == 1:
                        continue
                    y = isqrt(r)
                    if y*y != r and pow(2, r-1, r) != 1:
                        continue
                    U[r] = max(U.get(r, Fraction(1)), Fraction(num, r**(o-1)))
        return prod_frac(U.values()), U

    def prod_frac(vals):
        F = Fraction(1)
        for v in vals:
            F *= v
        return F

    myF = {}
    for f in (52, 60):
        global maxd
        maxd = f-1
        F, U = loss(maxd)
        myF[f] = F
        x = cert['price_ibranch'][str(f)]
        need(F == Fraction(int(x['F'][0]), int(x['F'][1])), 'f=%d: F matches certificate' % f)
        need(sorted(str(r) for r in U) == x['loss_candidates'],
             'f=%d: deficit candidate list matches certificate' % f)
        print('PASS f=%d: independent loss enumeration F=%s, candidates %r'
              % (f, F, sorted(U)), flush=True)
    need(myF[52] == Fraction(T*T, 11**32) == myF[60], 'F = t^2/11^32 for d=51 and d=59')

    # D. corrected external-Euler i-branch
    need(sig(P, E) == T and sig(T, 52) % T == 1 and sig(T, 60) % T == 1,
         'all t-supply at f=52/60 is external (sigma(t^f) = 1 mod t)')
    need(5**3433 < B < 5**3434, 'alpha <= 3433')
    need((3433+1)//2 < T, '(alpha+1)/2 <= 1717 < t so e = i')
    expected = {52: (51, 11, 12), 60: (59, 35, 36)}
    for f in (52, 60):
        d, last_closed, first_open = expected[f]
        x = cert['price_ibranch'][str(f)]
        need(x['d'] == d, 'f=%d d' % f)
        need(Fraction(int(x['F'][0]), int(x['F'][1])) == myF[f], 'f=%d cert F' % f)
        Fl = myF[f]
        closed1, floors1, closed5 = [], {}, []
        for i in range(0, d+1):
            Q = max(5, 2*T**i - 1)
            need(Q % 4 == 1, 'Q(i)=1 mod 4')
            if i >= 1:
                need((Q+1) % T**i == 0 and Q == 2*T**i - 1, 'Q(i)=-1 mod t^i, minimal')
            LB1 = Fraction(P**E * T**f * Q * T**(2*(d-i)), 1)/Fl
            floors1[str(i)] = floor10_frac(LB1)
            if LB1 > B:
                closed1.append(i)
            LB5 = Fraction(P**E * T**f * Q**5 * T**(2*(d-i)), 1)/Fl
            if LB5 > B:
                closed5.append(i)
            # alpha>=5 explanation: Euler base alone dominates the i=0 slice
            need(Q**5 > T**(2*i), 'f=%d i=%d: Q^5 > t^(2i)' % (f, i))
        need(closed1 == list(range(0, last_closed+1)), 'f=%d alpha=1 closed set' % f)
        need(closed1 == x['alpha1_closed_i'], 'f=%d alpha=1 closed list matches cert' % f)
        need(list(range(first_open, d+1)) == x['alpha1_open_i'], 'f=%d open i range' % f)
        need(floors1 == x['alpha1_floors'], 'f=%d floors match cert' % f)
        need(closed5 == list(range(0, d+1)) == x['alpha_ge5_closed_i'],
             'f=%d alpha>=5 excludes all i' % f)
        need(x['alpha_ge5_open_i'] == [], 'f=%d alpha>=5 open empty' % f)
        need(all(floors1[str(i)] >= 2400 for i in closed1), 'f=%d closed floors >=2400' % f)
        need(all(floors1[str(i)] < 2400 for i in range(first_open, d+1)),
             'f=%d open floors <2400' % f)
        need(closed1[-1] == last_closed and (last_closed+2) not in closed1,
             'f=%d boundary strict' % f)
        print('PASS f=%d: alpha=1 closed i<=%d (floor %d), OPEN i in [%d,%d]; '
              'alpha>=5 all i closed; boundary strict'
              % (f, last_closed, floors1[str(last_closed)], first_open, d), flush=True)

    # E. retraction accuracy
    need(cert['price_closed'] == [], 'price_closed empty')
    need('RETRACTED' in cert['price_retraction']['status'] and
         sorted(cert['price_retraction']['old_claim_data']['price_closed']) == [52, 60],
         'retraction record')
    need(sorted(cert['residual_16_retracted']) ==
         [1, 2, 4, 6, 8, 12, 16, 18, 22, 24, 28, 30, 36, 40, 42, 46], 'residual_16 record')
    need(sorted(set(cert['residual_18']) - set(cert['residual_16_retracted'])) == [52, 60],
         'residual_18 = residual_16 + {52,60}')
    # the v1 fixed-Euler floors (no Q factor) and the corrected i=0 slices
    v1 = {}
    corr0 = {}
    for f in (52, 60):
        d = f-1
        fixed = Fraction(P**E * T**f * T**(2*d), 1)/myF[f]
        v1[f] = floor10_frac(fixed)
        corr0[f] = floor10_frac(fixed*5)
    need(v1 == {52: 2588, 60: 2989}, 'v1 fixed-Euler floors 2588/2989')
    need(corr0 == {52: 2589, 60: 2990}, 'corrected i=0 slices 2589/2990')
    cert0 = {f: cert['price_ibranch'][str(f)]['alpha1_floors']['0'] for f in (52, 60)}
    need(cert0 == corr0, 'certificate i=0 floors = corrected Q(0)=5 slices')
    if v1 != corr0:
        findings.append(
            'retraction wording: RETRACTION.md says the v1 floors 2588/2989 "are exactly the '
            'i=0 (Q(0)=5) slices"; the corrected i=0 slices are 2589/2990 (the v1 expression is '
            'the Q-less fixed-Euler form, i.e. Q=1). Status/scope are correct; fix the parenthetical.')
    print('PASS retraction status; NOTE v1 floors %r vs corrected i=0 %r (prose issue flagged)'
          % (v1, corr0), flush=True)

    # F. domain, frozen coverage and residual map (independent re-implementation)
    def trim(n, p):
        while n % p == 0:
            n //= p
        return n

    def legal_prefix(rows):
        names = dict(rows)
        if len(names) != len(rows) or any(q in BANS for q in names):
            return False
        if sum(f % 2 for f in names.values()) > 1:
            return False
        if any(f % 2 and f % 4 != 1 or f % 2 and q % 4 != 1 for q, f in names.items()):
            return False
        x = 1
        s = 1
        for q, f in names.items():
            x *= q**f
            s *= sig(q, f)
        if gcd(s, 19*7) != 1 or s > 2*x:
            return False
        sd = s//(s & -s)
        d = sd
        for q, f in names.items():
            if sd % q**(f+1) == 0:
                return False
            d = trim(d, q)
        return x*d <= B

    def val(n, q):
        v = 0
        while n % q == 0:
            n //= q
            v += 1
        return v

    a = sig(P, E)
    need(a == T and a % T == 0, 'sigma(11^16)=t')
    c = val(a, T)
    x = P**E*(a//T**c)
    raw = c
    r = x*T**c
    live, rejected = [], []
    while r <= B:
        (live if legal_prefix(((P, E), (T, raw))) else rejected).append(raw)
        raw += 1
        r *= T
    need(raw == 143 and len(live) == 47 and len(rejected) == 95, 'domain 47 live / tail 143 / 95 rejected')
    need(live == cert['domain']['live'], 'domain live list matches certificate')
    need(P**E * T**142 <= B < P**E * T**143, 'strict adjacent size tail')
    print('PASS first-pivot domain: 47 live, raw tail 143, 95 rejected', flush=True)

    fcov = json.loads((EL/'ForestCoverage.json').read_bytes())['11:16']
    accepted = sorted(fcov['accepted'])
    need(accepted == cert['accepted_25'], 'accepted 25 list matches frozen coverage')
    nested = {10, 13, 25, 26}
    need(sorted(nested) == cert['nested_covered'], 'nested set')
    need(set(accepted) <= set(live) and nested <= set(live), 'covered inside domain')
    covered = set(accepted) | nested
    residual = [f for f in live if f not in covered]
    need(residual == [1, 2, 4, 6, 8, 12, 16, 18, 22, 24, 28, 30, 36, 40, 42, 46, 52, 60]
         == cert['residual_18'], 'residual 18 recovered from domain')
    need(sorted(set(fcov['remaining']) - nested) == residual and
         len(fcov['remaining']) == 22, 'frozen residual 22 - nested 4 == 18')
    need(len(covered) == 29 and len(live) == 47 and len(covered)+len(residual) == 47,
         '29/47 covered + 18 residual')
    need(cert['scope']['covered_first_fibers'] == 29 and cert['scope']['residual_count'] == 18,
         'scope counts')
    print('PASS coverage: 25 accepted + 4 nested = 29 of 47; residual 18 exact', flush=True)

    # G. no remaining overclaim / vacuous checks
    need('NOT closed' in cert['scope']['key_status'] or 'NOT' in cert['scope']['key_status'],
         'scope says key not closed')
    need(all(f in cert['residual_18'] for f in (52, 60)), '52,60 in residual (open)')
    need('RETRACTED' in cert['price_retraction']['status'], 'retraction status')
    vt = (PK/'REPORT.md').read_text(encoding='utf8')
    rt = (PK/'RETRACTION.md').read_text(encoding='utf8')
    need('f = 52 and f = 60 are **NOT closed**' in vt or 'NOT closed' in vt,
         'REPORT states 52/60 not closed')
    need('RETRACTED' in rt and 'NOT closed' in rt, 'RETRACTION states not closed')
    vcode = (PK/'verify11x16.py').read_text(encoding='utf8')
    # one known non-graded check pattern (pre-existing, also flagged by auditor-one):
    # the Seal25 strict bound is an assert inside seal25_price, not a CK.check
    need(vcode.count('CK.check(True') == 1 and 'assert lb > B' in vcode,
         'Seal25 non-graded-check pattern is backed by an assert')
    if vcode.count('CK.check(True') == 1:
        findings.append(
            'non-graded check (pre-existing): verify11x16.py line ~874 uses CK.check(True) at the '
            'Seal25 priced terminal; the strict bound is enforced by "assert lb > B" inside '
            'seal25_price (would exit non-zero), so acceptance is not vacuous, but that terminal '
            'is not counted as a graded check.')
    need(vcode.count('alpha >= 5') >= 1 and 'alpha1_closed_i' in vcode and
         'alpha_ge5_closed_i' in vcode, 'verifier has both Euler branches')
    # A6 section label still says residual 16 while iterating the 18 residual exponents
    need('frozen-evidence obstruction for the residual 16' in vcode,
         'A6 label found')
    if 'residual 16' in vcode and 'residual_18' in vcode:
        findings.append(
            'stale label: verify11x16.py section A6 is titled "obstruction for the residual 16" '
            'but iterates the full 18-element residual list (the certificate and REPORT state 18; '
            'the historical residual_16_retracted record is correct). Cosmetic only.')
    print('PASS no remaining overclaim: price_closed empty, 52/60 in residual, scope states NOT closed', flush=True)

    for f_ in findings:
        print('FINDING:', f_, flush=True)
    print('AUDIT PASS (%d independent checks); %d finding(s)' % (checks[0], len(findings)), flush=True)


maxd = 0
if __name__ == '__main__':
    main()
