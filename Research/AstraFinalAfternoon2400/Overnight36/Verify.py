"""Single-entry verifier for the (3,6) overnight triage.

Runs the three independent modules from frozen inputs and writes
Certificate.json with the exact remaining domain, branch data, evidence gaps
and the witness-family obstruction.

Run from anywhere:
    python -I -S -B -X int_max_str_digits=0 Verify.py

Exit 0 means every exact assertion in Reconstruct.py, EvidenceAudit.py and
Obstruction.py held.  No network, no third-party module.
"""
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import Reconstruct
import EvidenceAudit
import Obstruction
import Replay


def hfile(p):
    return sha256(Path(p).read_bytes()).hexdigest()


def main():
    print("== Reconstruct.py ==", flush=True)
    rec = Reconstruct.main()
    print("== EvidenceAudit.py ==", flush=True)
    ev = EvidenceAudit.main()
    print("== Obstruction.py ==", flush=True)
    obs = Obstruction.main()
    print("== Replay.py (prior verifiers) ==", flush=True)
    rep = Replay.main()

    cert = {
        "claim": "canonical key (3,6): independent reconstruction of the exact "
                 "remaining domain, evidence audit and precise obstruction",
        "scope": "no branch, exact key or shard is closed; frontier unchanged",
        "frozen_inputs": rec["frozen_sha256"],
        "scripts": {
            "Reconstruct.py": hfile(HERE / "Reconstruct.py"),
            "EvidenceAudit.py": hfile(HERE / "EvidenceAudit.py"),
            "Obstruction.py": hfile(HERE / "Obstruction.py"),
            "Replay.py": hfile(HERE / "Replay.py"),
            "Verify.py": hfile(HERE / "Verify.py"),
        },
        "base_arithmetic": rec["base"],
        "remaining_domain": rec["domain"],
        "branches": rec["branches"],
        "frozen_euler_and_trade": rec["frozen_euler_and_trade"],
        "evidence_audit": {
            "missing_citations": ev["E1"]["missing"],
            "closed_first_packets": ev["E2"],
            "frozen_astra_state": ev["E3"],
            "residuals": ev["E4"],
            "covering_reductions": ev["E5"]["covering_reductions"],
        },
        "prior_verifier_replay": rep,
        "obstruction": {
            "witness_family": obs["W1"],
            "exact_Phi37": obs["W2"],
            "branch_status": obs["W3"],
            "statement": obs["W4"],
        },
        "conclusion": (
            "PARTIAL / blocked for full closure. The exact remaining domain is "
            "v_1093 in {2,156,256}; under 2: v_398581 in {102,108,150}; under "
            "156: v_2035349=46. Branches B2-102 and B2-108 have no committed "
            "covering reduction; B2-150 and B156 only force an unenumerated new "
            "high base z<=10^8 with free exponent; B256 has only conditional "
            "trade bounds. For every candidate z the exponent e=36 (or any "
            "e=l-1 with prime l>31) passes every local test, so banned-factor "
            "and square-row chains cannot close any branch."),
    }
    out = HERE / "Certificate.json"
    out.write_text(json.dumps(cert, indent=1, sort_keys=True), encoding="utf-8")
    print(f"WROTE {out.name} sha256={hfile(out)}", flush=True)
    print("VERIFY PASS")


if __name__ == "__main__":
    main()
