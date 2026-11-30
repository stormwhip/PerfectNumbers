import time, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import Lib
import Compose as C

cells = Lib.all_cells()
tot = sum(len(c) for c, _ in cells.values())
print('cells per fiber', {f: len(cells[f][0]) for f in cells}, 'total', tot, flush=True)
pr = Lib.prime_list(10**6)
print('primes<=1e6', len(pr), flush=True)
# benchmark one f=18 cell
st = cells[18][0][list(cells[18][0])[-1]]
D = st.D
print('D bits', D.bit_length(), 'base bits', st.base.bit_length(), flush=True)
t0 = time.time()
k, n = Lib.strip_known(D, Lib.CFAC[18])
k2, U = Lib.trial_strip(n, pr)
print('1e6 sieve time %.2f' % (time.time()-t0), 'U bits', U.bit_length(), 'known', len(k2), flush=True)
pr7 = Lib.prime_list(10**7)
print('primes<=1e7', len(pr7), flush=True)
t0 = time.time()
k3, U2 = Lib.trial_strip(U, pr7)
print('1e7 full sieve time %.2f' % (time.time()-t0), 'U bits', U2.bit_length(), flush=True)
