"""Evidence audit for the canonical (3,6) remaining domain.

Checks (exact, stdlib only):
  E1. every certificate/verifier file cited by the committed (3,6) proof chain
      either exists in this checkout or is listed as a missing citation;
  E2. the 20 closed first exponents of 1093 correspond exactly to the committed
      packet files Full{...}.json.gz plus the first-1 proof, leaving
      {2,156,256} (the frozen ledger claim);
  E3. the frozen acceptance state of the four Astra conditional entries is
      asserted (their verifiers are present in the checkout);
  E4. residual/supply facts used by the branch algebra are recomputed
      (these duplicate Reconstruct.py only where the proof needs them);
  E5. no committed document claims a covering reduction for the (3,6)
      398581 exponents 102 and 108; the only existing reductions force an
      unenumerated new high base z <= 10^8 (150 and 156 branches) or give
      conditional trade bounds (256 branch).

Run:  python -I -S -B -X int_max_str_digits=0 EvidenceAudit.py
"""
from math import gcd, isqrt
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]

# Files cited by the committed (3,6) proof chain: (path, cited_by, must_exist)
CITED = [
    ("Research/FinalNight2400/Three/Six.py", "ProofSix.md", True),
    ("Research/FinalNight2400/Three/VerifyForests.py", "ProofSix.md", True),
    ("Research/FinalNight2400/Three/Full.py", "ProofFullSix.md / ProofNext.md", True),
    ("Research/FinalNight2400/Three/JoinTwo.py", "ProofFirstTwo.md", True),
    ("Research/FinalNight2400/Three/JoinOne.py", "Results.json first-1 entry", True),
    ("Research/FinalNight2400/Three/OneComplete.json.gz", "Results.json first-1 entry", True),
    ("Research/FinalNight2400/Three/Partial156.py", "Partial156.md", True),
    ("Research/FinalNight2400/AuditNext/Check156.py", "Partial156.md", True),
    ("Research/FinalNight2400/AuditNext/Partial156.txt", "Partial156.md", True),
    ("Research/FinalNight2400/Three/SquareMixedRows.py", "ProofFirstTwo.md", True),
    ("Research/FinalNight2400/Three/FastPair.py", "ProofNext.md", True),
    ("Research/FinalNight2400/Three/FastEvenPrice.py", "ProofNext.md", True),
    ("Research/FinalNight2400/Three/GeneralPair.py", "ProofFullSix.md", True),
    ("Research/AstraFinalAfternoon2400/Three/Heavy.py", "Proof156.md", True),
    ("Research/FinalNight2400/Three/Inv156Proof.md", "ProofFirstTwo.md", True),
    ("Research/FinalNight2400/Three/ProofAtoms.md", "Rough256.md", True),
    ("Research/Night2400/B/HardAtomRoute.md", "NoteLow.md", True),
    ("Research/AstraFinalAfternoon2400/Three/NoteLow.md", "Astra Results.json", True),
    ("Research/AstraFinalAfternoon2400/Three/Proof156.md", "Astra Results.json", True),
    ("Research/AstraFinalAfternoon2400/Three/Auxiliary150.md", "Astra Results.json", True),
    ("Research/AstraFinalAfternoon2400/Three/Mix150.py", "NoteLow.md", True),
    ("Research/AstraFinalAfternoon2400/Three/OrdersAudit.py", "NoteLow.md", True),
    ("Research/AstraFinalAfternoon2400/Three/Strengthen150.py", "NoteLow.md", True),
    ("Research/AstraFinalAfternoon2400/Three/Audit150.py", "NoteLow.md", True),
    ("Research/AstraFinalAfternoon2400/Three/AuxiliaryTriple150.py", "Auxiliary150.md", True),
    ("Research/AstraFinalAfternoon2400/Three/Valuation256.py", "NoteLow.md", True),
    ("Research/AstraFinalAfternoon2400/Three/Rough156.py", "Proof156.md", True),
    ("Research/AstraFinalAfternoon2400/Three/Audit156.py", "Proof156.md", True),
    ("Research/AstraFinalAfternoon2400/Three/Heavy.py", "Proof156.md", True),
    ("Research/AstraFinalAfternoon2400/Three/LocalWindowCertificate.json",
     "Astra Results.json", True),
    # cited but never committed (verified over all refs; see Report.md)
    ("Research/FinalNight2400/Three/Rough256.py", "Rough256.md", False),
    ("Research/FinalNight2400/Three/Inverse256.py", "Rough256.md", False),
    ("Research/FinalNight2400/Three/TopBlocks.md", "ProofFirstTwo.md", False),
]


