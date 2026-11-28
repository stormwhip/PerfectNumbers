# (3,12) — Overnight3-12 report: reconstruction, candidate tables, obstruction

**Status: PARTIAL (blocked for full closure). No branch, exact key or shard is
closed. The frontier is unchanged.**

Task: task-6. Target: canonical exact key `(3,12)` — odd perfect `N <= 10^2400`,
canonical root `3`, `v_3(N)=12`, absent `19,7,11,31,13`; singleton shard
`P3_I00007`. Everything below is exact integer/rational arithmetic from frozen
repository inputs plus the read-only theory branch `pr15branch`
(commit `8579958eb02ea6715b448f41552609d53412d3d4`). Nothing under
`Research/AstraFinalAfternoon2400/Overnight3-12/` edits shared files; the git
branch `overnight-frontier-2400` was not switched and nothing was committed.

## 1. Reconstructed remaining domain (independently re-derived)

From `sigma(3^12) = 797161` (prime), `sigma(797161) = 2*398581` (prime) and the
frozen frontier ledger (`FinalNight2400/Results.json`, key `[3,12]`,
`ProofReference Three/ProofR.md`; `Report.md`; `UnitBalance2400/Inventory.md`
line 48), the exact remaining domain of the key is **exactly three terminal
branches**:

| branch | exact components | Euler prime |
|---|---|---|
| A | `3^12`, `797161^1`, `398581^102` | forced: `797161` |
| B | `3^12`, `797161^1`, `398581^108` | forced: `797161` |
| C | `3^12`, `797161^96` | exterior, unknown |

* `v_797161=66` is already excluded as a complete fiber by `Three/ProofR.md`;
  the frozen ledger records exactly the three branches above as remaining.
* In A/B, `3^12` and `398581^h` have even exponent and `797161 = 1 mod 4`, so
  the unique odd-exponent prime (Euler prime) is forced to be `797161`.
* Branch C is split further by the Euler prime: `q != 5` (table `S(1700)`) and
  `q = 5` (table `S(4400)` + five named labels).

## 2. What is machine-verified here

All commands are `python -I -S -B -X int_max_str_digits=0 <script>` run in
`Research/AstraFinalAfternoon2400/Overnight3-12/`; all exit 0.

1. **`Reconstruct.py`**
   * `sigma(3^12)=797161`, `797161`, `398581` prime, `sigma(797161)=2*398581`.
   * frozen remaining-domain text of `Results.json` / `Report.md` /
     `Inventory.md` asserted verbatim.
   * for every branch `XD > 10^1120` and `N/(XD) < 10^1280` (measured digits
     1155 / 1222 / 1139); `D` odd, nonsquare, coprime to all fixed bases,
     `D | M^2`, and the exact identity
     `D*sigma(M^2) = 3^12 * 398581^(h-1) * M^2`.
     Exact `I(M^2) = 3^12*398581^(h-1)/D = 1.333329152...` for `h=102,108`
     (572-digit numerator rational).
   * marking constants of the three tables: external-row caps 213 / 199 / 177
     from `(K^2)^m > 10^1280`, interior cap 171, and the exact cost sums
     `1484393/5550000 < 2/7`, `137/500 < 2/7`,
     `3036872148128989/29310100612650000 < 2/19 < log(10/9)`, with the exact
     rational lower bounds for `log(4/3)` and `log(10/9)`.
2. **`Chains.py`** — every arrow `y | x^2+x+1` of the audited short-chain
   tables re-verified exactly; all 63 base exclusions below 401 cover **all**
   odd primes `< 401` outside `{3, 7,11,13,19,31}` and the eight audited
   survivors `{97,223,229,241,271,293,313,383}`; 30 intermediate primes;
   Pocklington rows for `990151, 147739, 8715961, 3348577, 3737657091169`
   re-evaluated (no FactorDB label trusted); the `5^alpha` table and the six
   large labels `1303,149,83,1549,2069,107` verified.
3. **`Candidates.py`** — the three pivot tables enumerated exactly as defined
   in `ThreePivotSet.md` `S(K) = A u B u C` (primes <= K; the unique `>K`
   factor of `F(x)` for each usable square base `x <= K`; named chain
   intermediates `> K`):
   `|S(1200)| = 257 <= 614`, `|S(1700)| = 347 <= 562`,
   `|S(4400)| = 801 <= 1723` (A/B/C breakdown 189+65+17 / 259+84+17 /
   592+202+23, and the crude justifications 292+292+30, 2*266+30,
   1012+676+30+5 are themselves asserted). `max{B(1200)} < 1.45e6` (doc
   claim), `4401^2 < 2*10^7`, max `>1200` chain label `8715961` (doc claim).
   `398581` (fixed high base of A/B) is itself a large target and is removed,
   as are `797161` and the banned roots.
