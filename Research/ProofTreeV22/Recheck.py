"""Cold replay of the delivered certificates against pinned frontier queries."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from BigPrime import _historical_q46, load_registry
from Frontier import BASE, REPO, open_queries
from Overlap import overlaps
from Verify import verify_summary


def main():
    data = json.loads((HERE / "Results.json").read_bytes())
    if data["base"] != BASE:
        raise ValueError("wrong frontier baseline")
    queries = open_queries()
    items = data["proved_cells"]
    fibers = data.get("proved_first_fibers", [])
    nineteen = data.get("proved_q46_cells", [])
    euler_pairs = data.get("proved_high_euler_pairs", [])
    all_items = items + fibers + nineteen + euler_pairs
    if len({x["query"] for x in all_items}) != len(all_items):
        raise ValueError("duplicate proof coverage")
    fresh = {name for name, entry in queries.items()
             if name.startswith("7x12.new7.") and entry.scope == "residual-cell"}
    if not {x["query"] for x in items} <= fresh or data["source_residual_cells_after"] != len(fresh) - len(items):
        raise ValueError("residual-ledger mismatch")
    q46_base = {name for name, entry in queries.items()
                if name.startswith("19x46.q10.") and entry.scope == "residual-cell"}
    if (not {x["query"] for x in nineteen} <= q46_base
            or data.get("q46_residual_cells_after", len(q46_base)) != len(q46_base) - len(nineteen)):
        raise ValueError("q46 residual-ledger mismatch")
    q46_registry = (_historical_q46(REPO / "Research/Night2400/C11/DeepLeaves.json.gz")[0]
                    if nineteen else None)
    euler_registry = (load_registry(HERE / "Certificates/E36Primes.json") if euler_pairs else None)
    for height in (102, 108):
        prefix = f"3x6.B2-{height}."
        pairs = {name: q.rows[-1][1] for name, q in queries.items()
                 if q.scope == "euler-pair" and name.startswith(prefix)}
        closed = {x["query"] for x in euler_pairs if x["query"].startswith(prefix)}
        remaining = set(pairs) - closed
        if euler_pairs and (not closed <= pairs.keys() or data["high_euler_pair_summary"][str(height)] != {
                "prior": len(pairs), "remaining": sorted(remaining),
                "alpha_ceiling": max([225, *(pairs[q] for q in remaining)])}):
            raise ValueError("high Euler pair residual mismatch")
    fiber_counts: dict[str, int] = {}
    for item, scope, registry, cell_count in (
            [(x, "residual-cell", None, len(fresh)) for x in items]
            + [(x, "residual-cell", q46_registry, len(q46_base)) for x in nineteen]
            + [(x, "first-fiber", None, 0) for x in fibers]
            + [(x, "euler-pair", euler_registry, 0) for x in euler_pairs]):
        name = item["query"]
        query = queries[name]
        if query.scope != scope:
            raise ValueError("unexpected claim scope")
        if scope == "first-fiber":
            key = f"{query.key[0]}x{query.key[1]}"
            fiber_counts[key] = fiber_counts.get(key, 0) + 1
        seed = (HERE / "Certificates" / item["seed"]).read_text(encoding="ascii")
        proof = (HERE / "Certificates" / item["proof"]).read_text(encoding="ascii")
        if seed != query.seed(registry=registry) or sha256(proof.encode("ascii")).hexdigest() != item["proof_sha256"]:
            raise ValueError(f"scope or proof hash mismatch: {name}")
        t = perf_counter()
        replay = verify_summary(seed, proof, registry=registry, collect_open=False)
        if (not replay.proved or sum(replay.operators.values()) != item["nodes"]
                or replay.closed_leaves != item["leaves"]
                or (scope == "residual-cell" and item["source_residual_cells_before"] != cell_count)):
            raise ValueError(f"incomplete replay: {name}")
        print(f"PROVED {name}; {item['nodes']} nodes; {perf_counter()-t:.4f}s")
    fiber_remaining = {key: sum(1 for name, q in queries.items()
                                if name.startswith(key + ".") and q.scope == "first-fiber") - count
                       for key, count in fiber_counts.items()}
    if (fiber_remaining != data.get("first_fibers_remaining", {})
            or data["proved_first_fibers_against_pinned_frontier"] != len(fibers)):
        raise ValueError("first-fiber ledger mismatch")
    old, other = overlaps(fibers)
    if len(old) != data["first_fibers_already_published"] or len(other) != data["first_fibers_novel_after_historical_overlap"]:
        raise ValueError("later first-fiber overlap accounting mismatch")
    print(f"PASS {len(items)} seven-root cells, {len(nineteen)} nineteen-root cells; "
          f"{len(euler_pairs)} high Euler pairs, "
          f"{len(fibers)} complete first fibers ({len(old)} already in later historical ledger); no whole key or shard claimed")


if __name__ == "__main__":
    main()
