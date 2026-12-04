"""Negative tests and brute tiny-prime comparisons for the independent replay."""
from copy import deepcopy
from math import gcd
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Replay import HERE, Q, QMF, exceptions, lucas, not_disproved, prove_fibers


def must_reject(call):
    try:
        call()
    except AssertionError:
        return
    raise AssertionError('accepted corrupt input')


def brute(q, max_e, cap, atom):
    result = set()
    for r in range(3, q**cap, 2):
        if r == q or gcd(r, q) != 1 or not not_disproved(r):
            continue
        base = r*r if atom else r
        # Directly multiply in the base group, not a primitive-root method.
        order = 1
        z = base % q
        while z != 1:
            z = z*base % q
            order += 1
        e = (2 if atom else 1)*(order-1)
        if order == 1 or order % 2 == 0 or e > max_e:
            continue
        S = sum(base**i for i in range(order))
        v = 0
        while S % q == 0 and v < cap:
            S //= q
            v += 1
        if r**e < q**(2*v):
            result.add((r, e, v))
    return result


def main():
    assert __debug__
    configurations = [(7, 3, 5), (13, 2, 11), (19, 2, 17), (31, 3, 29)]
    nonempty = [False, False]
    signed = False
    for p, g, max_e in configurations:
        for atom in (False, True):
            for cap in (1, 2, 3):
                actual, counts = exceptions(p, g, max_e, cap, atom=atom)
                expected = brute(p, max_e, cap, atom)
                assert actual == expected, (p, cap, atom, actual, expected)
                nonempty[atom] |= bool(actual)
                if atom and counts['high_roots']:
                    assert 2*counts['negative_roots'] == counts['high_roots']
                    signed = True
    assert all(nonempty) and signed
    must_reject(lambda: lucas(Q, QMF, witness=1))
    bad_factors = dict(QMF)
    del bad_factors[7]
    must_reject(lambda: lucas(Q, bad_factors))
    original = json.loads((HERE.parent/'Large'/'Certificate.json').read_bytes())
    for mutate in (
        lambda d: d['fixed_euler'].pop(),
        lambda d: d['t33']['root_primes'].__setitem__(0, 19),
        lambda d: d['t33']['sigma_square_primes'].__setitem__(0, 4),
        lambda d: d['t33']['root_primes'].__setitem__(0, d['t33']['root_primes'][1]),
        lambda d: d['t42'].__setitem__('minimum_linear_return', 20),
    ):
        changed = deepcopy(original)
        mutate(changed)
        must_reject(lambda: prove_fibers(changed))
    print('PASS: 24 toy exhaustive comparisons, both Euler signs enumerated, 7 rejected mutations')


if __name__ == '__main__':
    main()
