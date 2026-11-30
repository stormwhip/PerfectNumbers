import sys, json
from pathlib import Path
from math import gcd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Lib
import Compose as C

T, P, E = Lib.T, Lib.P, Lib.E
cells = Lib.all_cells()
for f in (1, 2, 12, 18):
    q = Lib.PIVOT[f]
    Df = C.State([(P, E), (T, f)]).D
    print('f=%d Df bits=%d pivot divides %s' % (f, Df.bit_length(), Df % q == 0), flush=True)
    Cfac = Df // q
    # exact decomposition of each cell D
    bad = 0
    for h, st in sorted(cells[f][0].items()):
        Sq = C.sig_odd(q, h)
        prod_ = Cfac * Sq
        if st.D != prod_:
            bad += 1
            if bad <= 3:
                g = gcd(st.D, prod_)
                print('   h=%d D=%d bits, Cfac*Sq=%d bits, D/(Cfac*Sq) ratio gcd bits %d'
                      % (h, st.D.bit_length(), prod_.bit_length(), g.bit_length()))
    print('   cells where D != Cfac*sig_odd(q,h):', bad, '/', len(cells[f][0]), flush=True)
