"""Rank the 319 remaining exact cells by base bit gap to B = 10^2400."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from K712 import *

def cells():
    rows = space()
    rem = residual()
    out = []
    for tag, v in rem.items():
        P = rows[tag]
        if v is None:
            out.append((tag, None, P))
        else:
            for h in v['exponents']:
                out.append((tag, h, P + [(v['pivot'], h)]))
    return out

if __name__ == '__main__':
    assert __debug__
    lg = (10 ** 2400).bit_length()
    res = []
    for tag, h, pk in cells():
        s = state(pk)
        assert not s.conflict
        res.append((lg - s.base.bit_length(), tag, h, s.base.bit_length(), s.D.bit_length()))
    res.sort()
    print('total cells', len(res), 'B bits', lg)
    for g, tag, h, bb, db in res[:40]:
        print(f'gap={g:5d} base_bits={bb:5d} D_bits={db:5d} {tag} h={h}')
