"""Summarize normalized frontier evidence without promoting local proof status."""

from collections import Counter, defaultdict


def _key(value):
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError(f"invalid frontier key: {value!r}")
    if any(type(item) is not int or item <= 0 for item in value):
        raise ValueError(f"invalid frontier key: {value!r}")
    return tuple(value)


def _count(value):
    if type(value) is not int or value < 0:
        raise ValueError(f"not a nonnegative count: {value!r}")
    return value


def _deduplicate(entries, name):
    """Avoid counting the same evidence twice; reject inconsistent copies."""
    unique = {}
    for entry in entries:
        identifier = entry["id"]
        if identifier in unique and unique[identifier] != entry:
            raise ValueError(f"conflicting {name} evidence: {identifier}")
        unique[identifier] = entry
    return [unique[k] for k in sorted(unique)]


def analyze(rows: list[dict]) -> dict:
    """Analyze supplied rows, not the mathematical validity of their proofs.

    Only OPEN ``scope=key`` rows constitute the formal open incidence graph;
    ``arithmetic.shards`` holds their formal shard IDs. Other statuses are
    relative to their own scopes. Audit denominators and terminal-tag censuses
    are reported per evidence ID, never pooled across scopes or methods.
    """
    open_keys = set()
    formal_keys = set()
    shard_keys = defaultdict(set)
    key_shards = defaultdict(set)
    local = defaultdict(list)
    declared_totals = set()
    seen = {}
    audits, censuses = [], []

    for row in rows:
        key = _key(row["key"])
        row_id = (key, row["id"])
        if row_id in seen:
            if row != seen[row_id]:
                raise ValueError(f"conflicting frontier row: {row_id}")
            continue
        seen[row_id] = row
        scope, status = row["scope"], row["status"]
        arith = row["arithmetic"]
        if scope == "key":
            if key in formal_keys or status not in {"OPEN", "CLOSED"}:
                raise ValueError(f"invalid or duplicate formal key row: {key}")
            formal_keys.add(key)
            if status == "OPEN":
                open_keys.add(key)
                shards = arith["shards"]
                if (not isinstance(shards, (list, tuple)) or not shards or
                        any(not isinstance(shard, str) or not shard for shard in shards)):
                    raise ValueError(f"invalid formal shards for {key}")
                for shard in shards:
                    shard_keys[shard].add(key)
                    key_shards[key].add(shard)
            if "ledger_totals" in arith:
                totals = arith["ledger_totals"]
                declared_totals.add((_count(totals["total_shards"]), _count(totals["closed_shards"])))
        else:
            local[key].append(row)
        for audit in arith.get("rule_audits", []):
            tested, excluded = _count(audit["tested"]), _count(audit["excluded"])
            if excluded > tested:
                raise ValueError(f"excluded exceeds tested: {audit['id']}")
            audits.append({**audit, "not_excluded": tested - excluded})
        for census in arith.get("rule_census", []):
            tags = {tag: _count(n) for tag, n in sorted(census["terminal_counts"].items())}
            n_open = _count(census["open_terminals"])
            if any(tag.casefold() == "open" for tag in tags):
                raise ValueError(f"open terminals must be counted separately: {census['id']}")
            censuses.append({**census, "terminal_counts": tags,
                             "closed_terminals": sum(tags.values()),
                             "total_terminals": sum(tags.values()) + n_open})

    formal = {
        "open_shards": len(shard_keys),
        "distinct_keys": len(open_keys),
        "singleton_shards": sum(len(keys) == 1 for keys in shard_keys.values()),
        "shard_key_edges": sum(map(len, shard_keys.values())),
        "keys_by_root": dict(sorted(Counter(str(p) for p, _ in open_keys).items(), key=lambda kv: int(kv[0]))),
        "shard_degree_histogram": {str(n): c for n, c in sorted(Counter(map(len, shard_keys.values())).items())},
    }
    if declared_totals:
        if len(declared_totals) != 1:
            raise ValueError("conflicting formal ledger totals")
        total, closed = declared_totals.pop()
        if total - closed != len(shard_keys):
            raise ValueError("formal ledger totals disagree with open shard incidence")
        formal.update(total_shards=total, closed_shards=closed)

    details = []
    for key in sorted(open_keys):
        scoped = sorted(local.get(key, []), key=lambda row: (row["scope"], row["id"]))
        counts = defaultdict(Counter)
        evidence = defaultdict(set)
        support_counts = Counter()
        target_rows = Counter()
        euler_counts = Counter()
        scoped_domains = []
        obligations = 0
        for row in scoped:
            scope, status = row["scope"], row["status"]
            counts[scope][status] += 1
            if row.get("source"):
                evidence[scope].add(row["source"])
            arith = row["arithmetic"]
            if scope in {"ordered_child", "euler_projection"}:
                fields = {
                    "ordered_child": ("owner", "remaining_exponents", "tested_exponents", "excluded_exponents"),
                    "euler_projection": ("positive_coordinates", "axis_origin_coordinates", "euler_exponent",
                                         "q_lower_exclusive", "q_upper_exclusive"),
                }[scope]
                scoped_domains.append({"id": row["id"], "scope": scope, "status": status,
                                       "source": row.get("source"),
                                       **{name: arith[name] for name in fields if name in arith}})
            if scope != "obligation" or status != "OPEN" or "required_returns" not in arith:
                continue
            # The distribution is over recorded rows, not disjoint solution sets.
            targets = {int(p) for p, needed in arith["required_returns"] if int(needed) > 0}
            obligations += 1
            target_rows.update(targets)
            support_counts[len(targets)] += 1
            euler = ("unspecified" if "euler_fixed" not in arith else
                     "not_fixed" if arith["euler_fixed"] is None else "fixed")
            euler_counts[euler] += 1
        shards = sorted(key_shards[key])
        details.append({
            "key": list(key),
            "shards": shards,
            "singleton_shards_if_key_proved": [s for s in shards if shard_keys[s] == {key}],
            "has_open_local_rows": any(row["status"] == "OPEN" for row in scoped),
            "scope_status_counts": {scope: dict(sorted(counts[scope].items())) for scope in sorted(counts)},
            "scope_sources": {scope: sorted(values) for scope, values in sorted(evidence.items())},
            "scoped_domains": scoped_domains,
            "return_obligations": {
                "recorded_rows": obligations,
                "demanded_target_count_histogram": {str(n): c for n, c in sorted(support_counts.items())},
                "most_frequent_targets": [
                    {"prime": str(p), "recorded_rows": n}
                    for p, n in sorted(target_rows.items(), key=lambda kv: (-kv[1], kv[0]))[:10]
                ],
                "euler_status_counts": dict(sorted(euler_counts.items())),
            },
        })

    return {
        "formal": formal,
        "key_bottlenecks": details,
        "rule_audits": _deduplicate(audits, "rule audit"),
        "rule_censuses": _deduplicate(censuses, "terminal census"),
    }
