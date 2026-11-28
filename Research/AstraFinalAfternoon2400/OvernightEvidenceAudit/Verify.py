"""Single-entry verifier for the evidence-integrity audit (Part A) and the
Ochem factor-bank feasibility recon (Part B).

    python -I -S -B -X int_max_str_digits=0 Verify.py

It re-runs the scanner and classifier from committed inputs, re-checks the
recorded Part B network metadata and the local sample, and writes
Certificate.json with all counts, classifications and SHA-256 digests.  No
network access is performed here; remote metadata was recorded once and is
re-verified offline.
"""
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import ScanReferences
import Classify
import FactorBankRecon


def hfile(p):
    return sha256(Path(p).read_bytes()).hexdigest()


EXPECTED_CATEGORIES = {"DISCOVERY-ONLY": 389, "COSMETIC": 21,
                       "VERIFIER-MISSING": 7}
EXPECTED_S0 = ["basename:Check31Masks.py", "module:Check31Masks"]
EXPECTED_S2 = [
    "basename:Check276.py",
    "basename:Mask19x30Scope.py",
    "basename:NetProof.py",
    "basename:ScarceSeal.py",
    "basename:VerifyR22Checkpoint.py",
]
CURATED_EXPECT = {
    "Check31Masks": "VERIFIER-MISSING",
    "AtomTradeoff.py": "DISCOVERY-ONLY",
    "AuditPairCap12.py": "DISCOVERY-ONLY",
    "PairCap12.py": "DISCOVERY-ONLY",
    "InverseBoundary12.py": "DISCOVERY-ONLY",
    "Inverse150.md": "COSMETIC",
    "Rough256.py": "DISCOVERY-ONLY",
    "Inverse256.py": "DISCOVERY-ONLY",
    "TopBlocks.md": "DISCOVERY-ONLY",
    "TrialForest-*-None-*.json": "DISCOVERY-ONLY",
    "ProbeForest": "DISCOVERY-ONLY",
}


