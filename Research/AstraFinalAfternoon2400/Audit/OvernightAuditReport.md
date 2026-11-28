# Audit receipt — consolidated overnight report `Overnight2400/REPORT.md`

- **Task:** team task-28, independent fact-check (auditor `auditor-one`, delegated by `lead`).
- **Repository:** `E:\PerfectNumbers`, branch `overnight-frontier-2400` (not switched,
  nothing committed). Only new files: `Research/AstraFinalAfternoon2400/OvernightAudit/*`
  and this receipt (plus one side effect noted in §7: replaying a documented command
  regenerated `Overnight3-6/Certificate.json`).
- **Version audited:** `Research/AstraFinalAfternoon2400/Overnight2400/REPORT.md`
  sha256 **`912a9b83a1c638a7dc0d6a90cda7c5ae01d9f00c32754232837c013f23b3e0cd`**
  (25,471 B, mtime 2026-11-28 23:42:59; text says “writing time 23:45”).
  **No refreshed version had landed by 00:12** (hash re-checked); if a refreshed
  version lands after this receipt, the same checks apply and I should re-audit it
  and record its new SHA-256 (the lead’s plan is a refresh after `(7,34)`).
- **Verdict: PASS WITH REQUIRED CORRECTIONS.**  No headline or closure claim exceeds
  the evidence; the ledger, all 47 long SHA-256 strings (at audit start), all
  truncated hashes, the per-key numbers, the retraction, the infrastructure audit,
  and the reproduction commands all check out.  Two **factual** corrections are
  required (`30/26/4 → 20/16/4` bank labels; `391 → 389` DISCOVERY-ONLY), plus
  ledger-staleness and citation/format fixes (§5).  No new broken links.
- **Machine check:** `OvernightAudit/audit_report_factcheck.py` → 95 checks,
  **2 hard failures** (both are the corrections in §5.1/§5.2), 11 soft warnings.
  Logs: `report_factcheck_output.txt`, `report_factcheck.json`,
  `report_structure_checks.txt`, `report_repro_results.txt`,
  `report_repro_results2.txt`, `report_ledger_diff.txt`.

## 1. Headline numbers (report §0 / abstract) — MATCH (writing-time), now stale

| claim | audit |
|---|---|
| 3072 / 3031 / 41 / 50 / 33, `INCOMPLETE_FRONTIER` | MATCH (`OpenFrontier.json`) |
| `NewFullKeys = (7,48),(7,438),(31,6)`; `NewClosedShards = P7_I00084,P31_I00002` (pre-existing) | MATCH |
| `BaselineCommit 495c59f5…` = HEAD `1ed12990` ancestor | MATCH (`git merge-base --is-ancestor`) |
| `Results.json` HEAD 851 = 848+3; workspace 856 = 853+3 | MATCH at HEAD; **workspace is now 858 = 855+3** (2 later entries) |
| `RegisteredConditionalEntries` HEAD 848 → writing-time 853 (+5) | MATCH at writing; **now 855 (+7)**; the five +5 entries are exactly the report’s five (§2) |
| no new complete key / closed shard | MATCH (all frontier fields unchanged vs HEAD) |

The two later entries are `11-16-f52-external-euler-i-le-11` and
`11-16-f60-external-euler-i-le-35` (corrected `i/α` scope, registered after the
report; both reference `certificate_11x16.json` + `verify11x16.py` and an audit
receipt).  §0/§2 must be refreshed (§5.4).

## 2. Per-key table (§1) — verdicts

