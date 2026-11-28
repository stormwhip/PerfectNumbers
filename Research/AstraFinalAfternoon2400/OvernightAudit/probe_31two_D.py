import runpy
from math import gcd

Bm = runpy.run_path('OvernightAudit/audit_11x16_b.py')
St = Bm['St']


def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def mobius(m):
    r = 1
    p = 2
    while p * p <= m:
        if m % p == 0:
            m //= p
            if m % p == 0:
                return 0
            r = -r
        p += 1
    if m > 1:
        r = -r
    return r


def phi(n, x):
    num = den = 1
    for d in divisors(n):
        mu = mobius(n // d)
        if mu == 1:
            num *= x ** d - 1
        elif mu == -1:
            den *= x ** d - 1
    return num // den


for h in (4, 6, 130):
    s = St(((31, 2), (331, h)))
    D = s.D
    cand = 3 * phi(h + 1, 331)
    print('h', h, 'D == 3*Phi_{h+1}(331):', D == cand,
          'D digits', len(str(D)), 'candidate digits', len(str(cand)),
          'ratio', D // gcd(D, cand))
