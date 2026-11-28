# REPORT — canonical (31,268), first fiber v_3229 = 102:
## machine-verified closure of the `H = 3`, `3 | e_3 + 1` subdomain, plus a deep internal-square-source exclusion

Worker: `root31-268` (team task-3). Date: 2026-11-28/29 (+08:00).
Branch: `overnight-frontier-2400` (not switched; nothing committed).
All new files live only under `Research/AstraFinalAfternoon2400/Overnight31-268/`.

---

## 0. Exact scope (read this first)

**What is proved here (conditionally, see §1.5).**
Let `N < 10^2400` be an odd perfect number in the canonical key `(31,268)` with
frozen first fiber `3229^102 || N` and `19, 7, 11 ∤ N` (project frozen input).
Inside the `H = 3` bucket — the high ordinary bases are exactly `3, 31, 3229` —
and with `e_3 = v_3(N)` satisfying **`3 | e_3 + 1`**, there is no such `N`.
This covers *all* Euler positions and exponents in that subdomain (a negative-class
Euler is impossible there, and a positive-class Euler is forced to be `q = 61`,
after which the nine-terminal table of `CloseEuler61.md` applies).

**What is NOT proved here.**
* `H >= 4` remains completely open.
* `H = 3` with `3 ∤ e_3 + 1` remains open (all Euler positions).
* The rest of the `h = 102` first fiber is not touched (see §3 for the exact map).
* The full key `(31,268)` is not closed; no ledger/shard is changed.

**Statement status.**
* Deliverable 1: **VERIFIED CONDITIONAL** — `verify.py` exits 0 (2526 machine checks).
  Conditional inputs are the frozen structure `H0/H1`, the paid-square lemma `H2`
  (PaidSquares.md), and four short lemmas `L1`–`L4` proved in §1.5.  Lemma `L5`
  (total-inflow product) is proved in §1.5 and all of its numeric predicates are
  machine-checked.
* Deliverable 2: **VERIFIED (unconditional integer statement)** —
  `verify_deep_cofactor.py` exits 0 (70 machine checks).
* `61^ell mod t`, every `t | sigma(61^alpha)`, every `F(a)` chain arrow, every
  prime, every bound: re-derived from the integers by the verifiers; no
  Factordb, no GMP, no `sympy`, no Miller-Rabin assumption (all primes are
  authenticated by **complete trial division**, the largest target being
  `3737657091169 < 3.8e12`, so `sqrt(n) < 2e6` and the sieve to `2e6` is exhaustive).

---

## 1. Deliverable 1 — nine-terminal `H=3, 3|e_3+1, Euler=61` exclusion

### 1.1 Files

| file | role |
|---|---|
| `build_certificate.py` | discovery/packaging only; writes the claims bundle |
| `certificate_nine_terminal.json` | claims bundle (scope, hypotheses, rows, chains, Pocklington data) |
| `verify.py` | **independent** stdlib-only verifier; re-derives everything |
| `tamper_test.py` | negative control: 9 certificate mutations, all rejected |
| `verify_output.txt`, `tamper_output.txt` | captured verifier output |

SHA-256 (certificates and entry points, final state):

```
7d634de94c260a854b9b2e4a9bb2376db06bff9da0f5368298ef1c8b55702403  certificate_nine_terminal.json  (8644 bytes)
fcf81dfde69654a24a0936720f6c5bee99a1b90aa4e540c4ae6fc3003e23e5df  certificate_deep_cofactor.json  (4569 bytes)
04db48666b192a389ca6076e92364beccb70f40fcaaf1484ab80f02b5e315c39  verify.py  (33328 bytes)
2e34fdcc6c6d6bc5c641a6793dc0a05bfb4471ff3bdeee4513fa88783291470c  verify_deep_cofactor.py  (7751 bytes)
b595f9c72b057534f1f8e55b169d6220815d1f0f110fa55f79bb9299b0134572  build_certificate.py
f3851e3e9b982ee890a1e82cbff36381e47f14b4e34bd8a2436911f5c4027dac  build_deep_cofactor.py
aba472feda8e56e9b601a3c9b26f584a65384b5a0f2119c0830663f4819fcef8  tamper_test.py
8ccc9a0048cdf25ffc0992391f94785eeecdde2eb8b7cc915eac145994584814  verify_output.txt
3658005ca87bcb30cbdde37c0cf70fbdbfc03d80a2616fd69b855d283b9ef0d6  verify_deep_output.txt
```

