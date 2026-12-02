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
from Verify import verify_summary


def main():
    data = json.loads((HERE / "Results.json").read_bytes())
    if data["base"] != BASE:
        raise ValueError("wrong frontier baseline")
    queries = open_queries()
    items = data["proved_cells"]
    if len({x["query"] for x in items}) != len(items):
        raise ValueError("duplicate proof coverage")
    for item in items:
        name = item["query"]
        query = queries[name]
        if query.scope != "residual-cell":
            raise ValueError("unexpected claim scope")
        seed = (HERE / "Certificates" / item["seed"]).read_text(encoding="ascii")
        proof = (HERE / "Certificates" / item["proof"]).read_text(encoding="ascii")
        if seed != query.seed() or sha256(proof.encode("ascii")).hexdigest() != item["proof_sha256"]:
            raise ValueError(f"scope or proof hash mismatch: {name}")
        t = perf_counter()
        replay = verify_summary(seed, proof, collect_open=False)
        if not replay.proved or sum(replay.operators.values()) != item["nodes"]:
            raise ValueError(f"incomplete replay: {name}")
        print(f"PROVED {name}; {item['nodes']} nodes; {perf_counter()-t:.4f}s")
    print(f"PASS {len(items)} residual cells; no first fiber, whole key, or shard claimed")


if __name__ == "__main__":
    main()
