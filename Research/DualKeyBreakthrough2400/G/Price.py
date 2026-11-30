"""G: exact price floors and joint supply/kernel inequalities for (3,12).

Reuses the frozen repository price machine (AstraFinalAfternoon2400/Three) as a
read-only library: Prices.py / CleanPrice.py / Explore.py / Emitters.py at the
frozen baseline 32fec6a0.  Every final comparison below is an exact integer
comparison with B = 10^2400.
"""
import sys
from fractions import Fraction as F
from math import gcd, isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
THREE = ROOT / 'Research' / 'AstraFinalAfternoon2400' / 'Three'
sys.path.insert(0, str(THREE))

from Prices import B, vp, sig, floor10              # noqa: E402
from CleanPrice import price2                        # noqa: E402
from Explore import CASES                            # noqa: E402
from Emitters import certificate                     # noqa: E402

q = 797161
p = 398581

def run():
    out = {}
    for h in (102, 108):
        rows = CASES['12-1-%d' % h]
        R, fixed, odd, X, S, D, spec = certificate(rows)
        assert odd == 1 and fixed[q] == 1
        V, E = price2(rows, p)
        V = F(V)
        assert len(E) <= 1
        c = fixed[p] - vp(S, p)
        assert c == h - 1 and D == sig(p, h)
        out[h] = dict(V=V, losses=E, c=c, X=X, D=D)
        print('h=%d  X digits %d  D digits %d  demand c=%d  price floor log10 V = %d  losses=%d'
              % (h, len(str(X)), len(str(D)), c, floor10(V), len(E)))

    # branch C: fixed prefix 3^12 * 797161^96, target 797161 demand 95
    rows = CASES['12-96']
    R, fixed, odd, X, S, D, spec = certificate(rows)
    assert odd == 0 and spec == [(q, 97, D)]
    V, E = price2(rows, q)
    Vc = F(V)
    c = fixed[q] - vp(S, q)
    assert c == 95
    print('C   X digits %d  D digits %d  demand c=%d  price floor log10 V = %d  losses=%d'
          % (len(str(X)), len(str(D)), c, floor10(Vc), len(E)))
    out['C'] = dict(V=Vc, losses=E, c=c, X=X, D=D)

    import json
    print('json-ready keys', list(out), 'V floors', {str(k): floor10(v['V']) for k, v in out.items()})
    return out

if __name__ == '__main__':
    run()
