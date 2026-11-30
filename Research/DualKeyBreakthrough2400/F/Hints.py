"""Inspect known factorisation of the (19,46) q^6 fibre blocks from Q46Hints.json."""
import sys, json
from pathlib import Path
from math import prod, isqrt
sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent
C2 = HERE.parents[1] / 'Conserved2400' / 'C' / 'Phase2'
sys.path.insert(0, str(C2))
import Other46 as O

q, g0, D = O.q, O.g0, O.D
HINTS = json.loads((C2 / 'Q46Hints.json').read_bytes())


def blocks(z, d):
    return dict(O.blocks(z, d))


def known(z, f):
    """known factor list of sigma(z^f) via Phi_d blocks, from hints"""
    fs = []
    for d in range(2, f + 2):
        if (f + 1) % d == 0:
            b = blocks(z, d - 1)[d]
            key = '%d:%d' % (z, d)
            if key in HINTS:
                fac = HINTS[key]
                assert prod(a ** h for a, h in fac) == b
                fs += [(a, h) for a, h in fac]
            else:
                fs += [(b, 1)]
    return fs


if __name__ == '__main__':
    for z, name, cap in ((q, 'q', 6), (g0, 'A6', 28), (D, 'D', 34)):
        for f in range(2, cap + 2, 2):
            fs = known(z, f)
            big = [(a, h) for a, h in fs if a > 10**6]
            # multiplicative structure: which blocks fully factored?
            print(name, f, 'factors', len(fs), '>1e6', len(big),
                  'maxdigits', max((len(str(a)) for a, h in fs), default=0), flush=True)
