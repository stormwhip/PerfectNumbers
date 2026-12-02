"""Rebuild roadblock complements and compare count and knapsack cutoffs.

These are forced-support statements, not exclusions of the parent query.
The program tests every integer cutoff up to each first positive witness by
bisection on the monotone relaxations; each final witness is replayed through
its full ordered open child list. It does not call the archive prototype.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from time import process_time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Frontier import BASE, open_queries
from Verify import _arithmetic, _knapsack, _road, _seed, verify_summary


def check(seed, r, t):
    B, root = _seed(seed)
    state = _arithmetic(root)
    if state.conflict:
        raise ValueError("comparison query has a direct contradiction")

    def solve(name):
        def witness(b):
            try:
                return list(_road(root, state, b, r, B) if name == "road" else
                            _knapsack(root, state, b, r, t, B))
            except ValueError:
                return None
        t0 = process_time()
        high = t
        if witness(high) is None:
            return {"cutoff": None, "candidates": None, "cpu_s": process_time() - t0}
        lo = 3
        while lo < high:
            b = (lo + high) // 2
            if witness(b) is None:
                lo = b + 1
            else:
                high = b
        children = witness(lo)
        node = f"road {lo} {r}" if name == "road" else f"knapsack {lo} {r} {t}"
        summary = verify_summary(seed, f"V22CERT1\n{node}\n" + "open\n" * len(children))
        if tuple(children) != summary.open_queries:
            raise RuntimeError("covered states mismatch")
        return {"cutoff": lo, "candidates": [next(iter(q.present - root.present)) for q in children],
                "cpu_s": process_time() - t0}

    return {name: solve(name) for name in ("road", "knapsack")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trial", type=int, choices=range(2, 200001), default=20000, metavar="[2..200000]")
    parser.add_argument("--limit", type=int, choices=range(3, 200001), default=5000, metavar="[3..200000]")
    a = parser.parse_args()
    q = open_queries()
    # Ochem–Rao Figure 1 uses the first root 127, no predecessor bans, and 10^1500.
    cases = {"OR-Figure1-127x192": "V22SEED1\nbound 1500\nexact 127 192\n",
             "31x268.f102": q["31x268.f102"].seed()}
    print(json.dumps({"baseline": BASE, "trial": a.trial, "limit": a.limit,
                      "cases": {i: check(s, a.trial, a.limit) for i, s in cases.items()}}, indent=2))


if __name__ == "__main__":
    main()
