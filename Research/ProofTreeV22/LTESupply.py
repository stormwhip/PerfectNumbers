"""Exact finite LTE supply bound for one authenticated odd target prime.

The caller supplies the deficit g, cap = floor(B/X), and, if the Euler
slot is open, exterior = floor(B/(XD)) and a coprime partition of D.
Here X is the exact product and D its forced residual. True certifies a
contradiction; False includes both insufficient strength and resource limits.
"""
from fractions import Fraction
from functools import lru_cache
from math import gcd, isqrt

MAX_TARGET = 20_000_000_000
MAX_GAP = 512
MAX_WEIGHT = 64
MAX_CAP_BITS = 32_768
MAX_BLOCKS = 128
MAX_EXCLUDED = 1024
MAX_INDEX_VAL = 8
MAX_ORDER = 4096
MAX_ROOTS = 200_000
MAX_LIFT_WORK = 350_000_000
MAX_ROWS = 100_000
MAX_FERMAT_BITS = 512
MAX_FERMAT_WORK = 10_000_000
MAX_REBATES = 10_000
MAX_REBATE_BITS = 4_194_304
MAX_PRODUCT_BITS = 262_144
MAX_PRICE_TABLE_BITS = 64_000_000
MAX_COMPLEMENTS = 64
MAX_COMPLEMENT_WORK = 65_536
SMALL_PRIMES = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59,
                61, 67, 71, 73, 79, 83, 89, 97)


class _Limit(Exception):
    pass


def _small_composite(q):
    return any(q != s and q % s == 0 for s in SMALL_PRIMES)


def _cost(q, a, cap):
    """Return q**a only when affordable, without huge failed powers."""
    if (q.bit_length() - 1) * a >= cap.bit_length():
        return None
    cost = q**a
    return cost if cost <= cap else None


