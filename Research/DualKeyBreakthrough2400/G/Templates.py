"""G: exact application of the three new dual-key templates to (3,12).

Templates (frozen baseline 32fec6a0):
  EMIT-SQUARE  Research/DualKeyBreakthrough2400/Headroom.py
  CORE-REFLUX  Research/DualKeyBreakthrough2400/Theory/Proof.md
  EULER-OUT    Research/DualKeyBreakthrough2400/Literature/Report.md

All statements below are exact integer / rational arithmetic.  Nothing here
excludes a branch; the module records which template consequence is valid and
why it does not close the branch.
"""
from fractions import Fraction as F
from math import gcd, isqrt
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'Research' / 'AstraFinalAfternoon2400' / 'Three'))
from Prices import B, sig, vp, floor10          # noqa: E402
from CleanPrice import price2                    # noqa: E402
from Explore import CASES                        # noqa: E402
from Emitters import certificate                 # noqa: E402

q, p = 797161, 398581
K = {102: 150000000001, 108: 120000000001, 'C': 90000000001}

def logfloor(n):
    return floor10(F(n))

# ----------------------------------------------------------------------------
# 1. CORE-REFLUX
# ----------------------------------------------------------------------------
def core_reflux():
    print('== CORE-REFLUX ==')
    # branches A/B: X = 3^12 * p^h is a perfect square, Euler q = 797161, alpha=1
    for h in (102, 108):
        X = 3 ** 12 * p ** h
        assert isqrt(X) ** 2 == X
        # Euler q is forced: v_q(N)=1 is odd and 797161 = 1 mod 4.
        assert q % 4 == 1
        # F = sigma(X) = q * D, with D = Phi_{h+1}(p); gcd(X,F)=1, F | N.
        D = sig(p, h)
        assert sig(3, 12) * sig(p, h) == q * D
        # (q+1)/2 = p, so the support part t = p and the exterior part m = 1.
        assert (q + 1) // 2 == p
        assert p in (3, p)                      # t = p (support {3,p})
        m = 1
        # t | 3^12 * p^h  (valid, but no information)
        assert (3 ** 12 * p ** h) % p == 0
        # N/X = (M/(3^6 p^{h/2}))^2 is a perfect square, so D*H is a square.
        # Write D = s^2*k with k its squarefree kernel (NOT computed: the kernel
        # is only bounded below, K > 1.2e11 / 1.5e11).  D*H square <=> H=k*w^2.
        assert not (isqrt(D) ** 2 == D)          # D nonsquare
        print('  h=%d: X square, Euler q=797161^1 fixed, (q+1)/2 = p, t=p, m=1;' % h)
        print('        D nonsquare, D = s^2*k, k > K endpoint; H = k*w^2; no new constraint (m=1).')

    # branch C: X = 3^12 * 797161^96 square, Euler q exterior/unknown
    Xc = 3 ** 12 * q ** 96
    assert isqrt(Xc) ** 2 == Xc
    Dc = sig(q, 96)
    # support S = {3, q}; F = sigma(X) = q * Dc ; strip S part -> A = Dc
    F_ = q * Dc
    A = F_ // q                                  # S-part of F is q^1
    assert F_ == q * A and gcd(A, 3 * q) == 1
    # t | 3^(12-0) * q^(96-1)
    tmax = 3 ** 12 * q ** 95
    print('  C: X square, F=sigma(X)=797161*Phi_97(797161), A = Phi_97(797161) = D.')
    print('     CORE-REFLUX (e = Euler prime): (e+1)/2 = t*m, t | 3^12*797161^95, '
          'm | H, e*D*H square.')
    # From q*D*H square and D=s^2*k: q*k*H is a square, so H = q^alpha * k * w^2
    # when q does not divide k; if q|k then q<=D first.  Derive the size
    # consequence q^2 <= 2*tmax*B/(X*K)  using m | k*w^2, q = 2tm-1,
    # q^alpha*w^2*k <= B/(X*D).
    bound_C = 2 * tmax * B // (Xc * K['C'])
    qb = isqrt(bound_C)
    while qb * qb > bound_C:
        qb -= 1
    print('     => when q does not divide D: q^2 <= 2*tmax*B/(X*K0), i.e. '
          'q < 10^%d  (weak; q|D gives q<=D first)' % len(str(qb)))
    return qb

