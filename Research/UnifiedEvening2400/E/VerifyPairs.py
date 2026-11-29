"""Replay the full list of reciprocal Phi_3 prime pairs dividing an OPN <= 10^2400.
No probabilistic primality decisions; uses only Python's integer arithmetic.
"""
if not __debug__:
    raise RuntimeError('Run verification without -O')
from math import isqrt, gcd


def small_primes(limit):
    sieve = bytearray(b'\1') * (limit + 1)
    sieve[:2] = b'\0\0'
    for d in range(2, isqrt(limit) + 1):
        if sieve[d]:
            sieve[d*d::d] = bytes((limit-d*d)//d+1)
    return [d for d in range(2,limit+1) if sieve[d]]


TRIAL = small_primes(20000)
KNOWN = {3,13,61,22419767768701,107419560853453}


def status(n):
    if n == 1:
        return 'unit'
    if n in KNOWN:
        # Including the large two: actual complete odd trial division.
        assert n % 2 and all(n % d for d in range(3,isqrt(n)+1,2))
        return 'prime'
    for p in TRIAL:
        if n > p and n % p == 0:
            return 'small-divisor'
    for a in (2,3,5,7,11,13):
        if n > a and pow(a,n-1,n) != 1:
            return 'Fermat-witness'
    return 'unresolved'


def main():
    from collections import Counter
    # For two distinct actual prime divisors, the smaller is at most the
    # second largest; BVZ Theorem 2 gives a^4 < 2N (i=1).
    bound = 2 * 10**2400
    a, b = 1, 1
    found = []
    stats = Counter()
    while a**4 < bound:
        if a == 1:
            stats['unit'] += 1
        else:
            tag = status(a)
            if tag not in ('small-divisor','Fermat-witness'):
                tag2 = status(b)
                if tag == tag2 == 'prime':
                    found.append((a,b))
                    stats['both-prime'] += 1
                else:
                    assert tag2 in ('small-divisor','Fermat-witness'), (a,b,tag,tag2)
                    stats[tag2] += 1
            else:
                stats[tag] += 1
        a, b = b, 5*b-a-1
    assert stats == Counter({'unit':2,'small-divisor':729,'Fermat-witness':150,'both-prime':3})
    assert sum(stats.values())==884
    assert found == [(3,13),(13,61),(22419767768701,107419560853453)]
    for p,q in found:
        assert (p*p+p+1) % q == 0 and (q*q+q+1) % p == 0
    P,Q = found[-1]
    assert gcd((P*P+P+1)//Q,(Q*Q+Q+1)//P) == 21
    assert 13**2+13+1 == 3*61 and 61**2+61+1 == 3*13*97
    print('checked consecutive pairs:',sum(stats.values()),dict(sorted(stats.items())))
    print('surviving pairs:',found)


if __name__ == '__main__':
    main()
