"""Exact Road B tail census; prime candidates are retained, not asserted prime."""
from functools import cache
from math import isqrt
from pathlib import Path
import sys

V22 = Path(__file__).resolve().parents[2] / 'ProofTreeV22'
sys.path.insert(0, str(V22))
from LTESupply import _orders, _root_ladder, _small_composite
from RoadB import verify_partition
from RoadBChildren import CAP_PRIME, GAP, HORIZON, P, WANT
from Verify import _arithmetic, _floor_log, _prime, _vp


@cache
def premises():
    bound, states, qs, _ = verify_partition()
    st = states[0]
    ar = _arithmetic(st)
    assert bound == 10**2400 and _prime(P) and not ar.conflict
    assert st.exact == ((3, 12), (P, 108), (CAP_PRIME, 1)) and st.euler
    assert _floor_log(bound//ar.x, 5) + 1 < P
    assert tuple(dict(st.exact)[p] - _vp(ar.sigma, p)[0] for p in (P, 3, CAP_PRIME)) == (GAP, WANT, 0)
    return bound//ar.x, st.ban, dict(zip(qs, states))


def divides_sigma(q, n, p):
    """p | sigma(q^(n-1)); works at residue 0 or 1 too."""
    return n % p == 0 if q % p == 1 else pow(q, n, p) == 1


@cache
def census(k=1, num=1, den=1, edge=None):
    """Every tail (q,a,j) with adjusted cost below max(K,(num/den)^j).

    The output is a relaxed superset: a base surviving compositeness tests
    is kept even if its primality has not been proved.
    """
    if not __debug__:
        raise RuntimeError('assertions required')
    assert 1 <= k <= 256 and 1 <= den <= num <= 256 and num <= 2*den
    cap, root_bans, states = premises()
    zero = (root_bans if edge is None else states[edge].ban) | {CAP_PRIME}
    assert all(q <= HORIZON for q in zero - {CAP_PRIME})
    reps = 0
    rows = set()
    uppers = [min(cap, (P**(2*j)*max(k*den**j, num**j)-1)//den**j)
              for j in range(GAP+1)]
    assert uppers == sorted(uppers)
    for d in _orders(P-1):
        if d == 1 or d % 2 == 0 or (HORIZON+1)**(d-1) > uppers[-1]:
            continue
        for j, m, roots in _root_ladder(P, d, GAP):
            firsts = [r + max(0, (HORIZON + m - r)//m)*m for r in roots]
            if min(firsts)**(d-1) > cap:
                break  # higher lift classes are subsets of the current ones
            for q in firsts:
                while q**(d-1) <= uppers[j]:
                    reps += 1
                    if reps > 250000:
                        raise ValueError('tail census work bound exceeded')
                    if (q % 2 and q not in zero and q != P and not _small_composite(q)
                            and isqrt(q)**2 != q
                            and not any(divides_sigma(q, d, z) for z in zero)
                            and pow(q, d, m*P) != 1
                            and pow(2, q-1, q) == 1):
                        # d divides a+1 (both odd) and q**a increases with a.
                        for a in range(d-1, _floor_log(uppers[j], q)+1, 2*d):
                            v3 = _vp(a+1, 3)[0] if q % 3 == 1 else 0
                            if v3 <= WANT and not any(divides_sigma(q, a+1, z) for z in zero):
                                rows.add((q, a, j, v3))
                    q += m
    return reps, tuple(sorted(rows))


def test():
    giant = 186118267689687751226487531650514625995310698194076157028092791953985281100999443377840439042887294460469331775859813900356585392943147102531
    small = ((159738511301,2,2,0), (giant,2,25,0))
    assert 1194649 == 1093**2 and pow(2,1194648,1194649) == 1
    for q, count in [(None,9), (41,7), (43,7)]:
        assert census(4,1,1,q) == (427,small)
        assert census(16,1,1,q) == (855,small)
        reps, rows = census(256,1,1,q)
        assert reps == 3423 and len(rows) == count and all(a == 2 for _,a,_,_ in rows)
        assert all(p**a < 256*P**(2*j) for p,a,j,_ in rows)
        assert census(256,21,20,q) == (reps,rows)
        print(f'PASS edge={q}: K=4/16/256 retained 2/2/{count}; P-depths {[j for _,_,j,_ in rows]}')


if __name__ == '__main__':
    test()
