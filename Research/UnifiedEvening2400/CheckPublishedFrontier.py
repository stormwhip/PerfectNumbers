"""Check published mainline projection against immutable predecessor and overlay."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def check():
    if not __debug__:
        raise RuntimeError("assertions required")
    old = read(ROOT / "Research/AstraFinalAfternoon2400/OpenFrontier.json")
    reg = read(HERE / "Results.json")
    actual = read(HERE / "OpenFrontier.json")
    remove = {tuple(r["key"]) for r in reg["newFullKeys"] if r["status"] == "VERIFIED_FULL"}
    assert len(remove) == len(reg["newFullKeys"]) == 2
    assert remove == {(19, 222), (19, 276)}
    remainder = {s: [k for k in ks if tuple(k) not in remove]
                 for s, ks in old["ShardRemainders"].items()}
    remainder = {s: ks for s, ks in remainder.items() if ks}
    reverse = {}
    for shard, keys in remainder.items():
        for p, e in keys:
            reverse.setdefault(f"{p},{e}", []).append(shard)
    assert set(old["ShardRemainders"]) - set(remainder) == set(reg["newClosedShards"])
    assert remainder == reg["projection"]["shardRemainders"] == actual["ShardRemainders"]
    assert reverse == actual["KeyToShards"]
    assert set(map(tuple, actual["NewFullKeys"])) == remove
    assert set(actual["NewClosedShards"]) == set(reg["newClosedShards"])
    assert actual["BaselineCommit"] == reg["frozenMain"]
    assert actual["RegisteredConditionalEntries"] == old["RegisteredConditionalEntries"]
    counts = (3072-len(remainder), len(remainder), len(reverse),
              sum(len(v) == 1 for v in remainder.values()))
    assert counts == (3033,39,48,31)
    assert counts == tuple(actual[k] for k in ("ClosedShards","OpenShards","DistinctKeys","SingletonShards"))
    assert actual["TotalShards"] == 3072 and actual["GlobalStatus"] == "INCOMPLETE_FRONTIER"
    for p, v in old["ByRoot"].items():
        rows = [k for s, ks in remainder.items() if s.startswith(f"P{p}_") for k in ks]
        n = sum(s.startswith(f"P{p}_") for s in remainder)
        assert actual["ByRoot"][p] == {"Closed": v["Closed"]+v["Open"]-n,
                                         "Open": n, "Keys": sorted({e for q,e in rows})}
    print("PASS published frontier: 3033 closed / 39 open / 48 keys / 31 singleton shards")

if __name__ == "__main__":
    check()
