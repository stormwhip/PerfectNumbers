# Independent audit — (3,856) E3, alpha=1, multiplier windows

**Auditor:** `root31-268` (independent of worker `root3-856`; no build/discovery/
FactorDB files were read as evidence, only `REPORT.md` + the certificates).
**Task:** team task-18. **Date:** 2026-11-28 (session time).
**Scope audited:** `Research/AstraFinalAfternoon2400/Overnight3-856/`

* required: `certificate_m1_m5_m17.json` — m in {1,5,17}, 680 <= s <= 856;
* optional: `certificate_m_le_1001.json` — 334 multipliers, m <= 1001, gcd(m,6)=1.

**Verdict**
* Required scope: **ACCEPT** (independently re-derived, 3,322 machine checks).
* Optional scope: **ACCEPT WITH SCOPE** — full independent structural + family
  audit of all 334 blocks; per-record/Lucas re-verification is a spot audit
  (1,871 of 17,674 records; 14 of 214 Lucas proofs). The worker verifier (which
  checks all) was re-run and passed; the residual limitation is stated in §4.
* The certificates are **conditional** on the cited theory window
  (`s <= 856` from v3 balance, `s >= 680` from Proof856/Proof856Prefix); those
  theory inputs were not re-proved here (out of the declared certificate scope).
* The results do **not** close the canonical (3,856) key or any shard; the
  survivor(s) are open Euler-prime branches. This matches the REPORT and the
  worker verifier's own scope NOTE.

---

## 1. Certificate identity

| certificate | sha256 | matches REPORT |
|---|---|---|
| `certificate_m1_m5_m17.json` | `594cec00abfe3b318b94a396c4e57a642b9631fea23edd20de2d41958ef0d073` | yes |
| `certificate_m_le_1001.json` | `66044847bf271ee5dee5f8c3f331247967b050da6f9704beb126a7ec4d5cab2f` | yes |
| legacy `certificate.json` (v1, m=1) | `4d53f948427a10f4a29c87a097a4febddc3c28fb08c3b30b44361ec598ec714a` | yes |

## 2. Required-scope audit (m = 1, 5, 17) — PASS

Independent stdlib reimplementation (`OvernightAudit/audit_required_3x856.py`):

1. **Candidates (531).** For every (m,s), s = 680..856, recomputed
   `q = 2*m*3^s - 1`, checked `q+1 = 2*m*3^s`, `q = 1 (mod 4)` (Euler role) and
   `q < 10^2400`; all hold.
2. **Families.** Re-derived from first principles: each listed p is prime
   (p <= 300000), the order of 3 mod p is recomputed exactly (factoring p-1 and
   testing the prime-cofactor reductions), `2*m*3^e = 1 (mod p)`, the member
   list is exactly the window congruence class `s = e (mod order)`, and
   `q_{m,s} = 0 (mod p)` for every covered (m,s). For m=1 the family primes are
   exactly the four paper families **{5, 7, 23, 31}**; m=5 has 22 families
   (91 covered), m=17 has 23 families (134 covered). Total family-covered 315.
3. **Composite records (215).** Structural split exact for every m:
   `remaining = window - family_covered` (87/86/43 = 216),
   `records = remaining - survivors` (87/86/42 = 215).
   * 190 records: explicit divisor `1 < d < q`, `q % d = 0`, `d` proven prime
     by deterministic fixed-base Miller-Rabin for `d < 2^64` (max divisor
     60 bits), divisor bit length exact.
   * 25 records: no divisor, Fermat base 2 with `2^(q-1) != 1 (mod q)`,
     an exact compositeness proof.
4. **Independent probable-prime sweep.** A deterministic-base Miller-Rabin sweep
   of all 531 candidates finds exactly one probable prime: **(m,s) = (17,827)**;
   no other candidate even survives a probable-prime test.
5. **Survivor (17,827) Lucas n+1 (BLS 1975 Thm 4) from scratch.**
   `q = 34*3^827 - 1` (397 digits); `q+1 = 2*3^827*17` fully factored with
   prime factors {2,3,17}; `d = 5`, Jacobi(5|q) = -1; per r in {2,3,17}
   `P^2-4Q = 5` (P,Q) = (7,11), (1,-1), (1,-1); exact Lucas sequences via 2x2
   matrix exponentiation mod q give `U_{q+1} = 0` and
   `U_{(q+1)/r} != 0` for r = 2,3,17, and each residue **equals the certificate
   value exactly**. Independence check: `q` is not assumed prime anywhere; the
   BLS theorem is the only primality input. `3^857 != 1 (mod q)` confirms the
   external flag (q does not divide sigma(3^856)).
6. **Totals.** `{'indices':531, 'family_covered':315, 'remaining':216,
   'records':215, 'survivors':1}` matches the certificate exactly.

Command (from repo root):
```
python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/OvernightAudit/audit_required_3x856.py
```
Result: `REQUIRED AUDIT: PASS (3322 checks)`; runtime ~2 s.

## 3. Optional-scope audit (m <= 1001) — PASS WITH SCOPE

Independent stdlib reimplementation (`OvernightAudit/audit_optional_3x856.py`):

