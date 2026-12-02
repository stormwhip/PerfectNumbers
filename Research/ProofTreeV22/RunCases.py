"""Auditable local batch plans for pinned scopes, without proof-evidence trust.

A plan supplies query IDs and optional command settings. Outputs, exact verification,
CPU record and resume are implemented by the normal Run CLI. This wrapper derives
rough mass order using the same ledger and refuses reserved or unknown scopes.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Run import main as run_main
from BigPrime import load_registry
from Sweep import queue


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--prefix", action="append", default=[])
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--registry", type=Path)
    p.add_argument("--plan-only", action="store_true")
    options, rest = p.parse_known_args()
    if options.limit < 1 or options.limit > 500:
        p.error("queue limit must be between 1 and 500")
    reg = load_registry(options.registry) if options.registry else None
    picked = sorted(queue(options.prefix, reg))[:options.limit]
    if options.plan_only:
        print(json.dumps([{"id": k, "headroom_bits": b} for b, k in picked], indent=2))
        return
    if not picked:
        raise SystemExit("no eligible ledger scopes")
    if options.registry:
        rest += ["--registry", str(options.registry)]
    sys.argv = [str(HERE / "Run.py"), *rest, *(key for _, key in picked)]
    run_main()


if __name__ == "__main__":
    main()
