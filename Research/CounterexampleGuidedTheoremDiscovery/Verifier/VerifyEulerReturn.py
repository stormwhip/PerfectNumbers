"""Independent exact replay of six whole x2 / Euler-once exponent scopes.

Use no price search, historical proof implementation, or discovery code.
The archival receipts are consulted only to annotate the prior frontier.
"""
from __future__ import annotations

import json
from math import gcd, isqrt, prod
from pathlib import Path

B = 10**2400
P, Q = 9163816273, 111753857
T = 243270318891483838103593381595151809701
W = 1517447385988826624856071573502814124388188817307601190223067900871037679977
FIXED = ((19, 30), (719850697, 2), (43534329360652033, 2), (T, 2), (W, 6), (P, 1))
PREFIX = [2, 6, 2, 719850697, 2, P, 1]
BUDGET = 1328
ARCHIVE = Path(__file__).resolve().parents[2] / 'P19I00009' / 'Continuation' / 'A'
PRIOR = [2, 4, 6, 8, 10, 14, 22]
INPUT_CUT = [6, 8, 10, 14, 22]
CUT = [4, *INPUT_CUT]


def sigma(p: int, h: int) -> int:
    return (p**(h+1)-1)//(p-1)


def prime_by_trial(p: int) -> bool:
    return p > 1 and (p == 2 or (p % 2 and all(p % d for d in range(3, isqrt(p)+1, 2))))


