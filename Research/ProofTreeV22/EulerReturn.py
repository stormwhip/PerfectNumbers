"""Standalone V22 Euler-return range replay, not a proof-tree terminal.

Usage: python -I -S -B Research/ProofTreeV22/EulerReturn.py --benchmark
       python -I -S -B Research/ProofTreeV22/EulerReturn.py seed.txt --trial 1000

For a vacant Euler slot let X be the product of the exact inputs and S their
full (odd) sigma product. Strip the fixed support from S to obtain D, and
let U = X/(S/D). If q^a is the Euler component, put c = v_q(D) and let W be
sigma(q^a)/2 with the fixed support stripped. The distinct sources give
S*sigma(q^a)/2 | N, so its fixed part from the Euler row divides U. Also
q does not divide its own sigma row. Thus c <= a, X*D*q^(a-c)*W | N and
2*U*W >= sigma(q^a) > q^a. In particular X*D*q^(2*a-c) < 2*B*U.

The output gives necessary caps only. The outside-D branch and each
pairwise coprime piece of D partition the unfixed Euler locations. In a
piece b that contains q, q^c divides b, hence X*D*q^(2*a) < 2*B*U*b.
For a split into small prime powers and a residual, the residual's
minimum prime is trial+1 (at least 5); its unresolved intervals stay open.
Presence is omitted in the coarse caps, then counted by actual union
in a named exact candidate. No anonymous parity premium is stacked.
"""
from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from math import gcd, isqrt, prod
from pathlib import Path
import sys

# Python isolated mode omits the script directory from sys.path.
if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from Verify import MAX_CUT, State, _arithmetic, _floor_log, _odd_prime, _seed, _sieve, _vp