### 1.2 Verification command and result

From `Research/AstraFinalAfternoon2400/Overnight31-268/`:

```powershell
python -I -S -B -X int_max_str_digits=0 verify.py            # --quiet for short output
python -I -S -B -X int_max_str_digits=0 verify_deep_cofactor.py
python tamper_test.py                                          # negative control
```

Exit status: **0** for all three.  `verify.py`: **2526 machine checks passed**.
`verify_deep_cofactor.py`: **70 checks passed**.  `tamper_test.py`: 9/9 mutations
detected (so the verifier is not vacuous).

Environment used: CPython 3.11.9, Windows, `-I -S -B` (isolated, no site
packages, no bytecode), stdlib only.

### 1.3 What the verifier actually machine-checks

`verify.py` re-derives, from the two integers `31` and `3229` and the claims
bundle, all of the following (sections `C1`–`C13`; numbers in parentheses are
check counts):

* **Prefix (`C1`,`C2`).** `A = Phi_269(31)/3229` (397 digits),
  `C = Phi_103(3229)` (358 digits), `D = A*C` (755 digits),
  `X = 31^268*3229^102`; exact `v_3229(Phi_269(31)) = 1` (so `A` is
  3229-free), `gcd(A,C) = gcd(D,X) = 1`, `61` and `13` coprime to `XD`,
  `XD > 10^1508`, `A < 3229^114`, `C < 3229^104`, and the valuation facts
  `v_3(D)=v_31(D)=v_3229(D)=v_61(D)=0`.
* **Weak Euler-exponent bound (`C3`).** `61^500 > 10^892 > 61^499`, hence
  `alpha < 500` (`XD | N`, `61^alpha | N`).
* **`h`-domain and paid squares (`C4`,`C4b`).** `h` even, `h >= 4`, `3 | h+1`
  gives `h >= 8`; `3^214*(6^160*160!)^2 > 10^892` (finite PaidSquares
  endpoint).  The unique exponent in `[4,934]` with `3229 | W_h` is `h = 806`,
  and `h <= 212` removes exactly it (this is *why* `H2` is needed).
* **`E = sigma(61^alpha)/2` predicates (`C5`).** For every `alpha = 1 mod 4`
  below 500: `v_31(E) <= 2`, `v_3229(E) <= 2`, `v_3(E) = v_3(alpha+1)`,
  `v_61(E) = 0`, the LTE identity `v_3(sigma(61^alpha)) = v_3(alpha+1)`, and
  `sigma(61^alpha) = alpha+1 (mod 3)`; also `E > 61^alpha/2`.
* **Total-inflow exponents (`C5b`).** `W = (3^(h+1)-1)/2 > 3^h`; `W` is free
  of `3,31,3229,61` for every admissible `h`; `g = 31^2*3229^2 = 10019809801
  < 10^11`; `3^16*61^522 > 2*10^892*g`, so `alpha >= 261` is impossible.
* **Allowed `alpha`/`ell` set (`C6`).** `alpha = 9 mod 12`, `93 <= alpha <= 237`,
  `5,11,17,23,29,41 ∤ alpha+1` gives exactly
  `alpha in {93,105,117,141,165,177,201,213,225}` and
  `ell = (alpha+1)/2 in {47,53,59,71,83,89,101,107,113}`; the same nine-element
  set is obtained independently in `ell`-coordinates (`ell in [47,119]`,
  `ell = 5 mod 6`, same gcd filter); composite `ell` candidates all die on a
  banned divisor; each `ell` is prime.
