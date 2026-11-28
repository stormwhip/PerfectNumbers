# PROGRESS — root3-twelve, task-12 (evidence-integrity audit + factor-bank recon)

Started 2026-11-28 22:53 (+08). Working only inside
`Research/AstraFinalAfternoon2400/OvernightEvidenceAudit/`. Branch untouched
(`overnight-frontier-2400`); no commits; shared files not edited.

## 23:00 — Part A scanner

* `ScanReferences.py`: enumerates every committed path (`git ls-files` +
  `git rev-list --objects --all`), scans all 2,549 committed Markdown / Python /
  shell / C++ / JSON / text files, and extracts local references of kinds
  md-link, command line, quoted path, glob, Python import, plain mention and
  external absolute path. Existence is checked against the working tree and the
  full object path set; unresolved targets are aggregated with every citation.
  Result: **417 missing local targets** (later runs reproduce this exactly).
* Fixed pitfalls: URL false positives, `.json.gz` alternation ordering,
  indented/`as` imports, path-normalisation fallbacks.

## 23:20 — Part A classification

* `Classify.py`: parses 20 committed `*Results.json` / `*Delta.json` ledgers,
  extracts 3,849 Proof/Certificate/Verifier/IndependentReview/References
  fields, resolves them (with unique/any-basename fallback), builds a two-level
  document closure, and classifies every missing target:
  **391 DISCOVERY-ONLY, 21 COSMETIC, 5 VERIFIER-MISSING**.
  * **S1 (file named directly by an accepted ledger field): 0.** No accepted
    conditional claim lost its primary Proof/Certificate/Verifier.
  * **S2 (missing replay program cited on an accepted ledger's closure): 5** —
    `Check276.py`, `Mask19x30Scope.py`, `NetProof.py`, `ScarceSeal.py`,
    `VerifyR22Checkpoint.py`; for all five the dependent entry's own direct
    ledger references are committed, so the accepted claim keeps a replay path.
  * The ten gaps from earlier root-3 work are recorded with curated
    justification: `AtomTradeoff.py`, `PairCap12.py`, `AuditPairCap12.py`,
    `InverseBoundary12.py`, `Rough256.py`, `Inverse256.py`, `TopBlocks.md`,
    `ProbeForest.py`, `TrialForest-*-None-*.json`, `/home/storm/opn` are
    DISCOVERY-ONLY; `Inverse150.md` is COSMETIC; the six generation-only (3,6)
    packets `D11/LowOne/RootNet1/MergedLow2/DeepPrimary2/PartialTwo.json.gz`
    are DISCOVERY-ONLY (replay uses the committed sealed packets), and three
    generated `Build/*.json` audit artefacts are COSMETIC.
* `Classify.py` regenerates the ranked `Report.md` (per-target citations,
  dependents, severity, reproducibility note) and `missing_classified.json`.

## 23:35 — Part B reconnaissance

* `Scripts/Run72hWSL.sh` pins `checkfacts.txt.gz` sha256
  `ff1e84b1…` and cites both lirmm and GitHub `data-v1`.
* Reachability measured with HEAD/range requests only: lirmm HTTP 200,
  Content-Length **698,719,834 B**, `Accept-Ranges: bytes`; GitHub asset has the
  same size and digest. Throughput ≈ **41.7 kB/s** (lirmm) and ≈ **21 kB/s**
  (GitHub via `gh`, direct `curl` blocked) → 4.5–9 h for the full download.
* Format verified from a 1 MB range sample: lines `base d f1 f2 …` with factors
  of `Φ_d(base)`, grouped and sorted by ascending base; matches Ochem's page and
  the committed `BuildIndex.cpp` / `Discover.Bank` hash lookup.
* Coverage evidence: Ochem's page itself uses the roadblock
  `σ(11^18)=6115909044841454629, σ(t^16)=C301`; `t1200.txt` contains base `t`
  (exponent 30) and 16 base-331 lines whose exponents include the residual
  firsts 130/150/172 of `(31,2)`. Exact first-level query list for all three
  blocked keys totals 54 `(base, index)` lookups.
* Go/no-go: **suitability GO, execution in this session NO-GO** (network-bound
  4.5–9 h). No huge file was downloaded; only the 1 MB range sample and the
  small `t1200.txt`, plus two aborted larger lists whose partial files were
  deleted.

## 23:45 — verified package

`python -I -S -B -X int_max_str_digits=0 Verify.py` re-runs the scanner,
classifier and factor-bank recon from committed/recorded inputs, reproduces all
counts, and writes `Certificate.json` (baseline commit + refs digest + hashes).
Artifacts: ScanReferences.py, Classify.py, FactorBankRecon.py, Verify.py,
Report.md (Part A), FactorBankRecon.md (Part B), missing_references.json,
reference_inventory.json, missing_classified.json, factor_bank_recon.json,
recorded network metadata (`lirmm_head.txt`, `release_assets.json`,
`sample_1MB.gz`, `t1200.txt`), Certificate.json, PROGRESS.md.

## 23:45 — task-16 correction and additions

* The full data-v1 checkfacts bank is local in WSL Ubuntu /home/storm/opn/ (acts.dat 745,826,778 B, acts.idx 1,322,332,128 B). Built ank/bank_query.py (stdlib mmap + exact 128-bit hash + 32-byte sorted IdxEntry protocol), ank/bank_dump.py (72 residual fibers + 54 first-level keys + anchors) and ank/validate_dump.py (exact-integer revalidation on Windows, no bank needed).
* Protocol established: key '<base> <d>', d = a+1, and the bank stores only PRIME d; a value is a prime factor of Phi_d(base)=sigma(base^(d-1)). Composite-d queries are empty; composite-index blocks are trial-factored <= 1e5. Anchors: '11 19' -> [sigma(11^18)]; committed (11,18) f=9 split prime under 't 5'; committed (11,16) f=25 divisor under 't16 2'.
* Dump result: 14/72 residual fibers have completely factored compulsory D: (11,18) F=1,2,4,10,22,28; (11,16) F=1,2,4,6,12; (31,2) F=4,6; (7,34) F=1. The (7,34) base 77192844961 is ABSENT from the bank, so root7-34 is not unblocked; (31,2) large exponents keep 317-702-digit cofactors.
* S0 finding added to Part A: the documented unified Astra entry point is BROKEN - 'Research/AstraFinalAfternoon2400/Verify.py root31-two-joint-independent' and '... root31-x2-first400-independent' fail with 'ModuleNotFoundError: No module named Check31Masks'; the missing module is imported by Check31Price316.py:10, Check31LastPrices.py:10, Check31Price400.py:8. Report.md now has an S0 section and Verify.py reproduces the failure; accepted full keys keep their replay paths, but the (31,2) price2_316/price2_400 paths are broken.


## 23:58 — frozen-input pinning, final verification

* Concurrent teammate edits to shared tracked files (Research/AstraFinalAfternoon2400/Results.json, OpenFrontier.json) changed working-tree content mid-audit; added frozen_io.py and pinned every frozen read to the HEAD commit (baseline_commit 1ed12990...), so the scan/classification/certificate are reproducible regardless of concurrent branches or staged edits.
* Final Verify: exit 0 (31 s), Certificate.json sha256 262ffe3a...; S0 broken-entry-point reproduction and all bank/Part B checks pass; Report.md regenerated with the S0 section.
* Bank deliverables final: bank/README_bank.md, bank/factor_dump.json (176 KB), bank/raw_query_results.json, bank/validation_summary.json, bank/factor_table.md, tools bank_query.py / bank_dump.py / validate_dump.py / gen_readme.py; 14/72 residual fibers have fully factored compulsory D; (7,34) base absent from bank.