1. **Counts.** Multipliers are exactly `{odd m <= 1001, gcd(m,6)=1}` (334
   values), window 177, so 59,118 = 334*177 candidates; scope fields consistent.
2. **Full structural audit of all 334 blocks.** 8,573 families independently
   re-derived (prime p <= 300000, exact order of 3, congruence, exact member
   list); per block `family_covered = union`, `remaining = window - covered`,
   `records = remaining - survivors`, counts exact. Totals recomputed:
   family_covered 41,230; remaining 17,888; records 17,674
   (9,984 with explicit divisor + 7,690 Fermat-only); survivors 214. All match
   `counts_total`.
3. **Survivors exactly = candidates with no composite record.** Verified
   structurally for every block (records are exactly remaining minus survivors);
   the 214 detailed survivor entries agree with the per-block survivor lists
   and their q digit/bit lengths are exact.
4. **Spot audit of 34 multipliers** (incl. m = 1, 5, 17, 1001, the
   survivor-heaviest and record-heaviest multipliers): 1,871 composite records
   re-checked exactly (explicit divisor divides q, deterministic primality for
   d < 2^64; or Fermat base witness) and 14 survivor Lucas n+1 proofs
   re-derived from scratch (full q+1 factorisation, Jacobi, per-r (P,Q),
   `U_{q+1}=0`, `U_{(q+1)/r}!=0`, residue equality, external flag).
   Note: the optional certificate uses several discriminants
   d in {5,-7,-11,13,17,21}; the BLS check was generalised to the certificate's
   own d (P^2-4Q = d) — no defect, all sampled proofs pass.
5. An independent MR probable-prime sweep on every sampled block equals that
   block's survivor list (no hidden prime, no missing survivor) in the sample.

Command:
```
python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/OvernightAudit/audit_optional_3x856.py
```
Result: `OPTIONAL AUDIT: PASS (76656 checks; full structural audit, 8573
families; 1871 records / 14 Lucas proofs sampled)`; runtime ~30 s.

## 4. Worker verifier and tamper test (re-run by the auditor)

```
cd Research/AstraFinalAfternoon2400/Overnight3-856
python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate_m1_m5_m17.json
  -> EXIT 0 (1.5 s), all PASS, verdict m=1/5 excluded, m=17 one open survivor
python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate_m_le_1001.json
  -> EXIT 0 (129.5 s), all PASS, 334 declared multipliers, 214 open survivors
python -I -S -B -X int_max_str_digits=0 tamper_test.py
  -> EXIT 0: all 15 mutations rejected; legacy v1 certificate also accepted
```
Captured in `OvernightAudit/worker_verify_required.txt`,
`worker_verify_optional.txt`, `worker_tamper.txt`.

**Optional-scope limitation (explicit).** The independent audit fully checks the
structure/families/counts of all 59,118 candidates and re-verifies a 10.6%
sample of records and 6.5% sample of Lucas proofs; the remaining records are
covered only by the worker verifier (which was re-run and passed). No independent
counterexample was found. If full independent coverage of the optional scope is
required, the audit script can be extended to all 17,674 records / 214 proofs
(estimated ~3–5 min of exact big-int arithmetic).

## 5. Concerns / notes

1. The certificates are conditional on the theory window and on the E3 /
   external-Euler / alpha=1 domain, all cited from other repository results;
   they do not re-prove those theory inputs. This is stated in REPORT §1.1 and
   §8 and matches the task's declared scope.
2. `m in {1,5,17}` and `m <= 1001` are declared scopes, not exhaustions of all
   multipliers; multipliers m > 1001 (or with gcd(m,6)>1) are untouched.
3. The optional certificate's m=1 block uses 20 discovered families
   (122 covered, 55 records), while the required certificate's m=1 block uses
   the 4 paper families (90 covered, 87 records). Both are valid and were
   independently verified; this is a redundancy difference, not an
   inconsistency.
4. Fermat-only records are genuine compositeness proofs (base 2 witness);
   they are not open cases.
5. MR probable-prime tests were used only as independent sanity, never as a
   primality proof; all survivor primality is by exact BLS n+1 arithmetic.
6. No key/shard closure is implied; the single required survivor (17,827) and
   the 214 optional survivors remain open Euler-prime candidate branches.

## 6. Audited artefacts

| file | sha256 |
|---|---|
| `OvernightAudit/audit_required_3x856.py` | `74439ca3c497e431833b1e1594976e8d866c68161d541b24cfef9717e2ad3a84` |
| `OvernightAudit/audit_optional_3x856.py` | `dde4aa28d5d2fc8d3a7e3a87b5781a5585d10eb712fd305f579b909644cdddad` |
| `OvernightAudit/audit_required_out.txt` | captured PASS output |
| `OvernightAudit/audit_optional_out.txt` | captured PASS output |
| `OvernightAudit/worker_verify_required.txt` | worker verifier, EXIT 0 |
| `OvernightAudit/worker_verify_optional.txt` | worker verifier, EXIT 0 |
| `OvernightAudit/worker_tamper.txt` | 15/15 mutations rejected |
