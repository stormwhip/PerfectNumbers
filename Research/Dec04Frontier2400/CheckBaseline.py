"""Recount the pinned research-frontier ledger; this is not a proof replay."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
LEDGER = ROOT / "StudyDec02/Key11x16/OpenFrontier.json"
EXPECTED_SHA256 = "9ce65bc5a35192add4e298705311a03403e65dc53106e82d757cd16f8580d7a8"
ROOT_TOTAL = {19: 287, 7: 412, 11: 341, 31: 253, 13: 325, 3: 676, 5: 481, 17: 297}


def strict_object(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError(f"duplicate JSON property: {k}")
        result[k] = v
    return result


def recount(data):
    if data["scope"] != "RESEARCH_FRONTIER":
        raise ValueError("incorrect ledger scope")
    reverse = defaultdict(list)
    counts_by_root = Counter()
    sizes = Counter()
    for sid, rows in data["ShardRemainders"].items():
        m = re.fullmatch(r"P([1-9][0-9]*)_I([0-9]{5})", sid)
        if not m or int(m[1]) not in ROOT_TOTAL or int(m[2]) >= ROOT_TOTAL[int(m[1])]:
            raise ValueError(f"unknown shard: {sid}")
        p = int(m[1])
        if not isinstance(rows, list) or not rows:
            raise ValueError(f"empty or malformed residual domain: {sid}")
        counts_by_root[p] += 1
        sizes[len(rows)] += 1
        local = set()
        for row in rows:
            if not isinstance(row, list) or len(row) != 2 or any(type(x) is not int for x in row):
                raise ValueError(f"incorrect exact key in {sid}: {row}")
            q, e = row
            if q != p or e <= 0 or (e % 2 and (e % 4 != 1 or p % 4 != 1)) or (q, e) in local:
                raise ValueError(f"illegal or duplicate exact key in {sid}: {row}")
            local.add((q, e))
            reverse[f"{q},{e}"].append(sid)
    expected_reverse = {k: sorted(v) for k, v in reverse.items()}
    if expected_reverse != {k: sorted(v) for k, v in data["KeyToShards"].items()}:
        raise ValueError("forward and reverse maps disagree")
    counts = dict(closed=sum(ROOT_TOTAL.values()) - sum(sizes.values()), open=sum(sizes.values()),
                  distinctKeys=len(reverse), singletonShards=sizes[1], shardKeyEdges=sum(k*v for k, v in sizes.items()))
    if counts != {k: data[k] for k in counts}:
        raise ValueError(f"inconsistent reported ledger aggregates: {counts}")
    by_root = {p: {"total": t, "open": counts_by_root[p], "closed": t-counts_by_root[p],
                   "distinctKeys": sum(k.startswith(f"{p},") for k in reverse)} for p, t in ROOT_TOTAL.items()}
    return {**counts, "byRoot": by_root}


def main():
    raw = LEDGER.read_bytes().replace(b'\r\n', b'\n')
    digest = sha256(raw).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f"frozen baseline digest mismatch: {digest}")
    result = recount(json.loads(raw, object_pairs_hook=strict_object))
    if (result["closed"], result["open"], result["distinctKeys"], result["singletonShards"],
        result["shardKeyEdges"]) != (3039, 33, 40, 27, 43):
        raise ValueError("this no longer matches the frozen Dec 04 main baseline")
    print(json.dumps({"ledgerSha256": sha256(raw.replace(b'\r\n', b'\n')).hexdigest(), **result}, indent=2))


if __name__ == "__main__":
    main()
