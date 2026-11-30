"""Value-10 joint price scan: P=(19^46, q^10, A10^f, 23^h), reviewed Price46 kernel.

Computes the exact weighted lower bound V for weights (1,2,1,1) (cheap; the frozen
q^6 analogue has no loss entries) and records excluded (f,h) cells with V > 10^2400.
"""
import sys, time, json
from pathlib import Path
sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'FinalNight2400' / 'TenNext'))
from Price46 import price, B, sig
Q = 70169234660105574400577005075855017842743056666917902427141
A10 = 4098026841288271
P23 = 23


def dom_after(k, r):
    """Complete direct exponent domain of r after the fixed prefix 19^46 q^k."""
    P = [(19, 46), (Q, k)]
    S = 1
    for p, e in P:
        S *= sig(p, e)
    X = 19**46 * Q**k
    from math import gcd
    C = S // gcd(S, X)
    c = 0
    s = C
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


if __name__ == '__main__':
    t0 = time.time()
    live10, ov10 = dom_after(10, A10)
    live23, ov23 = dom_after(10, P23)
    print('A10 domain', len(live10), live10[:3], live10[-3:], 'overflow', ov10, flush=True)
    print('23 domain', len(live23), live23[:3], live23[-3:], 'overflow', ov23, flush=True)
    rows = {}
    F = [f for f in live10]
    H = [h for h in live23]
    for f in F:
        for h in H:
            V, Qv, E, XC = price([(19, 46), (Q, 10), (A10, f), (P23, h)], [1, 2, 1, 1])
            rows['%d,%d' % (f, h)] = [int(V > B), len(E),
                                      len(str(V.numerator)) - len(str(V.denominator))]
        print('f', f, 'done', round(time.time() - t0, 1), flush=True)
    (HERE / 'Value10.json').write_text(json.dumps({'A10_domain': live10, 'p23_domain': live23,
                                                   'rows': rows}))
    print('total cells', len(rows), 'excluded', sum(v[0] for v in rows.values()),
          'seconds', round(time.time() - t0), flush=True)