| key / row | verdict |
|---|---|
| (31,268) 2 entries | MATCH: both entries exist, `VERIFIED_CONDITIONAL`, cite audit; certificates/verifiers SHA-256 match |
| (31,268) classification | numbers 319 / 132,796 / 108,609 / 24,187 / 205 / 46 / 51 all MATCH the certificates; **`H≥4 存活对 24,492` is the audited defect** (correct: 24,187 unconditional + 305 base-3 witness pairs requiring `e_3≥4`); `O1` should be `O2` (O1 is the safe two-row divisor); audit receipt `Audit/OvernightAudit31x268bc.md` not cited |
| (3,856) | MATCH: 531 = 315 family + 215 records + 1 survivor; survivor (17,827), 397 digits, Lucas n+1 proof data; optional 59,118 = 58,904 composite + 214 survivors, all listed; audit `OvernightAudit3x856v2.md` cited; **optional scope is a spot audit (1,871/17,674 records, 14/214 Lucas) — not disclosed** |
| (19,222) | MATCH: 5 branches/floors 1605/2224/1714/2189/2311, NON_CLOSED, two entries with `g≤10^51`, `g≤10^189`; audit cited |
| (11,16) retraction | MATCH: v2 certificate (`price_closed=[]`, retraction record, `price_ibranch` closed i≤11/i≤35, open 12–51/36–59), `residual_18` includes 52,60; 29/47, 18 residual, RETRACTION.md consistent; verifier 15,803 checks reproduced |
| (3,12), (3,6), (11,18) | MATCH: figures agree with `Audit/OvernightAuditNegatives.md` (audited obstruction, no overclaim); **audit receipt not cited in the table** |
| (11,18) bank attempt | MATCH: floors 515/1154/1298/1942/1772/1992 < B; nested closed children ≤ floor **4435** (verified 32 closed children, max 4435), every split has an open child, F=10 33-digit split f=1 floor 2393 |
| (31,2) | MATCH: 12 residual firsts, `D = 3·Φ_{h+1}(331)` verified exactly for h=4,6,130; bank dump only h=4,6 fully factored; harvest cache sizes 1,248,340,014 and 442,323,003 B |
| (7,34) | writing-time claim matches its PROGRESS (21 firsts, floor 2408, head 64, 7518 owners at 23:12); **now stale**: `Verify.py` and `Audit/OvernightAudit7x34.md` exist (scaffold, packet pending), `Work/best_78.json` was rewritten (6,873 owners) |
| (19,46) | MATCH: triage files only |

## 3. SHA-256 claims (§7 + table prefixes)

- 47 long hashes in §7: **all matched at audit start**.  One is a *generated*
  artifact: `Overnight3-6/Certificate.json` (quoted `168ccd31…`) embeds
  `sha256(AstraFinalAfternoon2400/Results.json)` in `frozen_inputs`; after the
  documented replay (`Overnight3-6/Verify.py`) against the integrated working tree
  it is regenerated as `09506b00c9b2dfe4e062dc0118d4f51c14bccc0fe0a4852a9c976db01ecf8bed`
  (verify PASS, content identical except the embedded ledger hash).  §1/§7 must
  not pin this generated hash (see §5.3).
- 33 truncated 8-hex prefixes: all matched except the same `168ccd31…`.

## 4. Infrastructure claims (§4) — mostly MATCH, two errors

- 417 = 389 DISCOVERY-ONLY + 21 COSMETIC + 7 VERIFIER-MISSING; 2,549 files /
  21,779 objects / 20 ledgers / 3,849 refs; directly-named primary missing 0;
  S0 = 2 entry points; S2 = 5 missing replay programs — all MATCH the EvidenceAudit
  certificate.  S0 reproduced: `Verify.py root31-two-joint-independent` and
  `root31-x2-first400-independent` exit 1 with `ModuleNotFoundError: Check31Masks`;
  `Audit/Check31Masks.py` absent from tree and all refs; the three importing scripts
  are `Check31LastPrices.py`, `Check31Price400.py`, `Check31Price316.py` — MATCH.
- Bank dump: 72 fibers / 91 blocks / 184 factors / 14 fully factored, and the
  14-list `(11,18) 1,2,4,10,22,28; (11,16) 1,2,4,6,12; (31,2) 4,6; (7,34) 1` —
  MATCH.  Sizes `facts.idx 1,322,332,128 B = 32 × 41,322,879`, `facts.dat
  745,826,778 B` — MATCH (`Run72hWSL.sh` pins both; `README_bank` records them).
  `(7,34)` base `77192844961` absent — MATCH.
- **Error:** §4.2 says “30 个大素数标签为银行发现；26 个有仓库内 ECPP 链，4 个没有”.
  `factor_dump.json` has **20** distinct `large-bank-claimed` labels (>2^64),
  **16** with an in-repo ECPP chain and **4** without (the 4 are exactly
  `(11,18)F=52`, `(11,16)F=36,42,60`).  `raw_query_results.json` gives the same 20.
- **Error:** §4.3 says “391 个 DISCOVERY-ONLY 目标”; the certificate (and §4.1 of
  the same report) says **389**.
- RepositoryStructureChecks: `issues=58`, identical to the stated baseline; no issue
  mentions `Overnight2400/REPORT.md` (it is untracked and uses backticks, not
  Markdown links — re-run after committing to be certain).

## 5. REQUIRED CORRECTIONS (edits for the report, not made by me)

1. **§4.2 (bank labels).** Replace “30 个大素数标签为银行发现；26 个有仓库内 ECPP
   链，4 个没有” with “**20** 个大素数标签为银行发现；**16** 个有仓库内 ECPP 链，
   **4** 个没有（下列 4 个）”.  Evidence: `factor_dump.json` distinct
   `large-bank-claimed` = 20 (16 with `in_repo_ecpp: true`, 4 without); the 4 are
   the ones already listed.
