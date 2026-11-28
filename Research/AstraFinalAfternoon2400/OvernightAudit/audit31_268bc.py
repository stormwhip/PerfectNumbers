"""Independent audit reimplementation for the (31,268) h=102 classification (task-19).

Auditor-side, stdlib only.  Rebuilds everything from the frozen definitions; the applicant's
builder scripts are not read or imported, and the applicant verifiers are only used as an
independent-artifact cross-check.  Run:
  python -I -S -B -X int_max_str_digits=0 audit31_268bc.py
Exit 0 iff every re-derived claim matches the certificates and the report.
"""
import gzip
import hashlib
import json
import sys
from math import gcd, isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RA = ROOT/'Research/AstraFinalAfternoon2400'
B = 10**2400
BANS = (5, 11, 23, 41, 53, 89)
checks = [0]


def need(c, msg):
    checks[0] += 1
    if not c:
        raise ValueError(msg)


def is_prime_td(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d*d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def primes_upto(n):
    out = []
    for p in range(3, n+1, 2):
        if is_prime_td(p):
            out.append(p)
    return out


def sig(q, h):
    return (q**(h+1)-1)//(q-1)


def factor_td(n):
    """complete trial-division factorisation of a <= 10^7 number."""
    f = {}
    d = 2
    while d*d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0)+1
            n //= d
        d += 1
    if n > 1:
        f[n] = f.get(n, 0)+1
    return f


def vp(n, p):
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def read(rel):
    return json.loads(gzip.decompress((ROOT/rel).read_bytes())) if rel.endswith('.gz') else json.loads((ROOT/rel).read_text())


