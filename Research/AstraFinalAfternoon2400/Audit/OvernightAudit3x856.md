# Audit receipt — `Overnight3-856` (`Q_s = 2·3^s − 1`, window 680 ≤ s ≤ 856)

- **Task:** team task-9, independent adversarial audit (auditor `auditor-one`).
- **Repository:** `E:\PerfectNumbers`, branch `overnight-frontier-2400` (not switched,
  nothing committed: `git status` shows only untracked directories, HEAD `1ed12990`).
- **Audited deliverable:** `Research/AstraFinalAfternoon2400/Overnight3-856/`
  (`REPORT.md`, `certificate.json`).  The worker's builder/discovery code was **not**
  read or imported; only the published report/certificate and my own arithmetic were used.
- **Date:** 2026-11-28/29 (+08:00).
- **Verdict: ACCEPT WITH SCOPE.**
  * The arithmetic is correct and fully re-derived independently: my script makes
    **1980 independent checks, 0 failed** (exit 0).
  * The declared scope is honest: external Euler, `alpha = 1`, multiplier `m = 1`,
    680 ≤ s ≤ 856 only; no key and no shard closure is claimed.
  * The only non-elementary inputs are the two depth bounds, which are imported theory
    (cited and, as far as the documents go, correctly cited) — the report says so.

## 1. Inputs and hashes (verified against the report table)

| file | SHA-256 | matches REPORT.md? |
|---|---|---|
| `certificate.json` | `4d53f948427a10f4a29c87a097a4febddc3c28fb08c3b30b44361ec598ec714a` | yes |
| `verify_certificate.py` | `d2d58ca186a04002803cc3ee32aadc0a9cdb7b163303de16e84ace23793b3f98` | yes |
| `tamper_test.py` | `2568a0d2c2b3299e26515c31b53f499299aecb4214a07886eb1026a36b6f1306` | yes |

## 2. Exact commands and exit statuses

From `Research/AstraFinalAfternoon2400/Overnight3-856/`:

```
python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate.json
    -> EXIT 0   (all PASS lines; prints "EXIT 0"; cert sha256 echoed correctly)
python -I -S -B -X int_max_str_digits=0 tamper_test.py
    -> EXIT 0   ("PASS: all 10 mutations rejected")
```

My own audit (from `Research/AstraFinalAfternoon2400/OvernightAudit/`):

```
python -I -S -B -X int_max_str_digits=0 audit_r1_856.py ../Overnight3-856/certificate.json
    -> EXIT 0   ("AUDIT R1: ALL 1980 INDEPENDENT CHECKS PASSED")
```

Logs kept here: `OvernightAudit/audit_r1_856.py`,
`OvernightAudit/r1_audit_output.txt`,
`OvernightAudit/worker_r1_verify_output.txt`,
`OvernightAudit/worker_r1_tamper_output.txt`.

## 3. What I recomputed myself (stdlib only, own code, no worker imports)

1. **The integer.** For every s = 680…856 (177 values):
   `Q_s = 2*3^s − 1`; `Q_s + 1 == 2*3^s`; `Q_s ≡ 1 (mod 4)`; `1 < Q_s < 10^2400`;
   `Q_s` odd and `Q_s ≡ 2 (mod 3)`.  All 177/177 pass.
2. **The four families from first principles.** For each claimed `(p, e, r)` I
   brute-forced the multiplicative order of 3 mod p, found the unique e in [0, r) with
   `2*3^e ≡ 1 (mod p)`, and recomputed the member list `{s in [680,856] : s ≡ e mod r}`:
   * F1: p=5, ord₅(3)=4, e=1, 44 members;
   * F2: p=7, ord₇(3)=6, e=4, 30 members;
   * F3: p=23, ord₂₃(3)=11, e=4, 16 members;
   * F4: p=31, ord₃₁(3)=30, e=6, 6 members.
   Each member satisfies the exact integer division `Q_s mod p == 0` with `1 < p < Q_s`.
   The certificate's family blocks (`prime`, `modulus`, `residue`, `order_of_3`,
   member lists) agree exactly with my re-derivation.
3. **Union / overlaps / complement.** Union = **90**, complement = **87**;
   |F1∩F2| = 0, |F1∩F3| = 4, |F2∩F3| = 2, F4 disjoint from all.  The certificate's
   `family_covered` and `remaining` lists equal my independently computed sets/lists.
