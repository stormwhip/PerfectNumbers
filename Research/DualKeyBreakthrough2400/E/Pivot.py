"""Second-pivot reconstruction for (19,30): machine D and small-factor profile."""
from pathlib import Path
import sys, time
from math import gcd, prod
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'Research/Nov25/Compose'))
sys.path.insert(0, str(ROOT/'Research/Session20261126'))
import Compose as C
from sympy import factorint, isprime

B = 10**2400
P, E = 19, 30
T = 243270318891483838103593381595151809701

def machine_D(f):
    s = C.State([(P,E),(T,f)])
    return s

def profile(f, limit=10**7):
    s = machine_D(f)
    D = s.D
    t0 = time.time()
    fs = factorint(D, limit=limit)
    dt = time.time()-t0
    small = {int(r):int(k) for r,k in fs.items() if int(r) <= limit}
    cof = 1
    for r,k in fs.items():
        if int(r) > limit: cof *= int(r)**int(k)
    print('f=%2d D bits=%5d base bits=%5d small(<%g)=%s cof bits=%d cof prime=%s t=%.1fs'
          % (f, D.bit_length(), s.base.bit_length(), limit, small, cof.bit_length(),
             isprime(cof) if cof > 1 else None, dt), flush=True)
    return s, small, cof

if __name__ == '__main__':
    for f in (1,2,6,8,12,18):
        profile(f)
