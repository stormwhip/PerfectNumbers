"""Counterexample-guided conjectures for unresolved return obligations.

The antecedent is an arithmetic relaxation, not a deduction from a frontier
row: ONE new odd prime q at a positive even exponent supplies EVERY recorded
return to its required valuation. A witness need not obey the mass cap or
extend to a proof-tree state. Nothing produced here authorizes pruning.
"""

from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from math import gcd, isqrt, lcm
import random


_FAMILIES = (
    "odd_order_or_self_hits",
    "odd_order_only_hits",
    "return_prime_powers_divide_count",
    "common_hit_across_receivers",
)
_ASSUMPTION = (
    "All receivers r are odd primes. A single new odd prime q, distinct from "
    "fixed and banned primes, has positive even exponent a, and "
    "r^gap divides sigma(q^a) for every receiver. This is a hypothesis, not "
    "implied by the frontier's total unpaid returns. Euler suppliers are out of scope."
)
_PROOF = (
    "Write n=a+1 (odd). If q=r, sigma(q^a)=1 mod r, impossible. "
    "If q=1 mod r, sigma(q^a)=n mod r, so r divides n. Otherwise "
    "ord_r(q)>1 divides both n and r-1; since n is odd this order divides "
    "oddpart(r-1). Thus gcd(n, r*oddpart(r-1))>1 for every receiver. "
    "This uses only the first unit of every positive gap."
)
_PHASES = ("exhaustive", "seeded_random", "targeted")


def _oddpart(n):
    return n // (n & -n)