4. **Every one of the 87 complement certificates.** Exactly one record per complement
   index, no duplicate, no missing record.  For each:
   * divisor branch: integer, `1 < d < Q_s`, `Q_s mod d == 0`, `d < 2^64`, and `d` prime
     by deterministic Miller–Rabin with bases 2,3,5,7,11,13,17,19,23,29,31,37 (valid below
     3.317·10^24) plus trial division — **81** such records, all valid;
   * Fermat branch: `gcd(2,Q_s) = 1` and `pow(2, Q_s−1, Q_s) != 1` computed by me —
     **87/87** records valid (all carry base 2);
   * **6** records are Fermat-only: `{680, 691, 692, 740, 743, 800}` — exactly the six
     the report lists.
5. **End-to-end.** For all 177 s I re-checked a valid compositeness proof directly from
   the integers (family divisor, explicit divisor, or Fermat witness): **177/177
   composite**.  Certificate `counts` (`indices=177, family_covered=90, remaining=87,
   explicit_divisors=81, fermat_only=6`) match the recomputation.
6. **Honesty of scope.** Certificate `statement` explicitly says it does **not** close
   `(3,856)` and does **not** close any canonical shard; `scope.multiplier_m = 1`,
   `euler_role = "external Euler prime, alpha = 1"`, window `[680,856]`; the report
   §1.3/§8 list the same exclusions (m ≠ 1, alpha ≥ 5, internal Euler, s outside the
   window, full key, shards).  No closure overclaim found.
7. **Theory inputs are cited, not invented.** Checked that the cited documents exist in
   the repo and state the claimed bounds: `Three/Proof856.md` (exterior emitter s ≥ 696,
   interior emitter s ≥ 678), `Three/Proof856Prefix.md` (refinements to exterior s ≥ 699
   and interior s ≥ 680, so s ≥ 680 in both roles), `LiteratureBreakthrough2400/
   MultiplierWindows.md` §2 (44+30+10+6 = 90; at most 87 left), and
   `VerificationPlan.md` item 2 (`m=1, q_s = 2·3^s−1, 680 ≤ s ≤ 856`, at most 87
   obligations), plus the v3 upper bound s ≤ 856 (`v3(σ(N)) = v3(2N) = 856`).
   I did not re-prove these documents (out of this audit's scope); the report labels
   them as imported theory.

## 4. Worker verifier and tamper test (run, not relied on)

`verify_certificate.py` recomputes the index lists, family membership and every
certificate integer itself (deterministic MR for divisors, exact `Q_s` arithmetic,
Fermat witnesses) and only asserts the certificate's declared scope strings — it does
not take any certificate-supplied number on trust for the arithmetic.  Its 10-mutation
tamper test rejects all 10 (family prime changed, family membership/coverage corrupted,
divisor +2, record dropped/duplicated, non-strict divisor, invalid Fermat base, scope
m changed, counts corrupted).  Exit codes: verifier 0, tamper 0.  My independent script
reached the same results without using either.

## 5. Concerns / gaps (none REJECT-level)

1. **The depth window is imported.**  680 ≤ s ≤ 856 is the cited theory input
   (Proof856/Proof856Prefix).  If those documents are wrong the scope changes.  The
   report states this explicitly; I only citation-checked, not re-proved.
2. **Bounded-search statement.**  For the six Fermat-only indices the report claims a
   bounded search found no divisor (all p < 10^9 plus factordb hints).  That negative
   search claim is not independently re-run here (the discovery program is excluded from
   evidence by the task); it is irrelevant to validity because the base-2 Fermat witness
   is a complete compositeness proof — I verified all 87 witnesses myself.
3. **Factordb provenance of 14 divisors** is stated as a hint only; the certificate is
   self-contained because every one of the 87 also has a Fermat witness.  Confirmed by
   my recomputation (87/87).
4. No arithmetic error, no missing/duplicate index, no scope overclaim was found.

## 6. Single most important checked fact

Independently of the worker code, I confirmed **Q_s is composite for every one of the
177 exponents s = 680…856**: the four congruence families cover 90 indices by exact
division, and for all 87 complement indices my own `pow(2, Q_s−1, Q_s)` yields a value
≠ 1 with `gcd(2,Q_s)=1` (and 81 of them also have an exact prime divisor that my
deterministic primality test accepts).  The labelled conditionality (external Euler,
alpha = 1, m = 1, cited depth window) is honest.

- **Verdict: ACCEPT WITH SCOPE.**
