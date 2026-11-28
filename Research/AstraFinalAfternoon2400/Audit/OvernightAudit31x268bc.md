# Independent audit — `(31,268)` h=102: 319-base classification + second-base obstruction

**Verdict: ACCEPT WITH SCOPE.** Every exclusion count and survivor total in
`Overnight31-268b` and `Overnight31-268c` was independently re-derived and reproduced exactly.
Two non-numeric defects require correction before registration: (i) the claim that `LB(r,b)` is
strictly increasing in `b` is **false** (22 adjacent violations), and the applicant monotonicity
test does not establish tail exclusion — the tail result happens to be true and was proved here
only by exhaustive recomputation of all 132,796 legal pairs; (ii) the `e3 = 0` conditional
survivor total is overstated by 305 (the certificate says 24,492; the correct set excludes the
305 base-3 witness pairs, which require `e3 >= 4`, so it is 24,187). Neither defect changes any
exclusion claim or the headline map. The result is scoped: it depends on the declared PR#15
witness theorem, the 3-row length bans / `h <= 934` and PaidSquares inputs, and O2 is a reasoned
obstruction, not a formal impossibility theorem.

Worker: `root19-222` (task-19, auditor — not the builder). Branch `overnight-frontier-2400`,
nothing committed, no shared ledger edited. This receipt and the working files are the only
writes. Reviewer environment: CPython 3.11.9, stdlib only, `python -I -S -B -X int_max_str_digits=0`.

## 1. Commands and exit status

| command | exit |
|---|---|
| `python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Overnight31-268b/verify31_268b.py --quiet` | **0** (2470 checks) |
| `python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Overnight31-268c/verify31_268c.py --quiet` | **0** (1168 checks) |
| `python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Overnight31-268b/tamper31_268b.py` | **0** (6 mutations rejected) |
| `python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Overnight31-268c/tamper31_268c.py` | **0** (6 mutations rejected) |
| `python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/OvernightAudit/audit31_268bc.py` | **0** (449,745 independent checks, 2 findings) |

Captured outputs: `OvernightAudit/applicant_b_verify.txt`, `applicant_c_verify.txt`,
`applicant_b_tamper.txt`, `applicant_c_tamper.txt`, `audit31_268bc_output.txt`.

Artifact SHA-256 (first 16 hex): certificate b `2e1e797a30f07157` (matches the hash pinned in
268c `frozen_reference`), verifier b `65c8f5e0991b48ea`, certificate c `851a8b56198a7f8e`,
verifier c `483a781004005675`, auditor script `3e68a1080c552dee`. No builder script was read or
used as evidence.

## 2. What I independently recomputed (from the frozen definitions only)

Prefix: `sigma(31^268) = 3229*A` (A, 397 digits), `C = sigma(3229^102)` (358), `D = A*C` (755),
`X = 31^268*3229^102`, `gcd(X,D) = 1`, `X*D > 10^1508`. I additionally verified the declared
roughness in full: trial division of A and C by **all 5,761,455 primes <= 10^8** (none divides).

Candidate set `S`, from scratch: `pi(1700)=266`; `P` = odd primes <= 1700 minus {7,11,19,31} =
**261**; admissible sources `x = 2 mod 3`, `gcd(F(x),7*19)=1`: **81**; complete trial-division
factorisation of every `F(x)` gives **58** extra primes `r>1700` (at most one per `F(x)`, each
with a unique source); `|S| = 319`, max 2,507,473; every candidate proved prime by complete trial
division, outside A and C.

Paid-cost domains: `LB(r,b) = D*r^b*lcm(X, sigma(r^b))`; `bmax_size(r)` exact; for **all 318
non-3 bases and all 132,796 legal even b** the sign of `LB-B` was evaluated directly:
`LB <= 10^2400` holds exactly for `b <= cap(r)` and `LB > 10^2400` for every `b > cap(r)`.
Totals reproduced: **132,796 legal, 24,187 survivors, 108,609 strict exclusions**, max cap 634;
`bmax_size` and `caps` tables identical to the certificate. Base 3: `bmax=5030`, H>=4 legal
(4..934 even, `h+1` coprime to 5,11,23,41,53,89) = **306**, strict dead = **{932}**, alive **305**;
H=3, `3 not| h+1`: **205** alive; positive-Euler **45** (max h = 210; the report's "h<=212" is a
bound, its "h<=210" is the actual maximum), negative **160**. Totals: **24,492 = 24,187 + 305**
and **108,610 = 108,609 + 1**.

268c: frozen-reference SHA of the 268b certificate re-hashed (matches); O1 subsumption
re-verified on **all 24,492 survivor pairs** (`3229*A*sigma(r^b) | LB` and
`C*sigma(r^b) | LB`). Conditional refinements re-derived exhaustively with `lcm(LB,81)` and
`lcm(LB,117)`: **A: 46 pairs removed, boundaries strict, caps/removed lists exact, non-3
24,141, H>=4 total 24,446**; **B: 51 pairs removed, non-3 24,136, H>=4 total 24,136** (no base-3
witness since `e3=2 < 4`); base-3 list unchanged under A because `3^h | LB(3,h)` for `h>=4`;
H=3 subdomain unchanged (205). I also checked there are **no holes**: for every base and legal b
the conditional survivor set is exactly `{4,6,...,cap'(r)}`.

## 2b. Lemma review (S3, O1) — logical audit

