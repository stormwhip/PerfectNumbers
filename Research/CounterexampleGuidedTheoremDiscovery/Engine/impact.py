"""Fixed-cohort research metrics. Candidate applicability is not exclusion."""
from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction


def rational(value):
    return {"numerator": value.numerator, "denominator": value.denominator}


def summarize(cohorts, removed):
    per_key = {}
    ratios = []
    for key, ids in sorted(cohorts.items()):
        if not ids:
            continue
        count = len(set(ids) & removed)
        ratio = Fraction(count, len(ids))
        per_key[key] = {"sample": len(ids), "removed": count, "R_k": rational(ratio)}
        ratios.append(ratio)
    return {"by_key": per_key, "V": rational(sum(ratios, Fraction()) / len(ratios)) if ratios else None}


def key_name(row):
    return ",".join(map(str, row["key"]))


def has_returns(row):
    return bool((row.get("arithmetic") or {}).get("required_returns"))


def evaluate(rows, evidence, *, checked_exclusions=None, holdout=()):
    """Count only externally checked, named-rule exclusions for fixed sample IDs.

    All exported arithmetically specified open rows form the fixed sample. Counts
    may include nested scopes, so are never interpreted as a coverage measure.
    """
    cohorts = defaultdict(set)
    for row in rows:
        if row.get("status") == "OPEN" and has_returns(row):
            cohorts[key_name(row)].add(row["id"])
    sample = set().union(*cohorts.values())
    variants = {"original_open_snapshot": summarize(cohorts, set())}
    union = set()
    for rule, identifiers in sorted((checked_exclusions or {}).items()):
        ids = set(identifiers)
        if not ids <= sample:
            raise ValueError("exclusion outside the frozen arithmetic cohort")
        variants[rule] = summarize(cohorts, ids)
        union.update(ids)
    if checked_exclusions:
        variants["union_of_checked_rules"] = summarize(cohorts, union)
    candidate_counts = Counter(candidate.get("family", "unknown") for candidate in evidence["candidates"])
    held_keys = {",".join(map(str, key)) for key in holdout}
    split = {key: ("holdout" if key in held_keys else "training") for key in sorted(cohorts)}
    return {"sample_definition": "OPEN rows with explicit required_returns, equal weight by key",
            "split_by_arithmetic_key": split,
            "holdout_without_arithmetic_rows": sorted(held_keys - set(cohorts)),
            "coverage_claim": False, "new_complete_first_fibres": 0,
            "new_complete_keys": 0, "new_complete_shards": 0,
            "candidate_instances_by_family": dict(sorted(candidate_counts.items())),
            "candidate_exclusions_counted": 0, "variants": variants}
