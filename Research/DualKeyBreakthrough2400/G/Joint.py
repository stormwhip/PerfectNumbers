"""G: exact size inequalities for (3,12) and why the b-free floor is the price.

Frozen facts: the price floor V (AstraFinalAfternoon2400/Three machine, with the
stated caveats) and the bounded square-kernel exclusions K > K0 for the three
anonymous blocks (replayed in KernelWheel.py).  Everything is exact integer /
rational arithmetic compared with B = 10^2400.

Notation:
  A/B: X = 3^12 * 797161 * 398581^h (h in {102,108}), D = Phi_{h+1}(398581),
       Euler prime 797161 (fixed, exponent one), demand c = h-1 units of
       398581 from the rows outside X.  b = number of those c units emitted by
       components whose base divides D ("internal supply").
       N >= max(V, V*D*K0/p^(2b)) for every b.
  C:   X = 3^12 * 797161^96 (a square), D = Phi_97(797161), demand 95 units of
       797161.  V is only a conditional diagnostic here (alpha=1 unfixed Euler
       emission is not covered by the frozen machine); the unconditional bound
       is the forced mass X*D*K0.
"""
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'Research' / 'AstraFinalAfternoon2400' / 'Three'))
from Prices import B, sig, vp, floor10            # noqa: E402
from CleanPrice import price2                      # noqa: E402
from Explore import CASES                          # noqa: E402
from Emitters import certificate                   # noqa: E402

q, p = 797161, 398581
K0 = {102: 150000000001, 108: 120000000001, 'C': 90000000001}

def nd(x):
    return len(str(x))

def ab(h):
    rows = CASES['12-1-%d' % h]
    R, fixed, odd, X, S, D, spec = certificate(rows)
    V = F(price2(rows, p)[0])
    c = h - 1
    print('--- A/B h=%d : V floor 10^%d, D %d digits, K0 > %d'
          % (h, floor10(V), len(str(D)), K0[h] - 1))
    # b-dependent joint bound: N >= max(V, V D K0 / p^(2b))
    best = V
    for b in range(0, c + 1):
        cand = max(V, F(V * D * K0[h], p ** (2 * b)))
        best = min(best, cand)          # guaranteed bound over all values of b
    print('    V*D*K0 = 10^%d ; V*D*K0 > B*p^(2b) for b <= %s'
          % (nd(int(V * D * K0[h])),
             max((b for b in range(c + 1) if V * D * K0[h] > B * p ** (2 * b)),
                 default=-1)))
    print('    b-free guaranteed floor = min_b max(V, VDK0/p^(2b)) = 10^%d  < 10^2400'
          % floor10(best))
    # where does the kernel term stop dominating?
    for b in range(c + 1):
        if F(V * D * K0[h], p ** (2 * b)) <= V:
            print('    kernel term drops to V at b = %d' % b)
            break
    return V

def C():
    rows = CASES['12-96']
    R, fixed, odd, X, S, D, spec = certificate(rows)
    V = F(price2(rows, q)[0])
    forced = X * D * K0['C']      # valid when the Euler prime does not divide D
    forced0 = X * D               # always valid
    print('--- C : forced mass X*D = 10^%d in general; X*D*K0 = 10^%d when'
          % (nd(forced0), nd(forced)))
    print('    the Euler prime does not divide D (e|D gives e<=D and loses one'
          ' kernel factor e)')
    print('    frozen price diagnostic V floor 10^%d is CONDITIONAL '
          '(alpha=1 unfixed Euler emission excluded)' % floor10(V))
    print('    b-free size floor: max over b of max(V, VDK0/q^(2b)) drops to V'
          ' = 10^%d even granting V' % floor10(V))
    return V

if __name__ == '__main__':
    ab(102)
    ab(108)
    C()
