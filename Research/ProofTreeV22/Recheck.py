"""Cold replay of the delivered certificates against pinned frontier queries."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Frontier import BASE, open_queries
from Overlap import overlaps
from Verify import verify_summary


def main():
    data = json.loads((HERE / "Results.json").read_bytes())
    if data["base"] != BASE:
        raise ValueError("wrong frontier baseline")
    queries = open_queries()
    items = data["proved_cells"]
    fibers = data.get("proved_first_fibers", [])
    if len({x["query"] for x in items + fibers}) != len(items) + len(fibers):
        raise ValueError("duplicate proof coverage")
    fresh = {name for name, entry in queries.items()
             if name.startswith("7x12.new7.") and entry.scope == "residual-cell"}
    if not {x["query"] for x in items} <= fresh or data["source_residual_cells_after"] != len(fresh) - len(items):
        raise ValueError("residual-ledger mismatch")
    fiber_counts: dict[str, int] = {}
    for item, scope in [(x, "residual-cell") for x in items] + [(x, "first-fiber") for x in fibers]:
        name = item["query"]
        query = queries[name]
        if query.scope != scope:
            raise ValueError("unexpected claim scope")
        if scope == "first-fiber":
            key = f"{query.key[0]}x{query.key[1]}"
            fiber_counts[key] = fiber_counts.get(key, 0) + 1
        seed = (HERE / "Certificates" / item["seed"]).read_text(encoding="ascii")
        proof = (HERE / "Certificates" / item["proof"]).read_text(encoding="ascii")
        if seed != query.seed() or sha256(proof.encode("ascii")).hexdigest() != item["proof_sha256"]:
            raise ValueError(f"scope or proof hash mismatch: {name}")
        t = perf_counter()
        replay = verify_summary(seed, proof, collect_open=False)
        if (not replay.proved or sum(replay.operators.values()) != item["nodes"]
                or replay.closed_leaves != item["leaves"]
                or (scope == "residual-cell" and item["source_residual_cells_before"] != len(fresh))):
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
    print(f"PASS {len(items)} residual cells, {len(fibers)} complete first fibers ({len(old)} already in later historical ledger); no whole key or shard claimed")


if __name__ == "__main__":
    main()
