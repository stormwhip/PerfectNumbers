"""Exact Q-valuation pricing for ordinary powers and odd-exponent Euler atoms."""
from functools import cache
from math import gcd

Q = 109912203092239643840221
Q_MINUS_ONE = {2:2, 3:2, 5:1, 7:3, 19:1, 127:1, 199:1, 523:1, 29989:1, 236377:1}
B = 10**2400
SMALL = (2,3,5,7,11,13,17,19,23,29,31,37)


def composite(n):
    """Only unconditional compositeness witnesses; False is not primality."""
    return any(n > a and (n % a == 0 or pow(a,n-1,n) != 1) for a in SMALL)


@cache
def g():
    # Certify Q and the full factorization of Q-1 at the caller.
    return next(a for a in range(2,100) if all(pow(a,(Q-1)//p,Q)!=1 for p in Q_MINUS_ONE))


def v_capped(x, p, cap):
    if x == 0:
        return cap
    a = 0
    while a < cap and x % p == 0:
        a += 1
        x //= p
    return a


@cache
def exceptions(cap, *, atom=False):
    """Return all unrefuted (base,min-exponent,Q-valuations) weight-2 failures.

    An ordinary row contributes sigma(r^e), e even. An Euler atom is
    sigma((r^2)^e), e positive even: for Euler exponent 4k+1,
    sigma(r^(4k+1)) = (r+1) * sigma((r^2)^(2k)). Its atom costs r^(4k).
    Bound each actual valuation at cap. Q is larger than every feasible index.
    """
    assert 1 <= cap <= 50
    bmax = 0
    while 3**(bmax+1) <= B:
        bmax += 1
    assert bmax+1 < Q
    powers = [Q**j for j in range(cap+1)]
    max_price_bits = (powers[cap]**2).bit_length()
    rows = []
    # o-1 is even; square atoms require 2(o-1) in the exponent of r.
    for o in range(3,bmax+2,2):
        emin = (o-1)*(2 if atom else 1)
        if emin > bmax or (Q-1)%o:
            continue
        step = pow(g(),(Q-1)//o,Q)
        r = 1
        lev = []
        for k in range(1,o):
            r = r*step % Q
            if gcd(k,o)==1:
                lev.append(r)
                if atom:
                    # r in this loop is an odd-order root for the base, not
                    # its square. Include the equally valid negative roots.
                    lev.append(Q-r)
        # For j>=H the price window r < Q^(2*cap/emin) fits in Q^H.
        # For j<H, emin>=2 implies r^emin < Q^(2j) => r < Q^j.
        H = min(cap, (2*cap+emin-1)//emin)
        order = 2*o if atom else o
        for j in range(1,H+1):
            for r in lev:
                if r<3 or r%2==0 or r in (19,Q) or (r.bit_length()-1)*emin >= max_price_bits:
                    continue
                a = v_capped(pow(r,order,powers[cap])-1,Q,cap)
                if r**emin < powers[a]**2 and not composite(r):
                    rows.append((r,emin,a))
            if j<H:
                m,N=powers[j],powers[j+1]
                lev = [r + m * ((-((pow(r,order,N)-1)//m) * pow(order*pow(r,order-1,Q),-1,Q))%Q) for r in lev]
    return tuple(sorted(set(rows)))
