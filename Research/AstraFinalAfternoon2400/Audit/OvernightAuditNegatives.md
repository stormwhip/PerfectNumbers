# Audit receipt — three NEGATIVE/obstruction reports: `(3,12)`, `(3,6)`, `(11,18)`

- **Task:** team task-22, independent adversarial audit (auditor `auditor-one`).
- **Repository:** `E:\PerfectNumbers`, branch `overnight-frontier-2400` (not switched,
  nothing committed by me).  My new files are only under
  `Research/AstraFinalAfternoon2400/OvernightAudit/` and this receipt.
- **Audited deliverables:**
  `Overnight3-12/{Report.md,Verify.py}`, `Overnight3-6/{Report.md,Verify.py}`,
  `Overnight11-18/{Report.md,Verify.py}` (plus their certificates).  No discovery
  code was imported; the two frozen forest recurrences used for bound checks are my
  own transcriptions from the frozen Compose/PivotCheck conventions.
- **Date:** 2026-11-28/29 (+08:00).

## VERDICT (per key)

| key | report status | audit verdict |
|---|---|---|
| `(3,12)` | PARTIAL, blocked for closure | **OBSTRUCTION ACCEPTED** |
| `(3,6)` | PARTIAL, blocked for closure | **OBSTRUCTION ACCEPTED** |
| `(11,18)` | PARTIAL, blocked by missing discovery/factorization evidence | **OBSTRUCTION ACCEPTED WITH UPDATE** |

**PROMINENT: no gap was found that reopens any key, and no report claims a closure
it does not have.**  All three reports are honest negatives: they claim no branch,
key or shard closure, and their machine-checked content is reproducible.  The one
material update is on `(11,18)`: its stated *reason* (“missing
discovery-and-factorization evidence”) was true for the **git-committed** tree, but
the working tree now contains an **untracked** local factor bank plus a parallel
packet (`Overnight11-18b`) that fully factors `D` for six of the 21 residuals and
builds forests from it; I independently verified those forests are still
**all < 10^2400**, so `(11,18)` remains OPEN, not reopened.

## 1. Exact commands and exit statuses

All from the repository root, `python -I -S -B -X int_max_str_digits=0`:

```
Research/AstraFinalAfternoon2400/Overnight3-12/Verify.py   -> EXIT 0  (~2.8 s)
Research/AstraFinalAfternoon2400/Overnight3-6/Verify.py    -> EXIT 0  (~5.6 s)
Research/AstraFinalAfternoon2400/Overnight11-18/Verify.py  -> EXIT 0  (~13 s)
```

My own audit scripts (from `OvernightAudit/`):

```
python ... audit_neg_3x.py     -> EXIT 0  (148 independent checks)
python ... audit_neg_1118.py   -> EXIT 0  (332 independent checks; ~1m53s)
```

Logs: `OvernightAudit/audit_neg_3x_output.txt`,
`OvernightAudit/audit_neg_1118_output.txt`,
`OvernightAudit/worker_{3x12,3x6,11x18}_verify_output.txt`.

## 2. `(3,12)` — witness-family soundness and “coverage ≠ exclusion”

**Recomputed independently:**

1. **Reconstruction.** `sigma(3^12) = 797161` (prime), `sigma(797161) = 2·398581`
   (398581, 547 prime).  The three terminal branches are
   `A = 3^12·797161^1·398581^102`, `B = …^108`, `C = 3^12·797161^96`; in A/B the
   Euler prime is forced to 797161 (`≡1 mod 4`, exponent 1), C has no fixed odd row
   (Euler exterior).  `D` odd, nonsquare, coprime to the fixed bases;
   `X·D` has **1155 / 1222 / 1139** digits (>10^1120) with remaining budget
   `B/(XD) < 10^1280`, matching the report.
2. **Tables vs bounds.**  `|S(1200)|=257`, `|S(1700)|=347`, `|S(4400)|=801` (with
   A/B/C breakdowns 189+65+17, 259+84+17, 592+202+23), all **≤** the audited
   coverage bounds 614/562/1723, i.e. the enumerated tables do **not** tighten the
   coverage claim; every listed base is prime and outside the banned set (and outside
   the table’s own fixed bases).  The report/certificate state explicitly that these
   are cardinality/coverage bounds that prove a **new high base exists**, not
   exclusions — verified verbatim in REPORT §4 and `verification_boundary`.
