"""Exact candidate heights for a certified daughter of the recurring square row."""
from math import gcd, prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from CheckFactors import A as SMALL, C as LARGE, U, check

T = 243270318891483838103593381595151809701
Q = 1517447385988826624856071573502814124388188817307601190223067900871037679977
A = 413072548678119968037270164539724036203
C = 596140214398776369195170703414090184896176016975670004579057721761514655872387305576569483369
BOUND = 10**2400
EXPECTED = {(4, SMALL): (39, [2, 6, 8, 10, 12, 16, 18]), (4, LARGE): (27, [4, 6, 10, 12]),
            (6, SMALL): (27, [2, 6, 8, 10, 12]), (6, LARGE): (19, [4, 6])}


def sigma(p, e):
    return (p**(e+1)-1)//(p-1)


def census(ae, satellite):
    fixed = [(19, 30), (T, 2), (Q, 8), (A, ae), (C, 2), (U, 2)]
    x = prod(p**e for p,e in fixed)
    output = prod(sigma(p,e) for p,e in fixed)
    d = output//gcd(x,output)
    if d % satellite or d % satellite**2 == 0:
        raise ValueError('expected a single prepaid satellite unit')
    heights, f = [], 1
    while x*(d//satellite)*satellite**f <= BOUND:
        if f % 2 == 0 or satellite % 4 == f % 4 == 1:
            xx = x*satellite**f
            yy = output*sigma(satellite,f)
            odd = yy//(1+f%2)
            if (gcd(odd,35) == 1 and yy <= 2*xx and xx*(odd//gcd(xx,odd)) <= BOUND
                    and all(odd % p**(e+1) for p,e in [*fixed,(satellite,f)])):
                heights.append(f)
        f += 1
    return f, heights


if __name__ == '__main__':
    check()
    for k,v in EXPECTED.items():
        got = census(*k)
        if got != v:
            raise ValueError((k,got,v))
        print(k,got)
