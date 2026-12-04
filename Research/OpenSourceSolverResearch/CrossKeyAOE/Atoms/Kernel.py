"""Proof-side extension of V23's local arithmetic; no discovery code imported."""
from fractions import Fraction
from math import gcd, isqrt, lcm, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'ProofTreeV23'))
from Arithmetic import (anonymous_premium, basic, cyclotomic, gcd_basis,
                        primes_to, remove)


def jacobi(a, n):
    if n < 1 or n % 2 == 0:
        raise ValueError('positive odd denominator required')
    a %= n
    sign = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                sign = -sign
        if a % 4 == n % 4 == 3:
            sign = -sign
        a, n = n % a, a
    return sign if n == 1 else 0


def atoms(rows, present, rough, outside):
    parts = [(p, i, v) for p, e in rows for i, v in cyclotomic(p, e+1)]
    fixed = {p for p, _ in rows}
    indices = {i for _, i, _ in parts}
    strip = {2} | set(present) | fixed | set(primes_to(rough))
    # Every prime dividing any represented index, not just the index of a
    # particular origin. Factor the (small) indices, not the output blocks.
    for i in indices:
        for r in primes_to(isqrt(i)):
            if i % r == 0:
                strip.add(r)
                i, _ = remove(i, r)
        if i > 1:
            strip.add(i)
    counts, blocks, origins = {}, [], []
    for p, i, v in parts:
        for r in strip:
            if v % r == 0:
                v, c = remove(v, r)
                if r != 2 and r not in fixed:
                    counts[r] = counts.get(r, 0) + c
            if v == 1:
                break
        if v > 1:
            blocks.append(v)
            origins.append((p, i))
    if prod(blocks) * prod(r**c for r, c in counts.items()) != outside:
        raise ArithmeticError('outside product changed under stripping')
    # gcd_basis checks reconstruction origin-by-origin including multiplicities.
    return counts, [(a, sum(vec.values()), tuple(origins[j] for j in sorted(vec)))
                    for a, vec in gcd_basis(blocks)]


def progression(a, order, rough):
    step = lcm(8, order)
    k = 1 + order * next(j for j in range(8 // gcd(8, order))
                         if (1 + j*order - a) % 8 == 0)
    k += step * ((max(rough, 1) - k) // step + 1)
    return k, step


def characters(provenance, k, step):
    """Drop duplicate and constant +1 characters; flag impossible provenance.

    For odd prime sources, reciprocity reduces the character to a constant
    mod 4 times the Legendre symbol of k mod p. The CRT step is a multiple
    of 4. Distinct sources not dividing step are independent *on unit residue
    classes over one period*, not necessarily among early candidates or primes.
    """
    active = []
    for p in sorted({p for p, i in provenance if i % 2}):
        if step % p:
            active.append(p)
        elif jacobi(p, k) != 1:
            raise ArithmeticError('constant character contradicts atom provenance')
    return tuple(active)


def scan(a, provenance, rough, checks=32, span=1024, qr=True):
    """Return (floor, visited candidates, exact tests, QR rejections, rank).

    Neither cap is a coverage claim: the first unprocessed candidate is a floor.
    At most `checks` divmod/isqrt tests and `span` raw progression candidates.
    """
    k, step = progression(a, lcm(*(i for _, i in provenance)), rough)
    ps = characters(provenance, k, step) if qr else ()
    visited = tested = skipped = 0
    while visited < span and tested < checks:
        visited += 1
        if any(jacobi(p, k) != 1 for p in ps):
            skipped += 1
        else:
            tested += 1
            q, rem = divmod(a, k)
            if not rem and isqrt(q)**2 == q:
                break
        k += step
    return k, visited, tested, skipped, len(ps)


def ordinary_witness_floor(a, provenance, rough, attempts=32):
    """A=3 mod 4: certify a minimum for its ordinary odd-valuation witness.

    Scan candidates for a prime divisor, not candidates for the entire kernel.
    Surviving composites are deliberately allowed as conservative stopping points.
    """
    order = lcm(*(i for _, i in provenance))
    start, refundable = anonymous_premium(a, order, rough)
    if refundable or a % 4 != 3:
        raise ValueError('need a nonrefundable mod-4 witness')
    step = lcm(4, order)
    ps = characters(provenance, start, step)
    for _ in range(attempts):
        if all(jacobi(p, start) == 1 for p in ps) and a % start == 0:
            break
        start += step
    return start


def floor(rows, banned, present, bound, rough, *, qr=True):
    reason, x, d = basic(rows, banned, present, bound)
    zero = (0, 0, 0, 0)
    if reason:
        return reason, x, zero
    m = x*d * prod(p for p in present if d % p)
    if m > bound:
        return 'bare-size', m, zero
    counts, basis = atoms(rows, present, rough, d)
    paid, refunds, stats = 1, [Fraction(1)], []
    vacant = not any(e % 2 for _, e in rows)
    for p in {p for p, c in counts.items() if c % 2} | (present - counts.keys()):
        paid *= p
        if vacant and p % 4 == 1:
            refunds.append(Fraction(p))
    for a, u, provenance in basis:
        if u % 2 == 0 or isqrt(a)**2 == a:
            continue
        native, refundable = anonymous_premium(a, lcm(*(i for _, i in provenance)), rough)
        if qr and not refundable:
            native = ordinary_witness_floor(a, provenance, rough)
        k, *stat = scan(a, provenance, rough, qr=qr)
        stats.append(stat)
        full = max(native, k)
        paid *= full
        if vacant:
            refunds.append(Fraction(full, 1 if refundable else native))
    discount = max(refunds)
    lower = m * paid * discount.denominator // discount.numerator
    return ('atom-size' if lower > bound else None), lower, tuple(map(sum, zip(*stats))) if stats else zero