3. **The witness family is logically sound.**  For a candidate base `z` and prime
   `l`, put `e = l−1`.  Then `Φ_l(z) | σ(z^e) = σ(N/…) | 2N`.  If a banned
   `p ∈ {7,11,13,19,31}` divided `Φ_l(z)`, then (since `p ∤ z` would force
   `ord_p(z)=l`, and `p | z−1` gives `Φ_l(z) ≡ l ≠ 0 mod p`, while `p | z` gives
   `Φ_l(z) ≡ 1`) one gets `l | p−1 ≤ 30 < l` — impossible for `l > 31`.  For `l > 3`,
   `3 ∤ Φ_l(z)` (both residue classes).  For the two fixed primes
   `797161−1 = 797160 = 2^3·3·5·7·13·73` and
   `398581−1 = 398580 = 2^2·3·5·7·13·73` have largest prime factor 73, and
   `37 ∤ 797160, 398580`, so the **universal witness `e = 36` (`l = 37`)** cannot
   force the Euler prime or the fixed base into `Φ_37(z)` either; it is even, `≥4`,
   and size-feasible for every candidate (`z ≤ 3737657091169`, `z^36 < 10^2400`).
   I checked this exact modular condition (no order shortcut) for **all 257+347+801
   candidate bases**: no banned prime, no 3, no 797161, no 398581 divides
   `Φ_37(z)`.
4. **Reported survivor counts.**  I recomputed the `l ∈ (73,4000]` admissible pairs
   with exact modular arithmetic and exact size tests: **32052 / 41297 / 83180**
   pairs, per-candidate minima **47 / 47 / 22**, matching the certificate and REPORT
   exactly.
5. **Roughness.**  For the three anonymous blocks `Φ_103(398581)` (572 digits),
   `Φ_109(398581)` (605), `Φ_97(797161)` (567): nonsquare and **no divisor
   `= 1 mod 2n` below 2·10^7** (97087 / 91743 / 103092 wheel points), matching the
   report; hence no prime factor ≤ 2·10^7.
6. **Overclaim check.**  REPORT: “Status: PARTIAL (blocked for full closure). No
   branch, exact key or shard is closed”, “the reduction is a *coverage* statement …
   It does not and cannot exclude one”, “The missing step is therefore genuine new
   mathematics”; certificate boundary: “They do NOT exclude any branch”.  So the
   conclusion is **“no generic-test closure”, not “no closure ever”** — correct.

**Verdict: OBSTRUCTION ACCEPTED.**  The tables cannot be turned into exclusions by
the listed tests; the missing step is genuinely new mathematics.  No key reopens.

## 3. `(3,6)` — domain counts, missing files, same witness family

**Recomputed independently:**

1. **Arithmetic.**  `sigma(3^6)=1093` (prime), `sigma(1093)=2·547`,
   `sigma(1093^2)=3·398581`; `2035349` prime, `ord_2035349(1093) | 157` and
   `v_2035349(sigma(1093^156))=1`; `2035349−1 = 4·7·157·463`, odd divisors below
   `hmax+1=2337` exactly `{7,157,463,1099}`; `sigma(2035349^46)` coprime to 1093.
2. **Five-branch domain counts.**  For
   `B2-102/108/150 = 3^6·1093^2·398581^h`, `B156 = 3^6·1093^156·2035349^46`,
   `B256 = 3^6·1093^256`, I recomputed `X, D, X·D` and the remaining budget:
   `X·D` digits **1152 / 1219 / 1690 / 1525 / 1559**, budget digits
   **1249 / 1182 / 711 / 876 / 842** — all matching the report/certificate; D odd,
   nonsquare, coprime to the fixed bases.  The exact residual supply identities
   `(5,1,h−1)` (B2), `(6,155,45)` (B156), `(6,255)` (B256) follow from the exact
   `v_3 / v_1093 / v_398581` of the fixed sigma rows, verified numerically.
