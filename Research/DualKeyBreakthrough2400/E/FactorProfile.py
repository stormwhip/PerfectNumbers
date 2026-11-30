"""Fast factor profile of the remaining (19,30) first fibers.

numpy segmented sieve for candidate primes r = 1 mod 26 (f=12) or 1 mod 38 (f=18);
same for all primes when factoring small D1, D2.
"""
from pathlib import Path
import sys, time
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'Research/Nov25/Compose'))
import Compose as C
from sympy import factorint, isprime

B = 10**2400
P, E = 19, 30
T = 243270318891483838103593381595151809701

def primes_np(limit):
    """All primes < limit as int64 array (limit up to ~2e9)."""
    bs = np.ones(limit, dtype=bool); bs[0:2] = False
    for i in range(2, int(limit**0.5)+1):
        if bs[i]: bs[i*i::i] = False
    return np.nonzero(bs)[0]

def machine(f):
    return C.State([(P,E),(T,f)])

def profile_f12(limit=10**8, step=26):
    s = machine(12); D = s.D; n = D; found = []; t0 = time.time()
    pr = primes_np(limit)
    cand = pr[(pr % step == 1) & (pr > step)]
    print('sieve %d -> %d primes, %d candidates ==1 mod %d (%.1fs)' % (limit, len(pr), len(cand), step, time.time()-t0), flush=True)
    for r in cand:
        r = int(r)
        if n % r == 0:
            k = 0
            while n % r == 0: n //= r; k += 1
            found.append((r, k)); print('  found', r, '^', k, 'remaining bits', n.bit_length(), flush=True)
    print('f=12 D bits', D.bit_length(), 'factors', found, 'cofactor bits', n.bit_length(),
          'cofactor prime', isprime(n) if n > 1 else None, 'time %.1fs' % (time.time()-t0), flush=True)
    return found, n

def profile_f18(limit=10**8, step=38):
    s = machine(18); D = s.D; n = D; found = []; t0 = time.time()
    pr = primes_np(limit)
    cand = pr[(pr % step == 1) & (pr > step)]
    print('sieve %d -> %d primes, %d candidates ==1 mod %d (%.1fs)' % (limit, len(pr), len(cand), step, time.time()-t0), flush=True)
    for r in cand:
        r = int(r)
        if n % r == 0:
            k = 0
            while n % r == 0: n //= r; k += 1
            found.append((r, k)); print('  found', r, '^', k, 'remaining bits', n.bit_length(), flush=True)
    print('f=18 D bits', D.bit_length(), 'factors', found, 'cofactor bits', n.bit_length(),
          'cofactor prime', isprime(n) if n > 1 else None, 'time %.1fs' % (time.time()-t0), flush=True)
    return found, n

if __name__ == '__main__':
    for f in (1,2):
        s = machine(f)
        print('f=%d D bits %d factorint...' % (f, s.D.bit_length()), flush=True)
        fs = factorint(s.D)
        print('  f=%d full factorization:' % f, {int(r): int(k) for r,k in fs.items()}, flush=True)
    profile_f12()
    profile_f18()
