import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sympy.ntheory.ecm import _ecm_one_factor
import json
HERE = Path(__file__).resolve().parent
cells = json.loads((HERE/'Cells.json').read_text())
for key in ['12_138', '18_102', '12_136', '18_90']:
    U = int(cells[key]['U'])
    print(key, 'U bits', U.bit_length(), flush=True)
    for (B1, B2, mc) in ((2000, 20000, 10), (10000, 100000, 20)):
        t0 = time.time()
        g = _ecm_one_factor(U, B1=B1, B2=B2, max_curve=mc)
        dt = time.time()-t0
        print('  B1=%d curves=%d time=%.2fs factor=%s' % (B1, mc, dt, (g.bit_length() if g else None)), flush=True)
        if g and 1 < g < U:
            break
