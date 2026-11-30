import sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Target

cells = Target.cells
for key in ['18_90', '12_138', '18_92']:
    U = int(cells[key]['U'])
    t0 = time.time()
    f = Target.find_factors(U, budget=15.0)
    print(key, 'bits', U.bit_length(), 'time', round(time.time() - t0, 1),
          'factors', [(p, d, p.bit_length()) for p, d in f.items()], flush=True)