2. **§4.3 (severity counts).** “391 个 DISCOVERY-ONLY” → “**389** 个”
   (`Certificate.json part_a.by_category`; consistent with §4.1).
3. **§7 / §1 (generated certificate hash).** `Overnight3-6/Certificate.json`
   `168ccd31…` is generated and embeds
   `sha256(AstraFinalAfternoon2400/Results.json)`.  After the documented replay it is
   `09506b00…`, and it will change again on the next ledger integration.  Either
   (a) drop it from the SHA-256 list, or (b) label it “generated; SHA-256 is for the
   853-entry snapshot and is regenerated whenever the ledger changes”, or
   (c) regenerate it after the final ledger freeze and re-quote.  (The file content
   and the `exit 0` claim are fine; only the pinned hash is not reproducible.)
4. **§0 / §2 (ledger advanced).** Current working tree: `Results.json` **858 =
   855+3**, `RegisteredConditionalEntries` **855**.  Two corrected `(11,16)`
   entries are now registered (`11-16-f52-external-euler-i-le-11`,
   `11-16-f60-external-euler-i-le-35`), so §2’s “未注册任何新条目” is stale.  Cite
   `Audit/OvernightAudit11x16v2.md` for the corrected scope.
5. **§1 (31,268) classification.** “H≥4 存活对 24,492” → “H ≥ 4 无条件存活对
   **24,187**（24,492 = 24,187 + 305 个 base-3 见证对，须 `e_3≥4`）”; “第二高基
   `O1` 重叠障碍” → “`O2` 重叠障碍（`O1` 是安全二行除子）”; add citation
   `Audit/OvernightAudit31x268bc.md` (ACCEPT WITH SCOPE; also records the
   `LB(r,b)` monotonicity defect, which is irrelevant to the report’s numbers).
6. **§1 (7,34) row.** Update status: `Overnight7ThirtyFour/Verify.py` exists and
   `Audit/OvernightAudit7x34.md` is a **SCAFFOLD COMPLETE / PACKET PENDING** audit
   (frozen-domain half only; packet expected ~04:00–04:30); `Work/best_78.json` was
   rewritten after writing (6,873 owners; the quoted 7,518 owners was the 23:12
   snapshot).  Keep floor 2408 as a worker claim.
7. **§1 (11,16) row and citation.** Add `Audit/OvernightAudit11x16v2.md`
   (ACCEPT WITH SCOPE) next to the v1 receipt.
8. **§1 (3,12)/(3,6)/(11,18) rows.** Add citation
   `Audit/OvernightAuditNegatives.md` (OBSTRUCTION ACCEPTED per key; no reopening).
9. **§1 (3,856) row.** Add the optional-scope audit status: worker verifier checks
   all; independent audit is spot (`1,871/17,674` records, `14/214` Lucas proofs;
   verdict ACCEPT WITH SCOPE).  Otherwise the 59,118/58,904/214 line reads as fully
   independently verified.
10. **§5.3 (cofactor range).** “317–702 位” → “**317–711 位**” (agrees with §1 and
    with `Overnight31Two/PROGRESS.md`).
11. **§1 (11,18) (D digits).** “最高约 975 位” → “最高约 **977** 位”
    (`residual_bounds[].D_digits` max = 977; 18.8·f still fits).
12. **§6 (reproduction commands).** The block says “从仓库根目录”, but 16/16 listed
    script paths are relative to `Research/AstraFinalAfternoon2400/` (e.g.
    `python ... Overnight31-268/verify.py`); from the repo root they fail.  Either
    prefix every path with `Research/AstraFinalAfternoon2400/` or change the
    instruction to “from `Research/AstraFinalAfternoon2400/`”.  Also mark
    `bank_dump.py` **WSL-only**: on Windows it fails with
    `FileNotFoundError: /home/storm/opn/facts.idx` (the report does label the bank
    as WSL elsewhere, so this is a formatting/labelling fix).
13. **§7 note (ecpp_ints.json).** The note “`Overnight11-16/ecpp_ints.json`（31 MB）
    不应进入 PR 提交” refers to a file that is currently absent (removed after the
    snapshot); drop it or mark it removed.
14. **Minor wording.** Abstract “blocked by missing factorizations/reductions, not by
    generic resistance” groups `(3,12)` with factorization gaps; `(3,12)`’s missing
    step is new exponent-exclusion mathematics (audit receipt).  Suggest splitting:
    `(3,12)`/`(3,6)` = local-test insufficiency; `(11,18)` = insufficient committed
    factorization depth.  Also “writing time 23:45” vs mtime 23:42:59 — align.