def _orders(n):
    divisors = [d for d in range(1, isqrt(n) + 1) if n % d == 0]
    return sorted(set(divisors) | {n // d for d in divisors})


def _index_exponent(d, pv, p, shape):
    """Minimum a with d | a+1, exact v_p(a+1)=v, and the given shape."""
    n = d * pv
    if shape == 2:
        if n % 2 == 0:
            return None
        first, step, minimum = 1, 2, 3
    else:
        if n % 4 == 0:
            return None
        first, step, minimum = (1, 2, 6) if n % 2 == 0 else (2, 4, 6)
    k = first + step * max(0, (minimum - n * first + n * step - 1) // (n * step))
    if k % p == 0:
        k += step  # p is odd, so the next multiplier is not divisible by p.
    return n * k - 1


@lru_cache(maxsize=16)
def _initial_roots(p, d):
    # Find a generator of the order-d subgroup. Every prime factor of d
    # must be tested: no proper subgroup may stand in for the complete census.
    prime_factors = []
    x = d
    for f in range(2, isqrt(d) + 1):
        if x % f == 0:
            prime_factors.append(f)
            while x % f == 0:
                x //= f
    if x > 1:
        prime_factors.append(x)
    for z in range(2, min(p, 4098)):
        w = pow(z, (p - 1) // d, p)
        if all(pow(w, d // f, p) != 1 for f in prime_factors):
            break
    else:
        raise _Limit
    roots = []
    value = 1
    for k in range(1, d):
        value = value * w % p
        if gcd(k, d) == 1:
            roots.append(value)
    inverses = tuple(pow(d * pow(r, d - 1, p), -1, p) for r in roots)
    return tuple(roots), inverses


def _root_ladder(p, d, length):
    """All roots of exact order d mod p, uniquely lifted through p**j."""
    roots, inverses = _initial_roots(p, d)
    modulus = p
    for j in range(1, length + 1):
        yield j, modulus, roots
        if j < length:
            nxt = modulus * p
            roots = [r + modulus * (-((pow(r, d, nxt) - 1) // modulus) * inv % p)
                     for r, inv in zip(roots, inverses)]
            modulus = nxt


def _first_base(r, m, shape, excluded):
    step = m * shape
    q = r + m * ((1 - r) * pow(m, -1, shape) % shape)
    if q < 3:
        q += step * ((3 - q + step - 1) // step)
    # A bounded skip is only a lower bound, not a primality assertion.
    for _ in range(16):
        if q not in excluded and not _small_composite(q):
            break
        q += step
    return q


def _rebates(p, gap, cap, excluded, num, den, fixed, target, cap_cost):
    # An actual component contributes at most gap. For d>1 its supply is
    # j+v, where j=v_p(q**d-1)>=1; for d=1 only v contributes by LTE.
    powers = [1]
    price_step = p**num
    if price_step.bit_length() * gap * (gap + 1) // 2 > MAX_PRICE_TABLE_BITS:
        raise _Limit
    for _ in range(gap):
        powers.append(powers[-1] * price_step)
    index_powers = []
    pv = 1
    for v in range(gap + 1):
        if v and _cost(3, pv - 1, cap) is None:
            break
        if v > MAX_INDEX_VAL:
            raise _Limit
        index_powers.append(pv)
        pv *= p

    divisions = _orders(p - 1)
    root_work = lift_work = row_work = fermat_work = rebate_bits = 0
    by_base = {}
    euler = Fraction(1)
    fermat = {}
    for shape in ((2,) if fixed else (2, 4)):
        for d in divisions:
            for v, pv in enumerate(index_powers):
                if (d == 1 and not v) or (d > 1 and v == gap):
                    continue
                a = _index_exponent(d, pv, p, shape)
                if a is None or _cost(3, a, cap) is None:
                    continue
                if d > MAX_ORDER:
                    raise _Limit
                # Order one is a single mod-p class; lifting it would wrongly
                # price numerator factors which are cancelled by q-1.
                stages = ((0, p, (1,)),) if d == 1 else _root_ladder(p, d, gap - v)
                for j, m, roots in stages:
                    root_work += len(roots)
                    lift_work += len(roots) * m.bit_length()**2
                    if root_work > MAX_ROOTS or lift_work > MAX_LIFT_WORK:
                        raise _Limit
                    first = [_first_base(r, m, shape, excluded) for r in roots]
                    low_cost = _cost(min(first), a, cap)
                    if low_cost is None:
                        # The next lifted classes are subsets of this one.
                        break
                    price = powers[v + j]
                    if (low_cost.bit_length() - 1) * den >= price.bit_length():
                        continue
                    low_unit = low_cost**den
                    if low_unit >= price:
                        continue
                    if shape == 4:
                        euler = max(euler, Fraction(price, low_unit))
                        continue
                    step = shape * m
                    for q in first:
                        while True:
                            row_work += 1
                            if row_work > MAX_ROWS:
                                raise _Limit
                            cost = _cost(q, a, cap)
                            if cost is None:
                                break
                            if (cost.bit_length() - 1) * den >= price.bit_length():
                                break
                            unit = cost**den
                            if unit >= price:
                                break
                            if q not in excluded and not _small_composite(q):
                                # Fermat is used only to prove compositeness;
                                # surviving composites can only weaken the bound.
                                bits = q.bit_length()
                                if (q not in fermat and bits <= MAX_FERMAT_BITS
                                        and fermat_work + bits**2 <= MAX_FERMAT_WORK):
                                    fermat_work += bits**2
                                    fermat[q] = pow(2, q - 1, q) == 1
                                if fermat.get(q, True):
                                    rebate = Fraction(price, unit)
                                    previous = by_base.get(q)
                                    if previous is None or rebate > previous:
                                        if previous is not None:
                                            rebate_bits -= (previous.numerator.bit_length()
                                                            + previous.denominator.bit_length())
                                        by_base[q] = rebate
                                        rebate_bits += rebate.numerator.bit_length() + rebate.denominator.bit_length()
                                        if len(by_base) > MAX_REBATES or rebate_bits > MAX_REBATE_BITS:
                                            raise _Limit
                            q += step

    ordinary = Fraction(1)
    for rebate in by_base.values():
        ordinary *= rebate
        if (ordinary.numerator.bit_length() > MAX_PRODUCT_BITS
                or ordinary.denominator.bit_length() > MAX_PRODUCT_BITS):
            raise _Limit
        if target * ordinary.denominator <= cap_cost * ordinary.numerator:
            return None, None
    return ordinary, euler


def _floor_root(value, degree):
    if degree == 1 or value < 2:
        return value
    # Integer Newton iteration from an upper bound, until the floor root.
    x = 1 << ((value.bit_length() + degree - 1) // degree)
    for _ in range(256):
        y = ((degree - 1) * x + value // x**(degree - 1)) // degree
        if y >= x:
            return x
        x = y
    raise _Limit


def _progression(lo, hi, r, m):
    first = lo + (r - lo) % m
    return first, max(0, (hi - first) // m + 1)


def _linear_possible(p, gap, cap, exterior, blocks, num, den, excluded,
                     threshold_num, threshold_den):
    # For a linear Euler prime q, q**den must not exceed
    # cap**den * ordinary * p**(num*j) / p**(num*gap).
    m = p**gap
    weight_step = p**num
    weight = m**num
    cap_cost = cap**den
    complement_work = 0
    for _ in range(gap + 1):
        residue = 2 * m - 1  # q = 1 mod 4 and q = -1 mod p**j.
        modulus = 4 * m
        too_deep = 2 * m * p - 1
        deeper_mod = modulus * p
        lo = max(5, residue)
        budget = threshold_num * weight // threshold_den
        if lo <= cap and (lo.bit_length() - 1) * den < budget.bit_length() and lo**den <= budget:
            hi = cap if budget >= cap_cost else _floor_root(budget, den)
            q = lo + (residue - lo) % modulus
            if q % deeper_mod == too_deep:
                q += modulus
            if q <= min(hi, exterior):
                return True  # Exterior is a size bound, not a factor block.
            inv = pow(residue, -1, modulus)
            deeper_inv = pow(too_deep, -1, deeper_mod)
            for block in blocks:
                # A linear forced q must divide exactly one block, so look
                # for c=block/q in the inverted interval and residue class.
                left, right = (block + hi - 1) // hi, block // lo
                if left > right:
                    continue
                first, count = _progression(left, right, block * inv % modulus, modulus)
                bad = block * deeper_inv % deeper_mod
                _, removed = _progression(left, right, bad, deeper_mod)
                candidates = count - removed
                complement_work += candidates
                if candidates > MAX_COMPLEMENTS or complement_work > MAX_COMPLEMENT_WORK:
                    raise _Limit
                for c in range(first, right + 1, modulus):
                    if c % deeper_mod != bad:
                        q, remainder = divmod(block, c)
                        if not remainder and q not in excluded and not _small_composite(q):
                            return True
        m //= p
        weight //= weight_step
    return False


def rejects_lte(p, g, cap, excluded, exterior, blocks, num, den, *, fixed):
    """Replay finite ordinary rebates, one nonlinear or linear Euler slot."""
    if not (3 <= p <= MAX_TARGET and p % 2 and 1 <= g <= MAX_GAP
            and 1 <= den <= num <= MAX_WEIGHT and 1 <= cap
            and cap.bit_length() <= MAX_CAP_BITS and len(excluded) <= MAX_EXCLUDED
            and p in excluded and 0 <= exterior <= cap and len(blocks) <= MAX_BLOCKS
            and all(1 <= block <= cap and block % 2 and block % p for block in blocks)):
        return False
    try:
        target, cap_cost = p**(num * g), cap**den
        if target <= cap_cost:
            return False
        ordinary, euler = _rebates(p, g, cap, excluded, num, den, fixed, target, cap_cost)
        if ordinary is None:
            return False
        threshold_num = cap_cost * ordinary.numerator
        threshold_den = target * ordinary.denominator
        if threshold_den * euler.denominator <= threshold_num * euler.numerator:
            return False
        return fixed or not _linear_possible(p, g, cap, exterior, blocks, num, den, excluded,
                                             threshold_num, threshold_den)
    except _Limit:
        return False
