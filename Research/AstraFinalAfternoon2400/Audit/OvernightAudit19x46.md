# Independent audit: (19,46) overnight triage result

**Audit target.** `Research/AstraFinalAfternoon2400/Overnight19-46/` (branch
`overnight-frontier-2400`, working tree, no commits): `certificate.json`,
`verify_certificate.py`, `REPORT.md`. Audited result: "81 new joint weighted-price exclusions on
the q^6 fiber of the exact key (19,46); reconstructed domains; new forced primes 43,71 from
sigma(q^6) and 23 from sigma(q^10); roughness of sigma(q^12) (no prime factor <= 10^6); q^12
level split 564 -> 222 with 81 outside / 141 inside".

**Audit task:** team board `task-30`, owner `root3-856`, same branch. New files only under
`Research/AstraFinalAfternoon2400/OvernightAudit/` and this receipt. Builder scripts
(`assemble_certificate.py`, `joint_price_grid.py`, `q12_level_dump.py`) were **not read** and are
not evidence; the audit uses only `certificate.json`/`REPORT.md`/`verify_certificate.py` as the
objects being checked and its own independent code.

**VERDICT: ACCEPT WITH SCOPE** -- the 81 pair exclusions, the exact domains, the forced-prime /
roughness facts and the q^12 564->222 / 81-141 split are independently reproduced and may be
registered as the stated **conditional** result. One minor numerical mis-statement in the
obstruction map is flagged for correction (C4); it does not affect any exclusion. No key and no
shard is closed, exactly as the report states.

---

## 1. Audited artifact digests (SHA-256)

| artifact | sha256 |
|---|---|
| `Overnight19-46/certificate.json` | `b22f39d4b22ab28c080aacaad8ae98649840eadaec87a815ff1794dd8d3e2d47` |
| `Overnight19-46/verify_certificate.py` | `a7c19f3bfe8021991772ddb5c7cfc3d74b75133aa7af46e1cc1669d344082406` |
| `Overnight19-46/REPORT.md` | `9f2ac7df526cc004b9e94c99e5590ff4af0b0428af3c44df28c15b86d2917b48` |

Audit implementation (this receipt's own code): `OvernightAudit/audit_price.py` (weighted price
reimplemented from scratch, no import of `Price46`/`Weighted`), `audit_stage1.py`,
`audit_children.py`, `audit_joint.py`+4 chunks, `audit_joint_merge.py`, `audit_q12.py`,
`audit_compare.py`, `audit_tamper.py`. All stdlib-only Python 3.11, run with
`python -I -S -B -X int_max_str_digits=0` where applicable.

---

## 2. What the auditor independently recomputed

### (1) q and the base primes (PASS)

* `q = sigma(19^46) = (19^47-1)/18` recomputed exactly; `q mod 4 = 1`.
* Primality of `q` verified by replaying its chain in the pinned
  `Research/Night2400/C11/DeepLeaves.json.gz` ECPP book (SHA-256
  `ba8eefff35a63aa1dc0c45fb0cd29d565d4f017ed9a2caa200f5930599a5d72b` pins the file; the chain
  is replayed with the repository-wide pure-integer ECPP level kernel `PrimeCheck.level`, and the
  chain terminus is checked with a deterministic 64-bit MR kernel written for this audit).
* `A6 = 2247860239402417332211` (3 mod 4, chain in the same ECPP book), `A10 = 4098026841288271`
  (3 mod 4, < 2^64, deterministic MR), `D = 1252106774386973` (1 mod 4, < 2^64, deterministic MR)
  all proved prime; exact divisibilities `A6 | sigma(q^6)`, `A10 | sigma(q^10)`,
  `D | sigma(q^6)` re-divided.

### (2) Direct domains and published exclusions (PASS)

Own implementation of the necessary-condition filter (X = 19^46 q^k, S = sigma(19^46)sigma(q^k),
C = S/gcd(S,X), monotone cutoff on Y*s > 10^2400) reproduces:

* `v_A6 in {2,4,...,38}` (19 values), first raw overflow index **78**;
* `v_A10 in {2,4,...,36}` (18 values), first raw overflow index **76**;
* `v_D` in **41** values (list identical to the certificate), first raw overflow **110**.

These equal the certificate's stored lists exactly (checked element by element).
The 13 published second-child exclusions were then **recomputed with the audit's own price
implementation**: `v_A6 = 30,32,34,36,38` and `v_A10 = 22,24,...,36` all give strict `V > 10^2400`
(see `OvernightAudit/children_audit.json`), leaving `v_A6` even 2..28 and `v_A10` even 2..20.
Replaying the reviewed packets `TenNext/VerifyAlternate.py` (exit 0) and `TenNext/VerifyDOne.py`
(exit 0, 15.3 s combined) confirms the D projection: 41-value domain, closed set
{odd values, 5..53, and even 36..54}, D^1 tree empty, so the remaining D exponents are exactly
even 2..34.

### (3) Forced primes / roughness (PASS, exact)

Complete trial division of `Phi_7(q)`, `Phi_11(q)`, `Phi_13(q)` by **every** prime <= 10^6 (sieve
of all 78,498 primes; exact `rem % p` division) gives:

