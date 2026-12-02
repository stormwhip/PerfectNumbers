"""Exact Zelinsky A59 Prop. 5/9 audit on independently replayed V22 open nodes.

This reports individual open-leaf contradictions, never upgrades an entire tree.
Uncertified factors, including factors from discovery databases, are not used.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
from functools import lru_cache
import json
from pathlib import Path
import sys

CHECKER = Path(__file__).resolve().parents[1] / "ProofTreeV22"
sys.path.insert(0, str(CHECKER))
from BigPrime import load_registry, prime64
from Verify import _arithmetic, _load, _seed, _sieve, verify_summary


@lru_cache(maxsize=8192)
def least_possible_prime(banned):
    p = 3
    while p in banned or not prime64(p):
        p += 2
    return p


def zelinsky5(primes, banned):
    minimum = least_possible_prime(banned)
    # In this call every member is a distinct proved prime dividing N.
    limit = Fraction(8 * minimum**2 + 9, 4 * minimum**2)
    h = Fraction(1)
    prefix = []
    for p in sorted(primes):
        prefix.append(p)
        h *= Fraction(p, p - 1)
        if h > limit:
            return minimum, tuple(prefix), h, limit
    return None


def screen(state, trial_primes):
    ar = _arithmetic(state)
    # V22 validates the structural position of an OPEN marker without
    # requiring its node to survive the elementary input arithmetic.
    if ar.conflict:
        return "conflict", None, None, None
    support = {p for p, _ in state.exact} | state.present | {p for p in trial_primes if ar.d % p == 0}
    # On a perfect number, H(N)/2 is also the product of the corrections
    # (1-p**(-a-1))**(-1).  An exact prefix gives a second valid bound.
    lower = least_possible_prime(state.ban)
    limit = Fraction(8 * lower**2 + 9, 8 * lower**2)
    corrections = Fraction(1)
    correction = None
    for p, a in state.exact:
        power = p**(a + 1)
        corrections *= Fraction(power, power - 1)
        if corrections > limit:
            correction = True
            break
    return (None, zelinsky5(support, state.ban), correction,
            next((p for p, a in state.exact if a % 2 and (p + 1) % 165 == 0), None))


def scan(seed, cert, registry=None, trial=200):
    _, root = _seed(seed, registry)
    props = {"conflict": 0, "prop5": 0, "prop5Corrections": 0, "prop9": 0, "union": 0}
    first = {}
    trial_primes = _sieve(trial)
    scanned = 0

    def record(row, _depth, state):
        nonlocal scanned
        scanned += 1
        line = row + 1   # physical line number includes the tree header
        if not root.ban <= state.ban or not set(root.exact) <= set(state.exact):
            raise ValueError(f"lost inherited exact/banned premise at line {line}")
        conflict, h, correction, q = screen(state, trial_primes)
        props["prop5Corrections"] += bool(correction)
        if correction:
            first.setdefault("prop5Corrections", {"line": line, "exact": state.exact, "ban": sorted(state.ban)})
        props["conflict"] += bool(conflict)
        if h:
            props["prop5"] += 1
            lower, support, product, limit = h
            first.setdefault("prop5", {"line": line, "minimumLowerBound": lower, "support": support,
                                       "supportProduct": str(product), "limit": str(limit)})
        if q is not None:
            props["prop9"] += 1
            first.setdefault("prop9", {"line": line, "eulerPrime": q})
        props["union"] += bool(h or correction or q is not None)

    result = verify_summary(seed, cert, registry=registry, collect_open=False, open_selector=record)
    if scanned != result.open_leaves:
        raise ValueError("verifier did not stream the complete open-node list")
    return {"openNodes": result.open_leaves, "trial": trial, **props, "firstWitness": first}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", type=Path)
    parser.add_argument("tree", type=Path)
    parser.add_argument("--registry", type=Path)
    parser.add_argument("--trial", type=int, default=200)
    args = parser.parse_args()
    if not 2 <= args.trial <= 10_000:
        parser.error("trial must be between 2 and 10000")
    print(json.dumps(scan(_load(args.seed), _load(args.tree), load_registry(args.registry) if args.registry else None, args.trial),
                     sort_keys=True))


if __name__ == "__main__":
    main()
