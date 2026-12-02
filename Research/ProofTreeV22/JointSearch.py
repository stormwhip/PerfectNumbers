"""Bounded discovery of replayable V22 joint witnesses for a single exact seed.

Run this as a separate scouting step. No optimization result closes a query.
Each printed witness was evaluated by the independent integer verifier, and
contains all implied candidates left as OPEN unless there are none.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from BigPrime import load_registry
from Verify import JOINT_DEN, JOINT_MAX_GAP, _arithmetic, _joint, _joint_logs, _seed, _vp, verify_summary


def tail_mu(t, p, gap, eta):
    low = t + 1
    supplier = low + (1 - low) % (2*p)
    z = []
    for j in range(gap + 1):
        l, u = _joint_logs(low if j == 0 else supplier)
        den = max(2, p**j - 1) * l
        z.append((JOINT_DEN * (u + eta*j) + den - 1) // den)
    return max(z)


def find(seed, *, b=3, r=1000, t=3000, trials=256, seconds=5, registry=None):
    B, state = _seed(seed, registry=registry)
    ar = _arithmetic(state)
    if ar.conflict or ar.sigma > 2*ar.x or not state.euler or ar.x*ar.d > B:
        return None, 0
    targets = [(p, e - _vp(ar.sigma, p)[0]) for p, e in state.exact if not ((p - 1) & (p - 2))]
    budget_bits = (B//(ar.x*ar.d)).bit_length()
    attempts = 0
    start = monotonic()
    for step in (0, -1, 1, -2, 2, -3, 3, 4, 5):
        for p, gap in sorted(targets, key=lambda p_g: -p_g[1]):
            if not 1 <= gap <= JOINT_MAX_GAP:
                continue
            # Sample eta at varying scales around the amount needed to make
            # the discrete valuation gap comparable to log 2. For long
            # prefixes, probe smaller weights first via successive factors.
            for raw_eta in (10**10, 10**11, 10**9, 10**12, 10**8):
                eta = raw_eta * (2**step) if step >= 0 else raw_eta // (2**(-step))
                eta = min(10**13, eta)
                mass = max(tail_mu(t, p, gap, eta), 1)
                reference = max(b, min(t, budget_bits + b))
                l, u = _joint_logs(reference)
                anchor = max(mass, (JOINT_DEN*u + 2*l-1)//(2*l))
                for mu in dict.fromkeys((mass, anchor, 2*mass, 4*mass, 8*mass, 2*anchor)):
                    if mu >= 2**32:
                        continue
                    for tau in (mu, 0, mu//2):
                        if attempts >= trials or monotonic()-start > seconds:
                            return None, attempts
                        attempts += 1
                        try:
                            children = list(_joint(state, ar, b, r, t, p, mu, eta, tau, B))
                        except ValueError:
                            continue
                        op = f"joint {b} {r} {t} {p} {mu} {eta} {tau}"
                        cert = f"V22CERT1\n{op}\n" + "open\n"*len(children)
                        result = verify_summary(seed, cert, registry=registry, collect_open=False)
                        if result.open_leaves != len(children):
                            raise RuntimeError("joint candidate replay disagreed")
                        return (cert, len(children)), attempts
    return None, attempts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", type=Path)
    parser.add_argument("--registry", type=Path)
    parser.add_argument("--cutoff", type=int, default=3)
    parser.add_argument("--rough", type=int, default=1000)
    parser.add_argument("--limit", type=int, default=3000)
    parser.add_argument("--trials", type=int, default=256)
    parser.add_argument("--seconds", type=float, default=5)
    args = parser.parse_args()
    if not 3 <= args.cutoff <= args.limit <= 200000 or not 2 <= args.rough <= 200000:
        parser.error("unsupported cutoff/roughness")
    if not 1 <= args.trials <= 4096 or not 0 < args.seconds <= 300:
        parser.error("invalid discovery budget")
    registry = load_registry(args.registry) if args.registry else None
    seed = args.seed.read_text(encoding="ascii")
    found, n = find(seed, b=args.cutoff, r=args.rough, t=args.limit, trials=args.trials,
                    seconds=args.seconds, registry=registry)
    print(json.dumps({"attempts": n, "witness": None if found is None else found[0],
                      "children": None if found is None else found[1]}))


if __name__ == "__main__":
    main()
