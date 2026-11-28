# Audit receipt — `Overnight31-268` (canonical (31,268), first fiber 3229^102)

- **Task:** team task-9, independent adversarial audit (auditor `auditor-one`).
- **Repository:** `E:\PerfectNumbers`, branch `overnight-frontier-2400` (not switched,
  nothing committed: `git status` shows only untracked directories, HEAD `1ed12990`).
- **Audited deliverable:** `Research/AstraFinalAfternoon2400/Overnight31-268/`
  (`REPORT.md`, `certificate_nine_terminal.json`, `certificate_deep_cofactor.json`,
  `verify.py`).  The worker's builder/discovery code was **not** read or imported; the
  verifier was read only for logic review and run as a cross-check, never relied upon.
- **Date:** 2026-11-28/29 (+08:00).
- **Verdicts:**
  * **Deliverable 1 (nine-terminal, `H=3`, `3|e_3+1`, Euler = 61): ACCEPT WITH SCOPE.**
    The conclusion is honestly conditional on H0/H1/H2 and L1–L5; every finite claim
    is correct as independently recomputed (my script: 2216 checks, 0 failed).  Gaps
    flagged in §6 below are documentation-level, not defects of the arithmetic.
  * **Deliverable 2 (deep internal-square-source exclusion): ACCEPT.**
    It is a pure unconditional integer statement and I re-derived it completely
    (roots, Hensel lifts, candidate cofactors, no divisor).

## 1. Inputs and hashes (verified against the report table)

| file | SHA-256 | matches REPORT.md? |
|---|---|---|
| `certificate_nine_terminal.json` | `7d634de94c260a854b9b2e4a9bb2376db06bff9da0f5368298ef1c8b55702403` | yes |
| `certificate_deep_cofactor.json` | `fcf81dfde69654a24a0936720f6c5bee99a1b90aa4e540c4ae6fc3003e23e5df` | yes |
| `verify.py` | `04db48666b192a389ca6076e92364beccb70f40fcaaf1484ab80f02b5e315c39` | yes |
| `verify_deep_cofactor.py` | `2e34fdcc6c6d6bc5c641a6793dc0a05bfb4471ff3bdeee4513fa88783291470c` | yes |
| `tamper_test.py` | `aba472feda8e56e9b601a3c9b26f584a65384b5a0f2119c0830663f4819fcef8` | yes |

## 2. Exact commands and exit statuses

From `Research/AstraFinalAfternoon2400/Overnight31-268/`:

```
python -I -S -B -X int_max_str_digits=0 verify.py --quiet
    -> EXIT 0   ("RESULT: ALL CHECKS PASSED (2526 machine checks)")
python -I -S -B -X int_max_str_digits=0 verify_deep_cofactor.py
    -> EXIT 0   ("RESULT: ALL CHECKS PASSED (66 machine checks)")
python -I -S -B -X int_max_str_digits=0 tamper_test.py
    -> EXIT 0   ("TAMPER TEST: PASS (all 9 mutations detected)")
```

My own audit (from `Research/AstraFinalAfternoon2400/OvernightAudit/`):

```
python -I -S -B -X int_max_str_digits=0 audit_r2_268.py \
    ../Overnight31-268/certificate_nine_terminal.json \
    ../Overnight31-268/certificate_deep_cofactor.json
    -> EXIT 0   ("AUDIT R2: ALL 2216 INDEPENDENT CHECKS PASSED")
```

Logs kept here: `OvernightAudit/audit_r2_268.py`, `OvernightAudit/r2_audit_output.txt`,
`OvernightAudit/worker_r2_verify_output.txt`, `worker_r2_verifydeep_output.txt`,
`worker_r2_tamper_output.txt`.

## 3. Deliverable 1 — what I recomputed myself

1. **Fixed prefix.** `A = Φ₂₆₉(31)/3229` = 397 digits, `C = Φ₁₀₃(3229)` = 358 digits,
   `D = A·C` = 755 digits, `X = 31^268·3229^102`; exact `v₃₂₂₉(Φ₂₆₉(31)) = 1`
   (so A is 3229-free); `gcd(A,C) = gcd(D,X) = 1`; `gcd(61,XD) = gcd(13,XD) = 1`;
   `X·D > 10^1508`; `A < 3229^114`, `C < 3229^104`; `3, 31, 3229, 61, 5 ∤ D`.
   All match the certificate/report.
