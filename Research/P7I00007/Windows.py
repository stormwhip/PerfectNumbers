"""Independent exact high-fiber certificate. Python -I -S -B Windows.py [--write]."""
from fractions import Fraction
from itertools import product
from math import gcd, isqrt, prod
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
P, rem = divmod(sum(7**j for j in range(19)), 419)
B = 10**2400
HS = (22, 28, 30, 36, 40, 42, 46, 58)


def admissible(b):
    # Conservative compositeness witnesses, *not* probable-prime proofs.
    if b % 2 == 0 or b in (1, 7, 19, P):
        return False
    def possible(n):
        return all(n == a or pow(a, n-1, n) == 1 for a in (2, 3, 5, 7, 11))
    s = isqrt(b)
    return possible(b) or (s*s == b and s % 4 == 1 and possible(s))


def deficits():
    factors = (2, 13, 19, 15913, 576791)
    assert not rem and prod(factors) == P-1 and all(all(n % k for k in range(2, isqrt(n)+1)) for n in factors)
    assert pow(2,P-1,P) == 1 and all(pow(2,(P-1)//k,P) != 1 for k in factors)  # Lucas
    assert 3**5030 <= B < 3**5031 and 5031 < P
    orders = sorted(d for e in product((0,1), repeat=5) if 1 < (d:=prod(p**a for p,a in zip(factors,e))) <= 5031 and d%2)
    assert orders == [13,19,247]
    caps = {h: {} for h in HS}
    for o in orders:
        unit = pow(2, (P-1)//o, P)
        roots = [pow(unit,j,P) for j in range(1,o) if gcd(j,o)==1]
        m = 1
        # If b^(o-1) < P^(12v), then b < P^v. For v above this
        # truncation depth b is still < P^depth since v<=57.
        depth = (12*57+o-2)//(o-1)
        for z in range(1, depth+1):
            m *= P
            if z > 1:
                # Teichmueller lift: r^P retains residue mod P, gains a digit.
                # Newton digit using r^o=1 mod (m/P) avoids a large exponent.
                step = m//P
                roots = [r + step*((-(pow(r,o,m)-1)//step * r * pow(o,-1,P))%P) for r in roots]
            assert len(set(roots)) == len(roots) and all(0 < r < m and pow(r,o,m)==1 for r in roots)
            cap = P**(12*(57 if z==depth else z))
            for r in roots:
                if r%2 == 0 or r.bit_length()-1 > cap.bit_length()//(o-1) or r**(o-1)>=cap or not admissible(r):
                    continue
                v = z
                while v < 57 and pow(r,o,P**(v+1)) == 1:
                    v += 1
                for h, exc in caps.items():
                    ratio = Fraction(P**(12*min(h-1,v)),r**(o-1))
                    if ratio > 1:
                        exc[r] = max(exc.get(r,1),ratio)
    return caps


def calculate():
    assert __debug__ and 13*6*(7**19-1) > 2*9*5*6*7**18  # I(7^18) I(3^2) I(5)>2
    result = {}
    for h, exc in deficits().items():
        U = prod(exc.values(), start=Fraction(1))
        X = 7**18 * P**h
        T = 419*P * ((P**(h+1)-1)//(P-1))
        D = T//gcd(T,X)
        assert gcd(X,D)==1 and D == T//P and P%4==3
        pairs = {}
        for i in range(h):
            a = max(5, 2*P**i-1)
            c = h-1-i
            if X*a*P**(12*c)*U.denominator > B*U.numerator: continue
            assert i > 0 and a > 419  # QR -> exterior; square atom has order one at P
            # q^alpha and P^c come from ordinary complement R. q may
            # supply 7, so do not charge the unresolved 7-debt here.
            allowed = []
            for alpha in range(1,5031,4):
                qa = a**alpha
                if X*D*qa>B or X*qa*P**(12*c)*U.denominator>B*U.numerator or T*qa**2*P**c>2*B: break
                allowed.append(alpha)
            if allowed: pairs[str(i)] = allowed
        result[str(h)] = {'exception_bases':sorted(exc),'U_numerator':U.numerator,'U_denominator':U.denominator,'windows':pairs}
    return result


if __name__ == '__main__':
    data = calculate()
    path = HERE/'Windows.json'
    if sys.argv[1:] == ['--write']:
        path.write_text(json.dumps(data,indent=2)+'\n',encoding='ascii')
    else:
        assert not sys.argv[1:] and json.loads(path.read_bytes()) == data
    for h,row in data.items():
        print(h, row['windows'])
