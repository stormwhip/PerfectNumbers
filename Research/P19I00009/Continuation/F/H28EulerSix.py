"""The last fixed-Euler branch in (12,28); no factor of Phi_7(Q) assumed."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from H28Low import P, Q, build, E, O
from H26 import registry
from Close22 import close_leaf

L = 1103383777433431657210307401798547942539908694496045844319834932757406287401803612989


def check():
    assert __debug__
    rows, split, hints, _, remaining = build(1)
    assert split['spectrum'] == list(range(2, 27, 2)) and 6 in remaining
    rows[Q] = 6
    assert (Q**7-1)//(Q-1) == sum(Q**i for i in range(7))
    assert rows[P] == 1 and P+1 == 2*3*61*281*75616811*249225257*L
    reg = registry((HERE/'H28Primes.json', HERE/'H28ExtraPrimes.json'))
    O.owner_registry = lambda: reg
    assert all(reg(q) for q in (*hints, L, 249225257))
    assert E.state(rows)[2] % L == 0
    leaf = close_leaf(rows, [12, 28, P, 1, Q, 6], (*hints, L, 249225257))
    assert leaf['closed'] and leaf['why'] == 'fixed_euler' and leaf['floor'] >= 2400
    # Independent stronger price after splitting Phi_7(Q) (not needed above).
    from H28SquareAxis import SEVEN
    from Close64 import exact_split
    assert SEVEN[0]*SEVEN[1] == sum(Q**i for i in range(7))
    reg = registry(tuple(HERE/n for n in ('H28Primes.json','H28ExtraPrimes.json','H28SecondaryPrimes.json')))
    O.owner_registry = lambda: reg
    assert all(reg(q) for q in SEVEN)
    leaf['seven_axes'] = [exact_split(rows,q,sp) for q,sp in zip(SEVEN, (list(range(2,17,2)),[2,4]))]
    strong = close_leaf(rows,leaf['scope'],(*hints,L,249225257,*SEVEN))
    assert strong['closed'] and strong['why']=='fixed_euler' and strong['floor']==2718
    leaf['factored_floor'] = strong['floor']
    return leaf


if __name__ == '__main__':
    print(json.dumps(check()))