2. **Weak Euler-exponent bound.** `61^499 < 10^892 < 61^500`, and
   `61^alpha | N`, `XD | N`, `gcd(61,XD)=1`, `N < 10^2400`, `XD > 10^1508`
   give `61^alpha < 10^892`, hence `alpha ≤ 499`.
3. **alpha ≡ 9 (mod 12).**  Euler gives `alpha ≡ 1 (mod 4)`.  I re-derived the 3-unit
   (unit-conservation) step myself: `U(σ(31^268)) = 2`, `U(σ(3229^102)) = 1`,
   `U(σ(3^h)) = 1` for all admissible h, `U(F(x)) = 1` for all x (checked on residues
   mod 9), all base values have `U = 1`; hence `U(2N) = 2` forces
   `U(σ(61^alpha)) = 1`, and with `3 ∤ alpha+1` this gives `alpha+1 ≡ 1 (mod 3)`,
   so `alpha ≡ 9 (mod 12)`.
4. **`3 ∤ alpha+1`.**  I verified `F(61) = 3·13·97`, that `3 | alpha+1` makes
   `F(61) | σ(61^alpha)` for every relevant `alpha+1` multiple of 3, and the chain
   `97 → 3169 → 3348577 → 3737657091169 → 181 → 79 → 7` arrow by arrow (exact
   division `b | F(a)`), so the forbidden prime 7 is forced — contradiction.
5. **`alpha < 261` (lemma L5, §1.5) re-derived.**  I re-checked every numeric premise:
   `N = D·3229·W·E·P`; `D, W` free of 3, 31, 3229, 61 for all admissible h; `W > 3^h`;
   `v_3(E) = v_3(alpha+1) = 0` (from step 4), `v_31(E) ≤ 2`, `v_3229(E) ≤ 2`, `61 ∤ E`,
   `E > 61^alpha/2`; `g = 31^2·3229^2 < 10^11`.  Hence
   `X·D·3^h·W·61^alpha·(E/g) | N` and
   `3^(2h)·61^(2alpha) < 2g·10^892 < 2·10^903`; with `h ≥ 8`,
   `3^16·61^522 > 2·10^903` excludes `alpha ≥ 261`.  So `alpha < 261`.
   (Note the valuation at 3 of the product needs `v_3(E) = 0`, i.e. `3 ∤ alpha+1` —
   established in step 4 before this step; the logical order is consistent, no
   circularity.)
6. **The domain.**  With `alpha ≡ 9 (mod 12)` and `alpha < 261`, every `alpha < 93`
   has a banned divisor of `alpha+1`; `alpha = 249` dies on `5 | 250`; `alpha = 237`
   dies on `17 | 238`; filtering by `5,11,17,23,29,41 ∤ alpha+1` gives exactly
   `{93,105,117,141,165,177,201,213,225}`, and `ell = (alpha+1)/2` gives exactly
   `{47,53,59,71,83,89,101,107,113}`.  The same nine-element ell set is obtained
   independently in ell-coordinates (`ell ≡ 5 mod 6`, `47 ≤ ell ≤ 119`, same gcd
   filter); every composite ell in the class (65, 77, 95, 119) dies on a banned
   divisor.  Certificate `derived.alpha_allowed` / `derived.ell_allowed` match.
7. **Six `alpha` bans.**  `d = 5` direct (`61 ≡ 1 mod 5`, so `5 | alpha+1` would give
   `5 | σ(61^alpha)`); `d = 11,17,23,29,41` via forced primes
   `t_d = 23,103,47,59,83`: each `t_d` is prime, `t_d ∤ 60`, `61^(2d) ≡ 1 (mod t_d)`,
   and (since `alpha+1` is even and `d | alpha+1`) `t_d | σ(61^alpha)` exactly for
   every `alpha ≡ 1 (mod 4)` with that divisibility; each F-chain
   `23→7`, `103→3571→181→79→7`, `47→37→7`, `59→3541→19`, `83→19` is exact and ends
   in a forbidden prime.  All recomputed; matches the certificate.