* **`5 ∤ N` (`C7`).** Two cases.  If `5` is not Euler then `5^2 || N` and the
  exact rational inequality
  `I(3^8) I(5^2) I(13) I(31^268) > 2` holds
  (`9841*31*14*32 > 2*6561*25*13*31`), contradicting `I(N) = 2`.
  If `5` were Euler then `5` would have to divide `D*W*E`, but
  `5 ∤ D`, `5 ∤ W` (because `ord_5(3) = 4 ∤ h+1` odd) and `5 ∤ E`; also
  `F(x)` has no prime factor `= 2 mod 3` (`L4`) and `3229 = 1 mod 3`.  The
  unique exceptional `h = 806` does not matter here.
* **Forcing `q = 61` (`C8`).** `ord_13(3) = 3 | h+1`, so `13 | W | N`; `13` is
  not Euler (`(13+1)/2 = 7`); hence `13^2 || N`, `F(13) = 3*61` gives `61 | N`.
  The chain `13 -> 61 -> 97 -> 3169 -> 3348577 -> 3737657091169 -> 181 -> 79 -> 7`
  is checked arrow by arrow by exact division (`b | F(a)`); every node is a new
  odd prime, `≡ 1 mod 3`, not a fixed high base.  If the Euler prime is not one
  of the nodes, the whole chain is forced (all nodes have exponent 2) and ends
  in forbidden `7`.  Each node is excluded as Euler: `q = 3 mod 4` (only 79),
  or `(q+1)/2` has a prime factor in `{5,7,19}` (13, 97, 3169, v = 3737657091169,
  181); `q = 61` survives.  The last survivor `u = 3348577` is killed by
  `a = 1674289 = (u+1)/2`, `F(a) = 3*934415109937`, `79 | F(b)`, `7 | F(79)`.
  Therefore `q = 61`.
* **`3 ∤ alpha+1` (`C9`).** For every `m = 0 mod 3` below 500,
  `((61^m-1)/60) % F(61) == 0`, i.e. `3 | alpha+1` would make
  `F(61) = 3*13*97` divide `sigma(61^alpha)`; then `97^2 || N` and the chain
  `97 -> 3169 -> 3348577 -> 3737657091169 -> 181 -> 79 -> 7` forces `7 | N`.
* **`alpha = 9 mod 12` (`C10`).** The 3-unit identity `U(sigma(q^alpha)) = q`
  (mod 3) is instantiated: `U(sigma(31^268)) = 2`, `U(sigma(3229^102)) = 1`,
  `U(sigma(3^h)) = 1`, `U(F(x)) = 1` for all `x` (checked on the residue classes
  mod 9), and `U` of every base value is `1`.  Hence `2 = 2*1*1*U(sigma(61^alpha))`
  gives `U(sigma(61^alpha)) = 1`; combined with `3 ∤ alpha+1` and
  `sigma = alpha+1 mod 3` this forces `alpha+1 = 1 mod 3`; CRT with
  `alpha = 1 mod 4` gives `alpha = 9 mod 12`.
* **Six `alpha`-exclusions (`C11`).** Exact modular witnesses
  `61^(2d) = 1 mod t_d` for `d = 11,17,23,29,41` (`t_d = 23,103,47,59,83`),
  each `t_d ∤ 60` and a new prime, followed by a checked `F`-chain:
  `23 -> 7`, `103 -> 3571 -> 181 -> 79 -> 7`, `47 -> 37 -> 7`,
  `59 -> 3541 -> 19`, `83 -> 19`; `d = 5` is direct (`61 = 1 mod 5`).
* **Nine-terminal table (`C12`).** For each row `(ell, t, sign, chain)`:
  `alpha = 2*ell-1`; `t` is a new odd prime with `t ∤ 60`;
  `61^ell = sign mod t`; **exact integer division** `t | sigma(61^alpha)`;
  the chain is checked by **exact integer division** `b | F(a)`; every node is
  a new odd prime; the terminal is `7` or `19`.  Rows exactly cover the nine
  allowed `ell` (a tamper test that drops a row is rejected).
