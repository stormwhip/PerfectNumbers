"""Bind independently replayed x2 Euler return exclusions to exact rows."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

RULE = "p19-x2-fixed-euler-return"
CHECKER = Path(__file__).resolve().parents[1] / "Verifier" / "VerifyEulerReturn.py"


def bind(rows):
    command = [sys.executable, "-I", "-S", "-B", str(CHECKER)]
    cert = json.loads(subprocess.run(command, text=True, capture_output=True, check=True).stdout)
    if cert["bound"] != "10^2400" or cert["whole_keys_closed"] or cert["whole_shards_closed"]:
        raise ValueError("unexpected certificate scope")
    cases = [set((int(p), e) for p, e in case["fixed_rows"]) for case in cert["closed_cases"]]
    owner, prefix = cert["secondary_owner"], cert["scope_prefix"]
    heights = cert["closed_heights"]
    if len(cases) != len(heights) or len(set(heights)) != len(cases):
        raise ValueError("unexpected certificate case list")
    matches = []
    for row in rows:
        if row["status"] != "OPEN" or row["key"] != cert["key"]:
            continue
        ar = row["arithmetic"]
        if not (ar.get("bound_exponent") == 2400 or ar.get("bound") == str(10**2400)):
            continue
        fixed = {tuple(pair) for pair in ar.get("fixed_rows", ())}
        for case, h in zip(cases, heights):
            if (owner, h) not in case:
                raise ValueError("wrong exponent in case")
            if case <= fixed:
                matches.append({"id": row["id"], "h": h, "input_only": h != 4,
                                "whole_exponent_scope": row.get("coordinates") == [*prefix, owner, h]})
    return {"id": RULE, "status": "independently_verified_research_exclusion",
            "checker_sha256": hashlib.sha256(CHECKER.read_bytes()).hexdigest(), "certificate": cert,
            "matched_open_rows": sorted(matches, key=lambda m: m["id"])}
