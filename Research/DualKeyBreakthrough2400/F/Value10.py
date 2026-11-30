"""Value-10 exact joint domain and weighted-price exclusions for (19,46).

Prefix  X = 19^46 q^10 A10^f 23^h  (all exponents even), f=v_A10(N), h=v_23(N).
Necessary conditions implemented exactly:
  (D1) v_p(sigma(X)) <= v_p(X) for every fixed prime p (otherwise sigma(X)|2N
       forces more of p in N than the exact exponent declares);
  (D2) X*A <= B  with A = sigma(X)/gcd(sigma(X),X)  (N = X*A*H, H>=1).
Then the reviewed integer weighted supplier price (Price46.price) is evaluated.
"""
import sys, json, time
from pathlib import Path
from math import gcd, prod
from functools import cache
sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'FinalNight2400' / 'TenNext'))
from Price46 import price, sig, B
Q = 70169234660105574400577005075855017842743056666917902427141
A10 = 4098026841288271
P23 = 23


@cache
def sigma(p, e):
    return (p**(e + 1) - 1) // (p - 1)


def direct_domain(k, r):
    """complete direct exponent domain of one next prime r after 19^46 q^k"""
    X0 = 19**46 * Q**k
    S0 = sigma(19, 46) * sigma(Q, k)
    C = S0 // gcd(S0, X0)
    c = 0
    s = C
    while s % r == 0:
        c += 1
        s //= r
    live, overflow = [], None
    f = c
    while True:
        Y = X0 * r**f
        if Y * s > B:
            overflow = f
            return live, overflow
        if not (f % 2 and not (r % 4 == f % 4 == 1)):
            Z = S0 * sigma(r, f)
            Dl = Z // gcd(Z, Y)
            if not gcd(Dl, Y) > 1 and Z <= 2 * Y and Y * Dl <= B:
                live.append(f)
        f += 1


def joint_ok(f, h):
    rows = [(19, 46), (Q, 10), (A10, f), (P23, h)]
    X = prod(p**e for p, e in rows)
    S = prod(sigma(p, e) for p, e in rows)
    for p, e in rows:
        t = S
        n = 0
        while t % p == 0:
            t //= p
            n += 1
        if n > e:
            return 'inner', None
    g = gcd(S, X)
    A = S // g
    if X * A > B:
        return 'size', None
    return 'live', X


if __name__ == '__main__':
    t0 = time.time()
    l10, o10 = direct_domain(10, A10)
    l23, o23 = direct_domain(10, P23)
    raw10 = list(l10)
    # The published price (prefix 19^46 q^10 A10^f) already excludes f = 22..36;
    # only f = 2..20 survives (TenNext/Proof46.md, reviewed).
    l10 = [f for f in l10 if f <= 20]
    print('A10 domain', len(l10), l10[0], l10[-1], 'overflow', o10, flush=True)
    print('23 domain', len(l23), l23[0], l23[-1], 'overflow', o23, flush=True)
    cells = {}
    for f in l10:
        for h in l23:
            if not (f % 2 == 0 and h % 2 == 0):
                continue
            st, X = joint_ok(f, h)
            cells['%d,%d' % (f, h)] = [st]
        print('direct f', f, round(time.time() - t0, 1), flush=True)
    live = [k for k, v in cells.items() if v[0] == 'live']
    print('direct live', len(live), 'of', len(cells), flush=True)
    # price
    for k in live:
        f, h = map(int, k.split(','))
        V, Qv, E, XC = price([(19, 46), (Q, 10), (A10, f), (P23, h)], [1, 2, 1, 1])
        cells[k] = ['excluded' if V > B else 'residual', len(E),
                    len(str(V.numerator)) - len(str(V.denominator))]
    print('price done', round(time.time() - t0), flush=True)
    (HERE / 'Value10.json').write_text(json.dumps({'A10_domain_raw': raw10, 'A10_domain': l10,
                                                   'A10_overflow': o10,
                                                   'p23_domain': l23, 'p23_overflow': o23,
                                                   'cells': cells}))
    inc = [k for k, v in cells.items() if v[0] == 'excluded']
    res = [k for k, v in cells.items() if v[0] == 'residual']
    print('excluded', len(inc), 'residual', len(res), 'inner/size',
          sum(1 for v in cells.values() if v[0] in ('inner', 'size')), flush=True)