4. **`AtomRough.py`** — the three anonymous cyclotomic blocks
   `Phi_103(398581)` (572 digits), `Phi_109(398581)` (605 digits),
   `Phi_97(797161)` (567 digits) are nonsquare and have **no** divisor
   `= 1 mod 2n` below `2*10^7` (97087 / 91743 / 103092 wheel points), hence no
   prime factor `<= 2*10^7`. (The stronger `> 10^11` roughness asserted in
   `ProofAtoms.md` is not replayed here.)
5. **`BranchB_Replay.py`** — branch B baseline: the square-free-kernel wheel
   gives 84858 bounded candidates and no `K*g^2 = Phi_109(398581)` with
   `K <= 1.2*10^11`, so the kernel is `>= 120000000001`; with the frozen
   repository scalar price `V` this yields `V*D*K > B*p^4`, i.e. "at least
   three incoming `398581`-units must come from the `D`-support". This
   recomputation reuses the repository pricing kernel (not an independent
   price reimplementation).
6. **`ExponentSurvivors.py`** — the decisive negative result: for **every**
   candidate of all three tables there exist prime `l > 73` with
   `z^(l-1) <= N` such that the exponent `e = l-1` passes every local generic
   test the machinery can supply (no banned root divides `Phi_l(z)`, no second
   copy of the Euler prime `797161`, zero 3-supply, size). Counts of admissible
   `(z, e)` pairs: 32052 for `S(1200)` (min 47 per candidate), 41297 for
   `S(1700)` (min 47), 83180 for `S(4400)` (min 22). Hence the enumerated
   tables cannot by themselves be converted into a branch exclusion.
7. **`Verify.py`** runs 1–6 and writes `Certificate.json` with all counts,
   exact fractions and SHA-256 digests.

## 3. The exact remaining subdomain

Let `S(1200)`, `S(1700)`, `S(4400)+points` be the enumerated tables above. The
machine-verified reduction (the `614/562/1723` quantifiers) states:

* if branch A or B holds, then there is a prime `z in S(1200)`,
  `z not in {3, 398581, 797161}`, and an **even** exponent `e = v_z(N) >= 4`
  (so `z^4 | N`, `z` is not the Euler prime);
* if branch C holds with Euler `q != 5`, then such a `z` lies in `S(1700)`
  (except finitely many named Euler bases handled by the source paper);
* if branch C holds with Euler `q = 5`, then such a `z` lies in
  `S(4400)` plus the five labels.

So the surviving domain is exactly: **one of the three exact branches, plus a
new high ordinary base `z` in the listed finite set with unknown even exponent
`e >= 4`.** Nothing in the repository excludes any such `(z, e)`.

## 4. Why the three branches are out of reach with the present tools

The reduction is a *coverage* statement (the independent audit `FinalAudit.md`
section 一 says the same): it converts "no new high base in `S(K)`" into the
abundance contradiction `I(N) < 2`, hence proves that a high base **exists**
inside the finite table. It does not and cannot exclude one, for four structural
reasons:

1. **Free exponent.** Once `z` is known to be a high base, its exponent `e` is
   not bounded by any existing argument (only `z^e <= N`). Every "square-row"
   chain in `Classification.md` / `OtherKeys.md` needs `v_z(N) = 2` exactly; it
   was used *inside* the marking hypothesis and is void for the high base.
2. **Universal obstruction to the only general test.** The only general
   consequence of `e >= 4` is: for every prime `l | e+1`,
   `Phi_l(z) | sigma(z^e) | 2N`. A contradiction needs `Phi_l(z)` to have a
   banned factor in `{7,11,13,19,31}`. But for every `z` and every prime
   `l > 31`, `Phi_l(z)` has **no** banned factor: a banned `p` would need
   `ord_p(z) = l` (as `p` does not divide `l`), while `ord_p(z) | p-1 <= 30`.
   Hence `e+1 = 37` (`e = 36`) is compatible with **every** candidate
   (`Candidates.py` records the exact `Bad(z) ⊆ {3,5,7,11,13,19,31}`; the
   surviving `e` are those with `gcd(e+1, prod Bad(z)) = 1`, and `e=36` always
   survives). The banned-factor chain can never eliminate a high base. This is
   machine-verified as a negative statement by `ExponentSurvivors.py`: every
   candidate admits at least 22 exponents `e = l-1` with `l` prime `> 73` that
   pass all local tests.
3. **The forced new primes are not controlled.** For `l | e+1` the primes of
   `Phi_l(z)` are `= 1 mod 2l` (or `l`) and enter `N`; their own exponents are
   unknown, so the descent does not terminate at a banned root. For `l > 31`
   these are new primes above 62 with no precomputed chain.
