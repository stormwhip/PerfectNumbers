"""Quantify the remaining linear Euler relaxations for exact h6 137^6; NOT closure."""
from fractions import Fraction
from itertools import product
from math import isqrt, prod
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Check import A, BASE, P, R19, S, T, anchor_packet, sig, state, vp


def floor10(x):
    return len(str(int(x))) - 1


def check():
    assert __debug__
    anchor_packet(6)
    sys.path.insert(0, str(R19 / 'Paired'))
    import BanCost as K
    rows = {19: 30, T: 2, S: 6, A: 16, P: 16, 137: 6}
    targets = S, A, P, T
    owners = 8933, 745603139
    X, out, D = state(rows)
    reg = K.T.O.owner_registry()
    assert all(reg(r) for r in rows.keys() | set(owners))
    assert prod(owners) == sig(137, 6)
    assert all(vp(D, r) == 1 for r in owners)
    # Same replayed branch-local support theorem and net prices as in BanCost.cost.
    prev = K.T.ratio
    K.T.ratio = K.admissible_ratio
    try:
        raw, ref, costs, losses, gaps = K.T.cost(rows, targets, hints=owners, details=True)
    finally:
        K.T.ratio = prev
    assert all(r in costs for r in owners)
    threshold = raw / BASE
    assert raw / ref > BASE and threshold > 1
    Y = prod(r**g for r, g in zip(targets, gaps))
    ext = BASE // (X * D)
    maxcost = max([1, *costs.values()])
    assert all(e % 2 == 0 for e in rows.values())
    # Only unnamed linear Euler remains: the named e=1 alternatives were already covered by ref.
    blocks = [sig(r, e) for r, e in rows.items()]
    worst = Fraction(1)
    widest = None
    inside, outside = [], []
    for ix in product(*(range(g + 1) for g in gaps)):
        M = prod(r**j for r, j in zip(targets, ix))
        q0 = max(3, 2*M - 1)
        if Fraction(M*M, q0) < threshold:
            continue
        for i, Z in enumerate(blocks):
            # If q | Z, the complementary integer lies in the positive -Z class.
            if q0*((-Z) % M or M) <= Z:
                inside.append([ix, list(rows)[i]])
        # For an exterior q, joint refund <= 3*M*Y*maxcost/(2*q^2).
        square = 3*M*Y*maxcost/(2*threshold)
        Hi = min(ext, int(M*M/threshold), isqrt(int(square)))
        if Hi < q0:
            continue
        Klast = (Hi + 1) // (2*M)
        Klast -= (Klast + 1) % 2
        assert Klast >= 1 and 2*M*Klast - 1 <= Hi < 2*M*(Klast + 2) - 1
        outside.append(ix)
        if widest is None or Klast > widest[0]:
            widest = Klast, ix
        refund = min(Fraction(M*M, q0), Fraction(3*M*Y, 2*q0*q0)*maxcost)
        if refund > worst:
            worst, wx = refund, ix
    assert widest and raw/worst <= BASE
    return {'scope': [2, 6, 16, P, 16, 137, 6], 'status': 'relaxation retains candidates',
            'named_and_nonlinear_floor10': floor10(raw/ref),
            'remaining_internal_block_pairs': len(inside),
            'remaining_exterior_return_vectors': len(outside),
            'largest_odd_multiplier_bound': str(widest[0]), 'widest_vector': widest[1],
            'weakest_exterior_vector': wx, 'weakest_exterior_floor10': floor10(raw/worst)}


if __name__ == '__main__':
    print(json.dumps(check(), indent=2))
