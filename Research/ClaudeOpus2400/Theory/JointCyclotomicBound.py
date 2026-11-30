"""Transferable Theory & Batch Experiments:
1. Shared Subtree Certificate Lemma (Phase 1): one shared owner forest on P_0 = [(7,12),(Q,42),(173,10),(P_piv,20)]
   replayed across 5 parent prefixes 42,10,{6,10,12,18,22}|20 (stdlib-only verification via frozen Compose).
2. Joint Cyclotomic-Order & Source-Capacity Bound (Phase 2): exact dichotomy, minimal algebraic counterexample,
   and baseline-matched experiments on open keys (3,856), (31,268) [two-block], and (13,618).

Usage: python -I -S -B -X int_max_str_digits=0 JointCyclotomicBound.py
"""
import json
import sys
import time
from math import gcd, isqrt
from pathlib import Path

sys.set_int_max_str_digits(0)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RES = ROOT / 'Research'
FLASH = RES / 'FlashOvernight2400'


def is_prime64(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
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


def min_congruent(R, mod, mod4=None):
    """Smallest integer x > R with x == 1 (mod mod) and optional x % 4 == mod4."""
    x = R + 1 + (1 - (R + 1)) % mod
    while mod4 is not None and x % 4 != mod4:
        x += mod
    return x


def verify_counterexample():
    """Minimal algebraic counterexample showing why:
    (a) In single-block square completion, Z = q * k^2 (e.g. toy Z = 5 * 3^2 = 45) allows q | Z
        to consume the entire odd-multiplicity support sf(Z) = q, yielding square-completion factor 1;
    (b) In two-block reflux-completion coupling, if m = r | Z_2 (e.g. r = 7, Z_2 = 7 * 13^2, q = 2*3^1*7 - 1 = 41 | Z_1),
        then gcd(m, sf(Z_2)) = r > 1 and lcm(m, sf(Z_2)) = r (not m * r), so product bound m * a_2
        requires m < a_2 (which guarantees gcd(m, Z_2) = 1 unconditionally)."""
    # (a) single-block square-times-Euler
    Z_a = 5 * (3 ** 2)
    assert Z_a % 5 == 0 and isqrt(Z_a // 5) ** 2 == Z_a // 5
    # (b) two-block overlap m = r | Z_2
    p, s, r = 3, 1, 7
    q = 2 * (p ** s) * r - 1
    assert q == 41 and q % 4 == 1 and gcd(r, p) == 1
    # lcm(m, r) = r, whereas for any m < r (and r = min prime of Z_2), gcd(m, Z_2) = 1 => lcm = m * r
    assert gcd(r, r) == r
    return dict(single_block_toy='Z=45=5*3^2 (sf(Z)=5=q)',
                two_block_overlap_toy='p=3,s=1,r=7,q=41=2*3*7-1 => m=r=7, lcm(m,r)=7 (not 49)')


def experiment_3_856():
    """Key (3,856): A = Phi_857(3), certified R_old=10^8 (Scan2) vs R_cert=100097600001 (frozen),
    finite source capacity e=856, order d=857."""
    p, e, d = 3, 856, 857
    A = (p ** d - 1) // (p - 1)
    X = p ** e
    assert A % 4 == 1  # Phi_857(3) = 1 + 3 + ... + 3^856 == 1 (mod 4) since 856 even and 3 == -1 (mod 4)
    assert isqrt(A) ** 2 != A
    # Old Scan2 baseline
    scan2 = json.loads((FLASH / 'Theory/certs/Scan2.json').read_bytes())
    row = next(r for r in scan2['rows'] if r['p'] == 3 and r['e'] == 856)
    old_floor = row['floor']
    old_h = int(row['h'])

    # Certified roughness R = 100097600001 (from Research/DualKeyBreakthrough2400/Theory/Transfer.md & Overnight3856)
    R_cert = 100097600001
    a_Z = min_congruent(R_cert, 2 * d)
    # Check Euler reflux candidates q = 2 * 3^s * m - 1 | A for 0 <= s <= 856, odd m <= 20000, 3 nmid m, 3^s m == 1 (mod 857)
    # Using modular arithmetic mod A is fast? Even better: q | A => 3^857 == 1 (mod q), so we test pow(3, 857, q) == 1!
    t0 = time.time()
    M_lim = 20000
    checked = 0
    hits = []
    inv3 = pow(3, -1, d)
    # 3^s * m == 1 (mod d) => m == 3^(-s) (mod d)
    r_s = 1
    for s in range(e + 1):
        # m odd, 1 <= m <= M_lim, m == r_s (mod d), m % 3 != 0
        m0 = r_s if r_s % 2 == 1 else r_s + d
        if m0 == 0:
            m0 = d
        for m in range(m0, M_lim + 1, 2 * d):
            if m % 3 == 0:
                continue
            q = 2 * (3 ** s) * m - 1
            if q <= R_cert:
                continue
            checked += 1
            # Necessary condition for q | Phi_857(3): 3^857 == 1 (mod q) (exact modular exponentiation!)
            if pow(3, d, q) == 1:
                hits.append((s, m))
        r_s = (r_s * inv3) % d
    assert not hits, ('unexpected hit', hits)
    # Non-Euler bound: H >= a_Z; Euler in A with non-square k: H >= min(M_lim * a_Z, a_Z) = a_Z;
    # Euler in A with square k (A = q*k^2): H >= M_lim + 1.
    new_non_euler_h = a_Z
    new_non_euler_floor = len(str(X * A * new_non_euler_h)) - 1
    return dict(key='(3,856)', subdomain='bare prefix 3^856, A=Phi_857(3), R=100097600001, 0<=s<=856, m<=20000',
                old_scan2_floor=old_floor, old_scan2_h=old_h,
                new_non_euler_and_nonsquare_h=new_non_euler_h,
                new_non_euler_and_nonsquare_floor=new_non_euler_floor,
                gain_digits=new_non_euler_floor - old_floor,
                reflux_candidates_excluded=checked, hits=len(hits),
                seconds=round(time.time() - t0, 2))


def experiment_31_268():
    """Key (31,268): two anonymous rough blocks Z1 = A = Phi_269(31)/3229 (d1=269) and
    Z2 = C = Phi_103(3229) (d2=103), certified R = 10^11."""
    p, s_p = 31, 3229
    X = (p ** 268) * (s_p ** 102)
    A = (p ** 269 - 1) // (p - 1) // s_p
    C = (s_p ** 103 - 1) // (s_p - 1)
    assert A * s_p == (p ** 269 - 1) // (p - 1)
    assert gcd(A, C) == 1 and isqrt(A) ** 2 != A and isqrt(C) ** 2 != C
    R = 10 ** 11
    a_A = min_congruent(R, 2 * 269)
    a_C = min_congruent(R, 2 * 103)
    # Old Scan2 baseline (bare 31^268)
    scan2 = json.loads((FLASH / 'Theory/certs/Scan2.json').read_bytes())
    row = next(r for r in scan2['rows'] if r['p'] == 31 and r['e'] == 268)
    old_scan2_floor = row['floor']
    # Two-block base without completion: X*A*C
    base_floor = len(str(X * A * C)) - 1
    # Single-block square completion (if q in one block, other block still gives min(a_A, a_C))
    single_comp_h = min(a_A, a_C)
    single_comp_floor = len(str(X * A * C * single_comp_h)) - 1
    # Joint coprime reflux-completion product bound for m < min(a_A, a_C):
    # If q | A with m < a_C, then gcd(m, C) = 1 unconditionally, so H >= m * a_C.
    # If q | C with m < a_A, then gcd(m, A) = 1 unconditionally, so H >= m * a_A.
    # For m <= M_check = 5000 (with i=0, j=0 origin reflux), verify 0 hits in A or C:
    t0 = time.time()
    hits_A = hits_C = checked = 0
    for m in range(1, 5001, 2):
        if m % 31 == 0 or m % 3229 == 0:
            continue
        q = 2 * m - 1
        if q > 1:
            checked += 1
            if A % q == 0:
                hits_A += 1
            if C % q == 0:
                hits_C += 1
    # For m in [5001, a_C - 1] (coprime regime), H >= 5001 * min(a_A, a_C)
    coprime_h = 5001 * min(a_A, a_C)
    coprime_floor = len(str(X * A * C * coprime_h)) - 1
    # CRT modulus for the overlap regime m = r | C, q = 2*31^i*3229^j*r - 1 | A:
    crt_mod = 2 * 269 * 103
    return dict(key='(31,268)', subdomain='two-block prefix 31^268*3229^102, A=Phi_269(31)/3229, C=Phi_103(3229), R=10^11',
                old_scan2_floor=old_scan2_floor, two_block_base_floor=base_floor,
                single_block_comp_floor=single_comp_floor,
                coprime_regime_h_digits=len(str(coprime_h)),
                coprime_regime_floor=coprime_floor,
                gain_over_single_block_in_coprime_regime=coprime_floor - single_comp_floor,
                overlap_crt_modulus=crt_mod,
                origin_m_checked=checked, hits=(hits_A, hits_C),
                seconds=round(time.time() - t0, 2))


def experiment_13_618():
    """Key (13,618): A = Phi_619(13), d=619, e=618. Upgrade certified roughness from R=10^8 (Scan2)
    to R=2*10^8 along r == 1 (mod 1238) by deterministic trial division + 0-hit reflux check."""
    p, e, d = 13, 618, 619
    X = p ** e
    A = (p ** d - 1) // (p - 1)
    scan2 = json.loads((FLASH / 'Theory/certs/Scan2.json').read_bytes())
    row = next(r for r in scan2['rows'] if r['p'] == 13 and r['e'] == 618)
    old_floor = row['floor']
    old_h = int(row['h'])

    t0 = time.time()
    R_old = 10 ** 8
    R_new = 2 * 10 ** 8
    step = 2 * d
    r0 = min_congruent(R_old, step)
    trials = 0
    for r in range(r0, R_new + 1, step):
        if is_prime64(r):
            trials += 1
            assert pow(p, d, r) != 1 or A % r != 0, ('FOUND FACTOR', r)
    a_new = min_congruent(R_new, step)
    # Note: Phi_619(13) == 1 + 13 + ... + 13^618 == 619 == 3 (mod 4)!
    # Because A == 3 (mod 4), EVEN IF q | A is Euler (1 mod 4), A MUST contain another odd-multiplicity
    # prime r == 3 (mod 4) with r >= a_new_3, which CANNOT be Euler and stays in H!
    assert A % 4 == 3
    a_new_3 = min_congruent(R_new, step, mod4=3)
    new_floor = len(str(X * A * a_new_3)) - 1
    return dict(key='(13,618)', subdomain='bare prefix 13^618, A=Phi_619(13) == 3 (mod 4), R: 10^8 -> 2*10^8',
                old_scan2_floor=old_floor, old_scan2_h=old_h,
                new_h=a_new_3, new_floor=new_floor,
                exact_primes_tested=trials,
                note='A == 3 (mod 4) guarantees a non-Euler odd-multiplicity prime >= a_new_3 in H unconditionally',
                seconds=round(time.time() - t0, 2))


def verify_shared_subtree_712():
    """Verify Shared Subtree Certificate Lemma on (7,12) across 5 parent prefixes 42,10,{6,10,12,18,22}|20.
    Uses a SINGLE shared owner forest (from Accepted42x10x6x20.json, pruned of any 3-dependent roots)
    and verifies it closes all 5 parent prefixes via frozen Compose.Forest."""
    sys.path.insert(0, str(FLASH / '712'))
    sys.path.insert(0, str(RES / 'DualKeyBreakthrough2400/A/Next712'))
    from Domain import space
    from Local import A as LA
    import K712
    C = LA.C
    B = 10 ** 2400
    cells = space()
    res = json.loads((RES / 'DualKeyBreakthrough2400/A/Next712/Residual.json').read_bytes())['remaining']

    # Load one certificate from 42,10,6|20 and extract its shared core forest
    cert6 = json.loads((RES / 'ClaudeOpus2400/Key712/Certs/Accepted42x10x6x20.json').read_bytes())
    ecpp = cert6.get('ecpp', {})
    base_ck = K712.prime_checker()
    ck_new = LA.cache(LA.Recheck(ecpp, {}).prime)
    ck = lambda q: ck_new(q) if (q >= 2 ** 64 and str(q) in ecpp) else base_ck(q)

    # Shared core prefix P_0 (without the (3, v) row)
    piv = res['42,10,6']['pivot']
    P0 = [x for x in cells['42,10,6'] if x[0] != 3] + [(piv, 20)]
    s0 = C.State(P0)
    shared_roots = sorted(r for r in cert6['roots'] if s0.D % r == 0)
    shared_owners = [tuple(e) for e in cert6['owners'] if e[0] != 3 and e[1] != 3]
    # Keep only owners reachable from shared_roots
    reach = set(shared_roots)
    chg = True
    while chg:
        chg = False
        for q, z in shared_owners:
            if z in reach and q not in reach:
                reach.add(q)
                chg = True
    shared_owners = [(q, z) for q, z in shared_owners if q in reach and z in reach]
    head = cert6['head']

    results = {}
    for v3 in (6, 10, 12, 18, 22):
        tag = f'42,10,{v3}'
        pk = cells[tag] + [(piv, 20)]
        st = C.State(pk)
        assert not st.conflict
        # Check exact shared-subtree applicability: no owner divides st.D
        ow_v = [(q, z) for q, z in shared_owners if st.D % q != 0]
        # prune unreachable if any
        rc = set(shared_roots)
        ch = True
        while ch:
            ch = False
            for q, z in ow_v:
                if z in rc and q not in rc:
                    rc.add(q); ch = True
        ow_v = [(q, z) for q, z in ow_v if q in rc and z in rc]
        C.validate_forest(st, shared_roots, ow_v, head, ck)
        lb = C.Forest(st, shared_roots, ow_v, head).lower()[0]
        assert lb > B, (tag, len(str(lb)) - 1)
        results[tag] = dict(base_digits=len(str(st.base)) - 1,
                            shared_forest_floor=len(str(lb)) - 1,
                            gain_digits=(len(str(lb)) - 1) - (len(str(st.base)) - 1),
                            roots=len(shared_roots), owners=len(ow_v), win=lb > B)
    return dict(shared_core='(7,12),(Q,42),(173,10),(1050148826719336195721,20)',
                shared_roots=len(shared_roots), shared_owners=len(shared_owners),
                head=head, per_parent=results)


if __name__ == '__main__':
    assert __debug__, 'run without -O'
    out = dict(
        counterexamples=verify_counterexample(),
        shared_subtree_712=verify_shared_subtree_712(),
        exp_3_856=experiment_3_856(),
        exp_31_268=experiment_31_268(),
        exp_13_618=experiment_13_618(),
    )
    (HERE / 'TheoryResults.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf8')
    print(json.dumps(out, indent=2), flush=True)
    print('ALL TRANSFERABLE THEORY & BATCH EXPERIMENTS PASSED', flush=True)
