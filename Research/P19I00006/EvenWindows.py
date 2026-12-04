"""Exact common Euler window filter; a retained tuple is OPEN, not a witness."""
import json
from math import gcd, prod
from pathlib import Path
import sys

H = Path(__file__).resolve().parent
R = H.parent
sys.path[:0] = [str(H/'Large'), str(R/'ProofTreeV22')]
from BigPrime import prime64, load_registry
from Price import Q, B, Q_MINUS_ONE, g, exceptions

EVEN = (2,4,6,8,10,12,16,18,20,22,24,26,28,30,36,38,40,42)


def sigma(p, e):
    return (p**(e+1)-1)//(p-1)


def ceil_res(r, significant, minimum):
    """Conservative distinct-prime-free lower bound in a residue class."""
    return minimum + (r-minimum) % significant


def filter_one(t):
    X = 19**18 * Q**t
    D0 = sigma(Q,t)
    D = D0//gcd(D0,19**18)
    T = Q*D0
    assert t%2==0 and D%2==1 and gcd(D,X)==1 and T%Q**2!=0
    out = {'internal':{},'exterior':{}}
    for i in range(t):
        qpower = Q**i
        # q = 1 (mod 4) and q = -1 (mod Q^i); Q is 1 (mod 4).
        # The i=0 row includes every q>=5; cap t-1 retains all valuations needed.
        a = max(5, 2*qpower-1)
        c = t-1-i
        s = Q**(2*c)
        for alpha in range(1,5040,4):
            A = a**alpha
            if X*A > B or X*(A if i else a)*s > B:
                break
            # With i >= 1 the Euler atom is not a Q supplier, so its whole
            # power is disjoint from the weight-2 price. Otherwise only q is.
            # Inside: if q|D and q≡−1 mod Q^i, D/q ≡−D (mod Q^i).
            # D and q are 1 mod 4 apart from D's own residue, and D/q odd.
            m = 4*qpower
            comp = ceil_res(-D+qpower*((2*D)%4), m, 1)
            assert comp%4 == D%4 and (comp+D)%qpower == 0
            if a*comp <= D:
                out['internal'].setdefault(i, []).append(alpha)
            # Outside: X D q^alpha | N. Independently the residual sigma must
            # supply q^alpha. It supplies Q^c as well if i>=1: then q^2≡1
            # and the atom's index < Q. Do not add these two size bounds.
            power = Q**c if i else 1
            if X*D*A <= B and T*A*A*power <= 2*B:
                out['exterior'].setdefault(i, []).append(alpha)
        else:
            raise AssertionError('missing strict Euler exponent tail')
    return out


def main():
    assert __debug__ and Q%4==1 and 3**5039>B
    assert Q==sigma(19,18) and prime64(19) and load_registry(R/'Dec04Frontier2400/LowKeys/Registry.json')(Q)
    assert all(prime64(p) and h>0 for p,h in Q_MINUS_ONE.items())
    assert prod(p**h for p,h in Q_MINUS_ONE.items())==Q-1
    assert pow(g(),Q-1,Q)==1 and all(pow(g(),(Q-1)//p,Q)!=1 for p in Q_MINUS_ONE)
    assert exceptions(41)==() and exceptions(41,atom=True)==()
    rows = {t:filter_one(t) for t in EVEN}
    assert rows[42]=={'internal':{},'exterior':{}}
    print(json.dumps(rows, separators=(',',':')))


if __name__=='__main__':
    main()
