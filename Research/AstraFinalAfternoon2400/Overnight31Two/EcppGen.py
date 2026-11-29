"""Discovery-side ECPP chain generator (Atkin-Goldwasser-Kilian) for primes  > 2**64.

Produces rows in exactly the format replayed by NightSevenForest/Release/PrimeCheck.level:
    level(n,t,s,a,P): m=n+1-t, s|m, q=m//s prime with q > (n^(1/4)+2)^2,
    curve y^2=x^3+ax+b over F_n of order m, P a point, sP affine, q(sP)=O.
Only class-number-one CM discriminants are used (j-invariant tables), which is
enough for a downrun because a fresh discriminant is tried at every level.
"""
import sys
import time
from math import gcd, isqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'Research/NightSevenForest/Release'))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'Research/AstraFinalAfternoon2400/ThirtyOne'))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'Research/Session20261126'))
import sympy
from sympy.ntheory.residue_ntheory import sqrt_mod
from PivotCheck import C

# discriminant -> (j-invariant, |D|)
CM = {
    -3: (0, 3),
    -4: (1728, 4),
    -7: (-3375, 7),
    -8: (8000, 8),
    -11: (-32768, 11),
    -12: (54000, 12),
    -16: (287496, 16),
    -19: (-884736, 19),
    -27: (-12288000, 27),
    -28: (16581375, 28),
    -43: (-884736000, 43),
    -67: (-147197952000, 67),
    -163: (-262537412640768000, 163),
}


def cornacchia(d, m):
    """Solve x^2 + d*y^2 = m with gcd(x,y)=1 (d>0), or None."""
    if m <= d:
        neg = (-d) % m
        r0 = sqrt_mod(neg, m, all_roots=False)
        if r0 is None:
            return None
    else:
        neg = (-d) % m
        r0 = sqrt_mod(neg, m, all_roots=False)
        if r0 is None:
            return None
    if r0 > m // 2:
        r0 = m - r0
    a, b = m, r0
    lim = isqrt(m)
    while b > lim:
        a, b = b, a % b
    x = b
    if x * x > m:
        return None
    y2 = (m - x * x) // d
    if y2 * d != m - x * x:
        return None
    y = isqrt(y2)
    if y * y != y2:
        return None
    return x, y


def repr_4n(n, D):
    """Return (t, v) with t^2 + |D| v^2 = 4n, or None."""
    d = abs(D)
    m = 4 * n
    # sqrt(-d) mod 4n via CRT: mod 4 and mod n
    if d % 4 == 0:
        r4 = 0
    else:
        r4 = 1 if (-d) % 4 == 1 else None
        if r4 is None:
            return None
    rn = sqrt_mod((-d) % n, n, all_roots=False)
    if rn is None:
        return None
    # combine r4 mod 4 and rn mod n
    # r = r4 + 4*k, 4k = rn - r4 mod n => k = (rn-r4)*inv(4,n) mod n
    k = ((rn - r4) * pow(4, -1, n)) % n
    r = r4 + 4 * k
    if (r * r + d) % m != 0:
        return None
    # Cornacchia on m with d
    res = cornacchia(d, m)
    if res is None:
        return None
    x, y = res
    # x^2 + d y^2 = 4n; t=x, v=y
    if x * x + d * y * y != m:
        return None
    return x, y


