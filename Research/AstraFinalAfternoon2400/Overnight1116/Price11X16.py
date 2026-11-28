#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DISCOVERY: weight-two t-price for the (11,16) residual first exponents.

Ported from the audited (11,48) price method (ElevenThirteen/Price48.md,
PivotPrice48.py): every odd order o = ord_t(r) | t-1, every exact depth
j <= d = f-1, every primitive o-th root modulo t^(j+1), and the strict
deficit r^(o-1) < t^(2j).  The correction product F over all possible
suppliers gives the unconditional bound

    N >= 11^16 * t^f * t^(2(f-1)) / F.

For f = 52 and f = 60 the enumeration finds NO deficit candidate at all
(F = 1), so N >= 11^16 * t^(3f-2) > 10^2400, closing those two first fibers
without factoring sigma(t^f).

Exploratory; the acceptance verifier re-implements the enumeration.
"""
import sys
from fractions import Fraction
from functools import cache
from math import gcd, isqrt, prod

P, E = 11, 16
T = 50544702849929377
B = 10 ** 2400
BANS = (19, 7)
SMALL = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61,
         67, 71, 73, 79, 83, 89, 97)


def factor(n):
    fs = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            fs[d] = fs.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        fs[n] = fs.get(n, 0) + 1
    return fs


def primitive_root(p, fs):
    for g in range(2, 200):
        if all(pow(g, (p - 1) // q, p) != 1 for q in fs):
            return g
    raise AssertionError


def odd_orders(limit=5100):
    fs = factor(T - 1)
    ds = {1}
    for q in fs:
        if q % 2:
            ds |= {d * q for d in list(ds)}
    return tuple(sorted(d for d in ds if 1 < d <= limit))


ORDERS = odd_orders()


def largest_r_below(o, num):
    """Largest r >= 1 with r^(o-1) < num."""
    if 2 ** (o - 1) >= num:
        return 0
    lo, hi = 2, 4
    while hi ** (o - 1) < num:
        hi *= 2
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid ** (o - 1) < num:
            lo = mid
        else:
            hi = mid - 1
    return lo


def primitive_roots_mod_t(o, g):
    base = pow(g, (T - 1) // o, T)
    return [pow(base, k, T) for k in range(1, o) if gcd(k, o) == 1]


def lift_roots(roots, o, depth):
    """table[j-1] = primitive o-th roots modulo T^j (least positive reps)."""
    table = [tuple(roots)]
    mod = T
    cur = list(roots)
    for level in range(2, depth + 1):
        m2 = mod * T
        inv_o = pow(o, -1, T)
        nxt = []
        for x in cur:
            w = ((pow(x, o, m2) - 1) // mod) % T
            deriv = (o * pow(x % T, o - 1, T)) % T
            sh = (-w * pow(deriv, -1, T)) % T
            nxt.append((x + sh * mod) % m2)
        cur = nxt
        mod = m2
        table.append(tuple(cur))
    return table


@cache
def price(d):
    g = primitive_root(T, factor(T - 1))
    losses = {}
    Rfinal = largest_r_below(3, T ** (2 * d)) if d else 0
    for o in ORDERS:
        if 3 ** (o - 1) >= T ** (2 * d):
            continue
        roots0 = primitive_roots_mod_t(o, g)
        Rlast = largest_r_below(o, T ** (2 * d))
        if Rlast < T:
            # any supplier r < T must equal a primitive root mod T
            for r in roots0:
                if r > Rlast:
                    continue
                for j in range(1, d + 1):
                    Rj = largest_r_below(o, T ** (2 * j))
                    if not 3 <= r <= Rj or r in (P, T, *BANS) or r % 2 == 0:
                        continue
                    if any(r % s == 0 and r not in (s, s * s) for s in SMALL):
                        continue
                    if pow(r, o, T ** (j + 1)) != 1:
                        continue
                    y = isqrt(r)
                    if y * y != r and pow(2, r - 1, r) != 1:
                        continue
                    losses[r] = max(losses.get(r, Fraction(1)),
                                    Fraction(T ** (2 * j), r ** (o - 1)))
        else:
            table = lift_roots(roots0, o, d)
            for j in range(1, d + 1):
                Rj = largest_r_below(o, T ** (2 * j))
                for r in table[j - 1]:
                    if not 3 <= r <= Rj or r in (P, T, *BANS) or r % 2 == 0:
                        continue
                    if any(r % s == 0 and r not in (s, s * s) for s in SMALL):
                        continue
                    y = isqrt(r)
                    if y * y != r and pow(2, r - 1, r) != 1:
                        continue
                    losses[r] = max(losses.get(r, Fraction(1)),
                                    Fraction(T ** (2 * j), r ** (o - 1)))
    F = prod(losses.values(), start=Fraction(1))
    return F, losses


if __name__ == "__main__":
    print("orders:", ORDERS)
    for f in (60, 52, 46, 42, 40, 36):
        d = f - 1
        F, losses = price(d)
        X = P ** E * T ** f
        lhs = X * T ** (2 * d) * F.denominator
        rhs = B * F.numerator
        print("f=%d d=%d exceptions=%d F=%s bound_digits=%d >B=%s"
              % (f, d, len(losses), F, len(str(lhs // rhs)) + len(str(rhs)) - 1,
                 lhs > rhs))
