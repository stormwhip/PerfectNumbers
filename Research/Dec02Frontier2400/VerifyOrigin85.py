"""Exact verifier: 5^73, 5^81, 5^85 and 17^21 excluded in the fixed (31,268) prefix."""
from math import gcd, isqrt, lcm, prod


def require(ok):
    if not ok:
        raise ValueError('invalid arithmetic or exclusion failed')


def prime(n):
    if n < 2:
        return False
    if n < 100000:
        return all(n % j for j in range(2, isqrt(n) + 1))
    # Deterministic for n < 2**64, using the first twelve prime bases.
    require(n < 2**64)
    bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    if any(n % p == 0 for p in bases):
        return False
    d, s = n-1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for p in bases:
        x = pow(p, d, n)
        if x in (1, n-1):
            continue
        for _ in range(s-1):
            x = x*x % n
            if x == n-1:
                break
        else:
            return False
    return True


BAD = (7, 11, 19)


def forbidden_lengths(r):
    require(all(r % b for b in BAD))
    return tuple(b if r % b == 1 else
                 next(i for i in range(1, b) if pow(r, i, b) == 1)
                 for b in BAD)


def min_power(orders, power):
    """Least nonnegative even h with power | h+1 and no forbidden length divisor."""
    period = lcm(*(o // gcd(o, power) for o in orders))
    return next((k*power-1 for k in range(1, 2*period, 2)
                 if all((k*power) % o for o in orders)), None)


def min_positive_even(r):
    o = forbidden_lengths(r)
    return next(f for f in range(2, 2*lcm(*o)+1, 2) if all((f+1)%j for j in o))


p, s = 31, 3229
X = p**268 * s**102
A = (p**269 - 1) // ((p-1)*s)
C = (s**103 - 1) // (s-1)
D = A*C
B, R, cutoff = 10**2400, 10**11+1, 50001


def unit_prefix(q, a):
    require(gcd(X*D, q) == 1 and gcd(X, D) == 1 and (A*s*C) % q != 0)
    cap = cutoff**(q-1)
    prices = []
    for r in range(2*q+1, cutoff, 2*q):
        if r in (*BAD, p, s, q) or not prime(r):
            continue
        orders = forbidden_lengths(r)
        prev = 0
        for j in range(1, a+1):
            h = min_power(orders, q**j)
            if h is None:
                break  # the domains nest, so every higher j is also impossible.
            inc = h-prev
            require(inc >= 0)
            prev = h
            if inc*(r.bit_length()-1) > cap.bit_length():
                continue
            z = r**inc
            if z <= cap:
                prices.append(z)
    prices += [cap]*a
    prefix = [1]
    for v in sorted(prices)[:a]:
        prefix.append(prefix[-1]*v)
    return prefix


def bound(q, a, mult, prefix):
    bound, d = min(
        (X*q**a*mult*prefix[a-d]*max(D, R**((q-1)*d)), d)
        for d in range(a+1)
    )
    require(bound > B)
    return len(str(bound))-1, d


def verify():
    q = 5
    prefix = unit_prefix(q, 85)
    result = {}
    for a, support in ((73, (3, 149, 9103, 29010221, 45920153384867, 13971969971, 8737481256739)),
                       (81, (3, 83, 43543, 9472026608675509)),
                       (85, (3, 1549, 9547))):
        T = (q**(a+1)-1) // (2*(q-1))
        require(all(prime(r) and (r % q != 1 or q in forbidden_lengths(r)) for r in support))
        require(len(set(support)) == len(support))
        require(T % prod(support) == 0 and gcd(prod(support), X*D*q) == 1)
        mult = prod(r**min_positive_even(r) for r in support)
        result[(q,a,'all')] = bound(q, a, mult, prefix)

    q, a = 17, 21
    prefix = unit_prefix(q, a)
    T = (q**(a+1)-1) // (2*(q-1))
    support = (3,23,947,87415373)
    r = 2141993519227
    z = prod(support)*r
    require(all(prime(v) and v % q != 1 for v in support))
    require(prime(r) and r % q == 1 and r >= cutoff)
    require(len(set((*support,r))) == len(support)+1)
    require(T % z == 0 and gcd(z, X*D*q) == 1)
    require(min_positive_even(r) == 4)
    K = prod(v**min_positive_even(v) for v in support)
    # If the true h>=6, prepay r^6. Any actual supplier needs h>=16,
    # and its first unit after that prepayment still costs at least cap.
    require(r**(q-1-6) >= cutoff**(q-1))
    result[(q,a,'h>=6')] = bound(q, a, K*r**6, prefix)
    # Otherwise h=4 and contributes no 17. Its sigma forces two more bases.
    extra = (41,641)
    w = prod(extra)
    require(all(prime(v) and v % q != 1 for v in extra))
    require(gcd(w, X*D*q*z) == 1 and (r**5-1)//(r-1)%w == 0)
    K *= prod(v**min_positive_even(v) for v in extra)
    result[(q,a,'h=4')] = bound(q, a, K*r**4, prefix)
    return result


if __name__ == '__main__':
    for (q,a,branch), (floor,d) in verify().items():
        print(f'PASS (q,alpha)=({q},{a}), {branch}: floor={floor}, worst internal supply={d}')