8. **`5 ∤ N`.**  Case 5 not Euler: `5^2 || N` and the exact abundance inequality
   `(9841/6561)(31/25)(14/13)(32/31) > 2` (checked as integers
   `9841·31·14·32 > 2·6561·25·13·31`) contradicts `I(N) = 2`.  Case 5 Euler: with
   `5 ∤ D`, `5 ∤ W`, `5 ∤ E`, `5 ∤ F(x)` (no root mod 5), the decomposition
   `N = D·3229·W·E·P` has `v_5(N) = 0`, contradicting `5^alpha || N`.  Both branches
   re-checked.
9. **Forcing `q = 61`.**  `ord₁₃(3) = 3 | h+1`, so `13 | W | N`; 13 is not Euler
   (`(13+1)/2 = 7`); hence `13^2 || N`, `F(13) = 3·61` forces `61 | N`.  If the Euler
   prime is not a chain node the whole chain
   `13→61→97→3169→3348577→3737657091169→181→79→7` is forced (all nodes ≡ 1 mod 3,
   all non-high, so exponent 2 each; every arrow `b | F(a)` exact) and ends in the
   forbidden 7.  Every node is then excluded as Euler: `79 ≡ 3 (mod 4)`; `(q+1)/2`
   contains 5 or 7 for 13, 97, 3169, 3737657091169, 181; `u = 3348577` is killed by
   the chain `a = 1674289, F(a) = 3·934415109937, 79 | F(b), 7 | F(79)`.  Only 61
   survives.  All recomputed; the u-chain and the documented identities are exact.
10. **The nine-terminal table.**  For each of the nine `(ell, t, sign, chain)` rows:
    `t` is prime, `t ∤ 60`, `t` is not 3/31/3229/61, `61^ell ≡ sign·1 (mod t)`
    (sign = ±1 as recorded), and — the load-bearing point — **`t | σ(61^alpha)` by
    exact integer division** (`alpha = 2ell−1`; I computed `σ(61^alpha)` myself and
    divided).  Every chain arrow `b | F(a) = a^2+a+1` is exact, every intermediate node
    is a new odd prime, and every terminal is 7 or 19 (in `{7,11,19}`).  The nine rows
    cover exactly the nine allowed ell (no missing/duplicate row).
11. **Pocklington rows.**  All six targets are prime by complete trial division
    (targets ≤ 3.74·10^12, so `sqrt(n) < 2·10^6`, the worker's sieve bound is
    exhaustive); for each `(n,d,b)` I verified `d` prime, `d | n−1`,
    `b = 2^((n−1)/d) mod n`, `gcd(b−1,n) = 1`, distinct `d` and `prod d > sqrt(n)`.
12. **Citation consistency.**  `CloseEuler61.md` §2 carries exactly the same nine-row
    table (t and chains identical), `Euler61.md` contains the `q=61` forcing and the
    11/17/23/29/41 bans, `PivotBuckets.md`/`ThirdBaseThree.md` state the `H=3`
    structure, `PaidSquares.md` (1) states exactly the imported H2 inequality and the
    `h ≤ 212` corollary, and `JointConservation2400/Root31x268.md` carries the frozen
    `31^268 || N`, `3229^102 || N`, `XD | N`, `X,A,C` coprime facts of H0.

## 4. Deliverable 2 — what I recomputed myself (unconditional)

`A = Φ₂₆₉(31)/3229`, `C = Φ₁₀₃(3229)`, `s = 3229`, `F(x) = x^2+x+1`.

1. Exhaustive search gives exactly the two roots of `F` mod `s`: **914, 2314**, both
   simple (`2r+1` invertible mod 3229).
2. I wrote an independent Hensel lift from the Taylor expansion
   `F(x+t·s^j) ≡ F(x) + t·s^j·F'(x) (mod s^(j+1))` for each block
   (`k = 58` for A, `k = 53` for C).  The two lifted roots equal the certificate roots
   exactly, satisfy `F(r) ≡ 0 (mod s^k)`, and are the only roots mod `s^k`.