def main():
    cert_b = read(str(RA/'Overnight31-268b/certificate_31_268b.json'))
    cert_c = read(str(RA/'Overnight31-268c/certificate_31_268c.json'))

    # ---------- A. frozen prefix ---------------------------------------------------------
    need(is_prime_td(31) and is_prime_td(3229), '31,3229 prime')
    S31 = sig(31, 268)                       # = Phi_269(31)
    need(S31 % 3229 == 0, '3229 | sigma(31^268)')
    A = S31//3229
    C = sig(3229, 102)                       # = Phi_103(3229)
    D = A*C
    X = 31**268 * 3229**102
    need(len(str(A)) == 397 and len(str(C)) == 358 and len(str(D)) == 755, 'block digit counts')
    need(gcd(X, D) == 1, 'gcd(X,D)=1')
    need(X*D > 10**1508, 'X*D > 10^1508')
    print('PASS prefix: A(397) C(358) D(755); gcd(X,D)=1; X*D>10^1508', flush=True)
    # full declared roughness: A, C have no prime factor <= 10^8 (sieve + trial division)
    LIM = 10**8
    bsieve = bytearray([1])*((LIM+1)//2)
    bsieve[0] = 0
    i = 3
    while i*i <= LIM:
        if bsieve[i//2]:
            st = i*i//2
            bsieve[st::i] = bytearray(len(range(st, len(bsieve), i)))
        i += 2
    small_primes = [2] + [2*i+1 for i in range(1, len(bsieve)) if bsieve[i]]
    need(len(small_primes) == 5761455, 'pi(1e8) count')
    need(all(A % p and C % p for p in small_primes), 'A or C has a prime factor <= 10^8')
    print('PASS A,C have no prime factor <= 10^8 (5,761,455 primes, full declared roughness)', flush=True)

    # ---------- B. candidate set S --------------------------------------------------------
    odd_primes = primes_upto(1700)
    need(len(odd_primes) + 1 == 266, 'pi(1700)=266')
    Pset = [p for p in odd_primes if p not in (7, 11, 19, 31)]
    need(len(Pset) == 261, '|P|=261')
    sources = [x for x in Pset if x % 3 == 2 and gcd(x*x+x+1, 7*19) == 1]
    need(len(sources) == 81, '81 admissible sources')
    extras = {}
    for x in sources:
        F = x*x+x+1
        need(len(str(F)) <= 7 and F < 1701**2, 'F(x) bound')
        fac = factor_td(F)
        big = [p for p in fac if p > 1700]
        need(len(big) <= 1, 'at most one prime factor > 1700 per F(x)')
        for p in big:
            need(P32 := is_prime_td(p), 'extra prime')
            extras.setdefault(p, []).append(x)
    S = sorted(set(Pset) | set(extras))
    need(len(extras) == 58 and len(S) == 319, '58 extras, |S|=319')
    need(3229 not in S and all(r not in S for r in (7, 11, 19, 31)), 'excluded primes removed')
    need(all(len(v) == 1 for v in extras.values()), 'unique source per extra')
    need(max(S) == 2507473, 'max candidate')
    for r in S:
        need(is_prime_td(r), 'candidate primality by complete trial division')
        need(A % r and C % r, 'candidate outside A,C')
    print('PASS candidate set: |P|=261, sources=81, extras=58, |S|=319; all prime/outside A,C', flush=True)

    # ---------- C. legal domains and paid-cost boundaries (r != 3) -------------------------
    bases = [r for r in S if r != 3]
    need(len(bases) == 318, '318 non-3 bases')

    def bmax_size(r):
        b = 0
        p = 1
        while p*r < B:
            p *= r
            b += 1
        return b - (b % 2)      # largest even b with r^b < B

    my_bmax = {}
    my_caps = {}
    n_legal = n_surv = 0
    removed_pairs = []
    nonmono = 0
    for r in bases:
        bm = bmax_size(r)
        my_bmax[r] = bm
        need(bm >= 4, 'legal domain nonempty')
        p = r**4
        prev_lb = None
        cap = None
        for b in range(4, bm+1, 2):
            s = sig(r, b)
            L = D * p * (X*s//gcd(X, s))
            n_legal += 1
            if L <= B:
                n_surv += 1
                cap = b
            else:
                removed_pairs.append((r, b))
            if prev_lb is not None and not (L > prev_lb):
                nonmono += 1
            prev_lb = L
            p *= r*r
        my_caps[r] = cap
    need(n_legal == 132796 and n_surv == 24187 and len(removed_pairs) == 108609, 'non-3 totals')
    print('PASS non-3 bases: legal %d, survivors %d, strict exclusions %d' %
          (n_legal, n_surv, len(removed_pairs)), flush=True)
    # strict boundary and the stronger direct statement: LB>B iff b>cap
    for r in bases:
        bm = my_bmax[r]
        p = r**4
        for b in range(4, bm+1, 2):
            s = sig(r, b)
            L = D * p * (X*s//gcd(X, s))
            if b <= my_caps[r]:
                need(L <= B, 'boundary: survivor bound exceeded at cap')
            else:
                need(L > B, 'boundary: excluded pair not strictly over B')
            p *= r*r
        need(my_caps[r] % 2 == 0 and my_caps[r] >= 4, 'cap parity')
        if my_caps[r] + 2 <= bm:
            sb = sig(r, my_caps[r]+2)
            need(D * r**(my_caps[r]+2) * (X*sb//gcd(X, sb)) > B, 'strict cap+2')
    print('PASS every legal pair: LB<=B exactly for b<=cap(r); strict cap+2 check', flush=True)
    # doc/verifier claim "LB is strictly increasing in b" is FALSE in general: count adjacent
    # violations and record a counterexample (the conclusion above is still exhaustive).
    viol = []
    for r in bases:
        bm = my_bmax[r]
        p = r**4
        prev = None
        for b in range(4, bm+1, 2):
            s = sig(r, b)
            L = D * p * (X*s//gcd(X, s))
            if prev is not None and not (L > prev[0]):
                viol.append((r, prev[1], b, L <= B, prev[0] <= B))
            prev = (L, b)
            p *= r*r
    need(max(my_caps.values()) == 634, 'max cap 634')
    print('NOTE monotonicity: %d adjacent (b,b+2) violations of strict increase; '
          'example %r; no legal pair crosses B (exhaustively checked above)'
          % (len(viol), viol[0] if viol else None), flush=True)
    # compare certificate tables
    cb_bmax = {int(k): v for k, v in cert_b['bmax_size'].items()}
    cb_caps = {int(k): v for k, v in cert_b['caps'].items()}
    need(cb_bmax == my_bmax and cb_caps == my_caps, 'certificate bmax/caps tables mismatch')
    print('PASS certificate bmax_size and caps tables identical to re-derivation', flush=True)

    # ---------- D. base 3 ----------------------------------------------------------------
    bm3 = bmax_size(3)          # 5030
    need(bm3 == 5030, 'bmax_size(3)')
    H4_legal = [h for h in range(4, 935, 2) if all((h+1) % q for q in BANS)]
    H4_dead = []
    H4_alive = []
    for h in H4_legal:
        L = D * 3**h * (X*sig(3, h)//gcd(X, sig(3, h)))
        (H4_alive if L <= B else H4_dead).append(h)
    need(len(H4_legal) == 306 and H4_dead == [932] and len(H4_alive) == 305, 'base-3 H4 domain')
    H3_legal = [h for h in H4_legal if (h+1) % 3]
    H3_alive = []
    for h in H3_legal:
        L = D * 3**h * (X*sig(3, h)//gcd(X, sig(3, h)))
        need(L <= B, 'H3 base-3 paid bound unexpectedly excludes h=%d' % h)
        H3_alive.append(h)
    need(len(H3_legal) == 205 and H3_alive == H3_legal, 'base-3 H3 domain')
    pos = [h for h in H3_alive if h <= 212]
    neg = [h for h in H3_alive if h > 212]
    need(len(pos) == 45 and len(neg) == 160, 'positive/negative split')
    cb_base3 = cert_b['base3']
    need(cb_base3['H4']['legal'] == H4_legal and cb_base3['H4']['alive'] == H4_alive
         and cb_base3['H4']['dead'] == H4_dead, 'certificate base-3 H4 lists')
    need(cb_base3['H3']['legal'] == H3_legal and cb_base3['H3']['alive'] == H3_alive, 'certificate base-3 H3 lists')
    need(cert_b['base3_positive_euler'] == pos, 'certificate positive-Euler list')
    print('PASS base 3: H4 306 legal / dead {932} / 305 alive; H3 205 alive (45 pos max h=%d, 160 neg)' % max(pos), flush=True)

    # ---------- E. totals and open map ----------------------------------------------------
    need(24187 + 305 == 24492 and 108609 + 1 == 108610, 'totals')
    t = cert_b['totals']
    need(t['non3_legal_pairs'] == 132796 and t['non3_survivor_pairs'] == 24187
         and t['non3_excluded_pairs'] == 108609 and t['base3_H4_legal'] == 306
         and t['base3_H4_alive'] == 305 and t['base3_H4_dead'] == [932]
         and t['base3_H3_legal'] == 205 and t['base3_H3_alive'] == 205
         and t['H4_survivor_pairs'] == 24492 and t['H3_survivor_pairs'] == 205
         and t['H3_positive_euler_alive'] == 45 and t['H3_negative_class_alive'] == 160, 'certificate totals')
    need(cert_b['groups'] == {'3': 1, '5-9': 1, '10-99': 18, '100-1700': 241,
                              '1701-9999': 16, '1e4-1e5': 18, '1e5-2.6e6': 24}, 'group counts')
    def group_of(r):
        for lo, hi, name in ((3, 3, '3'), (5, 9, '5-9'), (10, 99, '10-99'),
                             (100, 1700, '100-1700'), (1701, 9999, '1701-9999'),
                             (10**4, 10**5, '1e4-1e5'), (10**5, 2600000, '1e5-2.6e6')):
            if lo <= r <= hi:
                return name
        raise ValueError(r)
    my_groups = {}
    for r in S:
        g = group_of(r)
        my_groups[g] = my_groups.get(g, 0) + 1
    need(my_groups == cert_b['groups'], 'group membership counts')
    print('PASS totals and group membership counts', flush=True)

    # ---------- F. 268c: frozen reference, subsumption, conditional refinements -----------
    fr = cert_c['frozen_reference']
    rel = list(fr.keys())[0]
    got = hashlib.sha256((ROOT/'Research/AstraFinalAfternoon2400'/rel).read_bytes()).hexdigest()
    need(got == fr[rel], 'frozen reference certificate SHA')
    print('PASS frozen 268b certificate SHA-256 pinned by 268c', flush=True)

    survivors = []
    for r in bases:
        for b in range(4, my_caps[r]+1, 2):
            L = D * r**b * (X*sig(r, b)//gcd(X, sig(r, b)))
            survivors.append((r, b, L))
    for h in H4_alive:
        L = D * 3**h * (X*sig(3, h)//gcd(X, sig(3, h)))
        survivors.append((3, h, L))
    need(len(survivors) == 24492, 'survivor roster size')
    sub = 0
    for r, b, L in survivors:
        s = sig(r, b)
        # the fixed-row sigma products are already divisors of LB
        need(L % (3229*A*s) == 0, 'sigma31*r row not subsumed at (%d,%d)' % (r, b))
        need(L % (C*s) == 0, 'sigma3229*r row not subsumed at (%d,%d)' % (r, b))
        sub += 1
    need(sub == 24492, 'subsumption count')
    print('PASS O1/O2 subsumption: 3229*A*sigma(r^b) | LB and C*sigma(r^b) | LB on all 24,492 pairs', flush=True)

    def conditional(m):
        caps_new = {}
        removed_top = []          # pairs removed from the unconditional survivor set
        for r in bases:
            bm = my_bmax[r]
            cap = None
            for b in range(4, bm+1, 2):
                L = D * r**b * (X*sig(r, b)//gcd(X, sig(r, b)))
                if (L*m)//gcd(L, m) <= B:
                    cap = b
                elif b <= my_caps[r]:
                    removed_top.append([r, b])
            caps_new[r] = cap
        surv = sum((caps_new[r]-2)//2 for r in bases)
        removed_rows = [[r, my_caps[r], caps_new[r]] for r in bases if caps_new[r] != my_caps[r]]
        return caps_new, removed_top, removed_rows, surv

    for m, key, removed_n, non3_n, h4_n in ((81, 'A', 46, 24141, 24446), (117, 'B', 51, 24136, 24136)):
        caps_new, removed_top, removed_rows, non3_total = conditional(m)
        need(len(removed_top) == removed_n, 'conditional additional removed pairs m=%d' % m)
        need(24187 - non3_total == removed_n and len(removed_rows) == removed_n,
             'conditional removal arithmetic m=%d' % m)
        need(non3_total == non3_n, 'conditional non-3 survivors m=%d' % m)
        # exhaustive no-hole check: survivor set is exactly {4,6,...,cap(r)}
        for r in bases:
            bm = my_bmax[r]
            for b in range(4, bm+1, 2):
                L = D * r**b * (X*sig(r, b)//gcd(X, sig(r, b)))
                need((((L*m)//gcd(L, m)) <= B) == (b <= caps_new[r]),
                     'conditional survivor set has a hole at r=%d b=%d m=%d' % (r, b, m))
        row = cert_c['conditional_subcases'][key]
        need({int(k): v for k, v in row['caps'].items()} == caps_new, 'conditional caps table m=%d' % m)
        need([list(x) for x in row['removed']] == removed_rows, 'conditional removed list m=%d' % m)
        need(all((D*r**b*(X*sig(r, b)//gcd(X, sig(r, b)))*m)//gcd(D*r**b*(X*sig(r, b)//gcd(X, sig(r, b))), m) > B
                 for r, b in removed_top), 'conditional removed pair not strict m=%d' % m)
        base3_extra = 305 if m == 81 else 0
        need(non3_total + base3_extra == h4_n, 'conditional H4 total m=%d' % m)
        if m == 81:
            # base-3 survivors unchanged: 3^h | LB(3,h) so lcm(LB,81)=LB
            for h in H4_alive:
                L = D * 3**h * (X*sig(3, h)//gcd(X, sig(3, h)))
                need((L*81)//gcd(L, 81) == L, 'base-3 81-subsumption')
        print('PASS conditional %s (m=%d): %d pairs removed, non-3 survivors %d, H4 total %d'
              % (key, m, len(removed_top), non3_total, h4_n), flush=True)
    row = cert_c['conditional_subcases']['C']
    # FINDING: under e3 = 0 the witness r = 3 is impossible (witness r^b PARALLEL N needs
    # b = v_3(N) = e3 >= 4), so the e3=0 H>=4 survivor total is the non-3 survivor count
    # 24,187, not the unconditional 24,492 (which includes the 305 base-3 witness pairs).
    need(row['extra_fixed_divisor'] == 1 and row['condition'].startswith('e3 = 0'), 'subcase C record')
    c_claimed = row['H4_total']
    c_correct = n_surv          # non-3 survivor pairs; base-3 witness needs e3>=4
    findings = []
    if c_claimed != c_correct:
        findings.append('C-count: certificate/report states e3=0 H>=4 survivors = %d; correct '
                        'value excluding the 305 base-3 witness pairs (which require e3>=4) is %d'
                        % (c_claimed, c_correct))
    need(cert_c['H3_subdomain']['survivors'] == 205 and cert_c['totals']['H3_survivor_h_values'] == 205,
         'H3 unchanged')
    need(cert_c['totals']['new_unconditional_exclusions'] == 0, 'no unconditional claim')
    need(cert_c['obstruction']['subsumption_checked_pairs'] == 24492, 'obstruction record')
    print('PASS conditional C (no extra divisor) and H=3 unchanged; O2 record consistent', flush=True)

    # ---------- G. report-level prose cross-checks ----------------------------------------
    need(len(str(A)) == 397 and len(str(D)) == 755, 'report digit claims')
    nonmono_finding = ('monotonicity: the report/verifier assertion that LB(r,b) is strictly '
                       'increasing in b is FALSE (%d adjacent violations); the verifier test '
                       'r^2*sigma(cap+2)>sigma(cap) does not imply it. No legal pair crosses B, '
                       'so the cap conclusion holds by exhaustive recomputation only' % len(viol))
    findings.append(nonmono_finding)
    for f_ in findings:
        print('FINDING:', f_, flush=True)
    print('PASS report-level counts; %d independent checks' % checks[0], flush=True)
    print('AUDIT PASS (numbers): independent re-derivation matches both certificates; '
          '%d documentation/certificate finding(s) listed above' % len(findings), flush=True)


if __name__ == '__main__':
    main()
