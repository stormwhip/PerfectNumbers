"""Attach a cold-verified conditional carrier cut to eligible research rows.

This is not a V22/V23 terminal. It supplies a coupled constraint to downstream
models; no row closes merely because the constraint applies.
"""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

RULE = "p19-fixed-euler-joint-carrier-v1"
CHECKER = Path(__file__).resolve().parents[1] / "Verifier" / "VerifyJointCarrier.py"


def bind(rows):
    output = subprocess.run([sys.executable, "-I", "-S", "-B", str(CHECKER)],
                            check=True, capture_output=True, text=True)
    certificate = json.loads(output.stdout)
    if certificate["closed_states"] != 0:
        raise ValueError("carrier verifier must not register state closure")
    proof_scope = certificate["scope"]
    fixed = {(int(p), e) for p, e in certificate["fixed"]}
    target = certificate["fixed"][1][0]
    matched = []
    for row in rows:
        if row["status"] != "OPEN" or row["key"] != proof_scope["root"]:
            continue
        ar = row["arithmetic"]
        if (fixed <= {tuple(pair) for pair in ar.get("fixed_rows", ())}
                and (ar.get("bound_exponent") == 2400 or ar.get("bound") == str(10**2400))):
            matched.append(row["id"])
    return {"id": RULE, "status": "independently_verified_research_constraint",
            "scope": proof_scope, "binding": "exact prime powers plus 10^2400 bound",
            "constraint": {"population": "all prime divisors of Z that supply both 19 and T",
                           "Z": "sigma(T^18)/(19*42409)", "target": target, "sum_upper_bound": 1},
            "applicable_open_ids": sorted(set(matched)), "closed_ids": [],
            "checker_sha256": hashlib.sha256(CHECKER.read_bytes()).hexdigest(),
            "certificate": certificate}