| integer | small prime factors <= 10^6 | consequence |
|---|---|---|
| `sigma(q^6) = Phi_7(q)` | **43, 71** (once each) | 3 mod 4 => `43^2, 71^2 | N` |
| `sigma(q^10) = Phi_11(q)` | **23** (once) | 3 mod 4 => `23^2 | N` |
| `sigma(q^12) = Phi_13(q)` | **none** | every prime factor of C = sigma(q^12) > 10^6 |

The forcing argument is exact: each `sigma(q^k)` is odd, coprime to `19^46 q^k`, and divides
`sigma(N) = 2N`; the parity fact used for `p^2 | N` (any prime `p = 3 mod 4` has even exponent in an
odd perfect number) is the standard textbook lemma, not a new claim.

### (4) The 81 joint price exclusions (PASS, independently recomputed)

The auditor wrote a from-scratch implementation of the reviewed weighted supplier price
(`OvernightAudit/audit_price.py`, ~250 lines, no import of `Price46`/`Weighted`):
prefix `(19^46, q^6, A6^f, D^g)`, weights `(1,2,1,1)`, caps `(46,5,f-1,g-1)`,
`V = X*M/prod_r E_r` with the complete CRT enumeration of all rows `r^h` with
`m_w(r,h) > r^h` (low exponents by full per-target order/level CRT; high exponents by the weighted
pigeonhole `r^h < p^{H v_p}` per target), all arithmetic exact integer/Fraction.

Result over the full 238 even pairs (f in 2..28, g in 2..34):

* **zero** exceptional rows `E_r > 1` for every one of the 238 prefixes; hence
  `V = X*M = 19^92 * q^16 * A6^{2f-1} * D^{2g-1}`;
* `V > 10^2400` for **exactly 81** pairs; this set is **identical** to the certificate's 81 listed
  pairs (exact set equality, empty symmetric difference);
* the 81-pair set equals exactly `{(f,g): 19^92 q^16 A6^{2f-1} D^{2g-1} > 10^2400}` (explicit
  integer comparison), and the joint domain is 238 - 81 = **157** pairs;
* projection statement confirmed: the `f = 2` row survives for all 17 `g`, and the `g = 2` column
  survives for all 14 `f`; therefore the published projections `v_A6 in 2..28`, `v_D in 2..34`
  are **not** shrunk (as the report states);
* cross-validation of the implementation: it reproduces the reviewed kernel's `V` digit count on
  controls, e.g. `(f,g)=(2,2)` with weights (2,4,2,2) gives `V` with exactly 2041 decimal digits
  (as the report claims) and the q^12 price has 3467 digits with 4 loss entries, matching the
  reviewed kernel's `Price46.price`; all 238 V>B booleans agree with the certificate.

### (5) q^12 level split (PASS, with one reviewed substep noted)

Using the audit's own price for `P = (19^46, q^12)` (weights (2,4): `V > 10^2400`, 4 loss entries,
caps 46/11) and the auditor's own transcription of the balanced-emitter lower bound, the full
564-vector loop `(a,j) in 47 x 12` gives exactly:

* 289 vectors fail `lo > floor(B k / V)` (price), 0 size/external-size failures;
* 53 have neither a possible outside emitter (`X C pi (2pi/3) > B`) nor an admissible inside
  emitter (balanced bound);
* **222 necessary level pairs** remain, of which **81** allow a possible outside emitter and
  **141** require an ordinary emitter inside C;
* the 222-pair set is element-wise identical to the certificate's list and equals the documented
  ranges (`j=6: a=7..46`; `j=7,8,9: a=0..46`; `j=10: a=0..40`).

Substep note: 274 of the 564 vectors reach the reviewed **interior Euler window** check
(`InteriorPrice` kernel) which the auditor did not re-implement from scratch; that substep is
covered by replaying the reviewed `TenNext/Verify46.py` (exit 0 in 104.6 s) and by the fact that the
counts above do not depend on its internal mechanics (the interior assertions only certify that
pi is exterior for those vectors).

### (6) Verifier and obstruction-map inspection

* `python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate.json` (in
  `Overnight19-46/`) exits **0** in **149 s**, printing certificate sha256
  `b22f39d4...` and all PASS lines; captured in `OvernightAudit/replay_verifier.log`.
* The verifier is not vacuous for the new claims: it re-derives `q`, the ECPP chains, the
  divisibilities and domains, re-runs the price for each of the 81 pairs (not just a stored
  boolean), redoes the trial division to 10^6, recomputes the 564-vector q^12 loop, and compares
  the certificate's lists/counts; `--no-q12` is a documented fast partial mode (default run is
  full).
* Mutation test (`OvernightAudit/audit_tamper.py`): a certificate with a wrong joint weight vector
  `(1,1,1,1)`, and one where a listed exclusion is replaced by the non-excluded pair `(2,2)`, were
  both **rejected** (exit 1); the honest certificate is accepted.
* Obstruction map: the report claims no closure of (19,46) and none is implied by any recomputed
  item (verified textually and mathematically). The numbers "81 of 238", "157", "2 of the 141
  levels have slack below 10^6", "V about 2041 digits at (2,2)", and the quoted C11 counts
  "22 of 36 / 82 of 92" all check out.

