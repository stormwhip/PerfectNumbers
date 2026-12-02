"""Replay shared fixed-prefix, zero-edge certificates for q^10 row slices."""

import argparse
from collections import Counter
from functools import cache
import gzip
from hashlib import sha256
import json
from math import gcd, prod
from pathlib import Path
import runpy
import sys
from time import process_time

PACKET = Path(__file__).resolve().parent
sys.path.insert(0, str(PACKET))
from FrozenCore import B, C, O, bank, ecpp, pc
from Q10Projection import A, full10, rho

HEAD = 512
PARITY_LIMIT = 8192


def read_packet(name, digest):
    payload = (PACKET / name).read_bytes()
    assert sha256(payload).hexdigest() == digest, name
    return json.loads(gzip.decompress(payload))


def certificate_bank(*packets):
    primes, _, check_prime = bank()
    primes = set(primes)
    chains = {}
    for packet in packets:
        records = list(packet['cells'].values())
        records.extend(leaf for cube in packet['cubes'].values()
                       for _, leaf in cube['branches'] if 'roots' in leaf)
        for record in records:
            primes.update(record['roots'])
            chains.update((int(n), chain) for n, chain in record['ecpp'].items())
    extra = json.loads((PACKET / 'Q10RowPrimeChains.json').read_bytes())
    primes.update(extra['small'])
    chains.update((int(n), chain) for n, chain in extra['ecpp'].items())

    @cache
    def prove(n):
        if n < 2**64:
            return pc.prime64(n)
        if n in chains:
            return ecpp(n, chains[n])
        return check_prime(n)

    return primes | chains.keys(), prove


def shared_state(rows, divisor, minimum):
    state = C.State(rows, lo={23: minimum})
    partial = rho(23, divisor - 1)
    state.S *= partial
    state.D = C.nonsupport(state.S, prod(state.rows))
    state.base = state.X * state.D
    state.conflict |= (gcd(state.S, prod(state.bad)) > 1
                       or any(state.S % p**(f + 1) == 0 for p, f in rows))
    return state


@cache
def odd_ordinary_primes():
    return tuple(p for p in range(3, PARITY_LIMIT + 1, 4) if pc.prime64(p))


@cache
def ordinary_prime_product():
    return prod(odd_ordinary_primes())


def parity_multiplier(state, roots):
    """Pay one extra copy of a 3 mod 4 prime from the anonymous fixed block."""
    block = C.nonsupport(state.D, prod(roots))
    if block % 4 != 3:
        return 1
    small = gcd(block, ordinary_prime_product())
    if small > 1:
        for prime in odd_ordinary_primes():
            if small % prime == 0 and C.valuation(block, prime) % 2:
                return prime
    return PARITY_LIMIT + 1


class RowForest(C.Forest):
    """Zero-edge forest with the chosen progression at its ordinary 23 root."""

    def __init__(self, state, roots, head, divisor):
        super().__init__(state, roots, [], head)
        self.divisor = divisor

    def node(self, prime, minimum, mode):
        if prime != 23 or self.divisor == 1:
            return super().node(prime, minimum, mode)
        assert mode in (0, 1, 3)
        key = (prime, minimum, 0)
        if key not in self.memo:
            step = 2 * self.divisor
            exponent = minimum + (self.divisor - 1 - minimum) % step
            best = B + 1
            count = 0
            while count < self.head:
                size = prime**exponent
                if size >= best:
                    break
                if C.permitted(prime, exponent, self.s.bad):
                    count += 1
                    best = min(best, size * C.nonsupport(C.sigma(prime, exponent), self.U))
                exponent += step
            self.memo[key] = min(best, prime**exponent)
        return self.memo[key]


