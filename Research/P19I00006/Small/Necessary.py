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
    r, s = 3262949, 16842464147039939
    assert all(prime64(p) for p in (3,5,7,11,13,17,19,31,r,s))
    assert sigma(Q,1) == 2*r*s
    j1 = i(19,18)*i(Q,1)*i(r,2)*i(s,2)
    # Euler is Q. In the 3-and-5 support case, every other listed base
    # requires at least an even exponent 2. Eliminate the low exponents,
    # then recompute the exclusions with the stronger abundancy floor.
    assert j1*i(3,2)*i(5,2)*i(13,2) > 2 and sigma(3,2) == 13
    assert j1*i(3,2)*i(5,2)*i(11,2) > 2 and sigma(3,4)%11 == 0
    assert j1*i(3,6)*i(5,2)*i(31,2) > 2 and sigma(5,2) == 31 and sigma(5,4)%11 == 0
    banned = [p for p in range(7,100) if prime64(p) and p != 19 and j1*i(3,6)*i(5,6)*i(p,2)>2]
    assert banned == [7,11,13,17,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89]
    print(json.dumps({'t':1, 'whole_fiber_closed':False,
        '3_and_5_present_implies':{'v3_min':6,'v5_min':6,'absent':banned}}),flush=True)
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
        # Two different fixed rows supply 13; a root-only presence model
        # cannot justify dropping one of the two valuations.
        assert (sigma(Q,t)*sigma(3,2))%13**2 == 0
        # When 5 is absent, 7 cannot coexist with the lowest exponent
        # of 11,17,23 even if the Euler slot is still vacant.
        ban7 = [p for p in range(11,100) if prime64(p) and p not in [19,*roots] and
                j*i(7,2)*i(p,1 if p%4==1 else 2)>2]
        assert ban7 == [11,17,23]
        # On the high-3, 7-present subdomain, v13≥2 is impossible
        # even allowing every other 1-mod-4 root its cheapest exponent.
        high = j*i(3,6)/i(3,2)*i(7,2)
        assert high*i(13,2)/i(13,1) > 2
        # Once 13 is Euler, all other root exponents must be even.
        high_e13 = i(19,18)*i(Q,t)*i(3,6)*i(7,2)*i(13,1)*prod(i(p,2) for p in roots if p not in (3,13))
        assert high_e13*i(7,4)/i(7,2) > 2
        assert high_e13 < 2
        if t == 2:
            S2 = 10760206295810970254814774980512127221
            # The S2 base is certified in the frozen 2-P7VS2 forest packet.
            # This independent arithmetic implication is conditional on that
            # prime base, so no probable-prime test is substituted here.
            roots5 = (13,37,103,157,211,183361)
            assert all(prime64(p) for p in roots5)
            assert (sigma(Q,2)*sigma(S2,5))%prod(roots5) == 0
            assert i(19,18)*i(Q,2)*i(3,2)*i(S2,5)*i(7,4)*prod(i(p,2) for p in roots5) > 2
            assert sigma(S2,4)%5 == 0
            print(json.dumps({'t':2, '5_absent_7_high_v3_2_implies_vS2_not': [4,5]}),flush=True)
        print(json.dumps({'t':t, 'whole_fiber_closed':False,
            '5_present_implies':{'v5':1, 'v3':2, 'absent':ban5},
            'v3_2_implies_v13_min':2,
            '7_present_implies_absent':ban7,
            '7_present_and_v3_ge_6_implies':{'v13':1,'v7':2}}),flush=True)


if __name__ == '__main__':
    main()
