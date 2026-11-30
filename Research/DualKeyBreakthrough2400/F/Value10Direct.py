"""Fast value-10 joint direct domain (no price kernel): necessary conditions only.

X = 19^46 q^10 A10^f 23^h, all exponents even.
 (D1) v_p(sigma(X)) <= v_p(X) for every fixed prime p (exact-exponent consistency);
 (D2) X*A <= B with A = sigma(X)/gcd(sigma(X),X)  (N = X*A*H, H>=1).
Both conditions are unconditional (no Euler assumption).  Writes Value10Direct.json.
"""
import sys, json, time
from pathlib import Path
from math import gcd, prod
from functools import cache
sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'FinalNight2400' / 'TenNext'))
from Price46 import sig, B
Q = 70169234660105574400577005075855017842743056666917902427141
A10 = 4098026841288271


def dom(k, r):
    S = sig(19, 46) * sig(Q, k)
    X = 19**46 * Q**k
    C = S // gcd(S, X)
    c, s = 0, C
    while s % r == 0:
        c += 1
        s //= r
    live, overflow = [], None
    f = c
    while True:
        Y = X * r**f
        if Y * s > B:
            overflow = f
            return live, overflow
        if not (f % 2 and not (r % 4 == f % 4 == 1)):
            Z = S * sig(r, f)
            Dl = Z // gcd(Z, Y)
            if not gcd(Dl, Y) > 1 and Z <= 2 * Y and Y * Dl <= B:
                live.append(f)
        f += 1


@cache
def sigma(p, e):
    return (p**(e + 1) - 1) // (p - 1)


def state(f, h):
    rows = [(19, 46), (Q, 10), (A10, f), (23, h)]
    X = prod(p**e for p, e in rows)
    S = prod(sigma(p, e) for p, e in rows)
    for p, e in rows:
        t, n = S, 0
        while t % p == 0:
            t //= p
            n += 1
        if n > e:
            return 'inner'
    A = S // gcd(S, X)
    if X * A > B:
        return 'size'
    return 'live'


if __name__ == '__main__':
    t0 = time.time()
    l10, o10 = dom(10, A10)
    l23, o23 = dom(10, 23)
    cells = {}
    for f in l10:
        for h in l23:
            if f % 2 == 0 and h % 2 == 0:
                cells['%d,%d' % (f, h)] = state(f, h)
    out = {'A10_domain_raw': l10, 'A10_overflow': o10,
           'p23_domain': l23, 'p23_overflow': o23,
           'A10_domain_local_alpha_ge_5': [f for f in l10 if f <= 20],
           'cells': cells}
    (HERE / 'Value10Direct.json').write_text(json.dumps(out))
    from collections import Counter
    print(Counter(cells.values()), 'seconds', round(time.time() - t0))
