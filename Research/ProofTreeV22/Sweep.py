"""Select a reproducible bounded subset of the pinned V22 research queue.

Rank conditional residual cells and first fibers by an exact remaining mass
proxy: bit length of floor(10^2400/(X*D)). This is scheduling only. Results
already verified in this packet are skipped unless --include-proved is used.
Feed emitted IDs to Run.py for multi-worker search and verification.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from BigPrime import load_registry
from Frontier import open_queries
from Overlap import historical_first_fibers
from Verify import _arithmetic, _seed


def queue(prefixes=(), registry=None, include_proved=False):
    delivered = json.loads((HERE / "Results.json").read_bytes())
    completed = {item["query"] for scope in ("proved_cells", "proved_q46_cells", "proved_first_fibers", "proved_high_euler_pairs")
                 for item in delivered.get(scope, [])}
    if not include_proved:
        completed |= historical_first_fibers()
    for name, q in open_queries().items():
        if prefixes and not any(name.startswith(p) for p in prefixes):
            continue
        if q.scope not in ("first-fiber", "residual-cell", "residual-prefix", "euler-pair"):
            continue
        if not include_proved and name in completed:
            continue
        if not q.supported and (registry is None or any(not registry(p) for p, _ in q.rows)):
            continue
        bound, st = _seed(q.seed(registry=registry), registry=registry)
        raw = _arithmetic(st)
        yield (bound // (raw.x * raw.d)).bit_length(), name


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prefix", action="append", default=[])
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--registry", type=Path)
    p.add_argument("--include-proved", action="store_true")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    if not 1 <= a.limit <= 5000:
        p.error("limit outside 1..5000")
    registry = load_registry(a.registry) if a.registry else None
    for bits, name in sorted(queue(a.prefix, registry, a.include_proved))[:a.limit]:
        print(json.dumps({"id": name, "quotient_bits": bits}) if a.json else name)


if __name__ == "__main__":
    main()
