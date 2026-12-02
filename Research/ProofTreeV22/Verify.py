"""Independent stdlib verifier for scoped V22 odd-perfect-number proof trees.

Usage: python Verify.py seed.txt cert.txt
True means that there is no odd perfect N <= 10**bound satisfying the seed.
An OPEN result is a valid incomplete tree, not evidence for existence.
"""
from __future__ import annotations

import argparse
import json
from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from math import gcd, isqrt, prod
from pathlib import Path
import re
import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from BigPrime import PrimeRegistry

MAX_PRIME_BITS = 8192
MAX_PRIME_DIGITS = 2467
MAX_BOUND = 2400
MAX_EXP = 6000
MAX_CUT = 200000
MAX_ROUGH_CUT = 100_000_000
MAX_ROUGH_LEAVES = 16
MAX_DEPTH = 256
MAX_BYTES = 32_000_000
MAX_SEED_ROWS = 2048
MAX_SEED_EXACT = 64
MAX_OPEN_STATE_MEMBERS = 2_000_000
HEAVY_LEAF_LIMITS = dict.fromkeys(("cyclo-return", "cyclo-rebate", "cyclo-quota", "lte-supply",
                                 "joint-lte", "joint-cyclo"), 16) | {"rough-blocks": MAX_ROUGH_LEAVES, "lte-reserve": 4, "lte-reserve-full": 4, "lte-reserve-affine": 2, "lte-reserve-return": 2, "lte-reserve-parity": 2, "lte-reserve-split": 2, "reduced-three": 2, "road-reduced-three": 2, "lattice-212": 1, "lattice-210": 1, "fiber-214": 1, "fiber-212": 1, "fiber-210": 1, "fiber-172": 1}
MR64 = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
SMALL = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
DECIMAL = re.compile(r"0|[1-9][0-9]*", re.ASCII)


@lru_cache(maxsize=4)
def _local_checker(name: str):
    path = Path(__file__).resolve().with_name(name + ".py")
    spec = spec_from_file_location("_v22_local_" + name, path)
    if spec is None or spec.loader is None:
        raise ValueError("could not load local exact checker")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _cyclo_checker():
    return _local_checker("CycloSupply")


@dataclass(frozen=True)
class State:
    exact: tuple[tuple[int, int], ...] = ()
    present: frozenset[int] = frozenset()
    ban: frozenset[int] = frozenset()

    @property
    def euler(self) -> bool:
        return any(e % 2 for _, e in self.exact)


@dataclass(frozen=True)
class Summary:
    closed_leaves: int
    open_leaves: int
    operators: dict[str, int]
    open_queries: tuple[State, ...]
    open_lines: tuple[int, ...]
    open_depths: tuple[int, ...]
    open_members: int

    @property
    def proved(self) -> bool:
        return self.open_leaves == 0


def _rows(text: str, header: str) -> list[list[str]]:
    if len(text) > MAX_BYTES or not text.isascii():
        raise ValueError(f"{header}: input must be ASCII and within the size cap")
    # Only ASCII spaces/tabs and LF (or CRLF) are structural whitespace.
    text = text.replace("\r\n", "\n")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if not lines or lines[0] != header:
        raise ValueError(f"expected {header} header")
    rows = []
    for number, line in enumerate(lines[1:], 2):
        if not line or any(ord(c) < 32 and c != "\t" or ord(c) == 127 for c in line):
            raise ValueError(f"{header} line {number}: invalid whitespace or control character")
        tokens = line.split()
        if not tokens:
            raise ValueError(f"{header} line {number}: empty record")
        rows.append(tokens)
    return rows


def _number(text: str, low: int, high: int) -> int:
    if len(text) > len(str(high)) or not DECIMAL.fullmatch(text):
        raise ValueError(f"expected canonical decimal integer in [{low}, {high}]")
    value = int(text)
    if not low <= value <= high:
        raise ValueError(f"integer outside [{low}, {high}]")
    return value


@lru_cache(maxsize=16384)
def _prime(p: int) -> bool:
    if p < 2 or p >= 2**64:
        return False
    for q in SMALL:
        if p % q == 0:
            return p == q
    d, s = p - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in MR64:
        a %= p
        if not a:
            continue
        x = pow(a, d, p)
        if x in (1, p - 1):
            continue
        for _ in range(s - 1):
            x = x * x % p
            if x == p - 1:
                break
        else:
            return False
    return True


def _signed_nonzero(token: str, maximum: int) -> int:
    if token.startswith("-"):
        return -_number(token[1:], 1, maximum)
    return _number(token, 1, maximum)


def _odd_prime(token: str, registry: PrimeRegistry | None = None) -> int:
    if len(token) > MAX_PRIME_DIGITS or not DECIMAL.fullmatch(token):
        raise ValueError("invalid or oversized prime token")
    p = int(token)
    if not 3 <= p or p.bit_length() > MAX_PRIME_BITS or p % 2 == 0:
        raise ValueError("prime token outside supported odd-prime range")
    if not (_prime(p) if p < 2**64 else registry is not None and registry(p)):
        raise ValueError(f"not a supported odd prime: {p}")
    return p


def _seed(text: str, registry: PrimeRegistry | None = None) -> tuple[int, State]:
    rows = _rows(text, "V22SEED1")
    if len(rows) > MAX_SEED_ROWS:
        raise ValueError("seed exceeds maximum row count")
    if not rows or len(rows[0]) != 2 or rows[0][0] != "bound":
        raise ValueError("seed must begin with bound <digits>")
    bound = 10 ** _number(rows[0][1], 1, MAX_BOUND)
    exact: dict[int, int] = {}
    present: set[int] = set()
    ban: set[int] = set()
    odd = False
    for row in rows[1:]:
        op = row[0]
        if op == "exact" and len(row) == 3:
            p = _odd_prime(row[1], registry)
            e = _number(row[2], 1, MAX_EXP)
            if p in exact:
                raise ValueError("duplicate exact prime")
            if len(exact) >= MAX_SEED_EXACT:
                raise ValueError("seed exceeds maximum exact-row count")
            if e % 2:
                if odd or p % 4 != 1 or e % 4 != 1:
                    raise ValueError("illegal exact Euler prime or exponent")
                odd = True
            exact[p] = e
        elif op in ("present", "ban") and len(row) == 2:
            p = _odd_prime(row[1], registry)
            destination = present if op == "present" else ban
            if p in destination:
                raise ValueError(f"duplicate {op} prime")
            destination.add(p)
        else:
            raise ValueError("invalid seed row")
    if exact.keys() & present:
        raise ValueError("exact and present must be disjoint")
    return bound, State(tuple(sorted(exact.items())), frozenset(present), frozenset(ban))


