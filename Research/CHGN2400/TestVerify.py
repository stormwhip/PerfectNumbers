"""Cold positive and adversarial tests; no optional packages required."""
import copy
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Verify import (case, integer_roots, require, sides, verify_class, verify_record,
                    verify_window)


def rejects(fn, message):
    try:
        fn()
    except ValueError as exc:
        require(message in str(exc), f'unexpected rejection: {exc}')
    else:
        raise ValueError(f'invalid certificate accepted: {message}')


def multiply(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def test_roots():
    # Includes huge signed roots, a repeated root, an irrational pair and 1/2.
    B = 10 ** 240
    a = [1]
    for b in ([B, 1], [-B, 1], [0, 1], [0, 1], [-2, 0, 1], [-1, 2]):
        a = multiply(a, b)
    require(integer_roots(a, -B, B) == [-B, 0, B], 'incomplete signed roots')
    require(integer_roots(a, -B + 1, B - 1) == [0], 'inclusive boundary error')
    require(integer_roots(a, B, B) == [B], 'single-point interval')
    rejects(lambda: integer_roots([0, 0], -1, 1), 'zero root polynomial')


def test_divisors():
    from math import gcd
    for n in range(3, 170):
        for s in range(2, min(n, 14)):
            if gcd(n, s) != 1:
                continue
            for r in range(1, s):
                if gcd(s, r) != 1:
                    continue
                claims = []
                for _, lo, hi in sides(n, s, r):
                    claims.append([[end, 'direct'] for end in
                                   (min(i + 15, hi) for i in range(lo, hi + 1, 16))])
                expected = [d for d in range(2, n + 1) if not n % d and d % s == r]
                require(verify_class(n, s, r, claims) == expected, 'divisor coverage error')
    rejects(lambda: list(sides(99, 9, 1)), 'invalid unit progression')
    rejects(lambda: list(sides(97, 9, 3)), 'invalid unit progression')
    # Nonempty true divisor found via short polynomial; not a brute-force tripwire.
    # n=15, s=2, r=1, [x=2], f(w)=w+10; H=3w is in the lattice.
    require(verify_window(15, 2, 1, 2, 2, [2, 1, [[0, 3]]]) == [5],
            'lattice path failed to report true divisor')
    require(verify_class(15, 2, 1, [[[1, 'direct']], [[0, 'direct'], [1, 'direct']]]) == [3, 5, 15],
            'reciprocal path lost the divisor 15 from e=1')
    # H=1 is short and rootless, but cannot certify even this singleton.
    rejects(lambda: verify_window(15, 2, 1, 2, 2, [2, 1, [[1, 0]]]),
            'not in the integer row lattice')
    # Equality is insufficient: H=5w has norm 5, while D=5 and u=1.
    rejects(lambda: verify_window(25, 2, 1, 2, 2, [2, 1, [[0, 5]]]),
            'strict norm inequality')


def test_certificate():
    filename = Path(__file__).with_name('Certificate.json.gz')
    with gzip.open(filename, 'rt', encoding='ascii') as f:
        rec = json.load(f)['records'][0]
    verify_record(rec)
    a = copy.deepcopy(rec)
    a['classes'].pop()
    rejects(lambda: verify_record(a), 'missing CRT class')
    a = copy.deepcopy(rec)
    a['classes'][0][0].pop()
    rejects(lambda: verify_record(a), 'coverage gap')
    a = copy.deepcopy(rec)
    a['classes'][0][0].insert(1, a['classes'][0][0][0])
    rejects(lambda: verify_record(a), 'invalid window endpoint')
    a = copy.deepcopy(rec)
    claim = next(c for pair in a['classes'] for side in pair for c in side if c[1] != 'direct')
    claim[1][2][0][0] += 1
    rejects(lambda: verify_record(a), 'not in the integer row lattice')
    a = copy.deepcopy(rec)
    claim = next(c for pair in a['classes'] for side in pair for c in side if c[1] != 'direct')
    claim[1][2][0] = [0] * claim[1][0]
    rejects(lambda: verify_record(a), 'strict norm inequality')
    a = copy.deepcopy(rec)
    claim = next(c for pair in a['classes'] for side in pair for c in side if c[1] != 'direct')
    claim[1][2][0].pop()
    rejects(lambda: verify_record(a), 'wrong coefficient dimension')
    a = copy.deepcopy(rec)
    claim = next(c for pair in a['classes'] for side in pair for c in side if c[1] != 'direct')
    claim[1][1] = claim[1][0]
    rejects(lambda: verify_record(a), 'invalid lattice parameters')
    # Change a long window to a forged direct claim.
    a = copy.deepcopy(rec)
    claim = next(c for pair in a['classes'] for side in pair for c in side if c[1] != 'direct')
    claim[1] = 'direct'
    rejects(lambda: verify_record(a), 'direct window too large')
    # Exact scope change must invalidate the reused receipt.
    a = copy.deepcopy(rec)
    n, s, _ = case(a['case'], a['depth'])
    while s ** 3 < n:
        a['depth'] += 1
        n, s, _ = case(a['case'], a['depth'])
    rejects(lambda: verify_record(a), 'not a strictly quartic-to-cubic pilot')


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    test_roots()
    test_divisors()
    test_certificate()
    print('PASS cold signed/repeated roots, exhaustive small divisor oracle, and certificate mutations')