@dataclass(frozen=True)
class ReturnState:
    state: State
    bound: int
    x: int
    sigma: int
    d: int
    u: int

    @property
    def xd(self) -> int:
        return self.x * self.d

    @property
    def outside_component_cap(self) -> int:
        """Integer cap on q**a when q is outside D, independent of a."""
        return isqrt((2 * self.bound * self.u - 1) // self.xd)


def prepare(bound: int, state: State) -> ReturnState | None:
    """Prepare an authenticated V22 state, or skip an already-fixed Euler row."""
    if state.euler:
        return None
    ar = _arithmetic(state)
    if ar.conflict:
        raise ValueError('use the V22 conflict rule before Euler return')
    if ar.x * ar.d > bound:
        raise ValueError('use the V22 size rule before Euler return')
    if ar.sigma % 2 != 1 or ar.x % (ar.sigma // ar.d):
        raise ValueError('invalid vacant-Euler arithmetic')
    return ReturnState(state, bound, ar.x, ar.sigma, ar.d, ar.x // (ar.sigma // ar.d))


@dataclass(frozen=True)
class Location:
    """Outside D (piece=1), a trial factor q**c, or a trial-stripped piece."""
    piece: int
    q_min: int
    component_cap: int
    q_max: int | None
    prime: int | None = None
    valuation: int = 0

    def remaining_interval(self, exponent: int, first: int = 5,
                           last: int | None = None) -> tuple[int, int] | None:
        """Possibly viable q for a legal exact Euler exponent in [first,last].

        A nonempty result is only a range, not a prime/availability claim.
        Above it the necessary component bound excludes the whole tail.
        """
        if exponent < 1 or exponent % 4 != 1:
            raise ValueError('Euler exponent must be 1 mod 4')
        if exponent < self.valuation:
            return None
        lo = max(first, self.q_min)
        hi = _floor_root(self.component_cap, exponent)
        if last is not None:
            hi = min(hi, last)
        if self.q_max is not None:
            hi = min(hi, self.q_max)
        if self.prime is not None:
            return (self.prime, self.prime) if lo <= self.prime <= hi else None
        lo += (1 - lo) % 4
        hi -= (hi - 1) % 4
        return (lo, hi) if lo <= hi else None

    def last_possible_exponent(self) -> int | None:
        lower = self.q_min + (1 - self.q_min) % 4
        if self.component_cap < lower or (self.q_max is not None and lower > self.q_max):
            return None
        largest = _floor_log(self.component_cap, lower)
        largest -= (largest - 1) % 4
        return largest if largest >= self.valuation else None


def _floor_root(n: int, exponent: int) -> int:
    if n < 2 or exponent == 1:
        return n
    lo, hi = 1, 1 << ((n.bit_length() + exponent - 1) // exponent)
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if mid**exponent <= n:
            lo = mid
        else:
            hi = mid
    return lo


def locations(row: ReturnState, trial: int = 0,
              pieces: tuple[int, ...] | None = None) -> tuple[Location, ...]:
    """Independently reconstruct disjoint locations from an optional D partition.

    Only exact, pairwise coprime positive factors with product D are accepted.
    A location's interval may contain integers not in that location. Its
    predicate is still q|piece, or q∤D in the exterior, not interval membership.
    Trial factors q≠1 mod 4 are safely omitted only after stripping them.
    """
    if not 0 <= trial <= MAX_CUT:
        raise ValueError('trial limit outside the V22 resource cap')
    if pieces is None:
        pieces = (row.d,) if row.d > 1 else ()
    if len(pieces) > 128 or any(b <= 1 for b in pieces) or prod(pieces) != row.d:
        raise ValueError('invalid Euler internal factor partition')
    for i, b in enumerate(pieces):
        if any(gcd(b, a) != 1 for a in pieces[:i]):
            raise ValueError('Euler internal factors have overlapping support')
    out = [Location(1, 5, row.outside_component_cap, None)]
    for piece in pieces:
        b = piece
        for p in _sieve(trial):
            if b % p:
                continue
            c, b = _vp(b, p)
            if p % 4 == 1:
                cap = isqrt((2 * row.bound * row.u * p**c - 1) // row.xd)
                out.append(Location(p**c, p, cap, p, p, c))
            if b == 1:
                break
        if b > 1:
            cap = isqrt((2 * row.bound * row.u * b - 1) // row.xd)
            out.append(Location(b, max(5, trial + 1), cap, b))
    return tuple(out)


@dataclass(frozen=True)
class Candidate:
    necessary_divisor: int | None
    reason: str


def exact_candidate(row: ReturnState, q: int, exponent: int, registry=None,
                    *, over: bool = False) -> Candidate:
    """Replay a named (q,a) by fixing its exact row exactly once."""
    _odd_prime(str(q), registry)
    if q % 4 != 1 or exponent < 1 or exponent % 4 != 1:
        raise ValueError('illegal named Euler component')
    if q in dict(row.state.exact) or q in row.state.ban:
        return Candidate(None, 'fixed ordinary or banned Euler prime')
    if exponent > _floor_log(row.bound, q):
        return Candidate(None, 'naked Euler power exceeds bound')
    child = State(tuple(sorted((*row.state.exact, (q, exponent)))),
                  row.state.present - {q}, row.state.ban)
    ar = _arithmetic(child)
    if ar.conflict:
        return Candidate(None, 'Euler output conflicts with a ban or an exact capacity')
    m = ar.x * ar.d * prod(p for p in child.present if ar.d % p)
    if m > row.bound:
        return Candidate(m, 'return divisor exceeds bound')
    if over and ar.sigma > 2 * ar.x:
        return Candidate(m, 'exact abundancy exceeds two')
    return Candidate(m, 'open')


MAX_PAIRS = 5000


@dataclass(frozen=True)
class Coverage:
    checked: int
    open_pairs: tuple[tuple[int, int], ...]
    skipped: str | None = None

    @property
    def closed(self) -> bool:
        return self.skipped is None and not self.open_pairs


def finite_coverage(row: ReturnState | None, trial: int, pieces: tuple[int, ...] | None = None,
                    *, q_limit: int = MAX_CUT, max_pairs: int = MAX_PAIRS) -> Coverage:
    """Replay every viable small Euler pair, or abort without certifying coverage.

    The sieve limit is a workload guard, never a mathematical cutoff. If any
    nonempty interval extends above it, this function does not start replay.
    A pair cap overflow also returns SKIP, not a partial list of open pairs.
    """
    if not 5 <= q_limit <= MAX_CUT or not 0 <= max_pairs <= MAX_PAIRS:
        raise ValueError('Euler census resource cap out of range')
    if row is None:
        return Coverage(0, (), 'Euler already fixed')
    fixed_or_banned = set(dict(row.state.exact)) | row.state.ban
    inventory = []
    largest_q = 0
    for loc in locations(row, trial, pieces):
        if loc.prime in fixed_or_banned:
            continue
        max_a = loc.last_possible_exponent()
        if max_a is None:
            continue
        min_a = max(1, loc.valuation)
        min_a += (1 - min_a) % 4
        for a in range(min_a, max_a + 1, 4):
            interval = loc.remaining_interval(a)
            if interval is None:
                continue
            lo, hi = interval
            if hi > q_limit:
                return Coverage(0, (), 'Euler base interval exceeds sieve limit')
            inventory.append((loc, a, lo, hi))
            largest_q = max(largest_q, hi)
    primes = tuple(p for p in _sieve(largest_q) if p % 4 == 1 and p not in fixed_or_banned)
    pairs = []
    for loc, a, lo, hi in inventory:
        start = bisect_left(primes, lo)
        stop = bisect_right(primes, hi)
        for i in range(start, stop):
            q = primes[i]
            if not ((row.d % q != 0) if loc.piece == 1 else (loc.piece % q == 0)):
                continue
            if len(pairs) == max_pairs:
                return Coverage(0, (), 'Euler pair census exceeds replay limit')
            pairs.append((q, a))
    pairs.sort()
    opened = tuple((q, a) for q, a in pairs if exact_candidate(row, q, a, over=True).reason == 'open')
    return Coverage(len(pairs), opened)


def return_rejects_all(row: ReturnState | None, trial: int, pieces: tuple[int, ...] | None = None,
                       *, q_limit: int = MAX_CUT, max_pairs: int = MAX_PAIRS) -> bool:
    """A conservative closed-only interface; both OPEN and SKIP return False."""
    return finite_coverage(row, trial, pieces, q_limit=q_limit, max_pairs=max_pairs).closed


def _digits(n: int) -> int:
    return 1 + _floor_log(n, 10) if n else 1


def benchmark() -> None:
    """Cheap raw-state bounds; no historical caps or closed-scope claims."""
    expected = {
        '31x268.f102': (152, 605, 92, 605, 47, 301),
        '3x12.C': (451, 1801, 241, 1801, 121, 901),
    }
    for name, rows, bans, q in (
        ('31x268.f102', 'exact 31 268\nexact 3229 102', (7, 11, 19), 29),
        ('3x12.C', 'exact 3 12\nexact 797161 96', (7, 11, 13, 19, 31), 5),
    ):
        text = 'V22SEED1\nbound 2400\n' + rows + ''.join(f'\nban {p}' for p in bans)
        row = prepare(*_seed(text))
        if row is None or row.d % q == 0:
            raise RuntimeError('benchmark requires a verified vacant exterior scope')
        last = _floor_log(row.bound // row.xd, q)
        naked = list(range(1, last + 1, 4))
        allowed, opened = [], []
        for a in naked:
            candidate = exact_candidate(row, q, a)
            if candidate.necessary_divisor is not None:
                allowed.append(a)
            if candidate.reason == 'open':
                opened.append(a)
        got = (len(naked), naked[-1], len(allowed), allowed[-1], len(opened), opened[-1])
        if got != expected[name]:
            raise RuntimeError(f'{name}: changed exact census {got!r}')
        exterior = locations(row, 1000)[0]
        outside_digits = _digits(exterior.component_cap)
        if outside_digits != (822 if name == '31x268.f102' else 914):
            raise RuntimeError(f'{name}: changed exterior cap digit count: {outside_digits}')
        if exterior.remaining_interval(1, first=exterior.component_cap + 1) is not None:
            raise RuntimeError('exterior complement above its strict cap was not excluded')
        print(f'{name}: exterior q^a < 10^{outside_digits}; named q={q}: '
              f'naked {got[0]} (a<={got[1]}), ban/capacity {got[2]} (a<={got[3]}), '
              f'after full return {got[4]} (a<={got[5]}); diagnostic only')
    demo = 'V22SEED1\nbound 6\nexact 3 2\npresent 5\npresent 7\npresent 13'
    row = prepare(*_seed(demo))
    if row is None or row.d != 13:
        raise RuntimeError('internal-location regression fixture changed')
    outside, anonymous = locations(row, 12)
    if not (outside.piece == 1 and anonymous.piece == 13 and anonymous.q_min == 13):
        raise RuntimeError('outside/anonymous partition failed')
    outside, inside = locations(row, 13)
    if not (inside.prime == 13 and inside.valuation == 1 and
            inside.remaining_interval(1) == (13, 13) and
            inside.remaining_interval(inside.last_possible_exponent() + 4) is None and
            exact_candidate(row, 13, 1) == Candidate(4095, 'open')):
        raise RuntimeError('named internal partition or non-overlap regression failed')
    small = prepare(*_seed('V22SEED1\nbound 3\nexact 3 2'))
    with_present = prepare(*_seed(demo.replace('bound 6', 'bound 3')))
    if (finite_coverage(small, 12) != Coverage(2, ((5, 1), (13, 1))) or
            finite_coverage(small, 13) != Coverage(2, ((5, 1), (13, 1))) or
            finite_coverage(with_present, 13) != Coverage(2, ()) or
            not return_rejects_all(with_present, 13) or
            return_rejects_all(small, 13, q_limit=11) or
            return_rejects_all(with_present, 13, max_pairs=1)):
        raise RuntimeError('finite Euler coverage or resource-guard regression failed')
    print('Euler finite census: two open pairs with exact 3^2 at B=10^3; both close with present 5,7,13')
    fixed = 'V22SEED1\nbound 2400\nexact 3 12\nexact 797161 1\nexact 398581 102'
    if prepare(*_seed(fixed)) is not None or return_rejects_all(None, 13):
        raise RuntimeError('already-fixed Euler row did not skip the cut')
    print('3x12.A: skip (Euler already fixed)')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('seed', nargs='?', type=Path)
    parser.add_argument('--benchmark', action='store_true')
    parser.add_argument('--trial', type=int, default=1000, help='inclusive trial division limit')
    parser.add_argument('--exponent', type=int, help='display intervals for a specified Euler exponent')
    parser.add_argument('--above', type=int, default=4, help='display only q greater than this cutoff')
    parser.add_argument('--finite', type=int, metavar='Q_LIMIT',
                        help='replay the whole domain only if all base intervals end by Q_LIMIT')
    args = parser.parse_args()
    if args.finite is not None and (args.exponent is not None or not 5 <= args.finite <= MAX_CUT):
        parser.error(f'--finite requires 5 <= Q_LIMIT <= {MAX_CUT} and no exponent selection')
    if args.exponent is not None and (args.exponent < 1 or args.exponent % 4 != 1):
        parser.error('--exponent must be positive and 1 modulo 4')
    if args.above < 4 or (args.above != 4 and args.exponent is None):
        parser.error('--above must be at least 4 and needs --exponent')
    if args.benchmark:
        if args.seed is not None:
            parser.error('--benchmark does not accept a seed')
        benchmark()
        return
    if args.seed is None:
        parser.error('provide a V22 seed or --benchmark')
    row = prepare(*_seed(args.seed.read_text(encoding='utf-8')))
    if row is None:
        print('SKIP: Euler is fixed; its output is already in sigma(X)')
        return
    if args.finite is not None:
        coverage = finite_coverage(row, args.trial, q_limit=args.finite)
        if coverage.skipped is not None:
            print(f'SKIP: {coverage.skipped}')
        elif coverage.closed:
            print(f'CLOSED: complete exact Euler census ({coverage.checked} pairs)')
        else:
            print(f'OPEN: {len(coverage.open_pairs)} of {coverage.checked} Euler pairs')
            for q, a in coverage.open_pairs:
                print(q, a)
        return
    for i, loc in enumerate(locations(row, args.trial)):
        what = 'exterior (q does not divide D)' if i == 0 else (f'q={loc.prime}' if loc.prime else 'residual block')
        print(f'{i}: {what}, component cap={loc.component_cap}, '
              f'last possible exponent={loc.last_possible_exponent()}')
        if args.exponent is not None:
            interval = loc.remaining_interval(args.exponent, first=args.above + 1)
            if interval is None:
                print(f'   a={args.exponent}, q>{args.above}: excluded by range')
            else:
                print(f'   a={args.exponent}, q>{args.above}: OPEN in [{interval[0]}, {interval[1]}]')
    print('Ranges only; unexcluded locations and exponents are OPEN')


if __name__ == '__main__':
    main()