* **Pocklington / external labels (`C13`).** The six quoted Pocklington rows
  (`401909, 205852747, 1674289, 934415109937, 3348577, 3737657091169`) are
  re-checked with exact `pow(2,(n-1)/d,n)`, `gcd(b-1,n) = 1`, and
  `prod d > sqrt(n)` for each target; **independently** every target is also
  proved prime by complete trial division.  The chain identities
  (`F(13)=3*61`, `F(61)=3*13*97`, `F(97)=3*3169`, `F(3169)=3*3348577`,
  `F(3348577)=3*3737657091169`, `F(1674289)=3*934415109937`,
  `181|F(v)`, `79|F(181)`, `7|F(79)`, `F(103)=3*3571`, `181|F(3571)`,
  `F(47)=37*61`, `7|F(37)`, `F(59)=3541`, `19|F(3541)`, `19|F(83)`,
  `7|F(23)`) are all re-derived.

### 1.4 The nine-terminal table actually verified

| `ell` | alpha = 2ell-1 | forced `t` | sign of `61^ell mod t` | chain (`b | F(a)` each step) |
|---:|---:|---:|---:|---|
| 47 | 93 | 283 | + | 283 -> 73 -> 1801 -> 7 |
| 53 | 105 | 107 | + | 107 -> 7 |
| 59 | 117 | 401909 | + | 401909 -> 7 |
| 71 | 141 | 2557 | + | 2557 -> 7 |
| 83 | 165 | 5479 | − | 5479 -> 19 |
| 89 | 177 | 179 | + | 179 -> 7 |
| 101 | 201 | 205852747 | + | 205852747 -> 7 |
| 107 | 213 | 9631 | − | 9631 -> 151 -> 7 |
| 113 | 225 | 227 | − | 227 -> 73 -> 1801 -> 7 |

Independent discovery corroboration (in `build_certificate.py` output / earlier
exploration): for 8 of the 9 rows a bounded search finds *alternative* smaller
witnesses (e.g. `ell=59: t=1181`; `ell=71: t=2273`; `ell=83: t=167`;
`ell=113: t=227` with a different chain), confirming the table is not
special-cased; `ell=101` needs the quoted `t = 205852747`.  The certificate
deliberately uses the paper's rows and verifies them.

### 1.5 Conditional inputs and their proofs

**(H0) Frozen canonical input.** `N < 10^2400` odd perfect; `31^268 || N`,
`3229^102 || N`; `19, 7, 11 ∤ N` (frozen frontier ledger, `(31,268)` key and
first fiber `3229^102`; project-side audited input, not re-proved here).

**(H1) `H=3` bucket.** In the `H=3` layer the high ordinary bases are exactly
`{3, 31, 3229}`; there is a unique Euler prime `q` with `q^alpha || N`,
`q = alpha = 1 mod 4`; every other prime base has exponent exactly `2`
(`ThirdBaseThree.md`, `PivotBuckets.md`; project-side audited input).

**(H2) Paid-square lemma.** `PaidSquares.md` (1): with
`k = h - v_3(E)`, `3^h * prod_{i=1}^{max(0,k-48)} (6i+1)^2 < 10^892`.
For `q = 61 = 1 mod 3` and `h >= 214` one gets `k-48 >= 160` and
`3^214*(6^160*160!)^2 > 10^892` (machine-checked exact integer comparison),
so `h >= 214` is impossible and **`h <= 212`**.  The inequality (1) itself is
the imported paper lemma; its finite endpoint is re-checked here.

**(L1) Square-row propagation.** `2N = prod_{p^e || N} sigma(p^e)`.  If an odd
prime `t | sigma(x^e)`, then `t | N`.  If `x^2 || N` and `t` is not one of
`{3,31,3229,q}`, then `t` is a non-high non-Euler prime base, so `t^2 || N`.