# ----------------------------------------------------------------------------
# 2. EMIT-SQUARE (Euler-prime cutoff)
# ----------------------------------------------------------------------------
def emit_square():
    print('== EMIT-SQUARE ==')
    # A/B: the Euler prime is already fixed to 797161 by v_797161(N)=1, so the
    # template (which bounds an *unknown* Euler prime q) has no target.
    print('  A/B: Euler already fixed = 797161; EMIT-SQUARE has no unknown q.')
    # C: Euler prime Qe unknown (call it e to avoid colliding with 797161).
    # X = 3^12*797161^96 is a square, D = Phi_97(797161), and the actual
    # squarefree kernel K_act of D satisfies K_act > 9e10 (K0 := 9e10+1 is only
    # a LOWER bound; D*K_act | N gives the inequality N >= X*D*K0).
    #   case (i)  e | D          : then e <= D, and e is already inside the
    #             mass D*K_act; do NOT multiply by e again.
    #   case (ii) e does not divide D:
    #       (ii-a) emitter base r does not divide D: e, r^h, X, D are pairwise
    #              coprime, so N >= X*D*K0*e*r^h and e | sigma(r^h).  From
    #              sigma(r^h) < r^h*r/(r-1) <= (5/4) r^h and sigma(r^h) >= e
    #              we get r^h > (4/5) e, hence N > (4/5) X D K0 e^2.
    #       (ii-b) emitter base r does divide D: r^h is already inside the
    #              D-support mass, so only N >= X*D*K0*e is available.
    X = 3 ** 12 * q ** 96
    D = sig(q, 96)
    K0 = K['C']
    # case (i)
    print('  C case e|D        : e <= D = 10^%d' % len(str(D)))
    # case (ii-a)
    mass = F(4, 5) * X * D * K0
    lim2 = B / mass
    eb = isqrt(lim2.numerator // lim2.denominator)
    while eb * eb * mass > B:
        eb -= 1
    assert F(eb + 1) ** 2 * mass > B
    print('  C (ii-a) e exterior to D, emitter base exterior to D:')
    print('           (4/5)*X*D*K0*e^2 <= N <= B  =>  e < 10^%d' % len(str(eb)))
    # case (ii-b)
    triv = B // (X * D * K0)
    print('  C (ii-b) e exterior to D, emitter base r|D: only '
          'X*D*K0*e <= B  =>  e < 10^%d' % len(str(triv)))
    print('  => unconditional for branch C: e < max(10^%d, D, 10^%d) = 10^%d'
          % (len(str(eb)), len(str(triv)), max(len(str(eb)), len(str(D)), len(str(triv)))))
    return eb, triv

# ----------------------------------------------------------------------------
# 3. EULER-OUT ledger
# ----------------------------------------------------------------------------
def euler_out():
    print('== EULER-OUT ==')
    print('  A/B: Euler exponent is fixed to one and the Euler prime 797161 is')
    print('       already inside the fixed prefix; there is no "Euler row" to')
    print('       move out of the supply ledger.')
    # C: the Euler row e^alpha may itself emit target units of 797161.
    # The correct order condition is ord_{797161}(e) | alpha+1 (equivalently
    # e | sigma(e^alpha) is impossible since gcd(e,sigma(e^alpha))=1; the row
    # that emits 797161 must satisfy 797161 | sigma(e^alpha)).  Any u <= 95
    # units may be supplied by the Euler row: the order condition is
    # ord_{797161}(e) | alpha+1 and the size gives e^alpha <= B.  This removes
    # up to 95 price units from the ordinary ledger.
    for u in (0, 95):
        # price of 95-u ordinary units of 797161 (modelled by target weight 95-u)
        c = 95 - u
        X = 3 ** 12 * q ** 96
        # crude exchange: X*q^(2c) is the leading term of the price floor
        lead = X * q ** (2 * c)
        print('  C: if the Euler row supplies u=%2d units, ordinary rows need %2d;' % (u, c))
        print('     leading price mass X*q^(2c) has %d digits.' % len(str(lead)))
    print('  Euler row can in principle supply all 95 units (order/size compatible),')
    print('  so EULER-OUT cannot create a mass bound in branch C.')

# ----------------------------------------------------------------------------
# 4. price + forced block + kernel : exact gaps
# ----------------------------------------------------------------------------
def gaps():
    print('== price + D + kernel : exact gaps ==')
    res = {}
    for h in (102, 108):
        rows = CASES['12-1-%d' % h]
        R, fixed, odd, X, S, D, spec = certificate(rows)
        V = F(price2(rows, p)[0])
        c = h - 1
        # N >= V*D*K/p^(2b); contradiction iff V*D*K > B*p^(2b)
        last = -1
        for b in range(c + 1):
            if V * D * K[h] > B * p ** (2 * b):
                last = b
        gap = B // (V * D * K[h])          # floor of B/(V D K) if >=1
        print('  h=%d: V*D*K has %d digits; V*D*K > B*p^(2b) iff b <= %d;'
              % (h, len(str(int(V * D * K[h]))), last))
        print('        B/(V*D*K) floor = 10^%d (gap at b=0)' % logfloor(gap))
        res[h] = (last, gap)
    rows = CASES['12-96']
    R, fixed, odd, X, S, D, spec = certificate(rows)
    V = F(price2(rows, q)[0])
    # CAVEAT (independent V review): price2 does not cover the alpha=1 unfixed
    # Euler emission, so V is NOT an unconditional lower bound on N in branch C.
    # It is a frozen scalar diagnostic only, valid after excluding/charging the
    # alpha=1 Euler emission separately.  We therefore do not derive any
    # b-threshold from it; the only unconditional size bound is the forced mass
    # X*D*K0 below.
    forced = X * D * K['C']      # valid when the Euler prime does not divide D
    forced0 = X * D              # always valid
    print("  C: forced mass is X*D = 10^%d in general and X*D*K0 = 10^%d when the"
          % (len(str(forced0)), len(str(forced))))
    print("     Euler prime does not divide D (e|D gives e<=D and loses one kernel")
    print("     factor e in the parity completion).")
    print("     frozen scalar price diagnostic V (conditional, alpha=1 Euler omitted)")
    print("     has floor 10^%d; the b-free size floor is V = 10^%d < 10^2400"
          % (floor10(V), floor10(V)))
    print("     (the product V*D*K0 has %d digits only under the unforced b=0)."
          % len(str(int(V * D * K['C']))))
    res['C'] = dict(forced_digits=len(str(forced)),
                    scalar_price_floor=floor10(V),
                    note='V is conditional (alpha=1 unfixed Euler emission excluded)')
    return res

if __name__ == '__main__':
    core_reflux()
    emit_square()
    euler_out()
    gaps()
