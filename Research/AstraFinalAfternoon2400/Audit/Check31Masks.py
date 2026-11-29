"""Independent non-price Euler allocation check and shared root-31 audit bounds."""
from functools import cache
from hashlib import sha256
from itertools import product
import json
from math import gcd, isqrt, lcm
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Check31Domains import B, state, vp

LIMIT = 10**8
# An exterior Euler prime cannot supply the parity completion of a nonsquare
# rough block. At least one ordinary prime dividing it needs one extra copy.
R = LIMIT + 1


def prime(n):
    """Decide primality exactly for inputs below 2**64 (never a probable-prime fallback)."""
    if n < 2:
        return False
    if n >= 1 << 64:
        raise ValueError('deterministic primality check requires n < 2**64')
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    s = vp(n - 1, 2)
    d = (n - 1) >> s
    for base in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if base % n == 0:
            continue
        x = pow(base, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


@cache
def block(p, e, idx):
    """Certify the anonymous part of sigma(p**e) after removing known factor idx."""
    ell = e + 1
    assert __debug__ and p > 2 and prime(p) and ell > 2 and prime(ell)
    sigma, remainder = divmod(p**ell - 1, p - 1)
    assert not remainder and idx > 0
    a, remainder = divmod(sigma, idx)
    # ell itself cannot divide sigma unless p=1 mod ell. Every other prime
    # divisor has order ell (order one would force that divisor to be ell).
    assert not remainder and a > 1 and gcd(sigma, ell) == 1
    assert a % (2 * ell) == 1 and pow(2, a - 1, a) != 1
    assert isqrt(a)**2 != a
    assert all(a % d for d in range(2 * ell + 1, LIMIT + 1, 2 * ell))
    return a


def internal(a, ell, q0, period):
    """Return a lower bound on internal q, or zero when its class is impossible.

    Requires a composite, LIMIT-rough block with prime divisors 1 mod ell.
    q0 is a unit modulo period. Both q and a/q must exceed LIMIT.
    """
    modulus = period * ell
    inverse = pow(ell, -1, period)
    q_residue = 1 + ell * ((q0 - 1) * inverse % period)
    assert q_residue % period == q0 % period and gcd(q_residue, modulus) == 1
    c_residue = a * pow(q_residue, -1, modulus) % modulus
    assert c_residue % ell == 1
    q = R + (q_residue - R) % modulus
    c = R + (c_residue - R) % modulus
    if q * c > a:
        return 0
    if q * (c + modulus) > a and a % c:
        return 0
    return q


def allocations(f):
    """Recompute the historical non-price matrix, retaining the relaxed j=f row."""
    assert f in (102, 156, 210)
    e = 268
    x, s, viable = state(((31, e), (3229, f)))
    a, c = block(31, e, 3229), block(3229, f, 1)
    assert viable and gcd(a, c) == gcd(a * c, 31 * 3229) == 1
    assert (vp(s, 31), vp(s, 3229)) == (0, 1) and lcm(x, s) == x * a * c
    # The exact capped j range ends at f-1; f is an extra relaxation, retained
    # to reproduce the original matrix digests without narrowing its coverage.
    counts = {}
    survivors = []
    for i, j in product(range(e + 1), range(f + 1)):
        m = 31**i * 3229**j
        q0 = 2 * m - 1
        q = max(5, q0)
        # If i>0, 31 is not a quadratic residue mod a compatible Euler prime.
        qa = internal(a, e + 1, q0, 4 * m) if i == 0 else 0
        qc = internal(c, f + 1, q0, 4 * m)
        for alpha in (1, 5):
            mask = 0
            if qa and x * c * R * max(a, qa**alpha) <= B:
                mask |= 1
            if qc and x * a * R * max(c, qc**alpha) <= B:
                mask |= 2
            if x * a * c * R**2 * q**alpha <= B and 2 * x * q**(alpha + 1) <= 3 * B:
                mask |= 4
            key = (str(alpha), mask)
            counts[key] = counts.get(key, 0) + 1
            if mask:
                survivors.append((i, j, alpha, mask))
    assert sum(counts.values()) == 2 * (e + 1) * (f + 1)
    if f == 102:
        assert any(i == j == 0 and alpha == 5 and mask & 4 for i, j, alpha, mask in survivors)
    digest = sha256(json.dumps(survivors, separators=(',', ':')).encode()).hexdigest()
    return dict(f=f, price=False, counts=[[a, m, n] for (a, m), n in sorted(counts.items())],
                survivors_digest=digest)


if __name__ == '__main__':
    assert __debug__
    expected = {
        102: '0f4785bb763766e918432a6b63b0c4a80696c79592896dd83cac92c9c7883f7a',
        156: '9343823e6a6c23a9016da9a4daeab31e6f9b9f7083e6d4700791e8e41a611b0a',
        210: 'f1d8f7827ba215ec0e90635f678237b6f977aa1005a3e26c3fc81205a2eb5d55',
    }
    for f, digest in expected.items():
        result = allocations(f)
        assert result['survivors_digest'] == digest, result
        print(json.dumps(result), flush=True)