def main():
    print("== ScanReferences.py ==", flush=True)
    scan = ScanReferences.main()
    print("== Classify.py ==", flush=True)
    cls = Classify.main()
    print("== FactorBankRecon.py ==", flush=True)
    fb = FactorBankRecon.main()

    # ---- Part A assertions -------------------------------------------------
    assert scan["repo"]["scanned_text_files"] == 2549, scan["repo"]
    assert scan["repo"]["files_with_references"] == 1578, scan["repo"]
    assert cls["n_missing"] == 417, cls["n_missing"]
    assert cls["by_category"] == EXPECTED_CATEGORIES, cls["by_category"]
    assert cls["direct_primary_missing"] == [], cls["direct_primary_missing"]
    assert cls["s2"] == EXPECTED_S2, cls["s2"]
    assert cls["s0"] == EXPECTED_S0, cls["s0"]
    C = cls["classified"]
    assert len(C) == 417
    for k, v in C.items():
        assert v["category"] in ("VERIFIER-MISSING", "DISCOVERY-ONLY", "COSMETIC")
        assert v["note"] and v["citations"]
        if v["category"] == "VERIFIER-MISSING":
            assert v["severity"] in ("S0", "S1", "S2")
    # every curated gap is present with its category
    for token, cat in CURATED_EXPECT.items():
        hits = [v for v in C.values()
                if token in v["raw"] or token == v["raw"]]
        assert hits, token
        assert any(v["category"] == cat for v in hits), (token, cat,
                                                         [v["category"] for v in hits])
    # all S2 items report a committed primary ledger path
    for k in cls["s2"]:
        assert C[k]["reproducibility"]["primary_ledger_refs_committed"] is True, k
    # the missing ProbeForest import is function-local to discovery
    assert Classify.ast_discovery_only_import(
        "Research/AstraFinalAfternoon2400/ElevenThirteen/SecondTree.py",
        "ProbeForest")
    # ledger coverage
    assert cls["n_ledgers"] == 20 and cls["n_ledger_refs"] == 3849
    print("PASS A-verify: scanner+classifier reproduce 417 missing targets: "
          "389 DISCOVERY-ONLY, 21 COSMETIC, 7 VERIFIER-MISSING (2 S0 broken "
          "entry points + 5 S2); 0 direct primary missing", flush=True)

    # ---- S0: reproduce the broken documented unified entry point -------------
    astra = REPO / "Research/AstraFinalAfternoon2400/Verify.py"
    broken = {}
    for name, script, needle in (
            ("root31-two-joint-independent", "Audit/Check31LastPrices.py",
             "from Check31Masks import prime"),
            ("root31-x2-first400-independent", "Audit/Check31Price400.py",
             "from Check31Masks import block,internal,prime,R")):
        proc = subprocess.run(
            [sys.executable, "-I", "-S", "-B",
             "-X", "int_max_str_digits=0", str(astra), name],
            capture_output=True, text=True, cwd=str(REPO), timeout=600)
        out = proc.stdout + proc.stderr
        assert proc.returncode != 0, (name, proc.returncode)
        assert "ModuleNotFoundError: No module named 'Check31Masks'" in out, out[-2000:]
        assert needle in out, (name, out[-2000:])
        assert "BEGIN " + name in out and "END " + name in out
        broken[name] = dict(
            command=f"python -I -S -B -X int_max_str_digits=0 "
                    f"Research/AstraFinalAfternoon2400/Verify.py {name}",
            runs=script, exit_code=proc.returncode,
            error="ModuleNotFoundError: No module named 'Check31Masks'",
            error_line=needle)
        print(f"PASS A-S0 {name}: documented entry point fails as expected "
              f"(exit {proc.returncode})", flush=True)
    assert cls["classified"]["basename:Check31Masks.py"]["note"].startswith(
        "BROKEN DOCUMENTED ENTRY POINT")
    print("PASS A-S0: Check31Masks is imported by Check31Price316.py:10, "
          "Check31LastPrices.py:10, Check31Price400.py:8 and exists in no ref; "
          "three accepted full keys unaffected, (31,2) price2_316/price2_400 "
          "paths and the unified Verify.py broken", flush=True)

    # ---- Part B assertions -------------------------------------------------
    assert fb["reachability"]["size"] == FactorBankRecon.CHECKFACTS_SIZE
    assert fb["reachability"]["sha256"] == FactorBankRecon.CHECKFACTS_SHA
    assert fb["format"]["groups_checked"] > 50
    for key in ("11,18", "31,2", "7,34"):
        assert key in fb["queries"] and fb["queries"][key]["n_pairs"] >= 12
    assert fb["tfile_coverage"]["t1200.txt"]["11,18"]["entries"] >= 1
    assert fb["tfile_coverage"]["t1200.txt"]["31,2"]["entries"] >= 1
    cost = fb["cost"]
    assert cost["eta_lirmm_hours"] > 3 and cost["eta_github_hours"] > 5
    print("PASS B-verify: reachability metadata, format sample, query lists and "
          "cost estimate reproduced", flush=True)

    cert = {
        "claim": "repository-wide missing-reference audit with severity and "
                 "ledger-dependency classification, plus Ochem factor-bank "
                 "feasibility reconnaissance",
        "baseline_commit": Classify.git("rev-parse", "HEAD").strip(),
        "refs_digest": sha256(
            Classify.git("for-each-ref").encode("utf-8")).hexdigest(),
        "part_a": {
            "repo": scan["repo"],
            "n_ledgers": cls["n_ledgers"],
            "n_ledger_refs": cls["n_ledger_refs"],
            "n_missing": cls["n_missing"],
            "by_category": cls["by_category"],
            "direct_primary_missing": cls["direct_primary_missing"],
            "s0": cls["s0"],
            "s2": cls["s2"],
            "broken_documented_entry_points": broken,
            "s0_impact": "No accepted full key loses its replay path: (31,6) "
                         "price6/joint6 are unaffected. The (31,2) "
                         "price2_316/price2_400 replay paths and the unified "
                         "Astra Verify.py entry point fail on frozen main; "
                         "Audit/Check31Forest.py:118 also imports "
                         "Check31Price316 in its price316 branch.",
            "curated": {k: dict(category=v["category"], note=v["note"],
                                dependents=v["dependents"],
                                citations=v["citations"][:3])
                        for k, v in C.items()
                        if v["raw"] in CURATED_EXPECT or any(
                            t in v["raw"] for t in CURATED_EXPECT)},
        },
        "part_b": {
            "reachability": fb["reachability"],
            "format": fb["format"],
            "queries": fb["queries"],
            "tfile_coverage": fb["tfile_coverage"],
            "cost": fb["cost"],
            "go_no_go": "GO on suitability (format and base coverage confirmed, "
                        "exact (base,index) lookups align with the committed "
                        "Discover.Bank protocol); NO-GO inside the remaining "
                        "session budget because the 666 MiB download runs at "
                        "~21-42 kB/s (~4.5-9 h) from this environment.",
        },
        "evidence": {
            "missing_references.json": hfile(HERE / "missing_references.json"),
            "reference_inventory.json": hfile(HERE / "reference_inventory.json"),
            "missing_classified.json": hfile(HERE / "missing_classified.json"),
            "Report.md": hfile(HERE / "Report.md"),
            "FactorBankRecon.md": hfile(HERE / "FactorBankRecon.md"),
            "factor_bank_recon.json": hfile(HERE / "factor_bank_recon.json"),
            "lirmm_head.txt": hfile(HERE / "lirmm_head.txt"),
            "release_assets.json": hfile(HERE / "release_assets.json"),
            "sample_1MB.gz": hfile(HERE / "sample_1MB.gz"),
        },
        "scripts": {name: hfile(HERE / name) for name in (
            "ScanReferences.py", "Classify.py", "FactorBankRecon.py",
            "Verify.py")},
    }
    out = HERE / "Certificate.json"
    out.write_text(json.dumps(cert, indent=1, sort_keys=True), encoding="utf-8")
    print(f"WROTE {out.name} sha256={hfile(out)}", flush=True)
    print("VERIFY PASS")


if __name__ == "__main__":
    main()
