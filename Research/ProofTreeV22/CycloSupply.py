"""Integer replay of an ordinary-prime valuation pricing bound.

The caller reconstructs the exact seed arithmetic and authenticates p. No
approximate logs, finite prime testing of unknown sources, or factor hints.
"""
from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
from math import gcd, isqrt, lcm
from threading import Lock

MAX_TARGET = 200_000
MAX_DEFICIT = 256
MAX_WEIGHT = 64
MAX_ORDER_ROOTS = 4096
MAX_ROOT_STEPS = 200_000


def _divisors(n: int) -> list[int]:
    half = [d for d in range(1, isqrt(n) + 1) if n % d == 0]
    return sorted(set(half) | {n // d for d in half})


@lru_cache(maxsize=8)
def _roots(p: int, group: int) -> dict[int, tuple[int, ...]]:
    """Discover the entire subgroup of order ``group`` in F_p^*."""
    divisors = _divisors(group)
    factors = [d for d in divisors if d > 1 and len(_divisors(d)) == 2]
    for z in range(2, min(p, 4098)):
        w = pow(z, (p - 1) // group, p)
        if all(pow(w, group // f, p) != 1 for f in factors):
            break
    else:
        raise ValueError("cyclo-supply: unable to construct subgroup")
    table = {d: [] for d in divisors}
    root = 1
    for k in range(group):
        table[group // gcd(k, group)].append(root)
        root = root * w % p
    return {d: tuple(values) for d, values in table.items()}


SMALL_DIVISORS = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61,
                  67, 71, 73, 79, 83, 89, 97)


def _odd_allowed(residue: int, modulus: int, minimum: int, excluded: set[int]) -> int:
    q = residue + modulus * max(0, (minimum - residue + modulus - 1) // modulus)
    if q % 2 == 0:
        q += modulus
    for _ in range(16):
        if q not in excluded and not any(q != f and q % f == 0 for f in SMALL_DIVISORS):
            break
        q += 2 * modulus
    return q


@lru_cache(maxsize=12)
def _lift_class(p: int, d: int):
    roots = _roots(p, d)[d]
    inverses = tuple(pow(d * pow(root, d - 1, p), -1, p) for root in roots)
    return [(p, roots)], inverses


_LIFT_LOCK = Lock()


def _ladder(p: int, d: int, j_limit: int):
    """All exact order-d roots, lifting only as far as actually requested."""
    stages, inverses = _lift_class(p, d)
    for j in range(j_limit):
        with _LIFT_LOCK:
            if j == len(stages):
                m, previous = stages[-1]
                nxt = m * p
                current = tuple((root - (pow(root, d, nxt) - 1) // m * inv * m) % nxt
                                for root, inv in zip(previous, inverses))
                stages.append((nxt, current))
            stage = stages[j]
        yield stage


def rejects_fixed(p: int, deficit: int, cap: int, excluded: set[int], num: int, den: int) -> bool:
    """For fixed Euler: prove p**(num*j) <= q**(den*a) for every row.

    cap bounds the FULL unfixed product N/X (not N/(XD)); a is even and
    j=v_p(sigma(q^a)). Every actual contributor's j is at most deficit.
    """
    if not 3 <= p <= MAX_TARGET or not 1 <= deficit <= MAX_DEFICIT:
        return False
    if not (1 <= den <= num <= MAX_WEIGHT and cap >= 1 and p in excluded):
        return False
    # If the required total is cheaper than the budget this particular weight
    # does not contradict anything. Do the cheapest rejection first.
    if pow(p, num * deficit) <= pow(cap, den):
        return False
    minimum = 3
    while minimum in excluded:
        minimum += 2
    # If p divides a+1 then at least p-1 is required. Otherwise d=1
    # contributes nothing and the unramified d>1 class lifts to p**j.
    if pow(minimum, p - 1) <= cap:
        return False
    affordable = []
    root_steps = 0
    for d in _divisors(p - 1):
        # q has exact order d modulo p; d divides odd a+1.
        if d == 1 or d % 2 == 0:
            continue
        if pow(minimum, d - 1) > cap:
            break
        if d > MAX_ORDER_ROOTS:
            return False
        root_steps += d * deficit
        if root_steps > MAX_ROOT_STEPS:
            return False
        affordable.append(d)
    for d in affordable:
        for modulus, roots in _ladder(p, d, deficit):
            q = min(_odd_allowed(r, modulus, minimum, excluded) for r in roots)
            # It need not be prime: allowing composites only weakens the bound.
            cost = pow(q, d - 1)
            if cost > cap:
                # Deeper classes are contained in this one; even where the
                # small-composite cap binds, this is a lower bound on their primes.
                break
            if pow(cost, den) < pow(modulus, num):
                return False
    return True


def _amin(order: int, shape: int) -> int | None:
    if shape == 2:
        return order - 1 if order % 2 else None
    if order % 4 == 0:
        return None
    return max(5, order * (2 if order % 2 else 1) - 1)


def _low(residue: int, modulus: int, shape: int, minimum: int, excluded: set[int]) -> int:
    q = residue + modulus * ((1 - residue) * pow(modulus, -1, shape) % shape)
    step = shape * modulus
    q += step * max(0, (minimum - q + step - 1) // step)
    for _ in range(16):
        if q not in excluded and not any(q != f and q % f == 0 for f in SMALL_DIVISORS):
            break
        q += step
    return q


def _affords(q: int, a: int, cap: int) -> bool:
    # Guard against constructing huge powers for patently impossible rows.
    if q <= 1 or a < 1:
        raise ValueError("invalid affordable-row parameters")
    return (q.bit_length() - 1) * a < cap.bit_length() and pow(q, a) <= cap


def _ramification_possible(p: int, minimum: int, cap: int, fixed: bool) -> bool:
    # If q≡1 mod p, odd q≥2p+1 and p|a+1 gives a≥p−1.
    # Otherwise d=ord_p(q)>1 divides a+1 and is coprime to p.
    # d≥3 for an ordinary row, d≥2 with an unoccupied Euler slot.
    return (_affords(2 * p + 1, p - 1, cap)
            or _affords(minimum, (3 if fixed else 2) * p - 1, cap))


def _orders(p: int, gap: int, cap: int, minimum: int, shape: int, excluded: set[int]):
    # Order one sentinel means *no* supply constraint, not ord_p(q)=1.
    result = {1: [(1, (0,), minimum)]}
    steps = 0
    for d in _divisors(p - 1)[1:]:
        a = _amin(d, shape)
        if a is None or not _affords(minimum, a, cap):
            continue
        if d > MAX_ORDER_ROOTS:
            raise ValueError("joint-cyclo: order census budget exhausted")
        layers = []
        for m, residues in _ladder(p, d, gap):
            steps += len(residues)
            if steps > MAX_ROOT_STEPS:
                raise ValueError("joint-cyclo: order census budget exhausted")
            lo = min(_low(r, m, shape, minimum, excluded) for r in residues)
            if not _affords(lo, a, cap):
                break
            layers.append((m, residues, lo))
        if layers:
            result[d] = layers
    return result


def _linear_euler_supply(p: int, gap: int, exterior: int, blocks: list[int]) -> int:
    """Upper bound on v_p(q+1) if the Euler component is q^1."""
    modulus = pow(p, gap)
    for j in range(gap, 0, -1):
        # q+1 is twice an odd integer and p^j is odd.
        min_q = 2 * modulus - 1
        if min_q <= exterior:
            return j
        for piece in blocks:
            # q ≡ -1 mod p^j, so the complement piece/q ≡ -piece.
            # A zero residue has least positive representative p^j.
            complement = (-piece) % modulus or modulus
            if min_q * complement <= piece:
                return j
        modulus //= p
    return 0


def rejects_single_return(p: int, gap: int, cap: int, excluded: set[int],
                          exterior: int, blocks: list[int], num: int, den: int, *, fixed: bool) -> bool:
    """Cyclotomic supply with a bounded linear Euler contribution."""
    if not (3 <= p <= 20_000_000_000 and 1 <= gap <= 512
            and 1 <= den <= num <= MAX_WEIGHT and cap >= 1 and p in excluded):
        return False
    credit = 0 if fixed else _linear_euler_supply(p, gap, exterior, blocks)
    if pow(p, num * gap - (num - den) * credit) <= pow(cap, den):
        return False
    min_odd = 3
    while min_odd in excluded or any(min_odd != f and min_odd % f == 0 for f in SMALL_DIVISORS):
        min_odd += 2
    if _ramification_possible(p, min_odd, cap, fixed):
        return False
    for shape in ((2,) if fixed else (2, 4)):
        minimum = min_odd if shape == 2 else _low(1, 1, 4, min_odd, excluded)
        A = _orders(p, gap, cap, minimum, shape, excluded)
        for d, levels in A.items():
            if d == 1:
                continue
            a = _amin(d, shape)
            for modulus, _, lo in levels:
                if pow(lo, a * den) < pow(modulus, num):
                    return False
    return True


def rejects_finite(p: int, gap: int, cap: int, excluded: set[int], exterior: int,
                   blocks: list[int], num: int, den: int, *, fixed: bool, quota=False) -> bool:
    """Bound the product of all positive row rebates by distinct prime base."""
    if not (3 <= p <= 20_000_000_000 and 1 <= gap <= 512 and 1 <= den <= num <= MAX_WEIGHT
            and num <= 4 * den and cap >= 1 and p in excluded):
        return False
    target = pow(p, num * gap)
    cap_cost = pow(cap, den)
    credit = 0 if fixed else _linear_euler_supply(p, gap, exterior, blocks)
    linear = pow(p, (num - den) * credit)
    if target <= cap_cost * linear:
        return False
    minimum = 3
    while minimum in excluded or any(minimum != f and minimum % f == 0 for f in SMALL_DIVISORS):
        minimum += 2
    if _ramification_possible(p, minimum, cap, fixed):
        return False
    ordinary = Fraction(1)
    euler = Fraction(linear)
    ordinary_dp = [0] * (gap + 1)
    euler_options = {0: 0}
    def ceiling_bits(num: int, den: int) -> int:
        k = num.bit_length() - den.bit_length()
        return k + (num > den << k)
    if quota and not fixed:
        euler_options.update({j: ceiling_bits(pow(p, (num - den) * j), 1)
                              for j in range(1, credit + 1)})
    for shape in ((2,) if fixed else (2, 4)):
        low = minimum if shape == 2 else _low(1, 1, 4, minimum, excluded)
        loss = {}
        for d, stages in _orders(p, gap, cap, low, shape, excluded).items():
            if d == 1:
                continue
            a = _amin(d, shape)
            exponent = a * den
            for j, (m, roots, lo) in enumerate(stages, 1):
                price = pow(m, num)
                if pow(lo, exponent) >= price:
                    continue
                if exponent < num:
                    return False  # Would need more than one residue window.
                for r in roots:
                    q = _low(r, m, shape, low, excluded)
                    unit = pow(q, exponent)
                    if unit >= price or q in excluded or isqrt(q)**2 == q:
                        continue
                    # Any rebate implies q<m, so exactly one representative
                    # can possibly matter for this residue. Other actual
                    # exponents cost even more and have no larger rebate.
                    if quota:
                        by_base = loss.setdefault(q, {})
                        by_base[j] = max(by_base.get(j, 0), ceiling_bits(price, unit))
                    else:
                        rebate = Fraction(price, unit)
                        if rebate > loss.get(q, 1):
                            loss[q] = rebate
                    if len(loss) > 10_000:
                        return False
        if quota:
            if shape == 2:
                work = 0
                for options in loss.values():
                    nxt = ordinary_dp[:]
                    for j, score in options.items():
                        work += gap + 1 - j
                        if work > 2_000_000:
                            return False
                        for t in range(j, gap + 1):
                            nxt[t] = max(nxt[t], ordinary_dp[t-j] + score)
                    ordinary_dp = nxt
            else:
                for options in loss.values():
                    for j, score in options.items():
                        euler_options[j] = max(euler_options.get(j, 0), score)
        elif shape == 2:
            for rebate in loss.values():
                ordinary *= rebate
                if target * ordinary.denominator <= cap_cost * linear * ordinary.numerator:
                    return False
        else:
            euler = max(euler, max(loss.values(), default=1))
    if quota:
        worst = max(ordinary_dp[gap-j] + score for j, score in euler_options.items())
        return target > cap_cost << worst
    return target * ordinary.denominator * euler.denominator > cap_cost * ordinary.numerator * euler.numerator


def rejects_joint(p: int, g: int, t: int, h: int, cap: int, excluded: set[int],
                  euler_cap: int, num: int, den: int, *, fixed: bool) -> bool:
    """Two exact targets sharing one input mass, with one alpha=1 exception."""
    if not (3 <= p < t <= 20_000_000_000 and 1 <= g <= MAX_DEFICIT
            and 1 <= h <= MAX_DEFICIT and 1 <= den <= num <= MAX_WEIGHT
            and cap >= 1 and euler_cap >= 1 and {p, t} <= excluded):
        return False
    target = pow(p, g) * pow(t, h)
    if pow(target, num) <= pow(cap, den) * pow(euler_cap, num - den):
        return False
    min_odd = 3
    while min_odd in excluded or any(min_odd != f and min_odd % f == 0 for f in SMALL_DIVISORS):
        min_odd += 2
    if _ramification_possible(p, min_odd, cap, fixed) or _ramification_possible(t, min_odd, cap, fixed):
        return False  # We did not bound ramified indices, so cannot close.
    pairs = 0
    for shape in ((2,) if fixed else (2, 4)):
        minimum = min_odd if shape == 2 else _low(1, 1, 4, min_odd, excluded)
        A = _orders(p, g, cap, minimum, shape, excluded)
        B = _orders(t, h, cap, minimum, shape, excluded)
        for d, left in A.items():
            for e, right in B.items():
                if d == e == 1:
                    continue
                a = _amin(lcm(d, e), shape)
                if a is None or not _affords(minimum, a, cap):
                    continue
                for m, R, lo in left:
                    for n, S, hi in right:
                        if not _affords(max(lo, hi), a, cap):
                            continue
                        pairs += len(R) * len(S)
                        if pairs > 2_000_000:
                            return False
                        k = pow(m, -1, n)
                        w = m * n
                        first = min(_low(r + m * ((s - r) * k % n), w, shape, minimum, excluded)
                                    for r in R for s in S)
                        if _affords(first, a, cap) and pow(first, a * den) < pow(w, num):
                            return False
    return True
