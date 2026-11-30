"""Hunt additional prime roots of a fiber's exact D: extended trial division
and Pollard-Brent / ECM.  Discovery only; writes Keys13/Roots-*.json."""
import argparse
import json
import sys
import time
from math import gcd, isqrt
from pathlib import Path

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
from Grow13 import (FACTORS, PIVOTS, B, domain, divisors, cyc, primes_upto,  # noqa: E402
                    proof_kind, C)
import sympy  # noqa: E402


def brent(n, seed=2, max_iter=1 << 22):
    if n % 2 == 0:
        return 2
    y, c, m = seed, 1, 128
    g = r = q = 1
    while g == 1:
        x = y
        for _ in range(r):
            y = (y * y + c) % n
        k = 0
        while k < r and g == 1:
            ys = y
            for _ in range(min(m, r - k)):
                y = (y * y + c) % n
                q = q * abs(x - y) % n
            g = gcd(q, n)
            k += m
        r <<= 1
        if r > max_iter:
            return None
    if g == n:
        while True:
            ys = (ys * ys + c) % n
            g = gcd(abs(x - ys), n)
            if g > 1:
                break
    return None if g == n else g


def split(n, bits_cap=64, rounds=8):
    """Find a nontrivial factor of n with factors <= ~2^bits_cap."""
    f = brent(n)
    if f:
        return f
    return None


def squash(n, out, depth=0):
    if n == 1:
        return
    if sympy.isprime(n):
        out[n] = out.get(n, 0) + 1
        return
    if depth > 6:
        return
    if n < 2**80:
        try:
            got = sympy.factorint(n)
            for p, e in got.items():
                p = int(p)
                if sympy.isprime(p):
                    out[p] = out.get(p, 0) + e
            return
        except Exception:
            pass
    f = split(n)
    if f is None or f == n:
        return
    for part in (f, n // f):
        squash(part, out, depth + 1)


def hunt(p, e, f, trial_limit=10**8, ecm_budget=120.0):
    q = PIVOTS[p, e]
    s = C.State([(p, e), (q, f)])
    D = s.D
    known = {}
    # extended trial division
    t0 = time.time()
    new = {}
    n = D
    for pr in primes_upto(trial_limit):
        if n % pr == 0:
            c = 0
            while n % pr == 0:
                n //= pr
                c += 1
            new[pr] = new.get(pr, 0) + c
            if n == 1:
                break
    tn = time.time() - t0
    # 2. squash residual with factorint/pollard when small
    before = dict(new)
    if n > 1 and n.bit_length() <= 224:
        squash(n, new)
    tn2 = time.time() - t0
    return {'p': p, 'e': e, 'f': f, 'D_bits': D.bit_length(),
            'new': {z: c for z, c in new.items()},
            'trial_seconds': round(tn, 2), 'total_seconds': round(tn2, 2)}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--key', default='13:6')
    ap.add_argument('--fs', required=True)
    ap.add_argument('--trial', type=int, default=10**8)
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    p, e = map(int, a.key.split(':'))
    out = {}
    for f in [int(x) for x in a.fs.split(',')]:
        rec = hunt(p, e, f, trial_limit=a.trial)
        new = rec['new']
        rec['new_sorted'] = [[z, c, z.bit_length(), proof_kind(z) or 'NEEDCERT']
                             for z, c in sorted(new.items())]
        out[f] = rec
        print('f', f, 'D', rec['D_bits'], 'bits', rec['trial_seconds'], 's',
              [(z, z.bit_length(), proof_kind(z) or 'NEED') for z in sorted(new)],
              flush=True)
    if a.out:
        (H / a.out).write_text(json.dumps(out), encoding='utf8')
