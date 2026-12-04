"""Cold replay of support restrictions; these do not close a whole fiber."""
from fractions import Fraction
from math import prod
from pathlib import Path
import json
import sys

RESEARCH = Path(__file__).resolve().parents[1].parent
sys.path.insert(0, str(RESEARCH / 'ProofTreeV22'))
from BigPrime import load_registry, prime64

Q = 109912203092239643840221


def sigma(p, e):
    return (p**(e+1)-1)//(p-1)


def i(p, e):
    return Fraction(sigma(p,e), p**e)


def main():
    if not __debug__:
        raise RuntimeError('assertions are required')
    assert sigma(19,18) == Q and load_registry(RESEARCH/'Dec04Frontier2400/LowKeys/Registry.json')(Q)
    # The following tests deliberately use only the small compelled roots.
    # In particular they do not rely on primality of R or of the ECM factor.
    for t in (2,8):
        roots = [3,13,157,183361] + ([60661] if t == 8 else [])
        assert len(set(roots)) == len(roots) and all(prime64(p) for p in roots)
        assert sigma(Q,t)%prod(roots) == 0
        j = i(19,18)*i(Q,t)*prod(i(p,2 if p%4 != 1 else 1) for p in roots)
        assert j < 2 < j*i(5,2)
        # If 5 is present, v_5=1. Its Euler slot is fixed, so every
        # other root in the support has an even exponent.
        j5 = i(19,18)*i(Q,t)*i(5,1)*prod(i(p,2) for p in roots)
        assert j5 < 2 < j5*i(3,4)/i(3,2)
        ban5 = [p for p in range(7,250) if prime64(p) and p not in [19,*roots] and j5*i(p,2)>2]
        assert 151 in ban5 and 7 in ban5
        assert sigma(3,2) == 13 and sigma(5,1) == 6
        # When 5 is absent, 7 cannot coexist with the lowest exponent
        # of 11,17,23 even if the Euler slot is still vacant.
        ban7 = [p for p in range(11,100) if prime64(p) and p not in [19,*roots] and
                j*i(7,2)*i(p,1 if p%4==1 else 2)>2]
        assert ban7 == [11,17,23]
        print(json.dumps({'t':t, 'whole_fiber_closed':False,
            '5_present_implies':{'v5':1, 'v3':2, 'absent':ban5},
            '7_present_implies_absent':ban7}),flush=True)


if __name__ == '__main__':
    main()