def _vp(n: int, p: int) -> tuple[int, int]:
    count = 0
    while n % p == 0:
        count += 1
        n //= p
    return count, n


def _floor_log(n: int, base: int) -> int:
    if n < 1 or base < 2:
        raise ValueError("invalid floor log")
    lo, hi = 0, (n.bit_length() - 1) // (base.bit_length() - 1) + 1
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if base**mid <= n:
            lo = mid
        else:
            hi = mid
    return lo


@lru_cache(maxsize=8)
def _sieve(limit: int) -> tuple[int, ...]:
    flags = bytearray(b"\x01") * (limit + 1)
    flags[:min(2, limit + 1)] = b"\x00" * min(2, limit + 1)
    for p in range(2, isqrt(limit) + 1):
        if flags[p]:
            flags[p*p:limit + 1:p] = b"\x00" * ((limit - p*p) // p + 1)
    return tuple(p for p in range(3, limit + 1, 2) if flags[p])


@dataclass(frozen=True)
class Arithmetic:
    x: int
    sigma: int
    d: int
    conflict: bool


def _exact_arithmetic(exact: tuple[tuple[int, int], ...]) -> Arithmetic:
    """Reconstruct arithmetic shared by branches with the same exact rows."""
    x = sigma = 1
    for p, e in exact:
        power = p**e
        x *= power
        sigma *= (p * power - 1) // (p - 1)
    v2, d = _vp(sigma, 2)
    conflict = v2 > 1
    for p, e in exact:
        v, d = _vp(d, p)
        conflict = conflict or v > e
    return Arithmetic(x, sigma, d, conflict)


@lru_cache(maxsize=256)
def _cached_exact_arithmetic(exact):
    return _exact_arithmetic(exact)


def _arithmetic(state: State) -> Arithmetic:
    # Limit cached objects to normal subtraction-free states near the 2400-digit
    # horizon; adversarial giant seed products are reconstructed but not retained.
    exact = state.exact
    ar = (_cached_exact_arithmetic(exact) if sum(p.bit_length()*e for p,e in exact) <= 16_384
          else _exact_arithmetic(exact))
    if (ar.conflict or not state.ban
            or not (state.present & state.ban or any(p in state.ban for p,e in state.exact)
                    or any(ar.d % p == 0 for p in state.ban))):
        return ar
    return Arithmetic(ar.x, ar.sigma, ar.d, True)


def _next(c: int, first: int, step: int) -> int:
    return first + max(0, (c - first + step - 1) // step) * step


def _size(state: State, ar: Arithmetic, selected: list[int]) -> int:
    exact = dict(state.exact)
    ordinary = 1
    discounts = [1]
    for p in selected:
        if p in exact or (p not in state.present and ar.d % p):
            raise ValueError("size: selected prime is not a forced non-exact prime")
        c, _ = _vp(ar.d, p)
        even = _next(c, 2, 2)
        ordinary *= p ** (even - c)
        if not state.euler and p % 4 == 1:
            euler = _next(c, 1, 4)
            if euler < even:
                discounts.append(p ** (even - euler))
    return ar.x * ar.d * ordinary // max(discounts)


def _min_abundancy(state: State, ar: Arithmetic, selected: list[int]) -> Fraction:
    if len(selected) != len(set(selected)):
        raise ValueError("minover: duplicate selected prime")
    exact = dict(state.exact)
    product = Fraction(ar.sigma, ar.x)
    discount = Fraction(1)
    for p in selected:
        if p in exact or (p not in state.present and ar.d % p):
            raise ValueError("minover: selected prime is not a forced non-exact prime")
        c, _ = _vp(ar.d, p)
        even = _next(c, 2, 2)
        power = p**even
        ordinary = Fraction((p * power - 1) // (p - 1), power)
        product *= ordinary
        if not state.euler and p % 4 == 1:
            euler = _next(c, 1, 4)
            if euler < even:
                power = p**euler
                special = Fraction((p * power - 1) // (p - 1), power)
                discount = max(discount, ordinary / special)
    return product / discount


def _ban_abund(state: State, ar: Arithmetic, q: int, selected: list[int]) -> State:
    if q in dict(state.exact) or q in state.present or q in state.ban or ar.d % q == 0:
        raise ValueError("ban-abund: prime must have undecided support")
    proposed = State(state.exact, state.present | {q}, state.ban)
    if _min_abundancy(proposed, ar, [q, *selected]) <= 2:
        raise ValueError("ban-abund: including the prime does not force abundancy above two")
    return State(state.exact, state.present, state.ban | {q})


def _split(state: State, ar: Arithmetic, q: int, bound: int):
    if q in dict(state.exact) or (q not in state.present and ar.d % q):
        raise ValueError("split: prime is not a forced non-exact prime")
    c, _ = _vp(ar.d, q)
    m = ar.x * ar.d
    if m > bound:
        raise ValueError("split: use size for an oversized base")
    top = c + _floor_log(bound // m, q)
    exponents = list(range(_next(c, 2, 2), top + 1, 2))
    if not state.euler and q % 4 == 1:
        exponents += range(_next(c, 1, 4), top + 1, 4)
    for e in sorted(exponents):
        yield State(tuple(sorted((*state.exact, (q, e)))), state.present - {q}, state.ban)


def _support(state: State, ar: Arithmetic, p: int):
    if p in dict(state.exact) or p in state.present or p in state.ban or ar.d % p == 0:
        raise ValueError("support: prime must have undecided support")
    yield State(state.exact, state.present, state.ban | {p})
    yield State(state.exact, state.present | {p}, state.ban)


def _road_data(state: State, ar: Arithmetic, r: int) -> tuple[int, Fraction]:
    m = ar.x * ar.d
    c = ar.d
    known = set(state.present)
    for p in _sieve(r):
        if c == 1:
            break
        if c % p == 0:
            known.add(p)
            _, c = _vp(c, p)
    upper = Fraction(ar.sigma, ar.x)
    for p in sorted(known):
        upper *= Fraction(p, p - 1)
        if ar.d % p:
            m *= p
        elif p in state.present:
            _, c = _vp(c, p)
    limit = r + 1
    return m, upper * Fraction(limit, limit - 1) ** _floor_log(c, limit)


def _road_children(state: State, ar: Arithmetic, b: int):
    exact = dict(state.exact)
    banned = state.ban
    for q in _sieve(b - 1):
        if q in exact or q in banned or q in state.present or ar.d % q == 0:
            continue
        yield State(state.exact, state.present | {q}, banned)
        banned = banned | {q}


def _road(state: State, ar: Arithmetic, b: int, r: int, bound: int):
    if ar.x * ar.d > bound:
        raise ValueError("road: use size for an oversized base")
    m, upper = _road_data(state, ar, r)
    if m > bound:
        raise ValueError("road: use size for an oversized base")
    exponent_budget = _floor_log(bound // m, b)
    count = (exponent_budget + (not state.euler)) // 2
    if upper * Fraction(b, b - 1) ** count >= 2:
        raise ValueError("road: no-small assumption does not force upper abundancy < 2")
    yield from _road_children(state, ar, b)


LOG_SCALE = 10**12
DYADIC = 2**64


def _series_log_bounds(z_num: int, z_den: int) -> tuple[int, int]:
    # Given 0 <= z <= 1/3, log((1+z)/(1-z)) has positive odd
    # terms 2*z^(2*j+1)/(2*j+1). Sixteen terms leave tail at most
    # 2*(1/3)^33/(33*(1-1/9)), less than 1/LOG_SCALE.
    if not z_num:
        return 0, 0
    l, rem = divmod(DYADIC * z_num, z_den)
    h = l + bool(rem)
    low = high = 0
    lp, hp, dp = l, h, DYADIC
    for k in range(1, 32, 2):
        den = k * dp
        low += (2 * LOG_SCALE * lp) // den
        high += (2 * LOG_SCALE * hp + den - 1) // den
        lp *= l*l
        hp *= h*h
        dp *= DYADIC*DYADIC
    return low, high + 1


LN2 = _series_log_bounds(1, 3)


def _log_bounds(n: int, d: int) -> tuple[int, int]:
    if n < d or d < 1:
        raise ValueError("log requires a rational >= 1")
    k = n.bit_length() - d.bit_length()
    scaled_d = d << k
    if n < scaled_d:
        k -= 1
        scaled_d >>= 1
    l, h = _series_log_bounds(n - scaled_d, n + scaled_d)
    return l + k * LN2[0], h + k * LN2[1]


@lru_cache(maxsize=32768)
def _knapsack_item(p: int) -> tuple[int, int]:
    return 2 * _log_bounds(p, 1)[0], _log_bounds(p, p - 1)[1]


def _knapsack(state: State, ar: Arithmetic, b: int, r: int, t: int, bound: int):
    if ar.x * ar.d > bound:
        raise ValueError("knapsack: use size for an oversized base")
    m, known = _road_data(state, ar, r)
    if m > bound:
        raise ValueError("knapsack: use size for an oversized base")
    budget = _log_bounds(bound, m)[1]
    upper = _log_bounds(known.numerator, known.denominator)[1]
    if not state.euler:
        # Account for a possible unknown Euler prime without charging size.
        upper += _knapsack_item(b)[1]
    if upper >= LN2[0]:
        raise ValueError("knapsack: known upper bound is not strictly below ln(2)")
    omit = dict(state.exact).keys() | state.present | state.ban
    tail_c, tail_v = _knapsack_item(t + 1)
    # The fractional optimum takes greatest value/cost first. The log lower
    # function is nondecreasing within a dyadic band (all terms increase in
    # z), and across bands its unit part is <= LN2[0]. For values p/(p-1)
    # in (1, 2), k=0 and the log upper is nonincreasing as p increases.
    # Thus sieve order gives decreasing efficiency, followed by t+1 (tail).
    for q in _sieve(t):
        if q < b or q in omit or ar.d % q == 0:
            continue
        cost, value = _knapsack_item(q)
        if value * tail_c <= tail_v * cost:
            break
        if cost > budget:
            if upper * cost + budget * value >= LN2[0] * cost:
                raise ValueError("knapsack: relaxed upper bound is not strictly below ln(2)")
            yield from _road_children(state, ar, b)
            return
        budget -= cost
        upper += value
        if upper >= LN2[0]:
            raise ValueError("knapsack: relaxed upper bound is not strictly below ln(2)")
    if upper * tail_c + budget * tail_v >= LN2[0] * tail_c:
        raise ValueError("knapsack: relaxed upper bound is not strictly below ln(2)")
    yield from _road_children(state, ar, b)


def _supply(state: State, ar: Arithmetic, b: int, r: int, p: int, bound: int):
    exact = dict(state.exact)
    if not state.euler or p not in exact or (p - 1) & (p - 2):
        raise ValueError("supply: requires fixed Euler and an exact Fermat prime target")
    m, residual = ar.x * ar.d, ar.d
    named: dict[int, int] = {}
    for q in sorted(state.present):
        c, residual = _vp(residual, q)
        if not c:
            m *= q
        named[q] = max(c, 1)
    if m > bound:
        raise ValueError("supply: use size for an oversized base")
    q_budget = bound // m
    for q in _sieve(r):
        if residual == 1:
            break
        c, residual = _vp(residual, q)
        if c:
            named[q] = c
    if residual > 1 and _prime(residual):
        named[residual] = 1
        residual = 1
    n_bound = sum(_floor_log(c + _floor_log(q_budget, q) + 1, p)
                  for q, c in named.items() if q % p == 1)
    # Across unknown rough rows, j units on one row require exponent >= p**j - 1.
    # Fill successive cheapest marginal levels over an upper bound on row count.
    rough = r + 1
    rows = _floor_log(residual, rough)
    rough_budget = _floor_log(residual * q_budget, rough)
    step = p - 1
    rough_bound = 0
    while rows and rough_budget >= step:
        take = min(rows, rough_budget // step)
        rough_bound += take
        rough_budget -= take * step
        if take < rows:
            break
        step *= p
    external_bound = _floor_log(q_budget, b) // (p - 1)
    deficit = exact[p] - _vp(ar.sigma, p)[0]
    if n_bound + rough_bound + external_bound >= deficit:
        raise ValueError("supply: upper valuation capacity does not fall below the deficit")
    yield from _road_children(state, ar, b)


JOINT_DEN = 2**24
JOINT_MAX_WEIGHT = 2**32 - 1
JOINT_MAX_ETA = 10**13
JOINT_MAX_GAP = 256


@lru_cache(maxsize=32768)
def _joint_logs(q: int) -> tuple[int, int]:
    return _log_bounds(q, 1)[0], _log_bounds(q, q - 1)[1]


def _joint(
    state: State, ar: Arithmetic, b: int, r: int, t: int, p: int,
    mu: int, eta: int, tau: int, bound: int, *, exact_classes: bool = False,
):
    exact = dict(state.exact)
    if not state.euler or p not in exact or (p - 1) & (p - 2):
        raise ValueError("joint: requires fixed Euler and an exact Fermat prime target")
    gap = exact[p] - _vp(ar.sigma, p)[0]
    if not 1 <= gap <= JOINT_MAX_GAP or ar.sigma > 2 * ar.x:
        raise ValueError("joint: unsupported valuation gap or negative abundancy gap")

    m, delta = ar.x * ar.d, ar.d
    named = {}
    for q in sorted(state.present):
        c, delta = _vp(delta, q)
        if not c:
            m *= q
        named[q] = max(1, c)
    if m > bound:
        raise ValueError("joint: use size for an oversized base")
    for q in _sieve(r):
        if delta == 1:
            break
        c, delta = _vp(delta, q)
        if c:
            named[q] = c
    if delta > 1 and _prime(delta):
        named[delta] = 1
        delta = 1
    budget = bound // m
    powers = [p**j for j in range(gap + 1)]

    def score(q: int, j: int, increment: int, weight: int) -> int:
        size, abund = _joint_logs(q)
        return JOINT_DEN * (abund + eta * j) - weight * size * increment

    def supplier_exponent(c: int, j: int) -> int:
        pj = powers[j]
        u = ((max(2, c) + pj) // pj) | 1
        if exact_classes and u % p == 0:
            u += 2
        return u * pj - 1

    def row(q: int, c: int, max_topup: int | None) -> int | None:
        # If q contributes j>0, an odd p-order must be trivial since p-1
        # is a power of two. LTE computes v_p(a+1) in precisely that class.
        # Legacy joint rows relax the exact class to divisibility by p**j.
        supplier = q % p == 1
        best = None
        for j in range(gap + 1 if supplier else 1):
            if j or (supplier and exact_classes):
                a = supplier_exponent(c, j)
            else:
                a = _next(c, 2, 2)
            if max_topup is not None and a - c > max_topup:
                if exact_classes:
                    continue
                break
            value = score(q, j, a - c, mu)
            best = value if best is None else max(best, value)
        return best

    def rough_row(low: int, weight: int) -> int:
        supplier = low + (1 - low) % (2 * p)
        if exact_classes:
            other = low | 1
            if other % p == 1:
                other += 2
            # Exact j=0 for a congruent base may need higher exponent than
            # j=1 (e.g. p=3), so it has its own minimum and must not be merged.
            return max(score(other, 0, 2, weight),
                       max(score(supplier, j, supplier_exponent(0, j), weight)
                           for j in range(gap + 1)))
        return max(score(low if j == 0 else supplier, j, max(2, pj - 1), weight)
                   for j, pj in enumerate(powers))

    if rough_row(t + 1, mu) > 0:
        raise ValueError("joint: omitted prime tail has positive reduced benefit")
    # Named top-ups and full outside rows spend at most log(budget),
    # together with anonymous top-ups. Only anonymous rows spend already
    # prepaid log(delta), at the smaller weight tau <= mu.
    upper = mu * _log_bounds(budget, 1)[1] + tau * _log_bounds(delta, 1)[1]
    for q, c in named.items():
        gain = row(q, c, _floor_log(budget, q))
        if gain is None:
            raise ValueError("joint: no supported option at a named prime")
        upper += gain  # Named prime is mandatory, so a negative maximum is retained.
    if delta > 1:
        rows = _floor_log(delta, r + 1)
        upper += rows * max(0, rough_row(r + 1, tau))
    lhs = JOINT_DEN * (_log_bounds(2 * ar.x, ar.sigma)[0] + eta * gap)
    if upper >= lhs:
        raise ValueError("joint: upper combined benefit reaches required lower bound")
    omitted = exact.keys() | state.present | state.ban
    for q in _sieve(t):
        if q < b or q in omitted or ar.d % q == 0:
            continue
        upper += max(0, row(q, 0, None))
        if upper >= lhs:
            raise ValueError("joint: upper combined benefit reaches required lower bound")
    yield from _road_children(state, ar, b)


def _price(state: State, ar: Arithmetic, r: int, selected: list[int], bound: int) -> bool:
    if ar.x * ar.d > bound:
        raise ValueError("price: use size for an oversized base")
    base = ar.x * ar.d
    cap = bound // base
    impossible = cap + 1
    no_euler, used_euler = 1, impossible
    remaining = ar.d
    selected_set = set(selected)
    if selected_set & dict(state.exact).keys() or any(ar.d % p for p in selected):
        raise ValueError("price: every selected prime must divide D")
    # v_s of the pre-existing source product need only be computed once.
    fixed_overflow_moduli = [s ** (e - _vp(ar.sigma, s)[0] + 1) for s, e in state.exact]
    for p in selected:
        c, remaining = _vp(remaining, p)
        top = c + _floor_log(cap, p)
        minima = [impossible, impossible]
        for parity, first, step in ((0, 2, 2), (1, 1, 4)):
            if parity and (state.euler or p % 4 != 1):
                continue
            first = _next(c, first, step)
            incremental = p ** (first - c)
            power = p ** first
            ratio = p ** step
            for _ in range(first, top + 1, step):
                if incremental >= minima[parity]:
                    break
                row = (p * power - 1) // (p - 1)
                if not any(row % q == 0 for q in state.ban) and not any(
                    row % modulus == 0 for modulus in fixed_overflow_moduli
                ):
                    _, outside = _vp(row, 2)
                    # Remove the whole support, not merely the multiplicity in base.
                    while (common := gcd(outside, base)) > 1:
                        outside //= common
                    minima[parity] = min(minima[parity], incremental * outside)
                incremental *= ratio
                power *= ratio
        next_used = min(impossible, no_euler * minima[1], used_euler * minima[0])
        no_euler = min(impossible, no_euler * minima[0])
        used_euler = next_used

    return min(no_euler, used_euler) * _completion(state, remaining, r) > cap


def _completion(state: State, remaining: int, r: int, *, ordinary_block: bool = False) -> int:
    # Any required square-completion unit lies in the support of D, outside
    # selected roots (whose powers have been stripped) and the priced emissions.
    need_3 = remaining % 4 == 3
    need_any = (state.euler or ordinary_block) and isqrt(remaining) ** 2 != remaining
    if not need_3 and not need_any:
        return 1
    least_any = least_3 = r + 1
    for p in _sieve(r):
        if remaining % p == 0:
            v, remaining = _vp(remaining, p)
            if v % 2:
                least_any = min(least_any, p)
                if p % 4 == 3:
                    least_3 = min(least_3, p)
        if remaining == 1:
            break
    return max(least_3 if need_3 else 1, least_any if need_any else 1)


@lru_cache(maxsize=4)
def _rough_prefix(bound: int, primes_3_only: bool) -> tuple[tuple[int, int, int], ...]:
    """Chunk products covering every relevant prime <= bound, no external table."""
    products = []
    roots = _sieve(isqrt(bound))
    width = 1 << 18
    for lower in range(3, bound + 1, 2 * width):
        n = min(width, (bound - lower) // 2 + 1)
        upper = lower + 2 * (n - 1)
        live = bytearray(b"\x01") * n
        for p in roots:
            if p == 2:
                continue
            if p * p > upper:
                break
            start = max(p * p, lower + (-lower) % p)
            if start % 2 == 0:
                start += p
            k = (start - lower) // 2
            if k < n:
                live[k::p] = bytes((n - 1 - k) // p + 1)
        if primes_3_only:
            live[(1 if lower % 4 == 3 else 0)::2] = bytes((n + (lower % 4 == 1)) // 2)
        # A segment's product is a cheap cache key for collision-free gcd
        # rejection; use bounded chunks to avoid huge quadratic products.
        primes = [lower + 2 * i for i, flag in enumerate(live) if flag]
        for i in range(0, len(primes), 256):
            batch = primes[i:i + 256]
            products.append((batch[0], batch[-1], prod(batch)))
    return tuple(products)


@lru_cache(maxsize=64)
def _rough_completion(value: int, r: int, need_3: bool) -> int:
    # A cheap direct sieve handles most smooth blocks without constructing
    # the high prefix. For a 3 mod 4 block, the required odd valuation in
    # that class alone suffices to price both the square and mod-4 needs.
    low = _completion(State(), value, MAX_CUT, ordinary_block=not need_3)
    if low <= MAX_CUT:
        return low
    for first, last, squarefree_product in _rough_prefix(r, need_3):
        common = gcd(value, squarefree_product)
        if common == 1:
            continue
        # Recover only divisors in a hit chunk by trial from the known
        # interval. Since this gcd divides a product of proved distinct
        # primes, every prime factor is guaranteed to be within the chunk.
        for p in range(first, last + 1, 2):
            if common % p == 0 and _prime(p):
                if _vp(value, p)[0] % 2:
                    return p
                common //= p
                if common == 1:
                    break
    return r + 1


MAX_EULER_PAIRS = 5000


def _euler_terminal(state: State, ar: Arithmetic, r: int, t: int, bound: int) -> None:
    base = ar.x * ar.d
    if state.euler or ar.sigma % 2 != 1 or base > bound:
        raise ValueError("euler: requires an unoccupied Euler slot and size-admissible base")
    fixed_return = ar.sigma // ar.d
    spare, remainder = divmod(ar.x, fixed_return)
    if remainder:
        raise ValueError("euler: invalid fixed return capacity")
    banned = state.ban | dict(state.exact).keys()
    twice_budget = 2 * bound * spare

    def component_cap(piece: int) -> int:
        return isqrt((twice_budget * piece - 1) // base)

    def possible_at_least(low: int, high: int, cap: int) -> bool:
        first = low + (1 - low) % 4
        return first <= high and first <= cap

    checked = 0
    def check(q: int, first: int, cap: int, required: int = 0) -> None:
        nonlocal checked
        # q comes only from a mathematically exact sieve. No probable-prime
        # classification or unchecked factor hint enters this census.
        for a in range(_next(max(first, required), 1, 4), _floor_log(cap, q) + 1, 4):
            checked += 1
            if checked > MAX_EULER_PAIRS:
                raise ValueError("euler: candidate pair limit exceeded")
            child = State(tuple(sorted((*state.exact, (q, a)))), state.present - {q}, state.ban)
            ret = _arithmetic(child)
            if ret.conflict or ret.sigma > 2 * ret.x:
                continue
            minimum = ret.x * ret.d * prod(p for p in child.present if ret.d % p)
            if minimum <= bound:
                raise ValueError(f"euler: exact candidate ({q}, {a}) remains open")

    external_cap = component_cap(1)
    if possible_at_least(max(5, t + 1), external_cap, external_cap):
        raise ValueError("euler: exterior base interval exceeds sieve limit")
    residual = ar.d
    internal = []
    for q in _sieve(r):
        if residual == 1:
            break
        c, residual = _vp(residual, q)
        if not c or q % 4 != 1 or q in banned:
            continue
        cap = component_cap(q**c)
        if q > t and q**_next(c, 1, 4) <= cap:
            raise ValueError("euler: named internal base exceeds sieve limit")
        if q <= t:
            internal.append((q, c, cap))
    rough_cap = component_cap(residual)
    rough_low = max(5, r + 1)
    if residual != 1 and possible_at_least(max(rough_low, t + 1), residual, rough_cap):
        raise ValueError("euler: rough internal base interval exceeds sieve limit")
    primes = _sieve(min(t, max(external_cap, min(rough_cap, residual))))
    for q in primes[:bisect_right(primes, external_cap)]:
        if q % 4 == 1 and q not in banned and ar.d % q:
            check(q, 1, external_cap)
    for q, c, cap in internal:
        check(q, 1, cap, c)
    for q in primes[bisect_left(primes, rough_low):bisect_right(primes, min(rough_cap, residual))]:
        if q % 4 == 1 and q not in banned and residual % q == 0:
            v, _ = _vp(residual, q)
            check(q, 1, rough_cap, v)


def _block_partition(state: State, ar: Arithmetic) -> list[int]:
    # Every retained factor is charged exactly once, including factors that
    # overlap across source rows. Merging gives disjoint prime supports.
    pieces = []
    raw_count = 0
    fixed = [q for q, _ in state.exact]
    for p, e in state.exact:
        length = e + 1
        cyclotomic = {}
        small = [d for d in range(1, isqrt(length) + 1) if length % d == 0]
        divisors = sorted(set(small) | {length // d for d in small})
        for d in divisors:
            value = p**d - 1
            for j, previous in cyclotomic.items():
                if d % j == 0:
                    value, remainder = divmod(value, previous)
                    if remainder:
                        raise ValueError("blocks: non-exact cyclotomic division")
            cyclotomic[d] = value
            if d == 1:
                continue
            _, value = _vp(value, 2)
            for q in fixed:
                _, value = _vp(value, q)
            if value == 1:
                continue
            raw_count += 1
            if raw_count > 128:
                raise ValueError("blocks: cyclotomic factor limit exceeded")
            retained = []
            for old in pieces:
                if gcd(value, old) > 1:
                    value *= old
                else:
                    retained.append(old)
            pieces = [*retained, value]
    if prod(pieces) != ar.d:
        raise ValueError("blocks: inconsistent factor partition")
    return pieces


def _split_completion(pieces: list[int], factors: list[int], horizon: int) -> int:
    """Independent exterior Euler premiums after moving named prime powers out."""
    premium = 1
    remain = list(pieces)
    for q in factors:
        hits = [i for i, z in enumerate(remain) if z % q == 0]
        if len(hits) != 1:
            raise ValueError("lte-reserve-split: factor is not in exactly one block")
        i = hits[0]
        a, remain[i] = _vp(remain[i], q)
        if a % 2:
            premium *= q
    for z in remain:
        if isqrt(z)**2 != z:
            premium *= (_completion(State(), z, horizon, ordinary_block=True) if horizon <= MAX_CUT
                        else _rough_completion(z, horizon, z % 4 == 3))
    return premium


def _blocks(state: State, ar: Arithmetic, r: int, bound: int) -> bool:
    pieces = _block_partition(state, ar)
    if not pieces:
        return False
    mandatory = refundable = discount = 1
    wide_scans = 0
    cap = bound // (ar.x * ar.d)
    for value in pieces:
        if isqrt(value) ** 2 == value:
            continue
        must_3 = value % 4 == 3
        if r > MAX_CUT:
            # Bound the independent cost. Only the first two nonsquare
            # blocks use the elevated sieve; the rest use the fixed prefix.
            wide_scans += 1
            multiplier = (_rough_completion(value, r, must_3) if wide_scans <= 2 else
                          _completion(state, value, MAX_CUT, ordinary_block=True))
        else:
            multiplier = _completion(state, value, r, ordinary_block=True)
        if state.euler or must_3:
            mandatory *= multiplier
        else:
            refundable *= multiplier
            discount = max(discount, multiplier)
        if mandatory * (refundable // discount) > cap:
            return True
    return False


def _forest(
    state: State, ar: Arithmetic, head: int, r: int, roots: list[int],
    edges: list[tuple[int, int]], bound: int,
) -> bool:
    base = ar.x * ar.d
    if base > bound:
        raise ValueError("forest: use size for an oversized base")
    parents = dict(edges)
    nodes = set(roots) | parents.keys()
    if (not roots or len(nodes) > 64 or len(roots) != len(set(roots))
            or len(parents) != len(edges) or set(roots) & parents.keys()
            or nodes & state.ban or any(parent not in nodes for parent in parents.values())
            or any(ar.d % root for root in roots)
            or any(base % child == 0 for child in parents)):
        raise ValueError("forest: invalid nodes, roots, or parents")
    children: dict[int, list[int]] = {p: [] for p in nodes}
    for child, parent in parents.items():
        children[parent].append(child)
    seen: set[int] = set()

    def walk(p: int) -> None:
        if p in seen:
            raise ValueError("forest: graph is not a rooted forest")
        seen.add(p)
        for q in children[p]:
            walk(q)

    for p in roots:
        walk(p)
    if seen != nodes:
        raise ValueError("forest: unreachable nodes or cycle")

    cap = bound // base
    impossible = cap + 1
    base_support = base
    for p in parents:
        base_support *= p
    remaining = ar.d
    paid = {}
    for p in roots:
        c, remaining = _vp(remaining, p)
        paid[p] = c
    moduli = tuple(state.ban) + tuple(
        p ** (e - _vp(ar.sigma, p)[0] + 1) for p, e in state.exact
    )
    euler_vacant = not state.euler

    def multiply(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
        return (min(impossible, a[0] * b[0]), min(impossible, a[0] * b[1], a[1] * b[0]))

    @lru_cache(maxsize=None)
    def euler_subtree(p: int) -> bool:
        return euler_vacant and (p % 4 == 1 or any(euler_subtree(q) for q in children[p]))

    @lru_cache(maxsize=None)
    def price(p: int, h: int) -> tuple[int, int]:
        best = [impossible, impossible]
        c = paid.get(p, 0)
        top = c + _floor_log(cap, p)
        for parity, start, step in ((0, 2, 2), (1, 1, 4)):
            if parity and (not euler_vacant or p % 4 != 1):
                continue
            e = _next(h, start, step)
            for _ in range(head):
                if e > top:
                    break
                row = (p ** (e + 1) - 1) // (p - 1)
                if not any(row % modulus == 0 for modulus in moduli):
                    _, outside = _vp(row, 2)
                    while (common := gcd(outside, base_support)) > 1:
                        outside //= common
                    amount = min(impossible, p ** (e - c) * outside)
                    options = (impossible, amount) if parity else (amount, impossible)
                    for q in children[p]:
                        v, _ = _vp(row, q)
                        if v:
                            options = multiply(options, price(q, v))
                    best[0] = min(best[0], options[0])
                    best[1] = min(best[1], options[1])
                e += step
            # Unchecked larger exponents are not assumed impossible. Their
            # bare power is a lower bound even when all emissions are waived.
            if e <= top:
                tail = p ** (e - c)
                best[parity] = min(best[parity], tail)
                if not parity and any(euler_subtree(q) for q in children[p]):
                    best[1] = min(best[1], tail)
        return best[0], best[1]

    total = (1, impossible)
    for p in roots:
        total = multiply(total, price(p, paid[p]))
    return min(total) * _completion(state, remaining, r) > cap


def verify_summary(
    seed_text: str, cert_text: str, *, registry: PrimeRegistry | None = None,
    collect_open: bool = True, depth_limit: int = MAX_DEPTH,
    open_selector=None,
) -> Summary:
    """Return independently derived proof status, counts, and open query states.

    Raises ValueError for an invalid certificate or unsupported input. An open
    query state inherits the bound from the separately validated seed. Set
    collect_open=False for counts and status without retaining open states.
    An optional callable (line, depth, state) can receive every checked open
    state in streaming order; it is a consumer, never a proof predicate.
    """
    if not 0 <= depth_limit <= MAX_DEPTH:
        raise ValueError("invalid root-relative depth cap")
    bound, root = _seed(seed_text, registry)
    rows = _rows(cert_text, "V22CERT1")
    next_row = 0
    closed = open_count = open_members = 0
    opens = []
    open_lines = []
    open_depths = []
    operators: Counter[str] = Counter()

    def visit(state: State, depth: int) -> None:
        nonlocal next_row, closed, open_count, open_members
        if depth > depth_limit:
            raise ValueError("certificate exceeds root-relative depth cap")
        if next_row == len(rows):
            raise ValueError("certificate is missing a required proof node")
        row = rows[next_row]
        next_row += 1
        line = next_row + 1
        op = row[0]
        operators[op] += 1
        if op in HEAVY_LEAF_LIMITS and operators[op] > HEAVY_LEAF_LIMITS[op]:
            raise ValueError(f"too many {op} leaves")
        if op == "open" and len(row) == 1:
            open_count += 1
            open_members += 1 + len(state.exact) + len(state.present) + len(state.ban)
            if open_selector is not None:
                open_selector(next_row, depth, state)
            if collect_open:
                if open_members > MAX_OPEN_STATE_MEMBERS:
                    raise ValueError("open query listing exceeds resource cap; replay without collecting open states")
                opens.append(state)
                open_lines.append(next_row)
                open_depths.append(depth)
            return
        if op == "size" and len(row) == 1:
            # A checked exact divisor alone can exceed the bound, even if
            # other premises are contradictory; do not form giant sigma products.
            raw = 1
            for p, e in state.exact:
                raw *= p**e
                if raw > bound:
                    closed += 1
                    return
        ar = _arithmetic(state)
        if op == "conflict" and len(row) == 1:
            if not ar.conflict:
                raise ValueError(f"line {line}: conflict was not derived")
        elif ar.conflict:
            raise ValueError(f"line {line}: contradictory state must close via conflict")
        elif op == "over" and len(row) == 1:
            if ar.sigma <= 2 * ar.x:
                raise ValueError(f"line {line}: abundancy is not strictly greater than two")
        elif op == "minover":
            selected = [_odd_prime(token, registry) for token in row[1:]]
            if _min_abundancy(state, ar, selected) <= 2:
                raise ValueError(f"line {line}: minimum abundancy is not strictly greater than two")
        elif op == "ban-abund" and len(row) >= 2:
            q = _odd_prime(row[1], registry)
            selected = [_odd_prime(token, registry) for token in row[2:]]
            visit(_ban_abund(state, ar, q, selected), depth + 1)
            return
        elif op == "size":
            selected = [_odd_prime(token, registry) for token in row[1:]]
            if len(selected) != len(set(selected)):
                raise ValueError(f"line {line}: duplicate size prime")
            if _size(state, ar, selected) <= bound:
                raise ValueError(f"line {line}: size lower bound does not strictly exceed target")
        elif op == "euler" and len(row) == 3:
            r = _number(row[1], 2, MAX_CUT)
            t = _number(row[2], 5, MAX_CUT)
            _euler_terminal(state, ar, r, t, bound)
        elif op in ("cyclo-return", "cyclo-rebate", "cyclo-quota", "lte-supply") and len(row) == 4:
            p = _number(row[1], 3, 20_000_000_000)
            num = _number(row[2], 1, 64)
            den = _number(row[3], 1, num)
            exact = dict(state.exact)
            if p not in exact:
                raise ValueError("cyclo-return: target must be exact")
            deficit = exact[p] - _vp(ar.sigma, p)[0]
            pieces = [] if state.euler else _block_partition(state, ar)
            if op == "lte-supply":
                evaluate = _local_checker("LTESupply").rejects_lte
            else:
                checker = _cyclo_checker()
                evaluate = checker.rejects_single_return if op == "cyclo-return" else checker.rejects_finite
            kwargs = ({"quota": op == "cyclo-quota"} if op in ("cyclo-quota", "cyclo-rebate") else {})
            if not evaluate(p, deficit, bound // ar.x, state.ban | exact.keys(),
                            bound // (ar.x * ar.d), pieces, num, den, fixed=state.euler, **kwargs):
                raise ValueError(f"{op}: insufficient returned valuation bound")
        elif (op in ("lte-reserve", "lte-reserve-full", "lte-reserve-affine", "lte-reserve-return", "lte-reserve-parity") and len(row) == 4
              or op == "lte-reserve-split" and len(row) >= 7):
            p = _number(row[1], 3, 20_000_000_000)
            w = _number(row[2], 1, 64)
            f = _number(row[3], 2, 32)
            exact = dict(state.exact)
            if p not in exact:
                raise ValueError("lte-reserve: target must be exact")
            g = exact[p] - _vp(ar.sigma, p)[0]
            pieces = _block_partition(state, ar)
            unit = ar.x // gcd(ar.x, ar.sigma) if op in ("lte-reserve-return", "lte-reserve-parity", "lte-reserve-split") else None
            parity = prod(_completion(state, z, MAX_CUT, ordinary_block=True) for z in pieces) if op == "lte-reserve-parity" else 1
            if op == "lte-reserve-split":
                horizon = _number(row[4], 2, MAX_ROUGH_CUT)
                n = _number(row[5], 1, 64)
                if len(row) != 6+n:
                    raise ValueError("lte-reserve-split: wrong factor count")
                factors = [_number(t, 3, 2**64-1) for t in row[6:]]
                if len(set(factors)) != n or not all(_prime(q) for q in factors):
                    raise ValueError("lte-reserve-split: expected distinct proved odd primes")
                parity = _split_completion(pieces, factors, horizon)
            if not _local_checker("LTEReserve").rejects_reserve(p, g, bound // ar.x, bound // (ar.x*ar.d),
                    ar.d, pieces, state.ban | exact.keys(), w, f, fixed=state.euler,
                    full=op != "lte-reserve", affine=op == "lte-reserve-affine", return_unit=unit, parity=parity):
                raise ValueError("lte-reserve: insufficient certified ordinary reserve or Euler return")
        elif op in ("lattice-212", "lattice-210", "fiber-214", "fiber-212", "fiber-210", "fiber-172") and len(row) == 1:
            checker = "Fiber" + op[-3:] if op.startswith("fiber-") else "Lattice212"
            args = (210,) if op == "lattice-210" else ()
            try:
                _local_checker(checker).certify(bound, state, ar, *args)
            except AssertionError as error:
                raise ValueError(f"{op}: archived theorem conditions failed") from error
        elif (op == "reduced-three" and len(row) == 1 or op == "road-reduced-three" and len(row) == 2):
            cutoff = _number(row[1], 4, 20001) if op == "road-reduced-three" else None
            if cutoff is not None:
                from itertools import islice
                children = tuple(islice(_road_children(state, ar, cutoff), 33))
                if len(children) > 32:
                    raise ValueError("road-reduced-three: support window exceeds its cap")
                additions = frozenset(next(iter(x.present - state.present)) for x in children)
                restricted = State(state.exact, state.present, state.ban | additions)
            else:
                restricted = state
            margin = _local_checker("RoadBChildren").reduced_three_margin(bound, restricted, ar)
            if margin is None or margin <= 0:
                raise ValueError(f"{op}: unsupported state or nonpositive margin")
            if cutoff is not None:
                for child in children:
                    visit(child, depth + 1)
                return
        elif op == "joint-lte" and len(row) == 5:
            p = _number(row[1], 3, 2**64-2)
            q = _number(row[2], p + 1, 2**64-1)
            wp = _number(row[3], 1, 64)
            wq = _number(row[4], 1, 64)
            exact = dict(state.exact)
            if p not in exact or q not in exact:
                raise ValueError("joint-lte: both targets must be exact")
            g, h = (exact[z] - _vp(ar.sigma, z)[0] for z in (p, q))
            parts = [] if state.euler else _block_partition(state, ar)
            if not _local_checker("LTEJoint").rejects_joint_lte(p, g, wp, q, h, wq, bound // ar.x,
                    state.ban | exact.keys(), bound // (ar.x * ar.d), parts, fixed=state.euler):
                raise ValueError("joint-lte: insufficient jointly certified mass bound")
        elif op == "joint-cyclo" and len(row) == 5:
            p = _number(row[1], 3, 19_999_999_999)
            q = _number(row[2], p + 1, 20_000_000_000)
            num = _number(row[3], 1, 64)
            den = _number(row[4], 1, num)
            exact = dict(state.exact)
            if p not in exact or q not in exact:
                raise ValueError("joint-cyclo: both targets must be exact")
            g, h = (exact[z] - _vp(ar.sigma, z)[0] for z in (p, q))
            euler_cap = (1 if state.euler else
                         max(bound // (ar.x * ar.d), *_block_partition(state, ar), 1))
            if not _cyclo_checker().rejects_joint(p, g, q, h, bound // ar.x, state.ban | exact.keys(),
                                 euler_cap, num, den, fixed=state.euler):
                raise ValueError("joint-cyclo: insufficient joint full-mass bound")
        elif op == "cyclo-supply" and len(row) == 4:
            p = _number(row[1], 3, MAX_CUT)
            num = _number(row[2], 1, 64)
            den = _number(row[3], 1, num)
            exact = dict(state.exact)
            if not state.euler or p not in exact:
                raise ValueError("cyclo-supply: target must be exact and Euler fixed")
            deficit = exact[p] - _vp(ar.sigma, p)[0]
            if not _cyclo_checker().rejects_fixed(p, deficit, bound // ar.x,
                                                  state.ban | exact.keys(), num, den):
                raise ValueError("cyclo-supply: insufficient exact per-row mass bound")
        elif op in ("blocks", "rough-blocks") and len(row) == 2:
            if op == "rough-blocks":
                r = _number(row[1], MAX_CUT + 1, MAX_ROUGH_CUT)
            else:
                r = _number(row[1], 2, MAX_CUT)
            if not _blocks(state, ar, r, bound):
                raise ValueError(f"line {line}: block completion lower bound does not strictly exceed target")
        elif op == "price" and len(row) >= 2:
            r = _number(row[1], 2, MAX_CUT)
            selected = [_odd_prime(token, registry) for token in row[2:]]
            if len(selected) != len(set(selected)):
                raise ValueError(f"line {line}: duplicate price prime")
            if not _price(state, ar, r, selected, bound):
                raise ValueError(f"line {line}: price lower bound does not strictly exceed target")
        elif op == "forest" and len(row) >= 5:
            head = _number(row[1], 1, 32)
            r = _number(row[2], 2, MAX_CUT)
            nroots = _number(row[3], 1, 64)
            tail = row[4 + nroots:]
            if len(row) < 4 + nroots or len(tail) % 2 or nroots + len(tail) // 2 > 64:
                raise ValueError(f"line {line}: malformed forest record")
            roots = [_odd_prime(token, registry) for token in row[4:4 + nroots]]
            edges = [(_odd_prime(tail[i], registry), _odd_prime(tail[i + 1], registry))
                     for i in range(0, len(tail), 2)]
            if not _forest(state, ar, head, r, roots, edges, bound):
                raise ValueError(f"line {line}: forest lower bound does not strictly exceed target")
        elif op in ("split", "support", "road", "knapsack", "supply", "joint", "joint-exact"):
            if op == "split" and len(row) == 2:
                children = _split(state, ar, _odd_prime(row[1], registry), bound)
            elif op == "support" and len(row) == 2:
                children = _support(state, ar, _odd_prime(row[1], registry))
            elif op == "road" and len(row) == 3:
                b = _number(row[1], 3, MAX_CUT)
                r = _number(row[2], 2, MAX_CUT)
                children = _road(state, ar, b, r, bound)
            elif op == "knapsack" and len(row) == 4:
                b = _number(row[1], 3, MAX_CUT)
                r = _number(row[2], 2, MAX_CUT)
                t = _number(row[3], b, MAX_CUT)
                children = _knapsack(state, ar, b, r, t, bound)
            elif op == "supply" and len(row) == 4:
                b = _number(row[1], 3, MAX_CUT)
                r = _number(row[2], 2, MAX_CUT)
                children = _supply(state, ar, b, r, _odd_prime(row[3], registry), bound)
            elif op in ("joint", "joint-exact") and len(row) == 8:
                b = _number(row[1], 3, MAX_CUT)
                r = _number(row[2], 2, MAX_CUT)
                t = _number(row[3], b, MAX_CUT)
                p = _odd_prime(row[4], registry)
                mu = _number(row[5], 1, JOINT_MAX_WEIGHT)
                if op == "joint-exact":
                    eta = _signed_nonzero(row[6], JOINT_MAX_ETA)
                else:
                    eta = _number(row[6], 1, JOINT_MAX_ETA)
                tau = _number(row[7], 0, mu)
                children = _joint(state, ar, b, r, t, p, mu, eta, tau, bound,
                                  exact_classes=op == "joint-exact")
            else:
                raise ValueError(f"line {line}: wrong arity for {op}")
            had_child = False
            for child in children:
                had_child = True
                visit(child, depth + 1)
            if had_child:
                return
        else:
            raise ValueError(f"line {line}: unknown or malformed operator")
        closed += 1

    visit(root, 0)
    if next_row != len(rows):
        raise ValueError("certificate contains trailing proof nodes")
    return Summary(closed, open_count, dict(operators), tuple(opens), tuple(open_lines), tuple(open_depths), open_members)


def verify(seed_text: str, cert_text: str, *, registry: PrimeRegistry | None = None) -> bool:
    """Return True for proved, False for valid incomplete; raise on invalid."""
    return verify_summary(seed_text, cert_text, registry=registry, collect_open=False).proved


def _load(path: Path) -> str:
    with path.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("input file exceeds the byte cap")
    return data.decode("ascii")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", type=Path)
    parser.add_argument("certificate", type=Path)
    parser.add_argument("--summary", action="store_true", help="emit JSON including the derived open queries")
    parser.add_argument("--prime-registry", type=Path, help="optional offline ECPP registry")
    args = parser.parse_args()
    try:
        registry = None
        if args.prime_registry is not None:
            # Isolated Python (-I) omits the script directory. Resolve the
            # repository-local checker, not an ambient BigPrime module.
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            try:
                from BigPrime import load_registry
            finally:
                sys.path.pop(0)
            registry = load_registry(args.prime_registry)
        result = verify_summary(
            _load(args.seed), _load(args.certificate), registry=registry,
            collect_open=args.summary,
        )
    except (OSError, ValueError) as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 1
    status = "PROVED" if result.proved else "OPEN"
    if args.summary:
        print(json.dumps({
            "status": status,
            "closed_leaves": result.closed_leaves,
            "open_leaves": result.open_leaves,
            "operators": result.operators,
            "open_queries": [
                {"line": line, "depth": depth, "exact": state.exact,
                 "present": sorted(state.present), "ban": sorted(state.ban)}
                for line, depth, state in zip(result.open_lines, result.open_depths, result.open_queries)
            ],
        }))
    else:
        print(status)
    return 0


if __name__ == "__main__":
    sys.exit(main())