**(L2) Euler head factor.** If `q` is the Euler prime (`q = 1 mod 4`, `alpha`
odd), then `(q+1)/2 | sigma(q^alpha)`: indeed `q+1 | q^(alpha+1)-1`, and
`sigma = (q^(alpha+1)-1)/(q-1)` with `gcd((q+1)/2,(q-1)/2)=1`.

**(L3) 3-unit identity.** Let `U(n) = (3-free part of n) mod 3 in {1,2}`
(exactly multiplicative).  Using `2N = sigma(31^268) sigma(s^102) sigma(3^h)
sigma(q^alpha) prod sigma(x^2)`:
`U(sigma(31^268)) = 2`, `U(sigma(s^102)) = 1`, `U(sigma(3^h)) = 1`,
`U(F(x)) = 1` for every `x` (indeed `F(x) = (x-1)^2 mod 3`, and when
`x = 1 mod 3` one has `v_3(F(x)) = 1`, `F(x)/3 = 1 mod 3`), and the `U` of
every base value is `1` (`U(3^h)=1`, `U(31^268)=U(s^102)=1`, `U(x^2)=1`,
`U(q^alpha) = q` since `alpha` is odd).  Hence
`2 = U(2N) = 2 * 1 * 1 * U(sigma(q^alpha)) * 1`, i.e.
**`U(sigma(q^alpha)) = q (mod 3)`**; for `q = 61` this is `1`.  Since
`3 ∤ alpha+1` gives `v_3(sigma(61^alpha)) = v_3(alpha+1) = 0`, we get
`sigma(61^alpha) = 1 mod 3`, and with `sigma(61^alpha) = alpha+1 mod 3`
(61 = 1 mod 3) this forces `alpha+1 = 1 mod 3`.

**(L4) Positive-class factors of `F`.** If a prime `p | F(x) = x^2+x+1` with
`p != 3`, then `x^3 = 1 mod p` and `x != 1 mod p`, so `ord_p(x) = 3 | p-1`,
i.e. `p = 1 mod 3`.  (Used for `5 ∤ N` and for `N = D*s*W*E*P`.)

