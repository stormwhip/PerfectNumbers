"""Independent exact replay of the (19,30)/(18,1) shared Z-carrier cut.

Pure stdlib; does not import the discovery implementation or a prime registry.
This verifies a necessary condition, not the closure of a state/key/slice.
"""
from __future__ import annotations

import json
from math import gcd, isqrt, lcm, prod

B = 10**2400
S = 42409
T = 243270318891483838103593381595151809701
T_MINUS_ONE = {2: 2, 3: 1, 5: 2, 7: 3, 11: 1, 19: 1, 31: 1, 61: 1,
               127: 1, 151: 1, 211: 1, 271: 1, 911: 1, 2251: 1,
               1081291: 1, 2460181: 1}
LIFT_MINIMA = (
    218397540246587786314556468215531641421,
    136393989117680609519979975931365552840410666992631123361254004813128335724017,
    9082366697560645390368847187725604635974912431238686956483704556076240751099300264376031229821991299028422637568993,
)


def sigma(q: int, h: int) -> int:
    return (q**(h+1)-1)//(q-1)


def small_prime(n: int) -> bool:
    return n > 1 and (n == 2 or (n % 2 and all(n % j for j in range(3, isqrt(n)+1, 2))))


def val(n: int, q: int) -> int:
    assert n > 0
    e = 0
    while n % q == 0:
        n //= q
        e += 1
    return e


