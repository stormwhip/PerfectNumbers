"""Replay certified descendant exclusions in the (12,26) and (12,28) cells."""

import json
from math import prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.append(str(HERE.parents[2] / 'AstraFinalAfternoon2400/Nineteen'))

from Close22 import close_leaf, exact_split
import H26Banks
import H28Low
from H26 import O, R
from Pock import verify as verify_prime


H26_SIX_OWNER = 871207608053770672186963075373932247187645768110911
H26_EIGHT_FACTOR = 40568503867246440231841
H26_EIGHT_OWNER = 45235464401387197426890170664283552147
H26_EIGHT_PRIME = 10880977115758167306478912664977
H26_EIGHTEEN_FACTORS = (142542766844869, 17696135185559)
H28_OWNER = 384532947544139825108716627
H28_PRIME = 9155546370098567264493253
H28_SQUARE_OWNER = 5633312291702496136414396731331761398948833
H28_SQUARE_PRIME = 2544864990549007079741
H28_LAST_OWNER = 20487221707861051015170103148614510328735142211714574548939345813884301
H28_LAST_PRIME = 84176344987842383616822053325154078609795957
H28_LAST_PRIME_CHILD = 20840169563080227327660937
H28_FACTORS = (3, 19, 4482429826657, H28_OWNER)
H28_SQUARE_FACTORS = (3, 31, 25261, 11173, H28_SQUARE_OWNER)
H28_FOURTH_FACTOR = 52016711435812397551
H28_FOURTH_CHAIN = (
    562269095630462932993,
    2038370641899176865824865116585436301,
    250651931428634180126298317586754105418372914837,
    1503911588571805080757789905520524632510237489023,
    61686619521749248921891010262940675937821663552964051020838234931601,
    844426287258382552220914131417111221033842342237178442780625279180644298495468261,
)
H28_FOURTH_OWNER = H28_FOURTH_CHAIN[-1]
PRIME_BOOK = {
    str(H26_SIX_OWNER): [(47382011, 1, 2), (29804209, 1, 2), (712171, 1, 2),
                         (739, 1, 2), (7, 1, 2), (5, 1, 2), (3, 2, 3)],
    str(H26_EIGHT_FACTOR): [(1734576416879, 1, 2)],
    str(H26_EIGHT_OWNER): [(H26_EIGHT_PRIME, 1, 2)],
    str(H26_EIGHT_PRIME): [(2740599943, 1, 2), (2802749, 1, 2)],
    str(H28_OWNER): [(H28_PRIME, 1, 2)],
    str(H28_PRIME): [(2691310120985195081, 1, 2)],
    str(H28_SQUARE_OWNER): [(49450514482307, 1, 2), (H28_SQUARE_PRIME, 1, 2)],
    str(H28_SQUARE_PRIME): [(2511053893, 1, 2), (3050951, 1, 2)],
    str(H28_LAST_OWNER): [(H28_LAST_PRIME, 1, 2)],
    str(H28_LAST_PRIME): [(H28_LAST_PRIME_CHILD, 1, 2)],
    str(H28_LAST_PRIME_CHILD): [(8998054861, 1, 2), (21743983, 1, 2)],
    str(H28_FOURTH_FACTOR): [(16542387837559, 1, 2)],
    str(H28_FOURTH_CHAIN[0]): [(6901429, 1, 2), (257627, 1, 2)],
    **{str(prime): [(factor, 1, 2)] for factor, prime in zip(H28_FOURTH_CHAIN, H28_FOURTH_CHAIN[1:])},
}


def checked_axis(rows, scope, hints, factors, owner, spectrum, excluded):
    registry = O.owner_registry()
    certified = {q for q in (*hints, *factors) if str(q) in PRIME_BOOK}
    assert all(verify_prime(q, PRIME_BOOK, registry) for q in certified)
    assert all(registry(q) for q in factors if q not in certified)
    assert R.C.sigma(*scope[-2:]) % prod(factors) == 0
    old_registry = O.owner_registry
    O.owner_registry = lambda: lambda q: q in certified or registry(q)
    try:
        split = exact_split(rows, owner, spectrum)
        leaves = [close_leaf({**rows, owner: e}, scope + [owner, e], (*hints, *factors))
                  for e in excluded]
    finally:
        O.owner_registry = old_registry
    assert [leaf['scope'] for leaf in leaves] == [scope+[owner,e] for e in excluded]
    assert all(leaf['closed'] for leaf in leaves)
    remaining = sorted(set(spectrum) - set(excluded))
    return dict(scope=scope, split=split, excluded=excluded, remaining=remaining, leaves=leaves)