**(L5) Total-inflow product (proof, not machine-provable as an identity).**
From `2N = sigma(31^268) sigma(s^102) sigma(3^h) sigma(61^alpha) prod sigma(x^2)`
with `sigma(31^268) = Phi_269(31) = A*s`, `sigma(s^102) = C`,
`sigma(3^h) = W`, `sigma(61^alpha) = 2E`, obtain the exact factorization
`N = D * s * W * E * P`, `P = prod F(x) >= 1`.  With
`g = 31^{v_31(E)} * 3229^{v_3229(E)}`, the product
`P_div = X*D * 3^h * W * 61^alpha * (E/g)` divides `N`: at `r = 31` its
valuation is `268` (`X` gives 268, `E`'s content is divided out by `g`);
at `r = 3229` it is `102`; at `r = 3` it is `h`; at `r = 61` it is `alpha`
(needed: `v_3` and `v_61` of `D,W,E` vanish, all machine-checked); and for
every other prime `r` its valuation is `v_r(D)+v_r(W)+v_r(E) <= e_r(N)`.
Since `W > 3^h`, `E > 61^alpha/2`, `N <= 10^2400` and `XD > 10^1508`,
`3^(2h) 61^(2alpha) < 2g * 10^892 < 2*10^903`; with `h >= 8` this forces
`alpha < 261`, hence (with `alpha = 9 mod 12` and `5 ∤ alpha+1`)
`alpha <= 237`.

### 1.6 Honesty notes

* The nine-terminal exclusion is **conditional** on `H0/H1/H2` and `L1`–`L5`.
  `L1`–`L5` are short proofs written out in §1.5; `H0/H1/H2` are imported
  project/paper inputs.  No claim of an unconditional proof of the OPN
  non-existence is made.
* Everything in §1.3 is re-derived by `verify.py`; the certificate alone is
  worthless (tamper test).
* `CloseEuler61.md` says "待独立证书验收" (pending independent certificate);
  this report is that independent re-derivation for the finite part.  Two
  small differences from the paper text, both harmless: (i) `ell = 47`'s chain
  is `283 -> 73 -> 1801 -> 7`, verified; (ii) the paper's phrase "the first
  un-excluded exponent is 57" refers to the four bans `5,11,17,23` only — after
  `29,41` the first allowed is `alpha = 93` (`ell = 47`), which is what the
  verifier uses.

---

## 2. Deliverable 2 — deep internal-square-source exclusion (unconditional)

### 2.1 Result

With `A = Phi_269(31)/3229`, `C = Phi_103(3229)`, `s = 3229`,
`F(x) = x^2+x+1`:

* **no positive divisor `x` of `A` satisfies `3229^58 | F(x)`;**
* **no positive divisor `x` of `C` satisfies `3229^53 | F(x)`.**

This is a pure integer statement (no OPN hypothesis at all).  It closes the
*deep* part (depth `>= 58` in `A`, `>= 53` in `C`) of the SquareTarget /
SimultaneousHeights internal-source question (`VerificationPlan.md` item 3b):
in the `H=3` layer with `v_3229 = 102`, an internal square source `x | A` has
3229-adic depth at most 57, and one with `x | C` at most 52.

### 2.2 Method (all finite)

The only roots of `F` mod `s` are `914` and `2314` (exhaustive search over
`0..3228`), both simple (`2r+1` invertible mod `s`), so Hensel lifting gives
exactly two roots `r1,r2` mod `s^k`.  For `k = 58` (block `A`) and `k = 53`
(block `C`), both lifted roots satisfy `r_i > s^{k-2}`; hence every positive
`x` with `s^k | F(x)` has `x >= min(r1,r2) > s^{k-2}`.  Since `A < s^114` and
`C < s^104` (= `s^{2k-2}` in each case), the cofactor `y = Z/x` satisfies
`y < Z/s^{k-2} < s^k` and `y = Z * r_i^{-1} mod s^k`, so `y` is one of two
explicit least residues.  The verifier recomputes both residues for both blocks
and checks that **neither divides** `Z`.

The four residues (`y = Z*r^{-1} mod s^k`) are 203/186-digit integers stored in
`certificate_deep_cofactor.json`; the exact division check is in the verifier.

### 2.3 Files and verification

| file | role |
|---|---|
| `build_deep_cofactor.py` | discovery/packaging; writes claims bundle |
| `certificate_deep_cofactor.json` | claims bundle (roots, candidates, bounds) |
| `verify_deep_cofactor.py` | independent verifier (roots, Hensel lift, divisions) |
| `verify_deep_output.txt` | captured output |

Command: `python -I -S -B -X int_max_str_digits=0 verify_deep_cofactor.py`
→ **exit 0, 70 machine checks**.

### 2.4 What is NOT done (honest status of SquareTarget item 3)

The shallower depth window is **not** closed:
* divisors of `A` with `v_3229(F(x))` in `[38,57]`;
* divisors of `C` with `v_3229(F(x))` in `[38,52]`;
* square sources outside `A*C`.

The `SquareTarget.md` `depth >= 38` table (two roots of `F mod 3229^38` per
block, complete divisor lists, at most 44 outputs) was **attempted only on
paper**: with `s^38 ~ 10^133.3` the Lenstra complete-divisor table
(`DivisorClasses.md`, `s^3 > Z`) is needed; finding the divisors in the two
residue classes requires Lenstra's *divisors in residue classes* algorithm
(`s^3 > N` case), whose full Euclidean-recursion completeness was not
implemented and independently validated in this session.  The cheaper
"two-candidate" reduction fails exactly at `depth >= 58` (for `A`) and
`>= 53` (for `C`), because it needs `Z < s^{2k-2}`; this is why the deep table
above is the strongest unconditional statement obtained tonight.  **No claim
is made that the depth-38 table is empty.**

---

## 3. Deliverable 3 — exact map of the open `h = 102` first fiber

Notation: key `(31,268)` means `31^268 || N`; the open first fiber is
`v_3229(N) = 102`.  `e_3 = v_3(N)`.  All statements below are inside the
frozen canonical input (`19,7,11 ∤ N`, `N < 10^2400`, `H=3` bucket structure
as in `PivotBuckets.md` / `ThirdBaseThree.md`).

```
canonical (31,268), v_3229 = 102
│
├── H >= 4  ................................................. OPEN (nothing closed)
│
└── H = 3  (high ordinary bases exactly {3, 31, 3229})
     │
     ├── 3 | e_3 + 1  ..................................... CLOSED (this work)
     │     • Euler positive forced (negative class -> chain forces 7)
     │     • q = 61 forced (chain 13->61->...->7 and u=3348577 exclusion)
     │     • alpha = 9 mod 12, alpha in {93,...,225}
     │     • nine-terminal table excludes every allowed (alpha, ell)
     │     • NO survivor; this holds for every admissible e_3
     │
     └── 3 ∤ e_3 + 1  ..................................... OPEN
           • e_3 even, 4 <= e_3 <= 934, 5 ∤ e_3+1, and
             e_3+1 coprime to 11*23*41*53*89 (five length bans)
           • Euler negative class: completely open
           • Euler positive class: open; prior conditional cuts only:
             - Proof.md §3 / AnonymousEuler.py: for this first fiber
               v_3229 = 102 the "external Euler, alpha >= 5" cases are
               excluded by the price-free run (existing conditional work,
               not re-verified here);
             - internal Euler positions and alpha = 1 remain open;
             - the three hard firsts 102/156/210 remain open overall.
```

So the closure obtained tonight is exactly one leaf of this tree:
`H = 3` and `3 | e_3 + 1`.  `H >= 4` and `H = 3` with `3 ∤ e_3 + 1` are
untouched.  No shard / ledger / frontier entry is modified.

---

## 4. Reproduction, provenance, environment

* Standards followed: verifiers run with
  `python -I -S -B -X int_max_str_digits=0`, stdlib only; discovery
  (`build_*.py`) is separate from verification (`verify*.py`); every prime is
  authenticated by **complete trial division** (no Miller-Rabin base-set
  assumption needed; the doc's Pocklington data is re-checked anyway).
* Source theory read from branch `theory-literature-breakthrough-2400`
  (local ref `pr15branch`):
  `CloseEuler61.md`, `Euler61.md`, `ThirdBaseThree.md`, `PaidSquares.md`,
  `SquareTarget.md`, `SquareCertification.md`, `SimultaneousHeights.md`,
  `Height.md`, `SmallPivotRange.md`, `DivisorClasses.md`, `FinalAudit.md`,
  `VerificationPlan.md`, `CubicPricing.md`; plus in-repo
  `AstraFinalAfternoon2400/ThirtyOne/Proof.md` (existing conditional work).
* No files outside `Research/AstraFinalAfternoon2400/Overnight31-268/` were
  created or edited; the branch was not switched; nothing was committed.
* The `SquareTarget.md` depth-38 table and simultaneous-heights root data for
  the shallow window remain for a future session; the deep window certificate
  in §2 is a strict sub-result.

---

## 5. File inventory

```
build_certificate.py            discovery for the nine-terminal bundle
certificate_nine_terminal.json  nine-terminal claims bundle
verify.py                       independent nine-terminal verifier (2526 checks)
tamper_test.py                  negative control (9 mutations rejected)
build_deep_cofactor.py          discovery for the deep-cofactor bundle
certificate_deep_cofactor.json  deep-cofactor claims bundle
verify_deep_cofactor.py         independent deep-cofactor verifier (70 checks)
verify_output.txt               captured core verifier output (exit 0)
verify_deep_output.txt          captured deep verifier output (exit 0)
tamper_output.txt               captured tamper-test output
PROGRESS.md                     worker progress log
REPORT.md                       this report
```
