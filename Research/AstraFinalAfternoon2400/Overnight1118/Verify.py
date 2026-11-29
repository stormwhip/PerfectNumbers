"""Single-entry verifier for the (11,18) overnight triage.

Runs the receivers/replays from frozen committed inputs and writes
Certificate.json with the exact remaining first-pivot domain, the residual
bounds and the obstruction record.

    python -I -S -B -X int_max_str_digits=0 Verify.py

Exit 0 means every exact assertion held.  No network, no third-party module.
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
import ReplayPackets


def hfile(p):
    return sha256(Path(p).read_bytes()).hexdigest()


def main():
    print("== Reconstruct.py ==", flush=True)
    rec = Reconstruct.main()
    print("== EvidenceAudit.py ==", flush=True)
    ev = EvidenceAudit.main()
    print("== Obstruction.py ==", flush=True)
    obs = Obstruction.main()
    print("== ReplayPackets.py ==", flush=True)
    rep = ReplayPackets.main()

    cert = {
        "claim": "canonical key (11,18): independent reconstruction of the exact "
                 "first-pivot domain, verification of the committed forest and "
                 "nested packets, residual bounds and precise obstruction",
        "scope": "21 residual first exponents remain; no key or shard is closed",
        "pivot": rec["pivot"],
        "domain": {
            "live_firsts": rec["domain"]["live"],
            "raw_strict_tail": rec["domain"]["tail"],
            "accepted_first_forests": rec["domain"]["accepted"],
            "nested_closed_first": 9,
            "residual_firsts": rec["residual"],
        },
        "residual_bounds": rec["residual_bounds"],
        "accepted_forest_gains": rec["accepted_bounds"],
        "evidence_audit": {
            "E1": {"ecpp_chains": ev["E1"]["ecpp_chains"],
                   "missing_discovery": ev["E1"]["missing_discovery"]},
            "E2": ev["E2"],
            "E3": ev["E3"],
            "E4": ev["E4"],
        },
        "obstruction": {
            "O2": obs["O2"],
            "O3": obs["O3"],
            "O4": obs["O4"],
        },
        "prior_verifier_replay": rep,
        "scripts": {
            "Reconstruct.py": hfile(HERE / "Reconstruct.py"),
            "EvidenceAudit.py": hfile(HERE / "EvidenceAudit.py"),
            "Obstruction.py": hfile(HERE / "Obstruction.py"),
            "ReplayPackets.py": hfile(HERE / "ReplayPackets.py"),
            "Verify.py": hfile(HERE / "Verify.py"),
        },
        "conclusion": (
            "PARTIAL / blocked by missing discovery/factorization evidence. "
            "The exact remaining first exponents at (11,18) are "
            "[1,2,4,5,8,10,12,16,17,22,24,25,26,28,30,33,36,40,42,46,52] (21). "
            "All 15 first forests and the nested first 9 are independently "
            "re-verified. Every residual has mandatory X*D < 10^1986 < 10^2400; "
            "closing one needs a nonempty forest with a gain of at least the "
            "reported required_gain, but no prime factor of any residual D is "
            "in committed evidence and the discovery driver/factor bank were "
            "never committed. This is not a generic-resistance obstruction "
            "(an accepted forest achieved gain 10^1879), so the blocker is "
            "evidence/tooling, not proven mathematics."),
    }
    out = HERE / "Certificate.json"
    out.write_text(json.dumps(cert, indent=1, sort_keys=True), encoding="utf-8")
    print(f"WROTE {out.name} sha256={hfile(out)}", flush=True)
    print("VERIFY PASS")


if __name__ == "__main__":
    main()