3. **23 → 3 bookkeeping and committed packets.**  The 20 listed closed first
   exponents are distinct, disjoint from `{2,156,256}`, giving 23 historical
   exponents; the committed tree contains the **19** `Full{f}.json.gz` packets plus
   `JoinOne.py` + `OneComplete.json.gz` for f=1, and **no** packet for the three
   remaining branches.  Frozen acceptance numbers (1005 / 5666 / j≥198 / b-bounds)
   are asserted as frozen inputs, not re-derived here (they come from
   `OtherKeys.md`, `Audit150/156.py`, `Valuation256.py`; the latter replays in the
   worker verifier and my run confirms exit 0).
4. **Missing files — genuinely missing.**  `Rough256.py`, `Inverse256.py`
   (`Research/FinalNight2400/Three/`) and `TopBlocks.md` are absent from the working
   tree **and from every git ref/history** (`git log --all --full-history -- <path>`
   is empty; no file of those names exists anywhere in the tree).  The citing docs
   are present and do cite them (`Rough256.md` → the two `.py`; `ProofFirstTwo.md` →
   `TopBlocks.md`).  The report correctly says these conclusions are “not replayed or
   used here”.  (For completeness I also checked `(3,12)`’s cited-missing files:
   `AtomTradeoff.py`, `InverseBoundary12.py`, `PairCap12.py`, `Inverse150.py/.md`
   are likewise absent from all refs.)
5. **Witness family sample.**  Exactly **9585** primes `z ≤ 10^5` outside
   banned/fixed bases × **98** primes `l ∈ (31,600]`; exact integer size-feasibility
   gives **838930** pairs (matching the report; note the worker used floating
   `log10` but the count is correct).  I verified on the whole sample: every banned
   `ord_p(z) ≤ p−1 ≤ 30 < l`, `3 ∤ Φ_l(z)`, and the exact `Φ_37(z)` is coprime to
   3, to the banned primes and to the fixed primes for **all 9585** bases (the
   report’s exact check was over the 1222 primes `z ≤ 10^4`, which I also
   reproduced).  So `e=36` is a universal local-test witness here as well.
6. **Overclaim check.**  REPORT: “Status: PARTIAL / blocked for full closure. No
   branch, exact key `(3,6)` or shard `P3_I00005` is closed”; branch table, witness
   family and “what would close each branch” are consistent with the data.

**Verdict: OBSTRUCTION ACCEPTED.**  The absence of the three cited verifiers is
real (not a bookkeeping oversight), and the branches are not closable by the local
tests.  No key reopens.

## 4. `(11,18)` — data-block claims and the parallel working-tree evidence

**Recomputed independently:**

1. **Pivot/domain.**  `t = sigma(11^18) = 6115909044841454629` prime, `t ≡ 1 mod 4`;
   exact `Coverage.domain` rule gives **37 live firsts / raw tail 127**; the 15
   frozen first forests + nested `f=9` leave exactly the **21** residual firsts
   `{1,2,4,5,8,10,12,16,17,22,24,25,26,28,30,33,36,40,42,46,52}` (matches
   certificate, REPORT, and frozen `ForestCoverage` remaining-22 minus f=9).
2. **Residual mandatory bounds.**  For all 21 residuals I rebuilt `X = 11^18 t^f`
   and `D = S/gcd(S,X)` and verified `floor10(X·D)` = the report’s
   **56, 93, 169, 206, 319, 393, 469, 619, 657, 845, 920, 957, 995, 1070, 1145,
   1258, 1371, 1521, 1596, 1747, 1972** digits, all `< 10^1986 < 10^2400`, with
   `required_gain = 2400 − mandatory`; **the empty forest gives exactly `X·D` for
   both recurrences** (verified), so closure needs a nonempty forest.
3. **Small roots / improved bounds.**  My own trial division of each `D` up to 10^6
   reproduces the certificate’s `small_roots`; the roots-only forest bounds
   (both recurrences) reproduce the report’s “best local bound” column
   **10^61, …, 10^1986** — all far below B, and strict gains where roots exist.
4. **Accepted 15 forests + nested f=9.**  Replayed with my own DP: all 15 strict
   >10^2400; accepted **max gain = 1879** at f=14 (`X·D = 10^544 → floor 10^2423`),
   max achieved floor **3395**; the nested f=9 packet has exactly 1 split, 11 strict
   forest leaves (floors 2400–2957), all ECPP chains consumed.  Hence the
   “not generically resistant” argument is factual: **14 of the 21 residuals need
   less gain than an accepted forest already achieved** (verified list).