def independent_lower(state, roots, head, divisor):
    """Solve the zero-edge case by independently pricing each compulsory prime."""
    common = state.S // gcd(state.S, state.X)
    assert gcd(common, state.X) == 1 and common == state.D
    pool = state.X * common
    forbidden = prod(state.bad)
    base = pool
    ordinary = []
    euler = []
    for p in roots:
        valuation = C.valuation(common, p)
        start = max(valuation, state.lo.get(p, 1))
        base //= p**valuation

        def price(residue, step):
            exponent = start + (residue - start) % step
            seen = 0
            best = B + 1
            while seen < head and p**exponent < best:
                sigma = rho(p, exponent)
                if gcd(sigma, forbidden) == 1:
                    outside = sigma // (2 if residue % 2 else 1)
                    while (overlap := gcd(outside, pool)) != 1:
                        outside //= overlap
                    best = min(best, p**exponent * outside)
                    seen += 1
                exponent += step
            return min(best, p**exponent)

        plain = price(divisor - 1, 2 * divisor) if p == 23 else price(0, 2)
        ordinary.append(plain)
        euler.append(price(1, 4) if p % 4 == 1 and gcd(p + 1, forbidden) == 1 else plain)

    bound = base * prod(ordinary)
    return min([bound, *(bound // p * q for p, q in zip(ordinary, euler))])


def find_slice(rows, candidates, divisor, primes, prove, progression, parity):
    """Find a successful suffix using a common factor of sigma(23^h)."""
    assert candidates == sorted(set(candidates))
    assert all(h >= 2 and h % 2 == 0 and (h + 1) % divisor == 0 for h in candidates)
    if not candidates:
        return None
    state = shared_state(rows, divisor, candidates[0])
    if state.conflict:
        return candidates[0], None, []
    roots = sorted(p for p in primes if p not in state.rows and state.D % p == 0 and prove(p))
    assert 23 in roots
    step_divisor = divisor if progression else 1
    forest = RowForest(state, roots, HEAD, step_divisor)
    multiplier = parity_multiplier(state, roots) if parity else 1

    def price(minimum):
        forest.c[23] = max(minimum, C.valuation(state.D, 23))
        return forest.lower()[0] * multiplier

    left, right = 0, len(candidates)
    while left < right:
        middle = (left + right) // 2
        if price(candidates[middle]) > B:
            right = middle
        else:
            left = middle + 1
    if left == len(candidates):
        return None
    minimum = candidates[left]
    bound = replay_bound(rows, divisor, minimum, roots, prove, progression, parity)
    assert bound == price(minimum) and bound > B
    return minimum, bound, roots


def replay_bound(rows, divisor, minimum, roots, prove, progression, parity):
    state = shared_state(rows, divisor, minimum)
    C.validate_forest(state, roots, [], HEAD, prove)
    step_divisor = divisor if progression else 1
    bound = RowForest(state, roots, HEAD, step_divisor).lower()[0]
    assert bound == independent_lower(state, roots, HEAD, step_divisor)
    return bound * (parity_multiplier(state, roots) if parity else 1)


def benchmark(rows, members, divisor, minimum, roots, prove, progression, parity):
    start = process_time()
    assert replay_bound(rows, divisor, minimum, roots, prove, progression, parity) > B
    shared = process_time() - start
    start = process_time()
    for h in sorted(members):
        assert (h + 1) % divisor == 0 and h >= minimum
        assert replay_bound(rows, divisor, h, roots, prove, progression, parity) > B
    separate = process_time() - start
    print(f'BENCHMARK cells={len(members)} shared_cpu={shared:.3f}s '
          f'per_cell_cpu={separate:.3f}s', flush=True)


def make_receipt(raw, known, added, args):
    open_cells = raw.keys() - known - added

    def by_row(tags):
        rows = {}
        for f, h in sorted(tuple(map(int, tag.split('_'))) for tag in tags):
            rows.setdefault(str(f), []).append(h)
        return rows

    return {
        'baseline': 'adbccdcd623613113c469da8b53f91bcd21f213a',
        'scope': {'root': 19, 'exponent': 46, 'vq': 10},
        'rows_replayed': args.rows,
        'divisors': args.divisors,
        'uses_progression': not args.unrestricted,
        'uses_parity': not args.without_parity,
        'projection_cells': len(raw),
        'baseline_excluded': len(known),
        'added_count': len(added),
        'remaining_count': len(open_cells),
        'added': by_row(added),
        'remaining': by_row(open_cells),
    }


def main():
    if not __debug__:
        raise SystemExit('Enable assertions for exact replay')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rows', nargs='+', type=int, default=list(range(2, 21, 2)))
    parser.add_argument('--divisors', nargs='+', type=int)
    parser.add_argument('--unrestricted', action='store_true', help='Replay the initial relaxation of the 23 progression')
    parser.add_argument('--without-parity', action='store_true')
    parser.add_argument('--benchmark', action='store_true')
    receipt_mode = parser.add_mutually_exclusive_group()
    receipt_mode.add_argument('--write-receipt', type=Path)
    receipt_mode.add_argument('--check-receipt', type=Path)
    args = parser.parse_args()
    if any(d <= 0 or d % 2 == 0 for d in (args.divisors or [])):
        parser.error('odd positive divisors required')
    prior = read_packet('Q10Cells.json.gz', 'ca2b4a32496615cccd486dd646e56e5b60c8cebc65f30d90452768ec4327ee55')
    eighteen = read_packet('Q10Eighteen.json.gz', '4144e0a54667e5027546883703c7b031d29bbfc872eb64cbb3dbbb8d271530e4')
    known = set(prior['cells']) | set(prior['cubes']) | set(eighteen['domain'])
    raw, _ = full10()
    assert known <= raw.keys() and len(known) == 469 and len(raw) == 1534
    runpy.run_path(str(PACKET / 'Verify.py'))['base46_primes']()
    primes, prove = certificate_bank(prior, eighteen)
    progression = not args.unrestricted
    parity = not args.without_parity
    total = set()
    for f in args.rows:
        row = {int(tag.split('_')[1]) for tag in raw if tag.startswith(f'{f}_')}
        if not row:
            parser.error(f'row {f} outside the certified projection')
        open_row = {h for h in row if f'{f}_{h}' not in known}
        remaining = set(row)
        start = process_time()
        counts = Counter()
        rows = [(19, 46), (O.q, 10), (A, f)]
        divisors = args.divisors or range(1, max(row) + 2, 2)
        for divisor in divisors:
            candidates = sorted(h for h in remaining if (h + 1) % divisor == 0)
            proof = find_slice(rows, candidates, divisor, primes, prove, progression, parity)
            if proof is None:
                continue
            minimum, lower, roots = proof
            covered = {h for h in candidates if h >= minimum}
            added = sorted(covered & open_row)
            remaining -= covered
            total.update((f, h) for h in added)
            counts['certified'] += len(covered)
            counts['new'] += len(added)
            print(f'PASS f={f} d={divisor} h>={minimum} floor='
                  f'{len(str(lower)) - 1 if lower else "conflict"} '
                  f'roots={roots} covered={len(covered)} new={added}', flush=True)
            if args.benchmark and lower is not None and len(covered) > 1:
                benchmark(rows, covered, divisor, minimum, roots, prove, progression, parity)
        print(f'ROW f={f} raw={len(row)} open_before={len(open_row)} '
              f'open_after={len(remaining & open_row)} {dict(counts)} '
              f'CPU={process_time() - start:.3f}s', flush=True)
    added = {f'{f}_{h}' for f, h in total}
    assert added <= raw.keys() and added.isdisjoint(known)
    if args.write_receipt or args.check_receipt:
        receipt = make_receipt(raw, known, added, args)
        if args.write_receipt:
            with args.write_receipt.open('x', encoding='utf-8', newline='\n') as file:
                json.dump(receipt, file, indent=2)
                file.write('\n')
        else:
            assert receipt == json.loads(args.check_receipt.read_bytes()), 'coverage receipt mismatch'
            print('PASS exact coverage receipt', flush=True)
    print(f'PASS {len(total)} distinct additional cells relative to PR #26; '
          f'projection remaining={len(raw) - len(known) - len(total)}', flush=True)


if __name__ == '__main__':
    main()