def h26_six():
    root, hints = H26Banks.setup()
    p = H26Banks.P
    assert 6 in root['primary']['spectrum']
    rows = {**H26Banks.seed(26), p: 6}
    return checked_axis(rows, [12, 26, p, 6], hints, (127, 18974257, 185181981979, H26_SIX_OWNER),
                        H26_SIX_OWNER, [2, 4, 6, 8, 10], [4, 6, 8, 10])


def h26_eight():
    root, hints = H26Banks.setup()
    p = H26Banks.P
    assert 8 in root['primary']['spectrum']
    rows = {**H26Banks.seed(26), p: 8}
    factors = (7, 19, 646981, 4024507, 40043070799, 11149804207, H26_EIGHT_FACTOR, H26_EIGHT_OWNER)
    return checked_axis(rows, [12, 26, p, 8], hints, factors, H26_EIGHT_OWNER,
                        [2, 4, 6, 8, 10, 12], [6, 8, 10, 12])


def h26_eighteen():
    root, hints = H26Banks.setup()
    p = H26Banks.P
    assert 18 in root['primary']['spectrum']
    rows = {**H26Banks.seed(26), p: 18}
    return checked_axis(rows, [12, 26, p, 18], hints, H26_EIGHTEEN_FACTORS,
                        H26_EIGHTEEN_FACTORS[-1], list(range(2, 29, 2)), list(range(6, 29, 2)))


def h28():
    rows, _, hints, _, remaining = H28Low.build(1)
    assert 2 in remaining
    rows[H28Low.Q] = 2
    scope = [12, 28, H28Low.P, 1, H28Low.Q, 2]
    return checked_axis(rows, scope, hints, H28_FACTORS,
                        H28_OWNER, list(range(2, 19, 2)), list(range(6, 19, 2)))


def h28_square():
    rows, _, hints, _, remaining = H28Low.build(1)
    assert 2 in remaining
    rows[H28Low.Q] = 2
    assert R.C.sigma(H28Low.Q, 2) == prod(H28_FACTORS)
    rows[H28_OWNER] = 2
    scope = [12, 28, H28Low.P, 1, H28Low.Q, 2, H28_OWNER, 2]
    return checked_axis(rows, scope, (*hints, *H28_FACTORS), H28_SQUARE_FACTORS,
                        H28_SQUARE_OWNER, [2, 4, 6, 8, 10], [4, 6, 8, 10])


def h28_double_square():
    rows, _, hints, _, remaining = H28Low.build(1)
    assert 2 in remaining
    assert R.C.sigma(H28Low.Q, 2) == prod(H28_FACTORS)
    assert R.C.sigma(H28_OWNER, 2) == prod(H28_SQUARE_FACTORS)
    rows.update({H28Low.Q: 2, H28_OWNER: 2, H28_SQUARE_OWNER: 2})
    scope = [12, 28, H28Low.P, 1, H28Low.Q, 2, H28_OWNER, 2, H28_SQUARE_OWNER, 2]
    return checked_axis(rows, scope, (*hints, *H28_FACTORS, *H28_SQUARE_FACTORS),
                        (3, 13, 71263, 557334439, H28_LAST_OWNER), H28_LAST_OWNER,
                        [2, 4, 6], [2, 4, 6])


def h28_fourth():
    rows, _, hints, _, remaining = H28Low.build(1)
    assert 2 in remaining
    assert R.C.sigma(H28Low.Q, 2) == prod(H28_FACTORS)
    rows.update({H28Low.Q: 2, H28_OWNER: 4})
    scope = [12, 28, H28Low.P, 1, H28Low.Q, 2, H28_OWNER, 4]
    return checked_axis(rows, scope, (*hints, *H28_FACTORS), (497771, H28_FOURTH_FACTOR, H28_FOURTH_OWNER),
                        H28_FOURTH_OWNER, [2, 4], [2, 4])


if __name__ == '__main__':
    assert __debug__
    checks = {'h26_six': h26_six, 'h26_eight': h26_eight, 'h26_eighteen': h26_eighteen,
              'h28': h28, 'h28_square': h28_square, 'h28_double_square': h28_double_square,
              'h28_fourth': h28_fourth}
    assert len(sys.argv) == 2 and sys.argv[1] in checks
    print(json.dumps(checks[sys.argv[1]](), sort_keys=True), flush=True)