def primitive_roots(d: int) -> list[int]:
    assert (T-1) % d == 0
    g = pow(6, (T-1)//d, T)
    out = [pow(g, a, T) for a in range(1, d) if gcd(d, a) == 1]
    assert out and len(out) == len(set(out))
    assert all(r != 1 and pow(r, d, T) == 1 and all(
        pow(r, d//q, T) != 1 for q in T_MINUS_ONE if d % q == 0) for r in out)
    return out


def min_crt(roots: list[int], m: int) -> int:
    # Find t among 0,...,37; each x+t*m is the least positive representative.
    out = []
    for x in roots:
        choices = [x+t*m for t in range(38) if (x+t*m) % 38 == 1]
        assert len(choices) == 1 and 0 < choices[0] < 38*m
        out.append(choices[0])
    return min(out)


def hensel_19(roots: list[int], m: int) -> list[int]:
    out = []
    for r in roots:
        f = r**19-1
        derivative = 19*r**18 % T
        assert f % m == 0 and gcd(derivative, T) == 1
        t = (-(f//m)*pow(derivative, -1, T)) % T
        s = r + t*m
        assert 0 < s < m*T and s % m == r and pow(s, 19, m*T) == 1
        out.append(s)
    assert len(out) == len(set(out)) == 18
    return out


def rough_gcd(z: int) -> int:
    # Independent Eratosthenes sieve and modular prime product; no Z factoring.
    lim = 10**6
    sieve = bytearray(b'\1')*(lim+1)
    sieve[:2] = b'\0\0'
    for p in range(2, isqrt(lim)+1):
        if sieve[p]:
            sieve[p*p::p] = b'\0'*((lim-p*p)//p+1)
    total = 1
    chunk = []
    for p, prime in enumerate(sieve):
        if prime:
            chunk.append(p)
            if len(chunk) == 256:
                total = total*prod(chunk) % z
                chunk.clear()
    return gcd(total*prod(chunk), z)


def verify() -> dict:
    if not __debug__:
        raise RuntimeError('assertions must be enabled')
    assert T == sigma(19, 30)
    assert prod(q**a for q, a in T_MINUS_ONE.items()) == T-1
    assert all(small_prime(q) for q in (*T_MINUS_ONE, S, 4241))
    # Lucas primality certificate: the order of 6 mod every prime divisor of T
    # is exactly T-1, so any such divisor is at least T.
    assert pow(6, T-1, T) == 1
    assert all(gcd(pow(6, (T-1)//q, T)-1, T) == 1 for q in T_MINUS_ONE)

    x = 19**30*T**18*S
    fixed_output = T*sigma(T, 18)*(S+1)
    assert S % 4 == 1 and val(fixed_output, 2) == 1
    assert [val(fixed_output, q) for q in (19, T, S)] == [1, 1, 1]
    sig19 = sigma(T, 18)
    assert sig19 % (19*S) == 0 and S+1 == 2*5*4241
    z = sig19//(19*S)
    forced = fixed_output//2//gcd(fixed_output//2, x)
    assert forced == 5*4241*z and gcd(z, x) == 1 and rough_gcd(z) == 1
    assert pow(T, 19, z) == 1 and gcd(T-1, z) == 1 and z % 2 == 1

    assert x*1000001**277 <= B < x*1000001**278
    hmax = 277
    assert hmax+1 < min(T, 19**2)
    assert x*1000001**(16*18) > B  # at most 15 Z-owners return any 19
    ds = [d for d in range(3, hmax+2, 2)
          if (T-1) % d == 0 and lcm(d, 19) <= hmax+1]
    assert ds == [3, 5, 7, 11, 19, 57, 95, 133, 209]
    order_rows = []
    for d in ds:
        hmin = lcm(d, 19)-1
        roots = primitive_roots(d)
        m = min_crt(roots, T)
        reject = x*m**hmin > B
        assert reject == (d != 19)
        order_rows.append([d, hmin, len(roots), m, reject])

    roots = primitive_roots(19)
    m = T
    minima = []
    for j in range(1, 4):
        minima.append(min_crt(roots, m))
        if j != 3:
            roots = hensel_19(roots, m)
            m *= T
    assert tuple(minima) == LIFT_MINIMA
    r1, r2, r3 = minima
    checks = [(x*r3**18, B),
              (x*forced*r2**18, B*19*T**2),
              (x*forced*r1**36, B*19**2*T**2)]
    assert all(a > b for a, b in checks)
    # The next ordinary height with 19 | h+1 is 56. For the remaining
    # height and return j=1, bound the base by the strict output floor.
    assert x*r1**56 > B
    upper = 291196158351553530208656655002386942205954781585111914270
    assert x*forced*upper**18 < B*19*T <= x*forced*(upper+1)**18

    # Only relaxed coordinates: exact two-target valuations, no primality or
    # divisor ownership demanded. Neither example represents an OPEN leaf.
    ablation = []
    for bases, depths in (([r2], [2]),
                          ([4135305702470874749439441081731206868407,
                            5817968109620214141325691619235661301443], [1, 1])):
        assert len(bases) == len(set(bases))
        assert all(r > 10**6 and r % 38 == 1 and z % r != 0 for r in bases)
        assert all(pow(r, 19, T) == 1 and r % T != 1 for r in bases)
        sums = [sigma(r, 18) for r in bases]
        assert [val(output, 19) for output in sums] == [1]*len(bases)
        assert [val(output, T) for output in sums] == depths
        assert x*prod(r**18 for r in bases) <= B
        # The new rule rejects these supply labels only when imposed on the Z
        # owner model. This is not an actual prune or a primality claim.
        assert sum(depths) > 1
        ablation.append({'bases': list(map(str, bases)), 'height': 18, 'T_depths': depths,
                         'passes_input_only': True, 'passes_joint_cap': False,
                         'all_fail_Z_divisibility': True})
    return {'scope': {'root': [19, 30], 'joint_cell': [18, 1], 'bound': '10^2400'},
            'fixed': [[19, 30], [str(T), 18], [S, 1]], 'max_z_height': hmax,
            'carrier_digits': len(str(z)),
            'order_rows_d_hmin_phi_min_reject': [[d, h, k, str(r), rejected]
                                                for d, h, k, r, rejected in order_rows],
            'lift_minima': list(map(str, minima)), 'strict_integer_inequalities': len(checks),
            'conclusion': 'sum of T-returns from Z-owners with positive 19-return <= 1',
            'surviving_mixed_source_height': 18, 'surviving_mixed_source_base_upper_bound': str(upper),
            'relaxed_input_only_ablation': ablation, 'closed_states': 0}


if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))