@lru_cache(maxsize=8)
def _odd_primes(limit):
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[:min(2, limit + 1)] = b"\x00" * min(2, limit + 1)
    for p in range(2, isqrt(limit) + 1):
        if sieve[p]:
            sieve[p*p::p] = b"\x00" * ((limit - p*p) // p + 1)
    return tuple(q for q in range(3, limit + 1, 2) if sieve[q])


def _valuation(value, r):
    result = 0
    while value % r == 0:
        result += 1
        value //= r
    return result


def _strip_support(n, support):
    """Remove from n every factor whose prime divides support, without factoring."""
    shared = gcd(n, support)
    while shared > 1:
        n //= shared
        shared = gcd(n, support)
    return n


@lru_cache(maxsize=8192)
def _power(q, n, modulus):
    return pow(q, n, modulus)


def _target(q, checks, avoid):
    """Construct odd common count via order bounds and exact prime-power tests.

    Exponents may exceed the small/random bounds. Removing prime supports
    deliberately attacks proposed conclusions, never the antecedent checks.
    """
    # Reject incompatible residues modulo r first, before prime-power lifts.
    bases = []
    for r, gap, d in checks:
        if q == r:
            return None
        base = 1 if q % r == 1 else _strip_support(d, avoid)
        if _power(q, base, r) != 1:
            return None
        bases.append((r, gap, d, base))
    n = 1
    for r, gap, d, base in bases:
        need = gap - _return_valuation(q, base, r, d)
        if need > 0:
            if gcd(r, avoid) != 1:
                return None
            base *= r**need
        n = lcm(n, base)
    return (q, n) if n >= 3 else None


def _conclusions(returns):
    odd_parts = tuple(_oddpart(r - 1) for r, _ in returns)
    hit_products = tuple(r * d for (r, _), d in zip(returns, odd_parts))
    powers = tuple(r**gap for r, gap in returns)
    common = gcd(*hit_products)
    clauses = (
        [{"receiver": r, "odd_part": d, "hit_product": h, "relation": "gcd_gt_1"}
         for (r, _), d, h in zip(returns, odd_parts, hit_products)],
        [{"receiver": r, "odd_part": d, "relation": "gcd_gt_1"}
         for (r, _), d in zip(returns, odd_parts)],
        [{"receiver": r, "gap": gap, "divisor": p, "relation": "divides"}
         for (r, gap), p in zip(returns, powers)],
        [{"hit_product": common, "relation": "gcd_gt_1"}],
    )
    descriptions = (
        "For each r, some prime factor of a+1 divides r or the odd part of r-1.",
        "For each r, some prime factor of a+1 divides the odd part of r-1; omit the residue-1 route.",
        "For each (r,gap), require r^gap to divide a+1 even on the nontrivial-order route.",
        "Require the same prime factor of a+1 to hit every receiver's combined support.",
    )
    conclusions = [dict(kind=family, count="a+1", clauses=rows, description=description,
                        logic="common_hit" if i == 3 else "all_receivers")
                   for i, (family, rows, description) in enumerate(zip(_FAMILIES, clauses, descriptions))]
    return conclusions, odd_parts, common


def _failing_clauses(conclusion, n):
    return [i for i, clause in enumerate(conclusion["clauses"])
            if (n % clause["divisor"] != 0 if clause["relation"] == "divides"
                else gcd(n, clause.get("hit_product", clause.get("odd_part"))) == 1)]


@lru_cache(maxsize=8192)
def _initial_valuation(q, r, oddpart):
    """v_r(q^oddpart - 1), when q^oddpart = 1 (mod r)."""
    # Most primes have initial valuation 1. If exceptional, grow the bound
    # exponentially until the residue itself exposes the exact valuation.
    precision = 2
    while True:
        residue = _power(q, oddpart, r**precision)
        if residue != 1:
            return _valuation(residue - 1, r)
        precision *= 2


def _return_valuation(q, n, r, oddpart):
    """Exact after the first-level tests have established positive supply."""
    # In the residue-1 route, LTE cancels q-1 exactly. Otherwise the order
    # divides gcd(n, oddpart), which is coprime to r, so powering up from
    # that gcd to oddpart leaves the valuation unchanged. Powering up to n
    # contributes only v_r(n), avoiding large exponents in verification.
    lift = _valuation(n, r)
    return lift if q % r == 1 else lift + _initial_valuation(q, r, oddpart)


def _witness(q, n, returns, odd_parts, phase, failed):
    valuations = [[r, _return_valuation(q, n, r, d)] for (r, _), d in zip(returns, odd_parts)]
    return {"supplier_prime": q, "exponent": n - 1, "count": n, "phase": phase,
            "valuations": valuations, "failed_clause_indices": failed,
            "scope": "arithmetic_relaxation_only"}


def _search(returns, excluded, conclusions, odd_parts, common, params):
    stats = {phase: {"tested_pairs": 0, "joint_satisfying_pairs": 0} for phase in _PHASES}
    failures = [{phase: 0 for phase in _PHASES} for _ in conclusions]
    witnesses = [None for _ in conclusions]

    checks = tuple((r, gap, d) for (r, gap), d in zip(returns, odd_parts))

    @lru_cache(maxsize=4096)
    def first_level(q, n):
        return all(q != r and (n % r == 0 if q % r == 1
                               else _power(q, gcd(n, d), r) == 1)
                   for (r, _), d in zip(returns, odd_parts))

    def inspect(phase, pairs):
        for q, n in pairs:
            stats[phase]["tested_pairs"] += 1
            if not first_level(q, n) or not all(_return_valuation(q, n, r, d) >= gap
                                                for (r, gap), d in zip(returns, odd_parts)):
                continue
            stats[phase]["joint_satisfying_pairs"] += 1
            for i, conclusion in enumerate(conclusions):
                failed = _failing_clauses(conclusion, n)
                if failed:
                    failures[i][phase] += 1
                    if witnesses[i] is None:
                        witnesses[i] = _witness(q, n, returns, odd_parts, phase, failed)

    small = tuple(q for q in _odd_primes(params["exhaustive_limit"]) if q not in excluded)
    pool = tuple(q for q in _odd_primes(params["random_prime_limit"]) if q not in excluded)
    inspect("exhaustive", product(small, range(3, params["exhaustive_exponent_limit"] + 2, 2)))
    rng = random.Random(params["seed"])
    random_counts = range(3, params["random_exponent_limit"] + 2, 2)
    if pool and random_counts:
        # Draws are with replacement; the report counts pairs tested, not unique samples.
        inspect("seeded_random", ((rng.choice(pool), rng.choice(random_counts))
                                  for _ in range(params["random_trials"])))

    # Each sampled q gets a base construction and targeted removals, in canonical order.
    # Removing any single r attacks the prime-power rule too (base lifts already help).
    avoids = tuple(sorted({1, common, *odd_parts, *(r for r, _ in returns)}))
    targeted_pool = list(pool)
    random.Random(params["seed"]).shuffle(targeted_pool)
    built = set()
    attempted = 0
    def targeted():
        nonlocal attempted
        for q in targeted_pool[:params["targeted_trials"]]:
            for avoid in avoids:
                attempted += 1
                pair = _target(q, checks, avoid)
                if pair is not None and pair not in built:
                    built.add(pair)
                    yield pair
    inspect("targeted", targeted())
    stats["targeted"]["construction_attempts"] = attempted
    stats["exhaustive"]["complete_for_configured_box"] = True
    return stats, failures, witnesses


def _snapshot(row):
    key = row.get("key")
    return {"id": row.get("id"), "key": list(key) if key is not None else None,
            "scope": row.get("scope"), "source": row.get("source"), "path": row.get("path")}


def _row_spec(row):
    arithmetic = row.get("arithmetic") or {}
    raw = arithmetic.get("required_returns", row.get("required_returns")) or ()
    returns = {}
    for r, gap in raw:
        if type(r) is not int or r < 3 or r % 2 == 0 or type(gap) is not int or gap < 1:
            raise ValueError("required_returns must contain odd prime integers and positive integer gaps")
        returns[r] = max(returns.get(r, 0), gap)
    fixed = arithmetic.get("fixed_rows", row.get("fixed_rows")) or ()
    banned = arithmetic.get("banned_primes", row.get("banned_primes")) or ()
    excluded = {q for q, _ in fixed} | set(banned)
    key = row.get("key")
    if key is not None:
        excluded.add(key[0])  # the keyed prime-power is already fixed, even in a partial row
    euler = arithmetic.get("euler_fixed", row.get("euler_fixed"))
    if euler is not None:
        excluded.add(euler)
    return tuple(sorted(returns.items())), tuple(sorted(excluded))


def discover(rows, *, exhaustive_limit=97, exhaustive_exponent_limit=32,
             random_trials=128, random_prime_limit=10007, random_exponent_limit=256,
             targeted_trials=12, seed=0):
    """Instantiate conditional candidates from OPEN rows and test exact implications.

    ``required_returns`` is a sequence of ``[odd_prime, positive_gap]`` pairs
    under each row's ``arithmetic``. The primality of the supplied receivers
    is a premise, not (re)certified here. Exhaustive/random bounds are inclusive
    in q and a. ``targeted_trials`` caps the number of shuffled certified small
    supplier primes tried; odd counts are constructed outside the exponent box.
    Returns without a gap or rows without explicit requirements are not inferred.
    """
    params = dict(exhaustive_limit=exhaustive_limit, exhaustive_exponent_limit=exhaustive_exponent_limit,
                  random_trials=random_trials, random_prime_limit=random_prime_limit,
                  random_exponent_limit=random_exponent_limit, targeted_trials=targeted_trials, seed=seed)
    for name, value in params.items():
        if type(value) is not int or (name != "seed" and value < 0):
            raise ValueError(f"{name} must be an integer" + (" >= 0" if name != "seed" else ""))
    candidates = []
    cached = {}
    eligible = []
    open_rows = missing = 0
    for row in rows:
        if row.get("status", "OPEN") != "OPEN":
            continue
        open_rows += 1
        returns, excluded = _row_spec(row)
        if not returns:
            missing += 1
            continue
        frontier = _snapshot(row)
        eligible.append((json.dumps(frontier, sort_keys=True), returns, excluded, frontier))
    eligible.sort(key=lambda item: item[:3])
    lifecycle_counts = {}
    for frontier_key, returns, excluded, frontier in eligible:
        lookup = returns, excluded
        fingerprint = sha256(json.dumps((frontier_key, returns, excluded), separators=(",", ":"))
                             .encode("utf-8")).hexdigest()[:24]
        if lookup not in cached:
            conclusions, odd_parts, common = _conclusions(returns)
            cached[lookup] = conclusions, _search(returns, frozenset(excluded), conclusions, odd_parts, common, params)
        conclusions, (stats, failures, witnesses) = cached[lookup]
        for i, (family, conclusion, witness) in enumerate(zip(_FAMILIES, conclusions, witnesses)):
            tested = any(stats[phase]["tested_pairs"] for phase in _PHASES)
            joint = any(stats[phase]["joint_satisfying_pairs"] for phase in _PHASES)
            if witness is not None:
                status = "falsified"
            elif i == 0:
                status = "proved_conditionally"
            else:
                status = "survived_bounded_search" if tested else "untested"
            evidence = {phase: dict(stats[phase], violations=failures[i][phase]) for phase in _PHASES}
            lifecycle_counts[status] = lifecycle_counts.get(status, 0) + 1
            events = ["instantiated"]
            if tested:
                events.append("searched")
            events.append(status)
            candidates.append({"id": f"joint-square-{fingerprint}:{family}", "family": family,
                               "frontier": frontier, "required_returns": [list(pair) for pair in returns],
                               "excluded_supplier_primes": list(excluded), "antecedent": _ASSUMPTION,
                               "conclusion": conclusion, "conditional_proof": _PROOF if i == 0 else None,
                               "intentionally_stronger": i != 0, "pruning_authorized": False,
                               "lifecycle": {"status": status, "events": events, "joint_antecedent_observed": joint},
                               "search": evidence, "counterexample": witness})
    return {"schema_version": 1, "pruning_authorized": False, "search_parameters": params,
            "search_scope": "arithmetic relaxation; ignores mass cap and unrecorded branch restrictions",
            "summary": {"open_rows": open_rows, "rows_with_required_returns": len(eligible),
                        "open_rows_without_required_returns": missing, "candidates": len(candidates),
                        "archetype_counts": {"distinct_return_vectors": len({item[1] for item in eligible}),
                                             "distinct_search_profiles": len(cached),
                                             "distinct_families": len(_FAMILIES) if eligible else 0},
                        "instance_counts_are_not_independent": True,
                        "lifecycle_counts": lifecycle_counts},
            "candidates": candidates}
