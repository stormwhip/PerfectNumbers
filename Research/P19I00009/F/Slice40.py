"""Accept just the prior open (anchor 16, pivot height 16, v137=40) child."""
import json
import sys
from math import gcd, prod, isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Check import A, BASE, P, R19, S, T, anchor_packet, sig, state, vp


def check():
    assert __debug__
    anchor_packet(40)
    sys.path.insert(0, str(R19 / 'Paired'))
    import BanCost
    sys.path.insert(0, str(R19.parent / 'PairedAudit'))
    import Many
    rows = {19: 30, T: 2, S: 6, A: 16, P: 16, 137: 40}
    targets = (S, A, P, T)
    owners = (295201, 17226397)
    authentic = BanCost.T.O.owner_registry()
    assert all(authentic(r) for r in rows.keys() | set(owners))
    assert all(all(r % q for q in range(2, isqrt(r) + 1)) for r in owners)
    X, out, D = state(rows)
    z = sig(137, 40)
    assert all(vp(z, r) == vp(D, r) == 1 for r in owners)
    rem = z // prod(owners)
    assert gcd(rem, prod(owners)) == 1 and rem > 1
    assert all(r not in rows for r in owners)
    assert all(out % r == 0 for r in owners)
    assert all(r > (BASE // X).bit_length() + 1 for r in targets)
    assert [rows[r] - vp(out, r) for r in targets] == [5, 15, 15, 1]
    # Many independently checks with NO h6 support bans (a larger superset).
    independent = Many.check(16, P, 16, targets, owners, [(137, 40)])
    # BanCost uses the branch-local support lemmas and a separately written CRT search.
    nonlinear_and_named, unlisted_linear, witness = BanCost.cost(rows, targets, hints=owners)
    assert min(nonlinear_and_named, unlisted_linear) > BASE
    floor = lambda n: len(str(n.numerator // n.denominator)) - 1
    return {'scope': [2, 6, 16, P, 16, 137, 40], 'closed': True,
            'covered': 'one v137 child, not the (16,16) tuple',
            'targets': [str(r) for r in targets], 'forced_parity_owners': owners,
            'unchecked_cofactor_digits': len(str(rem)),
            'independent_floor10': independent,
            'named_or_nonlinear_floor10': floor(nonlinear_and_named),
            'linear_other_floor10': floor(unlisted_linear), 'weakest_linear': witness}


if __name__ == '__main__':
    print(json.dumps(check(), indent=2))
