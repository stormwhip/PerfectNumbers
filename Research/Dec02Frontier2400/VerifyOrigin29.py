"""Exact abundance length restriction for the root (31,268) and actual Euler q=29."""
from fractions import Fraction as F
from math import isqrt


def require(ok):
    if not ok:
        raise ValueError('Euler 29 arithmetic or coverage mismatch')


def prime(n):
    return n >= 2 and all(n % t for t in range(2, isqrt(n) + 1))


def abundancy(p, h):
    return F((p**(h+1)-1)//(p-1), p**h)


def length_witness(p, length, r=29):
    return sum(pow(r,j,p) for j in range(length))%p == 0


def verify():
    # Euler exponent a is 1 mod 4, so q+1 divides its sigma row. The
    # forced 3 and 5 are ordinary (even exponent). Then 13 is absent,
    # v_3=2 is forbidden by 13, v_3=4 by 11, and v_5=4 by 11.
    require(length_witness(3,2) and length_witness(5,2))
    require(abundancy(29,1)*abundancy(3,2)*abundancy(5,2)*abundancy(13,2)>2)
    require(length_witness(13,3,3) and length_witness(11,5,3) and length_witness(11,5,5))
    fixed = abundancy(31,268)*abundancy(3229,102)*abundancy(29,1)
    require(fixed*abundancy(3,6)*abundancy(5,6)>2)
    # Hence v_3 >= 6 and v_5=2. Any additional prime r <= 165
    # has I(r^h) >= (r+1)/r >= 166/165.
    require(fixed*abundancy(3,6)*abundancy(5,2)*F(166,165)>2)
    bad = [p for p in range(3,166) if p not in (3,5,29,31) and prime(p)]
    # At this stage no size/cap proof is needed for the unbounded length-factor
    # assertion. If p != q and p | sigma(q^(2*l-1)), l | n forces p | sigma(q^(2*n-1)).
    slots = ((3,13),(5,11),(7,7),(11,23),(13,53),(23,47),(29,59),
             (37,149),(41,83),(53,107))
    require(all(prime(l) and p in bad and length_witness(p,2*l) for l,p in slots))
    # The cap <=77 is inherited for the origin (q=29 has v31(q+1)=v3229(q+1)=0).
    require(30 % 31 != 0 and 30 % 3229 != 0)
    survivors = [a for a in range(1,78,4) if not any(length_witness(p,a+1) for p in bad)]
    require(survivors == [1,33,37,61])
    require(length_witness(149,74))
    return slots, survivors


if __name__ == '__main__':
    facts, survivors = verify()
    print('PASS Euler q=29 banned length divisors (ell,witness)=', facts)
    print('PASS Euler q=29 with alpha<=77: necessary alpha in', survivors)
