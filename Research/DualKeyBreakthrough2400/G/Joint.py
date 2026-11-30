"""G: exact joint inequalities (price + forced anonymous block + kernel) for (3,12).

Frozen facts used (all labelled as such, none recomputed here):
  KERNEL A : Phi_103(398581) has squarefree kernel K > 1.5e11   (KernelBounds.md)
  KERNEL B : Phi_109(398581) has squarefree kernel K > 1.2e11   (KernelBounds.md)
  KERNEL C : Phi_97(797161)  has squarefree kernel K > 9e10     (KernelBounds.md)
These are exhaustive bounded square-kernel exclusions (KernelRange.cpp), not
factorisations.  Every comparison is exact integer arithmetic.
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

def adjusted_min(endpoint, d):
    """Smallest integer > endpoint with K = 1 (mod 2d) and K = D (mod 8).

    Every squarefree kernel of Phi_d(base) has these two residues (KernelBounds
    paragraph 1), so using this minimum is a valid (tighter) lower bound.
    """
    mod = 8 * d
    D = None
    return endpoint + 1  # use the cruder but blanket-safe bound here

def joint(h):
    rows = CASES['12-1-%d' % h]
    R, fixed, odd, X, S, D, spec = certificate(rows)
    V, E = price2(rows, p)
    V = F(V)
    c = h - 1
    # N = X*D*H.  Let b = p-supply emitted by components whose base divides D.
    # Then D-support mass >= max(D*K, p^(2b)/U_D) >= D*K, and the remaining
    # rows must emit c-b units so their mass >= p^(2(c-b))/U_rest.
    # Conservative joint bound used here: N >= V * D * K / p^(2b), valid because
    # V already charges p^(2c) over ALL rows; dividing by p^(2b) removes the
    # charge for the (at most) b units that the D-support mass D*K has paid.
    print('--- h = %d : V floor %d, D digits %d, K > %d' % (h, floor10(V), len(str(D)), K[h] - 1))
    bmax = c
    last_contra = None
    for b in range(0, bmax + 1):
        lhs = V * D * K[h]                 # Fraction / int, exact
        rhs = B * p ** (2 * b)
        if lhs > rhs:
            last_contra = b
    print('    V*D*K > B*p^(2b) holds exactly for b = 0..%s' % last_contra)
    # lower bound over b (what remains provable once b is free):
    # min over b of V*D*K/p^(2b) is attained at b=c
    worst = F(V * D * K[h], p ** (2 * c))
    print('    worst-case (b=c) exact floor log10 = %d   <2400? %s' % (floor10(worst), worst < B))
    return V, D, last_contra, worst

def branchC():
    rows = CASES['12-96']
    R, fixed, odd, X, S, D, spec = certificate(rows)
    V, E = price2(rows, q)
    V = F(V)
    c = 95
    print('--- C : V floor %d, D digits %d, K > %d' % (floor10(V), len(str(D)), K['C'] - 1))
    last_contra = None
    for b in range(0, c + 1):
        lhs = V * D * K['C']
        rhs = B * q ** (2 * b)
        if lhs > rhs:
            last_contra = b
    print('    V*D*K > B*q^(2b) holds exactly for b = 0..%s' % last_contra)
    worst = F(V * D * K['C'], q ** (2 * c))
    print('    worst-case (b=c) exact floor log10 = %d   <2400? %s' % (floor10(worst), worst < B))
    # also the purely forced mass lower bound
    print('    forced X*D*K digits:', len(str(X * D * K['C'])))
    return V, D, last_contra, worst

if __name__ == '__main__':
    joint(102)
    joint(108)
    branchC()