**S3 (`LB(r,b) | N`).** `sigma(31^268)` and `sigma(3229^102)` are odd, hence divide `N`;
`sigma(31^268) = 3229*A`, so `A | N`, and `C | N`. `D = A*C` divides `N` because the total-inflow
identity `v_p(N) = v_p(sigma(N)) = sum_components v_p(sigma)` gives
`v_p(N) >= v_p(A) + v_p(C)` for every `p` (the `3229` is accounted once via
`v_p(sigma(31^268)) = v_p(3229) + v_p(A)`), and `gcd(X,D)=1` is verified numerically (in
particular `31,3229` do not divide `D`). For the witness `r^b || N` with `r` outside the support
of `X*D` and `b` even, `sigma(r^b)` is odd and divides `N`, `r^b | N`, `X | N`; hence
`lcm(D*r^b*X, D*r^b*sigma(r^b)) = D*r^b*lcm(X, sigma(r^b)) | N` as the lcm of two divisors of
`N`. The rationale is sound and the shipped verifier recomputes `LB` exactly.
**O1.** Per-prime check of the two-row lcm: for `p not in {r,z,31,3229,3}` the inflow sum from the
two fixed rows is `v_p(D) + v_p(sigma(r^b)) + v_p(sigma(z^{b'}))`, giving the `v_p(D)+max` demand;
for `p in {31,3229}` the `lcm(X,.)` caps the base-value demand at the total-inflow capacity of the
base; for `p in {r,z}` the lcm exponent is `max(b, v_p(sigma(other))) <= v_p(N)` because the two
rows are distinct sources; for `p=3` the inflow sum caps it (and `sigma(3^b) ≡ 1 mod 3`). I found
no gap in O1. The machine-checked part of O2 (all `sigma(31)`/`sigma(3229)` row products already
divide `LB` on all 24,492 survivors) reproduced exactly; O2 itself remains a reasoned obstruction
(see §4).

## 3. Findings (to correct before registration)

1. **Monotonicity claim is false; verifier tail argument is incomplete.** 268b REPORT §2 and
   `verify31_268b.py` (lines 257-268) compute `cap` by scanning upward only while
   `LB(r,b) <= 10^2400` and then check `r^2*sigma(cap+2) > sigma(cap)` as a "monotonicity"
   argument. The true ratio is
   `LB(b+2)/LB(b) = r^2 * (sigma(r^{b+2})/sigma(r^b)) * (g_b/g_{b+2})`,
   `g_b = gcd(X,sigma(r^b))`; the applicant check ignores `g_b/g_{b+2} <= 1` and is insufficient.
   There are **22 adjacent pairs with `LB(b+2) <= LB(b)`** (e.g. `r=5, b=90->92`; both with
   `LB <= 10^2400`). All 22 are status-preserving (no pair of the whole domain crosses
   `10^2400`), so the survivor/exclusion result is true — but it was **not established by the
   shipped verifier**. Correct patch: extend the verifier to evaluate every legal `b <= bmax`
   (as the auditor did) instead of stopping at the first failure, and delete/replace the false
   monotonicity sentences in the report. `verify31_268c.py` inherits the same first-failure `cap`
   computation (lines ~189-203); its conditional walks are boundary-only and also rely on the
   exhaustive (not shipped) hole check.
2. **`e3 = 0` conditional survivor total is overstated by 305.** 268c certificate/report state
   `conditional_C_H4_survivor_pairs = 24,492` and `conditional_subcases.C.H4_total = 24,492`.
   Under the stated hypothesis `e3 = v_3(N) = 0` the witness `r = 3` is impossible (a witness
   `3^b || N` requires `b = e3 >= 4`), so the correct `e3=0` H>=4 total is the non-3 count
   **24,187**. No exclusion is affected; the conditional map should read
   `e3=0 -> 24,187`, and `verify31_268c.py` should check that value (or the report must stop
   calling 24,492 an `e3 = 0` survivor total).
3. Minor: 268b REPORT §0 says "45 positive-Euler h <= 212" while §3 says "h <= 210"; the actual
   maximum is 210 (45 values either way). Harmless, but tighten.

## 4. Scope of acceptance (conditional inputs and limits)

* **S2** — the PR#15 small-witness theorem (every completion has a non-Euler `r in S` with
  `r^4 | N`, `r` outside A,C) is a declared theory input; this audit re-derived only the
  classification *given* that theorem, not the theorem itself.
* **S4** — 3-row length bans `h+1` coprime to `{5,11,23,41,53,89}` and `h <= 934` are PR#15
  inputs (`ThirdBaseThree.md`, `PaidSquares.md`); `h <= 934` was not re-proved here.
* **O2** is a negative obstruction argued from the certified data (no universal second-row
  divisor; no lower bound on the non-shared part of `sigma(z^{b'})`). It is a correct and
  well-scoped statement that the shipped lemma set yields no unconditional gain; it is **not** a
  theorem that no possible argument can gain. The machine-checked part (all `sigma(31)`/`sigma(3229)`
  row products already divide `LB` on all 24,492 survivors) reproduced exactly.
* The 319/108,610 object is an exact classification of the **small-witness** layer only. It is
  not a closure of `(31,268)`, any prefix, or any shard, and the 24,492 (resp. 205) survivors
  remain open — the packets claim exactly this, and no claim beyond it was found.

## 5. Files

`Research/AstraFinalAfternoon2400/OvernightAudit/audit31_268bc.py` (independent reimplementation)
and `audit31_268bc_output.txt` (449,745-check PASS with the two findings), plus the four captured
applicant outputs. This receipt: `Research/AstraFinalAfternoon2400/Audit/OvernightAudit31x268bc.md`.
