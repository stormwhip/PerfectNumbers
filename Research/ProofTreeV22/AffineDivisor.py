"""Bounded exact divisor search in an arithmetic progression (stdlib only)."""
from math import gcd

MAX_BOXES = 100_000
MAX_TESTS = 150_000
MAX_WORK = 350_000_000
MAX_FLOOR_STEPS = 8_000_000
TINY = 24


class Limit(Exception):
    """The given progression was not exhaustively searched."""


def floor_sum(n, m, a, b, work=None):
    """Sum floor((a*i+b)/m), 0 <= i < n, with signed a and b."""
    total = 0
    while True:
        if work is not None:
            work[3] += 1
            if work[3] > MAX_FLOOR_STEPS:
                raise Limit('floor-sum Euclidean step cap')
        k, a = divmod(a, m)
        total += k*n*(n - 1)//2
        k, b = divmod(b, m)
        total += k*n
        top = a*n + b
        if top < m:
            return total
        n, b = divmod(top, m)
        a, m = m, a


def count(xl, xh, yl, yh, a, b, m, work=None):
    """Count integer points in the box with y == a*x+b mod m."""
    if xl > xh or yl > yh:
        return 0
    n = xh - xl + 1
    offset = a*xl + b - yl
    return floor_sum(n, m, a, offset, work) - floor_sum(n, m, a, offset - (yh - yl + 1), work)


def divisors(z, m, r, lower, upper, p, deeper, work):
    """Yield admitted divisors q=r+mx in a finite closed interval.

    q != deeper (mod mp), with p an odd target prime. The published caller
    uses an odd block z coprime to p and residue r invertible mod mp. Work is
    a caller-owned four-element list: boxes, division probes, bit debit and Euclidean steps.
    """
    if (not 1 < lower <= upper <= z or not 0 < r < m or p < 3 or not 0 < deeper < m*p
            or (deeper-r) % m or gcd(r,m) != 1
            or gcd(deeper,m*p) != 1 or gcd(z,m*p) != 1
            or z.bit_length() > 8192 or (m*p).bit_length() > 2048):
        raise Limit('unsupported affine divisor geometry')
    inv = pow(r, -1, m)
    s = z*inv % m
    assert (z-r*s) % m == 0
    a = -s*inv % m
    b = ((z-r*s)//m)*inv % m
    xbad = ((deeper-r)//m) % p
    ybad = ((z*pow(deeper,-1,m*p) % (m*p)-s)//m) % p
    xl, xh = (lower-r+m-1)//m, (upper-r)//m
    tasks = []
    i = xl
    while i <= xh:
        j = min(xh, max(1, 2*i+1))
        tasks.append((i,j))
        i = j+1
    unit = z.bit_length() + 2*m.bit_length()
    while tasks:
        i, j = tasks.pop()
        work[0] += 1
        work[2] += unit
        if work[0] > MAX_BOXES or work[2] > MAX_WORK:
            raise Limit('affine box cap')
        l, h = r+m*i, r+m*j
        yl = ((z+h-1)//h-s+m-1)//m
        yh = (z//l-s)//m
        nx, ny = j-i+1, yh-yl+1
        if ny <= 0:
            continue
        if min(nx, ny) > TINY:
            hits = count(i,j,yl,yh,a,b,m,work)
            if hits and m % p == 0:
                shift = a*xbad+b-ybad
                if shift % p == 0:
                    hits -= count((i-xbad+p-1)//p, (j-xbad)//p,
                                  (yl-ybad+p-1)//p, (yh-ybad)//p, a, shift//p, m//p, work)
            if not hits:
                continue
            mid = (i+j)//2
            tasks.extend(((i,mid), (mid+1,j)))
            continue
        work[1] += min(nx, ny)
        if work[1] > MAX_TESTS:
            raise Limit('affine trial caps')
        if nx <= ny:
            for x in range(i,j+1):
                if x % p == xbad:
                    continue
                q = r+m*x
                if z % q == 0:
                    yield q
        else:
            for y in range(yl,yh+1):
                if y % p == ybad:
                    continue
                k = s+m*y
                if k > 0 and z % k == 0:
                    q = z//k
                    if l <= q <= h and q % m == r and q % (m*p) != deeper:
                        yield q
