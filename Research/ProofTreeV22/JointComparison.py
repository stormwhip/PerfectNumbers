"""Reproduce a joint-dual vs rational/knapsack cutoff on real (3,12):A.

Every reported child has an explicit OPEN proof node. No query closure is
inferred. The joint parameters are fixed discovery witnesses, not optimized
claims. The small positive valuation multiplier is not necessary for these
particular reductions; they do not demonstrate a real valuation-only gain.
"""
from __future__ import annotations
import json
from pathlib import Path
import sys
from time import process_time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from CompareRoad import check
from Frontier import open_queries
from Verify import _arithmetic, _joint, _seed, verify_summary


def main():
    seed = open_queries()["3x12.A"].seed()
    bound, root = _seed(seed)
    ar = _arithmetic(root)
    output = []
    for r, b, weight, anon, expected, signed in (
        (1000, 840, 500, 500, 139, (684, 600, 600, 117)),
        (20000, 264, 750, 46, 49, (228, 500, 40, 42)),
    ):
        t, p, eta = 10000, 3, 1
        baseline = check(seed, r, t)
        started = process_time()
        kids = list(_joint(root, ar, b, r, t, p, weight, eta, anon, bound))
        node = f"joint {b} {r} {t} {p} {weight} {eta} {anon}"
        proof = f"V22CERT1\n{node}\n" + "open\n"*len(kids)
        replay = verify_summary(seed, proof)
        if len(kids) != expected or tuple(kids) != replay.open_queries:
            raise RuntimeError("joint cutoff or partition changed")
        rec = {"rough": r, "horizon": t, "joint": {"witness": node,
               "children": len(kids), "cpu_s": process_time() - started},
               "baseline": {n: {"cutoff": z["cutoff"], "children": len(z["candidates"]), "cpu_s": z["cpu_s"]}
                            for n, z in baseline.items()}}
        sb, sw, sa, scount = signed
        snode = f"joint-exact {sb} {r} {t} {p} {sw} -330000000 {sa}"
        start = process_time()
        signed_replay = verify_summary(seed, f"V22CERT1\n{snode}\n" + "open\n"*scount)
        if signed_replay.open_leaves != scount:
            raise RuntimeError("signed cutoff partition changed")
        rec["signed"] = {"witness": snode, "children": scount, "cpu_s": process_time() - start}
        output.append(rec)
    print(json.dumps({"query": "3x12.A", "comparison": output}, indent=2))


if __name__ == "__main__":
    main()