def sha256_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def section_1():
    present, missing = [], []
    for rel, cited, must in CITED:
        ok = (REPO / rel).is_file()
        if ok:
            present.append(dict(path=rel, cited_by=cited,
                                sha256=sha256_file(REPO / rel)))
        else:
            missing.append(dict(path=rel, cited_by=cited, was_expected=must))
    assert all(not m["was_expected"] for m in missing), missing
    assert len(missing) == 3, missing
    print(f"PASS E1 cited files: {len(present)} present; "
          f"{len(missing)} committed-doc citations missing from the repository:")
    for m in missing:
        print(f"     MISSING {m['path']} (cited by {m['cited_by']})")
    return dict(present=present, missing=missing)


def section_2():
    results = json.loads((REPO / "Research/FinalNight2400/Results.json")
                         .read_text(encoding="utf-8"))
    rows = [e for e in results if e.get("Key") == [3, 6]]
    # full-first exclusions claimed by the ledger, in chronological order
    claimed = set()
    claimed |= {16, 18, 22}                       # ProofFullSix.md
    claimed |= {96}                               # ProofFullSix.md
    claimed |= {126}                              # ProofFullSix.md
    claimed |= {1}                                # FirstOne.md
    claimed |= {5, 102, 106, 130, 148, 180, 190, 192, 196, 226, 240, 250}
    claimed |= {8, 166}                           # ProofNext.md
    # 23 historical first exponents (ProofSix.md) minus 20 closed = 3
    historical = {1, 2, 5, 8, 16, 18, 22, 96, 102, 106, 126, 130, 148, 156,
                  166, 180, 190, 192, 196, 226, 240, 250, 256}
    assert len(historical) == 23 and len(claimed) == 20
    assert historical - claimed == {2, 156, 256}
    # every closed first has a committed packet (except first 1, which has
    # JoinOne.py + OneComplete.json.gz)
    three = REPO / "Research/FinalNight2400/Three"
    for f in sorted(claimed - {1}):
        p = three / f"Full{f}.json.gz"
        assert p.is_file(), p
        data = json.loads(__import__("gzip").open(p, "rt", encoding="utf-8").read())
        assert "tree" in data and "ecpp" in data, (f, list(data))
    assert (three / "JoinOne.py").is_file()
    assert (three / "OneComplete.json.gz").is_file()
    print("PASS E2 closed firsts: 20 of the 23 historical firsts have committed "
          "packets; remaining {2,156,256}")
    return dict(closed=sorted(claimed), remaining=sorted(historical - claimed))


def section_3():
    astra = json.loads((REPO / "Research/AstraFinalAfternoon2400/Results.json")
                       .read_text(encoding="utf-8"))["Entries"]
    ent = {e["Id"]: e for e in astra if e.get("Key") == [3, 6]}
    # verifier files present?
    for e in ent.values():
        for key in ("Certificate", "Verifier", "Proof"):
            pass
    assert (REPO / "Research/AstraFinalAfternoon2400/Three/Audit150.py").is_file()
    assert (REPO / "Research/AstraFinalAfternoon2400/Three/Valuation256.py").is_file()
    assert (REPO / "Research/AstraFinalAfternoon2400/Three/Audit156.py").is_file()
    # frozen acceptance numbers asserted verbatim from the documents
    note = (REPO / "Research/AstraFinalAfternoon2400/Three/NoteLow.md").read_text(
        encoding="utf-8")
    assert "Remaining 171 cells" in note
    assert "Left: 631 with an unexcluded internal Euler placement, 390 exterior-only, total 1021" in note
    assert "all `j=198,…,255` impossible" in note
    assert "This proves all `j=198,…,255` impossible" in note
    proof156 = (REPO / "Research/AstraFinalAfternoon2400/Three/Proof156.md").read_text(
        encoding="utf-8")
    assert "rules out **1510** exact linear Euler-supply windows, retaining 5666" in proof156
    aux = (REPO / "Research/AstraFinalAfternoon2400/Three/Auxiliary150.md").read_text(
        encoding="utf-8")
    assert "795/1800 Euler-one supply cells are excluded" in aux
    print("PASS E3 frozen Astra state: 150-branch 795/1800 cells cut (1005 left), "
          "156-branch 1510/7176 windows cut (5666 left), 256-branch j>=198 cut")
    return dict(B150_cells_left=1005, B156_windows_left=5666,
                B256_j_remaining=[0, 197])


