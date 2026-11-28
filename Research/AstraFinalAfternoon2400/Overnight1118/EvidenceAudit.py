"""Evidence audit for the (11,18) first-pivot forest target.

Checks:
  E1. every committed support/verifier file cited by the (11,18) proof chain is
      present; the discovery-only pieces (ProbeForest.py, the external factor
      bank, the TrialForest-* source packets) are absent and were never
      committed (checked over all git objects).
  E2. the frozen Astra ledger contains exactly 16 accepted (11,18) conditional
      fibers: 15 first-index forests + 1 nested first (exponent 9).
  E3. packet inventory: Forests.json.gz covers exactly the 15 first forests;
      Second-11-18-9.json.gz covers only first exponent 9 with the published
      digest; NO committed packet covers any other residual first exponent.
  E4. the frozen documents' own statements: Nested.md lists the exact remaining
      first exponents (21) at (11,18), README.md says the factor bank was used
      only by the discovery script.

Run:  python -I -S -B -X int_max_str_digits=0 EvidenceAudit.py
"""
from pathlib import Path
from subprocess import run
import gzip
import hashlib
import json

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
ELEVEN = REPO / "Research/AstraFinalAfternoon2400/ElevenThirteen"

SUPPORT = [
    "Research/AstraFinalAfternoon2400/ElevenThirteen/Coverage.py",
    "Research/AstraFinalAfternoon2400/ElevenThirteen/ForestPacket.py",
    "Research/AstraFinalAfternoon2400/ElevenThirteen/SecondTree.py",
    "Research/AstraFinalAfternoon2400/ElevenThirteen/SupplementalPrimes.py",
    "Research/AstraFinalAfternoon2400/ElevenThirteen/Seal25.py",
    "Research/AstraFinalAfternoon2400/ElevenThirteen/Forests.json.gz",
    "Research/AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json",
    "Research/AstraFinalAfternoon2400/ElevenThirteen/Second-11-18-9.json.gz",
    "Research/AstraFinalAfternoon2400/ElevenThirteen/Nested.md",
    "Research/Session20261126/PivotCheck.py",
    "Research/Nov25/Compose/Compose.py",
    "Research/AstraFinalAfternoon2400/Audit/Check11and13Forest.py",
    "Research/AstraFinalAfternoon2400/Audit/CheckNested11and13.py",
    "Research/AstraFinalAfternoon2400/Audit/Check31Domains.py",
    "Research/AstraFinalAfternoon2400/Audit/Check31Forest.py",
    "Research/AstraFinalAfternoon2400/Audit/Root11and13ForestReceipt.md",
    "Research/AstraFinalAfternoon2400/Audit/NextBatchReceipt.md",
    "Research/NightSevenForest/Release/PrimeCheck.py",
    "Research/Session20261126/OpenSupport.json",
]


def sha256_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git_objects(pattern):
    """Files with the given token in their path over all committed objects."""
    proc = run(["git", "rev-list", "--objects", "--all"],
               capture_output=True, text=True, cwd=str(REPO), timeout=600)
    assert proc.returncode == 0
    return [ln for ln in proc.stdout.splitlines() if pattern in ln]


def section_1():
    present = []
    for rel in SUPPORT:
        p = REPO / rel
        assert p.is_file(), rel
        present.append(dict(path=rel, sha256=sha256_file(p)))
    ecpp = REPO / "Research/NightOrder/ECPP"
    n_ecpp = len(list(ecpp.glob("*.json.gz"))) if ecpp.is_dir() else 0
    assert n_ecpp > 17000, n_ecpp
    # discovery-only artefacts: absent from the working tree and from all commits
    assert not (ELEVEN / "ProbeForest.py").is_file()
    assert git_objects("ProbeForest") == []
    assert git_objects("TrialForest") == []
    assert not any(ELEVEN.glob("TrialForest-*-None-*.json"))
    print(f"PASS E1 support files {len(present)} present (+{n_ecpp} ECPP chains); "
          f"ProbeForest.py / TrialForest-* never committed; external factor bank "
          f"is not in the repository")
    return dict(present=present, ecpp_chains=n_ecpp,
                missing_discovery=["ProbeForest.py (discovery driver)",
                                   "TrialForest-*-None-*.json (source packets)",
                                   "/home/storm/opn factor bank (external, non-repo)"])


def section_2():
    astra = json.loads((REPO / "Research/AstraFinalAfternoon2400/Results.json")
                       .read_text(encoding="utf-8"))["Entries"]
    ent = [e for e in astra if e.get("Key") == [11, 18]]
    assert len(ent) == 16, len(ent)
    firsts = sorted(e["Conditions"]["Exact"][0][1] for e in ent
                    if e["Id"].endswith("-first-forest"))
    assert firsts == [14, 21, 29, 32, 38, 44, 45, 49, 50, 53, 54, 57, 58, 60, 61]
    nested = [e for e in ent if e["Id"] == "11-18-9-nested-first"]
    assert nested[0]["Conditions"]["Exact"] == [[6115909044841454629, 9]]
    print("PASS E2 frozen ledger: 15 first forests + 1 nested first (f=9) = 16 "
          "accepted conditional fibers at (11,18)")
    return dict(forest_firsts=firsts, nested_first=9, total=16)


def section_3(firsts):
    # forests.json.gz rows
    pack = json.loads(gzip.decompress((ELEVEN / "Forests.json.gz").read_bytes()))
    rows = sorted(map(int, pack["rows"]["11:18"]))
    assert rows == firsts
    # nested packet digest and contents
    raw = (ELEVEN / "Second-11-18-9.json.gz").read_bytes()
    dg = hashlib.sha256(raw).hexdigest()
    assert dg == "176c08f4cfa07b1b8a584befff0aa9896a6704db93599c9f28891a5e4c1238ea", dg
    d = json.loads(gzip.decompress(raw))
    assert (d["row"]["p"], d["row"]["e"], d["row"]["f"]) == (11, 18, 9)
    # no other committed packet touches a residual first exponent
    covered = set(rows) | {9}
    residual = [1, 2, 4, 5, 8, 10, 12, 16, 17, 22, 24, 25, 26, 28, 30, 33, 36,
                40, 42, 46, 52]
    assert not (set(residual) & covered)
    packets = sorted(p.name for p in ELEVEN.glob("Second-11-18-*.json.gz"))
    assert packets == ["Second-11-18-9.json.gz"], packets
    print(f"PASS E3 packets: forests cover the 15 accepted firsts; the only "
          f"(11,18) nested packet is f=9 (digest {dg[:16]}...); no residual is "
          f"covered by any committed packet")
    return dict(nested_sha256=dg, residual=residual, packets=packets)


def section_4():
    nested_md = (ELEVEN / "Nested.md").read_text(encoding="utf-8")
    assert "The exact remaining first exponents at `(11,18)` are " \
           "`[1,2,4,5,8,10,12,16,17,22,24,25,26,28,30,33,36,40,42,46,52]`" in nested_md
    readme = (ELEVEN / "README.md").read_text(encoding="utf-8")
    assert "The read-only WSL factor bank was used only by the discovery " \
           "script, not during verification." in readme
    print("PASS E4 frozen texts: Nested.md lists the 21 exact residual firsts; "
          "README.md records that the factor bank is discovery-only")
    return dict(nested_md_residual=21, factor_bank_discovery_only=True)


def main():
    out = {}
    out["E1"] = section_1()
    out["E2"] = section_2()
    out["E3"] = section_3(out["E2"]["forest_firsts"])
    out["E4"] = section_4()
    print("EVIDENCE AUDIT PASS")
    return out


if __name__ == "__main__":
    main()