def subgroup_roots(d: int) -> list[int]:
    # Find any nonidentity root in the prime-order subgroup, not a prescribed seed.
    root = next(x for a in range(2, Q) if (x := pow(a, (Q-1)//d, Q)) != 1)
    return [pow(root, i, Q) for i in range(1, d)]


def depth_rows(d: int) -> list[dict]:
    roots = subgroup_roots(d)
    m = Q
    k = 1
    out = []
    while True:
        assert len(set(roots)) == len(roots) == d-1
        assert all(0 < x < m and pow(x, d, m) == 1 and x % Q != 1 for x in roots)
        # The other candidate in each residue class differs by the odd modulus.
        r = min(x if x % 2 else x+m for x in roots)
        price = r**(d-1)
        tail = price > B
        assert tail or price >= 1 << (BUDGET*k)
        # Keep three distinct odd integers per order/depth for the partition
        # (1,1,1). Additional higher representatives of a residue differ by 2*m.
        odds = sorted(x + a*(2*m) for x in (r if r % 2 else r+m for r in roots)
                      for a in range(3))[:3]
        assert len(odds) == len(set(odds)) == 3 and odds[0] == r
        out.append({'depth': k, 'least_odd_base': str(r), 'impossible_tail': tail,
                    'three_least_distinct_odd_bases': list(map(str, odds))})
        if tail:
            return out
        # Multiplicative lift independent of the derivative formula: x^Q
        # retains x mod m since d | Q-1, and ((x^d)^Q-1) is 0 mod m*Q.
        lifted = [pow(x, Q, m*Q) for x in roots]
        assert all(y % m == x for x, y in zip(roots, lifted))
        roots = lifted
        m *= Q
        k += 1
        assert k <= 7


def exclude_157_at_height_2(mass: int) -> dict:
    d = 157
    x = mass * Q**2
    s = prod(sigma(p, h) for p, h in (*FIXED, (Q, 2)))
    forced = s//2//gcd(s//2, x)
    target = B*Q
    # Strict raw output-only size bound, before the input at r is topped up.
    cap = 157684281
    assert x*forced*cap**(d-1) < target <= x*forced*(cap+1)**(d-1)
    step = 2*Q
    reps = []
    for r in subgroup_roots(d):
        first = r if r % 2 else r+Q
        reps.extend(range(first, cap+1, step))
    assert len(set(reps)) == len(reps) == 107
    for r in reps:
        assert r > 1 and r % 2 and r % Q != 1 and pow(r, d, Q) == 1
        a, rest = 0, forced
        while rest % r == 0:
            a += 1
            rest //= r
        assert x*forced*r**(d-1 + max(0, d-1-a)) >= target
    return {'height': 2, 'excluded_order': d, 'odd_representatives': len(reps),
            'inclusive_base_cap': cap, 'is_whole_height_exclusion': False}


def verify() -> dict:
    if not __debug__:
        raise RuntimeError('assertions must be enabled')
    assert prime_by_trial(Q) and prime_by_trial(P)
    assert len(set(p for p, _ in FIXED)) == len(FIXED) and Q not in dict(FIXED)
    assert P % 4 == 1 and all(h % 2 == (p == P) for p, h in FIXED)
    assert sigma(P, 1) == 2*41*Q and all(sigma(p, h) % Q for p, h in FIXED if p != P)
    assert 3**5030 <= B < 3**5031
    odd_primes = (67, 83, 157)
    assert all(prime_by_trial(p) for p in odd_primes) and Q-1 == 2**7*prod(odd_primes)
    assert Q > 5031 and 67*83 > 5031
    depth = {str(d): depth_rows(d) for d in odd_primes}
    assert [len(rows) for rows in depth.values()] == [5, 4, 3]

    low = json.loads((ARCHIVE/'R6X2EulerLowReceipt.json').read_bytes())
    assert low['scope'] == PREFIX and low['owner'] == Q and low['remaining'] == PRIOR
    assert low['excluded'] == [18, 20] and sorted(low['excluded']+PRIOR) == low['prior']
    assert all(not t['closed'] for t in low['trees'] if t['scope'][-1] in CUT)
    final = json.loads((ARCHIVE/'R6X2EulerFinalReceipt.json').read_bytes())
    assert final['scope'] == PREFIX and final['remaining'] == low['prior']
    first = json.loads((ARCHIVE/'R6X2EulerReceipt.json').read_bytes())
    assert first['scope'] == PREFIX and first['split']['spectrum'] == list(range(2, 81, 2))
    assert sorted(t['scope'][-1] for t in first['leaves'] if not t['closed']) == final['prior_remaining']

    mass = prod(p**h for p, h in FIXED)
    bounds = []
    for h in PRIOR:
        x = mass * Q**h
        bound = x << (BUDGET*(h-1))
        bounds.append([h, bound.bit_length(), bound > B])
    assert [h for h, _, rejects in bounds if rejects] == INPUT_CUT
    assert [bits for _, bits, _ in bounds] == [3465, 6175, 8884, 11594, 14303, 19722, 30560]

    # For h=4, the three remaining Q-returns have only these partitions.
    # Project each source to Phi_d(r), containing its entire Q-valuation and
    # no other fixed prime. The no-other-target assertion uses primality of
    # the given exact rows (scope premise) and d prime.
    assert all(p != d and gcd(p-1, d) == 1 for p, _ in FIXED for d in odd_primes)
    x = mass * Q**4
    s = prod(sigma(p, h) for p, h in (*FIXED, (Q, 4)))
    assert s % 4 == 2
    forced = s//2//gcd(s//2, x)
    first = depth['67'][0]['three_least_distinct_odd_bases']
    three_first = list(map(int, first))
    floor = three_first[-1]**66
    assert all(int(depth[str(d)][0]['least_odd_base'])**(d-1) >= floor for d in (83, 157))
    cheaper = {1: three_first[0]**66}
    for k in (2, 3):
        cheaper[k] = min(int(depth[str(d)][k-1]['least_odd_base'])**(d-1)
                         for d in odd_primes if not depth[str(d)][k-1]['impossible_tail'])
    partitions = [([1, 1, 1], prod(three_first)**66),
                  ([2, 1], cheaper[2]*cheaper[1]), ([3], cheaper[3])]
    assert all(x*forced*price > B*Q**3 for _, price in partitions)
    output = [[parts, (x*forced*price//Q**3).bit_length()] for parts, price in partitions]
    assert [bits for _, bits in output] == [8039, 8113, 8724]
    return {'key': [19, 30], 'scope_prefix': PREFIX, 'bound': '10^2400',
            'fixed_prefix_rows': [[str(p), h] for p, h in FIXED], 'secondary_owner': Q,
            'prior_secondary_exponent_rows': PRIOR, 'closed_heights': CUT,
            'closed_cases': [{'height': h, 'fixed_rows': [[str(p), e] for p, e in (*FIXED, (Q, h))]}
                             for h in CUT],
            'remaining_secondary_exponent_rows': [h for h in PRIOR if h not in CUT],
            'bound_bits': B.bit_length(), 'input_height_bound_bits_and_rejection': bounds,
            'output_h4_partitions_bound_bits': output,
            'conditional_remaining_height_filter': exclude_157_at_height_2(mass),
            'roots_by_order': depth, 'whole_keys_closed': 0, 'whole_shards_closed': 0}


if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))