4. **Exact accounting gives constraints but no contradiction.** Under A/B,
   `v_3(N)=12` forces the 3-supply to be exactly
   `sum_{r = 1 mod 3} v_3(e_r+1) = 12`; `v_797161(N)=1` forbids any other row
   from emitting `797161`; and `v_398581(N)=h` forces exactly `h-1` (101 or
   107) units of `398581` supply from the non-fixed rows, which can only come
   from rows whose length `e_r+1` is divisible by `ord_398581(r)` (an odd
   divisor of `398580`) or with `r = 1 mod 398581`. These are strong necessary
   conditions (the `D`-support trade replays one of them) but they bound no
   candidate: negative-class rows may supply `398581` without spending 3-units,
   so no counting contradiction arises.

The missing step is therefore genuine new mathematics: a way to rule out the
high-base exponent, e.g. a bound on `e` for `z <= 4400` together with an
exhaustive `(z,e)` exclusion, or a new supply/abundance identity that the
`S(K)` reduction does not see. No unverified claim to the contrary is made.

## 5. Verification boundary and evidence gaps (audit findings)

* The theory input is a *paper* input: `ThreePivotSet.md` explicitly says it did
  not enumerate the tables ("实际未去重或枚举"), did not re-run primality, and
  claims no branch exclusion. The PR #15 hand-off `Checkpoint.md` (final
  section) states the same for these tables: "候选规模为 614、562、1723,
  不是试这么多次整除就闭合" ("candidate sizes are 614, 562, 1723; it is not
  that testing that many divisibilities closes them"), and `ResearchReport.md`
  line 15 classes the three tables as "a necessary condition on the whole key,
  not a whole-key disproof". `FinalAudit.md` accepts only quantifier/coverage
  bounds. The present work supplies the machine enumeration and the chain
  arithmetic, not the missing exclusions.
* The same hand-off asks for an independent replay of the three small primality
  certificates in the root-3 tail; `Chains.py` re-evaluates exactly those
  Pocklington rows (`990151`, `147739`, `8715961`, and the `3348577` /
  `3737657091169` rows from `ThreePivotSet.md`) plus the six large labels and
  the `5^alpha` table.
* `Research/FinalNight2400/Three/AtomTradeoff.py`, cited as the certificate for
  the branch-B "`b >= 2`" consequence in `ProofAtoms.md`, **has never been
  committed** to this repository (checked over all refs). `InverseBoundary12.py`,
  `PairCap12.py`, `Inverse150.py` cited in `KernelBounds.md` are likewise
  absent. Those conclusions are therefore not replayed or used here.
* `KernelRange.cpp` needs GMP headers that are absent on this machine, so the
  C++/GMP wheel output was not replayed; the pure-Python wheel
  (`BranchB_Replay.py`, replicating `AuditKernel12.py`) was replayed and gives
  the same 84858 candidates.
* No comparison against FactorDB is used as proof; primes in the chain tables
  are certified by trial division / deterministic Miller-Rabin (12 bases,
  proven for `n < 3.317e24`) and by the published Pocklington rows re-evaluated
  exactly.
* The three tables are *over-approximations* by construction; the enumerated
  exact sizes (257 / 347 / 801) are smaller than the audited bounds
  (614 / 562 / 1723), so the counts do not tighten the coverage claim by
  themselves.

## 6. What would close each branch

* A/B: an argument bounding `e = v_z(N)` for `z` in the 257-element `S(1200)`
  (or excluding all `(z,e)` with `gcd(e+1, L(z)) = 1`, `e >= 4`), with an exact
  size/abundance certificate for the `D`-block and the `398581`-supply
  redistribution. The exact identity `D*sigma(M^2) = 3^12*398581^(h-1)*M^2`
  with `D | M^2` is the natural starting point; it pins `I(M^2)` to an exact
  rational `= 1.333329152...`, but `M` is otherwise unconstrained.
* C: additionally an identification/bound of the exterior Euler prime `q`
  (the sources' `q != 5` / `q = 5` split) and the same high-base exclusion on
  the 347- or 801-element tables.

## 7. Files

| file | role |
|---|---|
| `Reconstruct.py` | independent reconstruction of the 3 branches + marking constants |
| `Chains.py` | machine verification of the short-chain / prime-identity tables |
| `Candidates.py` | exact enumeration of `S(1200)`, `S(1700)`, `S(4400)+points` |
| `AtomRough.py` | roughness `> 2*10^7` of the three anonymous blocks |
| `BranchB_Replay.py` | branch-B square-kernel bound and scalar-trade replay |
| `ExponentSurvivors.py` | negative result: every candidate admits local-test-clean exponents |
| `Verify.py` | single-entry verifier; writes `Certificate.json` |
| `Certificate.json` | counts, exact fractions, frozen-input and script hashes |

Reproduce: `cd Research/AstraFinalAfternoon2400/Overnight3-12` and run
`python -I -S -B -X int_max_str_digits=0 Verify.py` (exit 0).