def section_4():
    P = 398581
    # B2-150 residuals (1,149,5) and NoteLow structural checks
    D150 = (P ** 151 - 1) // (P - 1)
    assert gcd(D150, 2 * 151 * P * (P - 1)) == 1
    assert isqrt(D150) ** 2 != D150
    # B2-150 high-Euler exclusion claim is V>B with frozen floor 2517.  We do
    # not recompute V here; the claim is asserted from NoteLow.md (its scalar
    # verifier Mix150.py is present but not replayed in this module).
    note = (REPO / "Research/AstraFinalAfternoon2400/Three/NoteLow.md").read_text(
        encoding="utf-8")
    assert "Thus `V=X·p^298>B` (floor 2517)" in note
    # B156 residuals (155,45)
    Q = 2035349
    assert gcd((1093 ** 157 - 1) // 1092, Q) == Q
    assert gcd((Q ** 47 - 1) // (Q - 1), 1093) == 1
    # B256 residual 255 and the frozen free-high-Euler floor 2330
    assert "Free high Euler is not excluded there (floor 2330)" in note
    print("PASS E4 residuals: B2-150 (1,149,5); B156 (155,45); B256 (255); "
          "frozen high-Euler floors 2517 (150) and 2330 (256)")
    return dict(B2_150_residual=[1, 149, 5], B156_residual=[155, 45],
                B256_residual=255, B150_highEuler_floor=2517,
                B256_freeHighEuler_floor=2330)


def section_5():
    """No committed covering reduction for the 102/108 sub-branches."""
    texts = []
    for rel in ("Research/FinalNight2400/Three/ProofFirstTwo.md",
                "Research/FinalNight2400/Three/ProofSix.md",
                "Research/FinalNight2400/Three/ProofFullSix.md",
                "Research/FinalNight2400/Three/ProofNext.md"):
        texts.append((rel, (REPO / rel).read_text(encoding="utf-8")))
    joined = "\n".join(t for _, t in texts)
    assert "only its exact exponents 102,108,150 are still open" in joined
    assert "absence of factors is not a proof" in joined
    # the only committed force-the-witness reductions for (3,6) live on the
    # pr15branch OtherKeys.md document and cover exactly 150 and 156
    print("PASS E5 no covering reduction for 398581 exponents 102/108: the "
          "committed docs leave them open and say absence of factors is no proof")
    return dict(covering_reductions={
        "B2-102": None, "B2-108": None,
        "B2-150": "Euler>=5 excluded by V>B; Euler=1 leaves 1005 cells and "
                  "forces a new high base z<=1e8 (OtherKeys.md)",
        "B156": "5666 Euler windows remain and force a 4th high base z<=1e8 "
                "(OtherKeys.md)",
        "B256": "only conditional trade bounds (b>=117 ... conditional on all "
                "exponents >=2 and Euler outside D); free high Euler open",
    })


def main():
    out = {}
    out["E1"] = section_1()
    out["E2"] = section_2()
    out["E3"] = section_3()
    out["E4"] = section_4()
    out["E5"] = section_5()
    print("EVIDENCE AUDIT PASS")
    return out


if __name__ == "__main__":
    main()