class Curve:
    def __init__(self, n, a, b):
        self.n = n
        self.a = a % n
        self.b = b % n

    def disc_ok(self):
        return gcd((4 * self.a ** 3 + 27 * self.b ** 2) % self.n, self.n) == 1

    def point(self):
        import random
        n = self.n
        for _ in range(60):
            xx = random.getrandbits(n.bit_length()) % n
            yy2 = (xx * xx * xx + self.a * xx + self.b) % n
            if yy2 == 0:
                continue
            if pow(yy2, (n - 1) // 2, n) != 1:
                continue
            yy = sqrt_mod(yy2, n, all_roots=False)
            if yy is None:
                continue
            return (xx, yy)
        return None

    def add(self, P, Q):
        n = self.n
        if P is None:
            return Q
        if Q is None:
            return P
        x1, y1 = P
        x2, y2 = Q
        if x1 == x2:
            if (y1 + y2) % n == 0:
                return None
            lam = (3 * x1 * x1 + self.a) * pow(2 * y1, -1, n) % n
        else:
            lam = (y2 - y1) * pow((x2 - x1) % n, -1, n) % n
        x3 = (lam * lam - x1 - x2) % n
        y3 = (lam * (x1 - x3) - y1) % n
        return (x3, y3)

    def mul(self, k, P):
        R = None
        for bit in bin(k)[2:]:
            R = self.add(R, R)
            if bit == '1':
                R = self.add(R, P)
        return R


def curve_from_j(n, j):
    """Yield many twists of a CM curve with j-invariant j over F_n."""
    import random
    if j % n == 0:
        # j = 0: y^2 = x^3 + b, six sextic-twist classes
        seeds = [1, 2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41]
        for k in range(80):
            b = seeds[k] if k < len(seeds) else random.randrange(1, n)
            c = Curve(n, 0, b)
            if c.disc_ok():
                yield c
        return
    if (j - 1728) % n == 0:
        # j = 1728: y^2 = x^3 + a x, four quartic-twist classes
        seeds = [1, 2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31]
        for k in range(80):
            a = seeds[k] if k < len(seeds) else random.randrange(1, n)
            c = Curve(n, a, 0)
            if c.disc_ok():
                yield c
        return
    try:
        k0 = (j % n) * pow((1728 - j) % n, -1, n) % n
    except ValueError:
        return
    for i in range(80):
        u = i + 1 if i < 20 else random.randrange(1, n)
        k = k0 * u % n
        c = Curve(n, 3 * k % n, 2 * k % n)
        if c.disc_ok():
            yield c


def split_cofactor(m, hasse=1, budget=20.0):
    """Find a prime factor q of m with q > hasse; return (m//q, q) or None."""
    from sympy.ntheory import ecm as _ecm
    t0 = time.time()
    rem = m
    primes = []
    for p in sympy.primerange(2, 1000000):
        if p * p > rem:
            break
        if rem % p == 0:
            while rem % p == 0:
                rem //= p
                primes.append(p)
    if rem > 1 and sympy.isprime(rem):
        primes.append(rem)
        rem = 1
    todo = [rem] if rem > 1 else []
    while todo and time.time() - t0 < budget:
        n = todo.pop(0)
        if n == 1:
            continue
        if sympy.isprime(n):
            primes.append(n)
            continue
        got = None
        try:
            res = _ecm(n, B1=50000, B2=500000, max_curve=120)
            for f in res:
                f = int(f)
                if 1 < f < n and n % f == 0:
                    got = f
                    break
        except Exception:
            got = None
        if got is None:
            return None
        todo.extend((got, n // got))
    if todo:
        return None
    for q in sorted(primes, reverse=True):
        if q > hasse:
            return m // q, q
    return None


def small_part_factor(m, limit=200000):
    """Remove small prime factors; return (product_of_removed, cofactor)."""
    s = 1
    for p in sympy.primerange(2, limit):
        if p * p > m:
            break
        while m % p == 0:
            m //= p
            s *= p
    return s, m


def make_level(n, verbose=False):
    """Find one ECPP level for prime n.  Returns (row, q) with q = level(*row)."""
    hasse = (isqrt(isqrt(n)) + 2) ** 2
    for D, (j, d) in CM.items():
        rep = repr_4n(n, D)
        if rep is None:
            continue
        t0, v = rep
        for sign in (1, -1):
            t = sign * t0
            if t * t >= 4 * n:
                continue
            m = n + 1 - t
            if m <= 0:
                continue
            if gcd(m, n) != 1:
                continue
            # find a factorisation m = s*q with q probable prime > hasse
            s = None
            q = None
            if m > hasse:
                if sympy.isprime(m):
                    s, q = 1, m
                else:
                    got = split_cofactor(m, hasse, budget=20.0)
                    if got is not None:
                        fs, fq = got
                        if fq > hasse and fq < n:
                            s, q = fs, fq
            if s is None:
                continue
            for c in curve_from_j(n, j):
                for _ in range(4):
                    P = c.point()
                    if P is None:
                        break
                    U = c.mul(s, P)
                    if U is None:
                        continue
                    if c.mul(q, U) is None:
                        row = [n, t, s, c.a, [P[0], P[1]]]
                        try:
                            qq = C.pc.level(*row)
                        except Exception:
                            continue
                        if qq == q:
                            return row, q
                        break
    return None, None


def make_chain(n, maxdepth=40, limit=400000, verbose=False):
    """Full chain from n down to a 64-bit prime, verified with C.pc.level."""
    rows = []
    cur = n
    steps = 0
    while cur >= 2 ** 64:
        if steps >= maxdepth:
            return None
        row, q = make_level(cur)
        if row is None:
            return None
        rows.append(row)
        cur = q
        steps += 1
        if verbose:
            print('   level', steps, 'digits', len(str(cur)), flush=True)
    try:
        t = n
        for row in rows:
            assert row[0] == t
            t = C.pc.level(*row)
        assert C.pc.prime64(t)
    except Exception:
        return None
    return rows


if __name__ == '__main__':
    # self-test on random primes of increasing size
    import random
    for bits in (70, 100, 140, 200, 300, 450, 570):
        for attempt in range(6):
            n = int(sympy.randprime(2 ** (bits - 1), 2 ** bits))
            t0 = time.time()
            rows = make_chain(n, verbose=False)
            if rows:
                print('bits', bits, 'OK depth', len(rows), 'time', round(time.time() - t0, 2),
                      'start', str(n)[:16], flush=True)
                break
        else:
            print('bits', bits, 'FAILED', flush=True)
