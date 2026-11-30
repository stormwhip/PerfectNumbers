"""Recompute the one-key ledger delta from the frozen predecessor."""
import argparse
import json
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASELINE = "3ad50fccfbde203c8b96aaf2007586482fcd8f85"
BASE_HASH = "f04e8b79c27227a037cf3c847eb378af978f53fad4620e36ee6eb4ec6334e36e"
KEY = [19, 358]
SHARD = "P19_I00070"


def projection():
    data = (HERE.parent / "UnifiedEvening2400/OpenFrontier.json").read_bytes()
    assert sha256(data).hexdigest() == BASE_HASH
    old = json.loads(data)
    remainders = old["ShardRemainders"]
    assert remainders[SHARD] == [KEY]
    reduced = {shard: [key for key in keys if key != KEY]
               for shard, keys in remainders.items()}
    reduced = {shard: keys for shard, keys in reduced.items() if keys}
    assert remainders.keys() - reduced.keys() == {SHARD}
    reverse = {}
    for shard, keys in reduced.items():
        for p, e in keys:
            reverse.setdefault(f"{p},{e}", []).append(shard)
    assert old["KeyToShards"].keys() - reverse.keys() == {"19,358"}
    by_root = {}
    for p, entry in old["ByRoot"].items():
        root_rows = [keys for shard, keys in reduced.items() if shard.startswith(f"P{p}_")]
        by_root[p] = {
            "Closed": entry["Closed"] + entry["Open"] - len(root_rows),
            "Open": len(root_rows),
            "Keys": sorted({e for keys in root_rows for q, e in keys if q == int(p)}),
        }
    summary = {
        "ClosedShards": old["TotalShards"] - len(reduced),
        "OpenShards": len(reduced),
        "DistinctKeys": len(reverse),
        "SingletonShards": sum(len(keys) == 1 for keys in reduced.values()),
    }
    assert tuple(summary.values()) == (3034, 38, 47, 30)
    return {
        **old, **summary, "BaselineCommit": BASELINE,
        "NewFullKeys": [KEY], "NewClosedShards": [SHARD],
        "ConditionalOverlay": "../UnifiedEvening2400/Results.json#methodScopedResults",
        "ByRoot": by_root, "ShardRemainders": reduced, "KeyToShards": reverse,
    }


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("assertion-enabled Python required")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate the checked-in snapshot")
    args = parser.parse_args()
    expected = projection()
    path = HERE / "OpenFrontier.json"
    if args.write:
        path.write_text(json.dumps(expected, indent=2) + "\n", encoding="utf-8")
    assert json.loads(path.read_bytes()) == expected
    print("PASS projection: P19_I00070 closed; 3034 / 3072, 38 open, 47 keys, 30 singleton shards")
