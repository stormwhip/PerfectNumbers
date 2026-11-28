"""Single-entry verifier for the (3,12) overnight reconstruction.

Runs the three independent modules from frozen inputs and emits Certificate.json
with the exact reconstructed remaining domain, the enumerated candidate tables
and their cardinalities, the exact rational cost bounds, and SHA-256 digests.

Run from anywhere:
    python -I -S -B -X int_max_str_digits=0 Verify.py

Exit status 0 means every exact assertion in Reconstruct.py, Chains.py and
Candidates.py held.  No network, no third-party module, no random source.
"""
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import Reconstruct
import Chains
import Candidates
import AtomRough
import BranchB_Replay
import ExponentSurvivors


def hfile(p):
    return sha256(Path(p).read_bytes()).hexdigest()


def main():
    print("== Reconstruct.py ==", flush=True)
    rec = Reconstruct.main()
    print("== Chains.py ==", flush=True)
    chains = Chains.main()
    print("== Candidates.py ==", flush=True)
    cand = Candidates.run()
    print("== ExponentSurvivors.py ==", flush=True)
    expo = ExponentSurvivors.main()
    print("== AtomRough.py ==", flush=True)
    rough = AtomRough.main()
    print("== BranchB_Replay.py ==", flush=True)
    branchB = BranchB_Replay.main()

    cert = {
        "claim": "canonical key (3,12): independent reconstruction of the three "
                 "terminal branches and of the 614/562/1723 pivot candidate tables",
        "scope": "conditional reduction only; no branch, key or shard is closed",
        "frozen_inputs": rec["frozen_sha256"],
        "theory_input_pr15branch_commit": rec["base_commit_pr15branch"],
        "scripts": {
            "Reconstruct.py": hfile(HERE / "Reconstruct.py"),
            "Chains.py": hfile(HERE / "Chains.py"),
            "Candidates.py": hfile(HERE / "Candidates.py"),
            "ExponentSurvivors.py": hfile(HERE / "ExponentSurvivors.py"),
            "AtomRough.py": hfile(HERE / "AtomRough.py"),
            "BranchB_Replay.py": hfile(HERE / "BranchB_Replay.py"),
            "Verify.py": hfile(HERE / "Verify.py"),
        },
        "arithmetic": {
            "sigma_3_12": rec["sig3_12"],
            "sigma_797161": 797162,
            "398581": "prime",
            "remaining_domain": rec["remaining_domain"],
            "branch_XD_digits": rec["branch_XD_digits"],
            "branch_I_M2": rec["branch_I_M2"],
        },
        "marking_bounds": rec["marking"],
        "candidate_tables": {
            tag: {"K": v["K"], "size": v["size"], "A": v["A"], "B": v["B"],
                  "C": v["C"],
                  "bound": {"S1200": 614, "S1700": 562, "S4400": 1723}[tag],
                  "candidates": v["candidates"]}
            for tag, v in cand.items()
        },
        "chain_data": {
            "nodes401": chains["nodes401"],
            "nodes_above_1200": chains["n_above_1200"],
            "nodes_above_4400": chains["n_above_4400"],
            "reduced_q5_above_4400": chains["reduced_q5"],
        },
        "roughness": rough,
        "branchB_baseline_replay": branchB,
        "exponent_survivors": expo,
        "verification_boundary": [
            "The 614/562/1723 claims are cardinality/coverage bounds: they prove "
            "that a surviving N must contain a new high ordinary base inside S(K).",
            "They do NOT exclude any branch: a high base z in S(K) has an unknown "
            "exponent e >= 4 and no chain argument applies to it once its presence "
            "is known.",
            "Bad(z) exponent filter is a necessary condition on e, not an exclusion.",
            "ExponentSurvivors.py proves the stronger negative statement: for every "
            "candidate z and some prime l>73 with z^(l-1)<=N, the exponent e=l-1 "
            "passes every local generic test (no banned root, no second Euler copy, "
            "zero 3-supply, size). The three tables therefore cannot be turned into "
            "branch exclusions by the present machinery.",
        ],
    }
    out = HERE / "Certificate.json"
    out.write_text(json.dumps(cert, indent=1, sort_keys=True), encoding="utf-8")
    print(f"WROTE {out.name} sha256={hfile(out)}", flush=True)
    print("VERIFY PASS")


if __name__ == "__main__":
    main()