3. `min root > s^(k−2)` (checked), `Z < s^(2k−2)` (checked: `A < s^114`,
   `C < s^104`), so for any positive divisor `x | Z` with `s^k | F(x)` one has
   `x ≡ r_i (mod s^k)`, `x ≥ min root > s^(k−2)`, hence `y = Z/x < s^k` and
   `y ≡ Z·r_i^(−1) (mod s^k)`.
4. I recomputed the two candidate residues `y = (Z mod s^k)·r_i^(−1) mod s^k`
   myself — they equal the certificate values — and verified `0 < y < s^k` and
   `y ∤ Z` for both.  Therefore no such divisor `x` exists:
   **no divisor of A has 3229-adic depth ≥ 58, no divisor of C has depth ≥ 53.**
   The certificate's scope note correctly leaves the shallower windows
   `[38,57]` (A) and `[38,52]` (C) and sources outside `A·C` open.

This statement uses no OPN hypothesis and is a valid unconditional integer statement.

## 5. Reviewer notes on `verify.py` (vacuous checks / trust of certificate values)

`verify.py` is genuinely recomputing: it re-derives the index sets, valuations, chains,
congruences, exact divisions, primalities (complete trial division to 2·10^6; the
largest target is 3737657091169 < 3.8·10^12, so the sieve is exhaustive) and the
Pocklington data, and it cross-checks the certificate's derived lists against its own
reconstructions.  It does **not** trust the certificate's arithmetic values; the
tamper test (9/9) plus my independent recomputation support this.  Weak points found:

