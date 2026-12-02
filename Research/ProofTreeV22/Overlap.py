"""Reconcile independently replayed V22 scopes with the separate later ledger.

Input digests (LF-normalized) bind the exact published accounting projection.
This script does not replace either proof checker; it prevents duplicate credit.
"""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
HISTORY = HERE.parent / "UnifiedEvening2400/Matrix/EulerOdd/Net.json"
HISTORY_SHA256 = "a0e1578df06d8b92b67793cb7b243fefcf1153605d6f619047270d65f2ec664a"


def historical_first_fibers():
    raw = HISTORY.read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != HISTORY_SHA256:
        raise ValueError("later historical accounting snapshot changed")
    hist = json.loads(raw)
    return {f'{k.replace(":", "x")}.f{f}' for k, record in hist.items()
            for label in ("odd", "even", "odd_surplus", "odd_child") for f in record.get(label, ())}


def overlaps(rows):
    earlier = historical_first_fibers()
    ours = {v["query"] for v in rows}
    return sorted(ours & earlier), sorted(ours - earlier)


def main():
    source = json.loads((HERE / "Results.json").read_bytes())
    overlap, other = overlaps(source["proved_first_fibers"])
    print(json.dumps({"pinned_v22_proofs": len(overlap) + len(other), "already_listed_later": overlap,
                      "outside_later_list": other}, indent=2))


if __name__ == "__main__":
    main()