## 6. What I recomputed independently (no worker acceptance script imported)

- Ledger: current and HEAD `OpenFrontier.json`/`Results.json` (all fields above),
  entry-set diff (+7 conditional entries vs HEAD), baseline commit ancestry.
- Every §7 long hash and every truncated table hash by direct SHA-256 of the file.
- `(31,268b)`: 319 prime set, 132,796 legal / 108,609 excluded / 24,187 survivor /
  24,492 H4 / 205 H3 pairs; `(31,268c)`: 46 / 51 refinements, obstruction fields.
- `(3,856)`: required 531/315/215/1 and optional 59,118/17,674/214/58,904 counts,
  survivor 397-digit Lucas-proof record, certificate/verifier hashes; re-ran
  `verify_certificate.py` (exit 0).
- `(19,222)`: re-ran `VerifyBounds19222.py` and `CheckBounds19222.py` (exit 0;
  NON_CLOSED; floors 1605/2224/1714/2189/2311).
- `(11,16)` v2: schema `…/v2`, `price_closed=[]`, retraction record with the v1
  floors 2588/2989 as i=0 slices, `price_ibranch` closed/open sets, `residual_18`
  includes 52/60; re-ran `verify11x16.py` (`ALL CHECKS PASSED (15803 machine checks)`,
  exit 0) and `tamper11x16.py` (exit 0, 11 mutations).
- `(11,18)` and `(11,18b)`: residual 21, gains 428…2344, D digits max 977; re-ran
  `Verify.py` (exit 0) and `Verify21.py` (exit 0); independently recomputed all six
  full-fiber floors (515/1154/1298/1942/1772/1992 < B), all nested child forests
  (32 closed, max floor **4435**; open children `{1,2}`, `{1}`, `{1,2,4,6,10}`,
  F=10 33-digit split f=1 floor 2393).
- `(3,12)`/`(3,6)`: re-ran both verifiers (exit 0); `(3,6)` certificate contains
  1005/5666/1510/7176 frozen counts; `D=3·Φ_{h+1}(331)` verified exactly for
  h=4,6,130; bank dump 14/72 list and 20/16/4 label counts.
- EvidenceAudit: 417/389/21/7, 2,549/21,779/20/3,849, S0 (2) and S2 (5) reproduced;
  `OvernightEvidenceAudit/Verify.py` exit 0 (38 s, all assertions); S0 entry points
  exit 1 with `Check31Masks` as claimed.
- `validate_dump.py` from the bank dir: exit 0.
- `Sources/Python/RepositoryStructureChecks.py`: 58 issues, same baseline; report
  mentions no failing link.
- All §6 commands: 11 main verifiers exit 0; 5 tamper tests exit 0; only
  `bank_dump.py` needs the WSL bank (fails on Windows as expected).

## 7. Audit-side note (side effect and scope)

- Replaying the documented §6 commands is **not fully read-only**:
  `Overnight3-6/Verify.py` regenerates `Overnight3-6/Certificate.json` and
  `Overnight3-12/Verify.py` / `Overnight11-18/Verify.py` / EvidenceAudit
  `Verify.py` rewrite their certificates (the latter three happened to reproduce
  their quoted SHA-256; `(3,6)` did not, because it pins the ledger hash).  The
  regenerated `(3,6)` certificate still verifies (exit 0); the replay recomputes the
  same claims and only the `frozen_inputs["AstraFinalAfternoon2400/Results.json"]`
  hash differs (pre-replay bytes not retained, so no byte-diff).
- I did not edit the report.  No new broken links, no ledger edit, no commit.
- Scripts/hashes: `OvernightAudit/audit_report_factcheck.py`
  `f5ff509b046d3de463f3151398709ce4125274b33d0172cdf9f7bf8ff6c3285a`;
  summary `OvernightAudit/report_factcheck.json`
  `a0b2fa02593ec0ca81dda43347fabbe7149d7db5ae379717c56ec847486decf4`;
  `OvernightAudit/report_structure_checks.txt` (issues=58);
  `OvernightAudit/report_repro_results{,2}.txt`.

**Bottom line:** the consolidated report is honest and evidence-aligned on every
headline and closure claim; before it is published, fix the two numeric errors
(bank labels 20/16/4, DISCOVERY-ONLY 389), the generated-certificate hash pin,
the ledger numbers/“no new entries” staleness, the `(31,268)` 24,492→24,187
defect and `O1/O2` naming, the `(7,34)` status, and the reproduction-command paths.