1. **Trivial / non-load-bearing checks.**
   `CK.check(True, ...)` in the `q % 4 == 3` branch (line ~480, the mathematical content
   is Euler's `q ≡ 1 mod 4`), the `E_probe` identity, the
   `all((5**m − 1) % 5 != 0 ...)` check (trivially true, also labelled with the q=5
   formula), `valuation(61^500−1, 61) == 0`, and `CK.check(F(t) > 0)` are tautologies /
   filler.  They inflate the check count slightly but do not hide an error.
2. **The logical bridge is prose, not machine-checked.**  The divisibility claim
   `X·D·3^h·W·61^alpha·(E/g) | N` (lemma L5) and hence `alpha < 261` is only
   *printed* as `[INFO]`; `verify.py` checks its numeric ingredients but not the
   divisibility/valuation argument itself.  The same applies to the H2 deduction
   `h ≤ 212` (only the finite endpoint inequality is checked) and to the global
   implication "each row forces 7 or 19 | N".  I re-derived L5 and found it correct;
   see §3.5.
3. **Certificate fields not read by `verify.py`.**  The whole `constants` block
   (`h_min/h_max`, `alpha_min/max`, `alpha_residue`, `ell_min/max/residue`,
   `XD_decimal_digits_min`, …) is never read by `verify.py` (my grep of all
   `cert[...]` accesses confirms this); only `scope`, `hypotheses`, `derived`,
   `q_forcing`, `alpha_eliminations`, `rows`, `pocklington` are used.  So that block is
   declared-but-unchecked by the worker (my audit independently re-derived those
   values).
4. **Report overstates a check count.**  `REPORT.md` §0 and §2.3 say
   `verify_deep_cofactor.py` gives **70** machine checks; the actual run (and the
   worker's own saved `verify_deep_output.txt`) says **66 machine checks**.  Minor
   reporting inconsistency, no mathematical consequence.

## 6. Hypothesis review (§1.5 H0/H1/H2, L1–L4) and explicit gaps

- **H0** (frozen `(31,268)` input: `N < 10^2400` odd perfect, `31^268 || N`,
   `3229^102 || N`, `19,7,11 ∤ N`): imported frozen-ledger input, matching
   `JointConservation2400/Root31x268.md` and `PivotBuckets.md`.  Not re-proved here
   (and not claimed to be).
- **H1** (`H = 3`: high ordinary bases exactly `{3,31,3229}`, unique Euler
   `q ≡ alpha ≡ 1 (mod 4)`, every other base exponent exactly 2): matches
   `PivotBuckets.md` (the `H=3` theorem says the only remaining high base is 3) and
   `ThirdBaseThree.md` ("all other components have actual exponent exactly 2").
   Not stronger than the cited theory.
- **H2** (`h ≤ 212` in the positive-class Euler case): exactly the corollary of
   `PaidSquares.md` (1) with `v_3(E) ≤ 6`; the finite endpoint
   `3^214·(6^160·160!)^2 > 10^892` is re-checked numerically by `verify.py`.
   Not stronger than cited.
- **L1, L2, L4** are elementary and correct (L2 in the report has a harmless extra
   gcd remark; the statement `(q+1)/2 | σ(q^alpha)` is true because
   `σ(q^alpha) = (q+1)·(1+q^2+…+q^(alpha−1))` with the second factor odd).
- **L3** (3-unit identity) matches `CubicPricing.md` unit conservation; I re-derived
   it and checked its numeric ingredients.
- **L5** (total-inflow product): correct as a proof (re-derived in §3.5), **but it is
   not listed in the certificate's hypotheses array** (the certificate lists exactly
   H0, H1, H2, L1–L4; `verify.py` hard-asserts that list) even though the
   `alpha < 261` bound — and therefore the nine-element `alpha` domain — depends on
   it.  The report text does mention L5 and states its numeric predicates are
   machine-checked, but the claims bundle omits it.  **Gap flagged.**
- **Honesty of the conclusion:** the report says the result is conditional on
   H0/H1/H2 and L1–L5 and that `H ≥ 4`, `H = 3` with `3 ∤ e_3+1`, and the rest of the
   `h = 102` fiber remain open; the certificate's `scope.not_excluded` lists the same
   three open regions.  The conditional statement is honestly labelled.  No claim of
   closing the key `(31,268)` or any shard was found.

## 7. Concerns / gaps summary (no REJECT-level defect)

1. **L5 is absent from the claims bundle** even though the domain derivation rests on
   it; its divisibility step is prose (I verified it independently — it is correct).
2. **H0/H1/H2 are imported theory** (correctly cited); the deliverable is genuinely
   conditional, as it states.
3. **Report check-count error:** deep verifier gives 66 checks, report says 70.
4. **Minor vacuous checks** in `verify.py` (§5.1) and the **unchecked `constants`
   block** in the certificate (§5.3) — documentation hygiene, not arithmetic errors.
5. The "independent discovery corroboration / alternative smaller witnesses"
   paragraph in `REPORT.md` §1.4 is not part of the certificate; I spot-checked it:
   `ell=59: t=1181` (prime, `61^59 ≡ 1 mod 1181`, `1181 | σ(61^117)`), `ell=71:
   t=2273` (prime, `61^71 ≡ −1 mod 2273`, `2273 | σ(61^141)`), `ell=83: t=167`,
   `ell=113: t=227` all check out; so the table is not obviously special-cased.
6. I found **no arithmetic error** in either certificate, no wrong congruence/sign,
   no broken chain arrow, no vacuous load-bearing check, and no scope overclaim.

## 8. Single most important checked fact

For **every** one of the nine admissible exponents (`alpha` in
{93,105,117,141,165,177,201,213,225}), my own exact integer computation confirms
`t | σ(61^alpha)` (not merely the modular sign: the full `σ(61^alpha)` is divisible by
the recorded `t`), and every `F`-chain arrow from `t` ends in the forbidden prime 7 or
19 — so the nine-terminal table really excludes the entire allowed `alpha` set, with
`q = 61` itself forced by the exact `13→61→97→3169→3348577→3737657091169→181→79→7`
chain.  For Deliverable 2, the decisive recomputed fact is that both candidate
cofactors `y = Z·r^(−1) mod 3229^k` (identical to the certificate values) fail to
divide `Z`, so no divisor `x | A` can have `3229^58 | F(x)` and no divisor `x | C` can
have `3229^53 | F(x)`.

- **Verdict: Deliverable 1 = ACCEPT WITH SCOPE; Deliverable 2 = ACCEPT.**