---

## 3. Concerns (none block registration of the scoped result)

**C1 (independence of the shipped verifier).** `Overnight19-46/verify_certificate.py` imports the
same `Price46`/`Weighted` price kernel that the builder used, so its "recomputation" is not
independent of the price implementation. This audit closes that gap with its own implementation
(`audit_price.py`), which agrees on all 238 V>B booleans and on control digit counts. For the 81
pairs the agreement is particularly transparent: the audit finds **no loss entries at all**, so
`V` is the explicit integer `19^92 q^16 A6^{2f-1} D^{2g-1}` and the exclusion set is exactly
`{V > 10^2400}`.

**C2 (price-lemma completeness is cited, not re-proved).** The completeness of the CRT/pigeonhole
enumeration rests on the reviewed weighted-price lemma (`Ten/ProofFull.md`). The audit
re-implements the enumeration and reproduces its output, but does not re-prove the paper lemma;
this is the same standard as other accepted packets in the repository.

**C3 (interior-Euler substep in q^12).** The 222-vector reduction's "pi cannot lie inside the
sigma-block" step (274 vectors) relies on the reviewed `InteriorPrice` kernel; it was not
independently re-implemented here. It is corroborated by the reviewed verifier replay (exit 0) and
by the independent reproduction of the same 222/81/141 counts and level list.

**C4 (minor numeric mis-statement in the obstruction map).** `REPORT.md` §3 says the inside slack
`B/(X C pi max(1,low))` "ranges from ~10^2 to ~10^35"; the audit's recomputation gives
`10^2.11 .. 10^339.86` (maximum at `(a,j) = (0,9)`). The claim "just 2 of the 141 levels have slack
below 10^6" is correct (`(39,10),(40,10)`). The error is in the *conservative* direction for the
reported obstacle (the real gap is larger, i.e. further from closure), so it changes no exclusion;
recommend correcting "~10^35" to "~10^340" before registering the obstruction-map text.

**C5 (inherited branches).** The D-projection exclusions and the 12 of the 13 children come from
previously reviewed packets; the auditor replayed those verifiers (exit 0) and recomputed the 13
children with its own price, but did not re-derive their deeper historical trees. This is outside
the new claims being registered.

**C6 (standard parity lemma).** The step `43,71,23 = 3 mod 4 => squares divide N` uses the
textbook OPN parity lemma (primes `3 mod 4` have even exponent); accepted as standard.

No other discrepancy, vacuous check, or unsupported claim was found for the new results.

---

## 4. Commands and timings (all exits 0 unless stated)

| command | result |
|---|---|
| `python -u audit_stage1.py` | PASS: q ECPP, residues, domains 19/18/41 (overflow 78/76/110), forced 43,71 / 23 / none (0.2 s) |
| `python -u audit_joint.py` x4 chunks + `audit_joint_merge.py` | 238 pairs: exactly 81 V>B, set equal to certificate, E=0 everywhere, projections unchanged |
| `python -u audit_children.py <batches>` (`ch*.log`) | 13/13 children strict V > 10^2400 with own price |
| `python -u audit_q12.py` | PASS: 289/53/222, 81 outside / 141 inside, pairs identical, slack stats (14.8 s) |
| `python -u audit_compare.py` | all reconciliation checks True (except C4 slack range) |
| `python -I -S -B Research/FinalNight2400/TenNext/Verify46.py` | exit 0, 104.6 s (reviewed packet replay) |
| `python -I -S -B Research/FinalNight2400/TenNext/VerifyAlternate.py` and `VerifyDOne.py` | exit 0/0, 15.3 s |
| `python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate.json` (Overnight19-46) | exit 0, 149 s |
| `python -u audit_tamper.py` | baseline exit 0; both mutations rejected (exit 1) |

## 5. Audit files

`OvernightAudit/`: `audit_price.py` (`4c92b0f4...`), `audit_stage1.py` (`5653ebbe...`),
`audit_children.py` (`85b484e8...`), `audit_joint.py` (`a5899606...`),
`audit_joint_merge.py` (`50d463b9...`), `audit_q12.py` (`56ccdebc...`),
`audit_compare.py` (`8f970113...`), `audit_tamper.py` (`d06d3ac9...`), plus the JSON/log outputs
`audit_stage1.json` (`fa82e4e9...`), `children_audit.json` (`71e20ea2...`),
`joint_audit_merged.json` (`93b5465d...`), `q12_audit.json` (`172962be...`),
`audit_compare.json` (`8dbeb8f9...`), `replay_verify46.log` (`760332d1...`),
`replay_verifier.log` (`0a258b7b...`).

**Registration statement.** Accepted, with scope: the (19,46) first q-fibers 6, 10, 12 remain open;
the joint q^6 domain is refined by the 81 strictly-excluded `(v_A6,v_D)` pairs (238 -> 157); the
forced-prime/roughness facts and the q^12 564 -> 222 (81/141) split are exact and re-derived; the
key and every shard remain open. C4 should be corrected in the obstruction-map text before the
report is treated as final.
