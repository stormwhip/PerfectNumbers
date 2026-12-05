"""Exact, bounded odd-order return-price tables for fixed-Euler states.

All positives are arithmetic necessities for a single receiver; distinct-source
partition relaxes owner competition and is not a test for OPN feasibility.
"""
from functools import lru_cache
from math import gcd, isqrt, prod


@lru_cache(maxsize=1024)
def factor(n):
    """Trial factor small orders only, never the large fixed receiver itself."""
    output = []
    d = 2
    while d*d <= n:
        if n % d == 0:
            output.append(d)
            while n % d == 0:
                n //= d
        d = 3 if d == 2 else d+2
    if n > 1:
        output.append(n)
    return tuple(output)


@lru_cache(maxsize=256)
def is_prime_64(n):
    if not 2 <= n < 2**64:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    odd = (n-1)//((n-1) & (1-n))
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        a %= n
        if not a:
            continue
        x = pow(a, odd, n)
        t = odd
        while x not in (1, n-1) and 2*t < n-1:
            x = x*x % n
            t *= 2
        if x != n-1 and not (x == 1 and t == odd):
            return False
    return True


def limit_exponent(base, cap):
    n, power = 0, 1
    while power <= cap//base:
        power *= base
        n += 1
    return n


@lru_cache(maxsize=512)
def primitive_roots(p, d, generator_limit):
    if (p-1) % d:
        raise ValueError('order must divide p−1')
    ds = factor(d)
    for a in range(2, min(p, generator_limit+1)):
        g = pow(a, (p-1)//d, p)
        if all(pow(g, d//t, p) != 1 for t in ds):
            out = tuple(pow(g, j, p) for j in range(1, d) if gcd(j, d) == 1)
            if len(out) != len(set(out)) or not out or any(pow(x, d, p) != 1 for x in out):
                raise ArithmeticError('invalid primitive root set')
            return out
    return None  # timeout/limit, NOT absence


def least_odd(root, mod, banned):
    n = root if root % 2 else root + mod
    while n < 3 or n in banned:
        n += 2*mod
    return n


def caps_for_target(p, demand, cap, banned=(), *, root_budget=32_000, generator_limit=96,
                    fixed_for_output=None, output_cap=None):
    """Return least relaxed input for exact j=1,..,demand, or no computed price.

    `cap` is the *entire* budget for remaining inputs, before charging forced D.
    `p > max_count` is essential: otherwise ramified index supply and LTE index
    promotion need coverage not provided here. A root cap leaves the state open.
    """
    if cap < 1 or not 1 <= demand <= 6000 or not is_prime_64(p):
        return None
    banned = frozenset(banned) | {p}
    qmin = next(q for q in range(3, 4+2*len(banned), 2) if q not in banned)
    max_count = limit_exponent(qmin, cap)+1
    if p <= max_count:
        return None
    gap = [None]*(demand+1)
    output = [None]*(demand+1)
    joint = [None]*(demand+1)
    covered = []
    used = 0
    for d in range(3, max_count+1, 2):
        if (p-1) % d:
            continue
        phi = d
        for f in factor(d):
            phi -= phi//f
        if used + phi > root_budget:
            return None
        roots = primitive_roots(p, d, generator_limit)
        if roots is None or len(roots) != phi:
            return None
        covered.append(d)
        disjoint = fixed_for_output is not None and all(
            t == p or (d % t and gcd(d, t-1) == 1) for t in fixed_for_output)
        mod = p
        for j in range(1, demand+1):
            used += phi
            if used > root_budget:
                return None
            r = min(least_odd(root, mod, banned) for root in roots)
            v = r**(d-1)
            if v > cap:
                break  # lifting restricts the class; the least allowed representative cannot fall
            if gap[j] is None or v < gap[j]:
                gap[j] = v
            # The length-d geometric sum captures the entire exact target
            # valuation, whether or not d itself is prime. Pay only a divisor
            # certified to avoid other fixed columns; otherwise use 1.
            value = v//mod + 1 if disjoint else 1
            if output[j] is None or value < output[j]:
                output[j] = value
            # Preserve one feasible choice of (d, base, depth) for both costs.
            # The quantity bounds input * output separately monetized, not N/XD.
            combined = v*value
            if joint[j] is None or combined < joint[j]:
                joint[j] = combined
            # Since p ≡ 1 mod d, x^p mod (mod*p) is the unique lift of x.
            if j != demand:
                roots = tuple(pow(root, p, mod*p) for root in roots)
                mod *= p
    return gap, (output, joint) if output_cap is not None else (None, None), covered, used


def partition(prices, demand, cap):
    """Minimize the product over all ordered positive parts summing to demand."""
    cost = [1]+[None]*demand
    for h in range(1, demand+1):
        for j in range(1, h+1):
            if prices[j] is None or cost[h-j] is None:
                continue
            value = prices[j]*cost[h-j]
            if value <= cap and (cost[h] is None or value < cost[h]):
                cost[h] = value
    return cost[demand]


def scan(rows, *, root_budget=32_000):
    results = []
    for row in rows:
        if row['status'] != 'OPEN':
            continue
        ar = row['arithmetic']
        exact = ar.get('fixed_rows', ())
        if not ar.get('euler_fixed') or not ar.get('fixed_mass'):
            continue
        bound = int(ar['bound']) if 'bound' in ar else 10**ar.get('bound_exponent', 2400)
        cap = bound//int(ar['fixed_mass'])
        excluded = set(ar.get('banned_primes', ())) | {q for q, _ in exact}
        fixed = {q for q, e in exact if e > 0}
        output_cap = int(ar['unpaid_multiplier_cap']) if ar.get('unpaid_multiplier_cap') else None
        for p, demand in ar.get('required_returns', ()):
            table = caps_for_target(p, demand, cap, excluded, root_budget=root_budget,
                                    fixed_for_output=fixed, output_cap=output_cap)
            if table is None:
                continue
            prices, (prices_out, prices_joint), orders, used = table
            price = partition(prices, demand, cap)
            price_out = partition(prices_out, demand, output_cap) if prices_out is not None else 1
            price_joint = partition(prices_joint, demand, cap*output_cap) if prices_joint is not None else 1
            rejects = None in (price, price_out, price_joint)
            results.append({'id': row['id'], 'key': row['key'], 'coordinates': row['coordinates'],
                            'receiver': str(p), 'demand': demand, 'orders': orders, 'root_checks': used,
                            'input_infeasible': price is None, 'output_infeasible': price_out is None,
                            'joint_infeasible': price_joint is None, 'partition_infeasible': rejects,
                            'relaxed_input_lower_bound_bits': None if price is None else price.bit_length()})
            if rejects:
                break
    return results


def main():
    import argparse
    import json
    from pathlib import Path
    import sys
    here = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(here))
    from Engine.frontier import extract
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo', type=Path, default=here.parents[1])
    ap.add_argument('--root-budget', type=int, default=32_000)
    args = ap.parse_args()
    if args.root_budget < 0:
        ap.error('--root-budget must be nonnegative')
    rows = scan(extract(args.repo), root_budget=args.root_budget)
    print(json.dumps({'evaluated_receiver_rows': len(rows),
                      'rejections': [r for r in rows if r['partition_infeasible']],
                      'root_checks': sum(r['root_checks'] for r in rows)}, indent=2))


if __name__ == '__main__':
    main()
