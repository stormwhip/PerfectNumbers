"""Exact local OPN lemmas for V23. No factorization oracle or floating point."""
from fractions import Fraction
from functools import lru_cache
from math import gcd, isqrt, lcm, prod


@lru_cache(maxsize=4096)
def cyclotomic(p, length):
    """Return (index, Phi_index(p)) for the nontrivial divisors of length."""
    factors = [(1, p - 1)]
    for d in range(2, length + 1):
        if length % d == 0:
            denominator = prod(v for j, v in factors if d % j == 0)
            value, rem = divmod(p**d - 1, denominator)
            if rem:
                raise ArithmeticError("nonintegral cyclotomic factor")
            factors.append((d, value))
    return tuple(factors[1:])


def remove(n, p):
    e = 0
    while n % p == 0:
        n //= p
        e += 1
    return n, e


@lru_cache(maxsize=128)
def primes_to(n):
    flags = bytearray(b'\1') * (n + 1)
    flags[:2] = b'\0\0'
    for p in range(2, isqrt(n) + 1):
        if flags[p]:
            flags[p*p:n+1:p] = b'\0' * ((n-p*p)//p+1)
    return tuple(p for p in range(2, n+1) if flags[p])


def gcd_basis(blocks):
    """Return factors with their exponent in each original block, not prime claims."""
    entries = {}

    def add(v, powers):
        if v > 1:
            row = entries.setdefault(v, {})
            for i, e in powers.items():
                row[i] = row.get(i, 0) + e

    for i, v in enumerate(blocks):
        if v < 1:
            raise ValueError("nonpositive block")
        add(v, {i: 1})
    while True:
        values = sorted(entries)
        found = next(((x, y, g) for i, x in enumerate(values)
                      for y in values[i+1:] if (g := gcd(x, y)) > 1), None)
        if found is None:
            break
        x, y, g = found
        a, b = entries.pop(x), entries.pop(y)
        add(g, a)
        add(g, b)
        add(x // g, a)
        add(y // g, b)
    # Cheap audit invariant: verify the exponent provenance before it can be used
    # for an order constraint. Coprimality is the loop's stopping condition.
    recovered = [1] * len(blocks)
    for v, row in entries.items():
        for i, e in row.items():
            recovered[i] *= v**e
    if recovered != list(blocks):
        raise ArithmeticError("invalid gcd basis")
    return sorted(entries.items())


def anonymous_premium(v, order, rough):
    """A necessary price, and whether it may be omitted for an Euler owner."""
    if isqrt(v)**2 == v:
        return 1, False
    step = lcm(2, order)
    # All divisors prime are 1 mod step; p > rough. Choose the first integer
    # in the class, not the first presumed prime. v=3 mod 4 guarantees that
    # an odd-multiplicity ordinary prime 3 mod 4 needs the upgrade.
    k = (rough - 1) // step + 1
    if v % 4 == 3:
        if step % 4 == 0:
            raise ArithmeticError("inconsistent cyclotomic atom")
        k |= 1
        return 1 + step*k, False
    return 1 + step*k, True


@lru_cache(maxsize=4096)
def kernel_floor(v, order, rough, attempts=32):
    """Lower bound on the full odd squarefree kernel of a nonsquare atom."""
    step = lcm(8, order)
    # v and its squarefree kernel agree mod 8; every prime of either is 1 mod order.
    k = 1 + order * next(a for a in range(8 // gcd(8, order)) if (1 + a*order - v) % 8 == 0)
    k += step * ((max(rough, 1) - k) // step + 1)
    for _ in range(attempts):
        q, rem = divmod(v, k)
        if not rem and isqrt(q)**2 == q:
            break
        k += step
    return k


def basic(rows, banned, present, bound):
    x = prod(p**e for p, e in rows)
    if x > bound:
        return 'input-size', x, 1
    s = prod((p**(e+1)-1)//(p-1) for p, e in rows)
    if s > 2*x:
        return 'abundance', x, 1
    d = s // (s & -s)
    for p, e in rows:
        d, c = remove(d, p)
        if c > e:
            return 'capacity', x, 1
    if any(d % p == 0 for p in banned) or banned & (present | {p for p, _ in rows}):
        return 'ban', x, d
    return None, x, d


def floor(rows, banned, present, bound, rough):
    """Return (terminal reason or None, exact lower bound, bare outside output).

    Only the integer value is a floor when the terminal is None or a size cut.
    All named primes and Euler hypotheses must be authenticated by the caller.
    """
    reason, x, d = basic(rows, banned, present, bound)
    if reason:
        return reason, x, d
    m = x*d * prod(p for p in present if d % p)
    if m > bound:
        return 'bare-size', m, d
    parts = [(i, v) for p, e in rows for i, v in cyclotomic(p, e+1)]
    explicit = {2} | present | {p for p, _ in rows}
    # Strip every possible ramified prime for all indices. Sieve once to
    # length+1 or rough, but don't strip primes irrelevant to either job.
    small = {p for p in primes_to(max([rough, 2] + [i for i, _ in parts]))
             if p <= rough or any(i % p == 0 for i, _ in parts)}
    known = small | explicit
    counts = {}
    blocks, indices = [], []
    fixed = {p for p, _ in rows}
    for i, v in parts:
        for p in known:
            if v % p == 0:
                v, c = remove(v, p)
                if p != 2 and p not in fixed:
                    counts[p] = counts.get(p, 0) + c
            if v == 1:
                break
        if v > 1:
            blocks.append(v)
            indices.append(i)
    if prod(blocks) * prod(p**e for p, e in counts.items()) != d:
        raise ArithmeticError("outside product changed under stripping")
    mandatory = 1
    refunds = [1]
    for p, e in counts.items():
        if e % 2:
            mandatory *= p
            # Even the odd lower exponent 3 permits an Euler refund as a
            # conservative relaxation; top-up when e is even is never required.
            if p % 4 == 1:
                refunds.append(p)
    for p in present - counts.keys():
        mandatory *= p
        if p % 4 == 1:
            refunds.append(p)
    fixed_euler = any(e % 2 for _, e in rows)
    # A kernel price is paid when the atom has no Euler component. If it
    # contains Euler, replace the *whole* price by the unconditional price.
    # The candidates below are ratios; exact cross products choose the most
    # expensive possible refund without rounding or double charging.
    refunds = list(map(Fraction, refunds))
    for v, powers in gcd_basis(blocks):
        if sum(powers.values()) % 2 and isqrt(v)**2 != v:
            order = lcm(*(indices[i] for i in powers))
            premium, refundable = anonymous_premium(v, order, rough)
            full = max(premium, kernel_floor(v, order, rough))
            mandatory *= full
            if not fixed_euler:
                refunds.append(Fraction(full, 1 if refundable else premium))
    discount = Fraction(1) if fixed_euler else max(refunds)
    lower = m * mandatory * discount.denominator // discount.numerator
    return ('atom-size' if lower > bound else None), lower, d