5. **Committed-evidence inventory.**  Only `Second-11-18-9.json.gz` is a
   git-tracked `(11,18)` packet; `Forests.json.gz` contains only the 15 accepted
   fibers; no committed packet covers a residual.  So the report’s
   “committed-evidence” statements are literally true.

**The material update (prominent).**  The working tree (all **untracked**, not
committed) now contains:
- `OvernightEvidenceAudit/bank/` — a local factor bank whose table marks `D` as
  **fully factored** for `(11,18)` residuals `f = 1, 2, 4, 10, 22, 28`;
- `Overnight11-18b/` — a parallel packet that uses those factorizations to build
  six full-fiber forests and attempts nested splits.

I verified this parallel evidence myself: for the six, the recorded root products
reproduce `D` exactly, every large node has a frozen ECPP chain, and my own DP gives
full-fiber floors **515 / 1154 / 1298 / 1942 / 1772 / 1992** — i.e. **all strictly
below 10^2400** (matching its report; `Verify21.py` exits 0).  Its split attempts
leave open children `{1,2,4,6,10}` for F=10, `{1,2}` for F=22, `{1}` for F=28, so
**no fiber is closed** and `verification.json` records `all_closed: false,
closures: []`.

**Reconciliation / verdict: OBSTRUCTION ACCEPTED WITH UPDATE.**  For
`(11,18)` the “missing discovery-and-factorization evidence” is (i) exactly right
for the 15 residuals that have no factorization anywhere in the working tree, and
(ii) now stale for six residuals, whose `D` is fully factored in an **untracked**
bank and whose forests are still short (best full-fiber floor 1992; best open split
child 2393, only 7 decimal digits short).  This does **not** reopen the key and does
**not** make the report’s “no closure” wrong; it does mean the report’s obstruction
sentence should be narrowed to “missing **committed** evidence / insufficient
factorization depth”, and the lead should decide whether to register the untracked
bank/11-18b evidence (my audit confirms its bounds and factorization, but it is not
git-committed).

## 5. Additional concerns (none reopens a key)

1. **`(11,18)` wording.**  “No prime divisor of any residual `D` is recorded in the
   committed evidence” is imprecise: the report itself records small prime roots
   found by trial division; the intended meaning (“no committed large factorization
   packet”) is correct, but the sentence should say “no committed factorization
   data”.
2. **`(3,12)` citation nit.**  REPORT §5 says `Inverse150.py` is cited by
   `KernelBounds.md`; the committed `KernelBounds.md` actually links the document
   `Inverse150.md` (both `Inverse150.md` and `Inverse150.py` are absent) — cosmetic.
3. **`(3,12)` tables are conservative but contain `z = 398581`** (a fixed base of
   branches A/B, allowed for branch C); the reports handle this explicitly, so it is
   not an error.
4. **`(3,6)` W1 uses floating `log10`** to count size-feasible pairs; the reported
   838930 is nonetheless exactly correct (my integer recomputation agrees).
5. **All three verifiers exit 0** and their printed data matches the reports; none of
   them claims more than a PARTIAL/blocked status.

## 6. Single most important checked facts

- `(3,12)`: the witness family is **sound** — `e = 36` (`l = 37`) passes every local
  generic test for **all 1405 enumerated candidate bases** (verified by exact
  modular arithmetic), and the 614/562/1723 tables are coverage bounds strictly
  larger than the enumerated 257/347/801 sets.  No branch exclusion is implied; the
  report says exactly that.
- `(3,6)`: the three cited files are **truly absent from all git refs** (and the
  domain/branch/packet counts check out); the same witness family applies, so the
  remaining branches are not closable by the local tests.
- `(11,18)`: `X·D < 10^1986 < 10^2400` for **all 21 residual fibers** and the empty
  forest is exactly `X·D`; the untracked parallel bank+11-18b evidence, which I
  independently verified, factors `D` for six residuals but its forests are still
  **all < 10^2400** — so the key remains open and no closure is hidden or missing.

**Gaps that would reopen a key: none found.**  The three reports are honest
obstruction/triage records; the only actionable item is the `(11,18)` evidence-status
update in §4.
