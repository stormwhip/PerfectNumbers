"""Independent Teichmüller-power replay of the Large 33/37/42 certificates.

No imports from the producer, registry, search, or baseline. Standard library only.
"""
from collections import Counter
from functools import cache
from math import gcd, isqrt, prod
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
Q, B, EMAX = 109912203092239643840221, 10**2400, 5030
QMF = {2: 2, 3: 2, 5: 1, 7: 3, 19: 1, 127: 1, 199: 1, 523: 1, 29989: 1, 236377: 1}
# Large atom candidates are not asserted prime. One exact witness suffices to reject.
WITNESSES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)


@cache
def prime_by_trial(p):
    return p == 2 or (p > 2 and p % 2 == 1 and all(p % d for d in range(3, isqrt(p) + 1, 2)))


def lucas(n, factors, witness=10):
    # Lucas' full factorization test: the unit's order equals n-1, so phi(n)>=n-1.
    assert prod(p**e for p, e in factors.items()) == n - 1
    assert all(type(e) is int and e > 0 and prime_by_trial(p) for p, e in factors.items())
    assert pow(witness, n - 1, n) == 1
    assert all(pow(witness, (n - 1)//p, n) != 1 for p in factors)


def prove_large_prime(n, factors):
    # These complete factor lists have small factors; trial is used only for them.
    m = n - 1
    assert prod(p**e for p, e in factors.items()) == m
    assert all(type(e) is int and e > 0 and prime_by_trial(p) for p, e in factors.items())
    for p in factors:
        assert any(pow(a, m, n) == 1 and gcd(pow(a, m//p, n) - 1, n) == 1
                   for a in range(2, 100))


def proved_prime64(p):
    # Deterministic seven-base Miller–Rabin for 0 <= p < 2**64.
    assert 2 <= p < 2**64
    if p % 2 == 0:
        return p == 2
    d = p - 1
    while d % 2 == 0:
        d //= 2
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % p == 0:
            continue
        z, k = pow(a, d, p), d
        while z not in (1, p - 1) and 2*k < p - 1:
            z, k = z*z % p, 2*k
        if z != p - 1 and not (z == 1 and k == d):
            return False
    return True


def not_disproved(n):
    return all(n == a or (n % a != 0 and pow(a, n - 1, n) == 1) for a in WITNESSES)


def odd_orders(q, max_e, atom):
    multiplier = 2 if atom else 1
    return [o for o in range(3, max_e//multiplier + 2, 2) if (q - 1) % o == 0]


def below_power(r, e, upper):
    # Fast integer lower bound; does not replace the exact strict comparison.
    return e*(r.bit_length()-1) < upper.bit_length() and r**e < upper


def exceptions(q, generator, max_e, cap, *, atom=False, forbidden=()):
    """Return unrefuted (base, minimum exponent, capped valuation) violations.

    Preconditions: q is prime, generator primitive modulo q, max_e+1 < q.
    Uses one direct high-modulus power per order, followed by reductions.
    """
    assert 1 <= cap < q and max_e + 1 < q
    powers = [q**k for k in range(cap+1)]
    upper = [m*m for m in powers]
    bad, examined = set(), Counter()
    for o in odd_orders(q, max_e, atom):
        emin = (2 if atom else 1)*(o-1)
        H = (2*cap + emin-1)//emin
        m = powers[H]
        step = pow(generator, (q-1)//o * powers[H-1], m)
        assert pow(step, o, m) == 1
        R = 1
        for h in range(1, o):
            R = R*step % m
            if gcd(h, o) > 1:
                continue
            for a in (R, m-R) if atom else (R,):
                examined['high_roots'] += 1
                if atom and a == m-R:
                    examined['negative_roots'] += 1
                for j in range(1, H+1):
                    examined['representatives'] += 1
                    r = a % powers[j]
                    if r < 3 or r % 2 == 0 or r == q or r in forbidden:
                        continue
                    if not below_power(r, emin, upper[j if j < H else cap]):
                        continue
                    examined['price_candidates'] += 1
                    # Exact capped divisibility test on the original integer.
                    n = pow(r, 2*o if atom else o, powers[cap]) - 1
                    v = cap
                    while n % powers[v]:
                        v -= 1
                    if below_power(r, emin, upper[v]) and not_disproved(r):
                        bad.add((r, emin, v))
    return bad, dict(examined)


def sigma(p, e):
    return (p**(e+1) - 1)//(p-1)


def prove_fibers(data):
    assert data['fixed_euler'] == [33, 37]
    out = {}
    # At odd t, Q is Euler; all residual supply comes from ordinary rows.
    for t in data['fixed_euler']:
        assert Q % 4 == t % 4 == 1
        s = sigma(Q, t)
        assert s % Q == 1 and s % 4 == 2
        lower = 19**18 * Q**(3*t-2)
        if t == 37:
            assert lower > B
            out[t] = {'floors': [len(str(lower))-1]}
            continue
        d = data['t33']
        r, fixed, next_ = d['split_prime'], d['root_primes'], d['sigma_square_primes']
        assert (len(fixed), len(next_)) == (4, 2)
        assert r in fixed and len(set(fixed + next_ + [Q, 19])) == 8
        prove_large_prime(r, {int(p): e for p, e in d['split_n_minus_one'].items()})
        assert all(proved_prime64(p) for p in (set(fixed + next_) - {r}))
        # Every potentially affordable odd order is checked, including order 1.
        orders = [1] + odd_orders(Q, EMAX, False)
        assert all(pow(p, o, Q) != 1 for p in fixed + next_ for o in orders)
        assert s % (2*prod(fixed)) == 0 and sigma(r, 2) % prod(next_) == 0
        lower *= prod(p**2 for p in fixed)
        lows = (lower * r**2, lower * prod(p**2 for p in next_))
        assert min(lows) > B
        out[t] = {'floors': [len(str(lo))-1 for lo in lows]}
    t = 42
    x, d = 19**18 * Q**t, sigma(Q, t)
    assert d % 2 == 1 and gcd(d, x) == 1
    cap = t-1
    limits = [max(5, 2*Q**i-1) for i in range(cap+1)]
    windows = [i for i, r in enumerate(limits) if x*r*Q**(2*(cap-i)) <= B]
    i0 = min(windows)
    assert i0 == data['t42']['minimum_linear_return'] and windows == list(range(i0, cap+1))
    assert x*d*limits[i0] > B and x*limits[i0]**5 > B
    m = Q**i0
    residue = (m-d % m) % m or m
    assert residue * limits[i0] > d
    out[t] = {'linear_return_windows': windows, 'internal_complement_excluded': True}
    return out


def main():
    if not __debug__:
        raise SystemExit('assertions required')
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else HERE.parent/'Large'/'Certificate.json'
    data = json.loads(path.read_bytes())
    assert data['key'] == [19, 18] and data['bound_exponent'] == 2400
    assert prime_by_trial(19) and data['pivot'] == Q == sigma(19, 18)
    assert {int(p): e for p, e in data['q_minus_one'].items()} == QMF
    lucas(Q, QMF)
    assert 3**EMAX <= B < 3**(EMAX+1) and EMAX+1 < Q
    counts = []
    for atom in (False, True):
        fails, stats = exceptions(Q, 10, EMAX, 41, atom=atom, forbidden={19})
        assert not fails, fails
        counts.append(dict(atom=atom, eligible_orders=len(odd_orders(Q, EMAX, atom)), **stats))
    print(json.dumps(dict(pricing=counts, fibers=prove_fibers(data))), flush=True)


if __name__ == '__main__':
    main()
