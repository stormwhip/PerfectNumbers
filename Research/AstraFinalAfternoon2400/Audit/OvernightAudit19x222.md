# Audit receipt — `Overnight19-222` (canonical (19,222), five-branch NON_CLOSED packet)

- **Task:** team task-20, independent adversarial audit (auditor `auditor-one`).
- **Repository:** `E:\PerfectNumbers`, branch `overnight-frontier-2400` (not switched,
  nothing committed).  My new files are only under
  `Research/AstraFinalAfternoon2400/OvernightAudit/` and this receipt.
- **Audited deliverable:** `Research/AstraFinalAfternoon2400/Overnight19-222/`
  (`REPORT.md`, `Overnight19222.json.gz`, `VerifyBounds19222.py`,
  `CheckBounds19222.py`).  The worker's discovery/packaging scripts
  (`BuildPacket.py`, `FreshBuild.py`, `Polish.py`, `Reparent.py`,
  `MergeForests.py`, `mkstart.py`) and the WSL factor bank were **not** read or
  imported as evidence; the two verifiers were read for logic review and run only
  as cross-checks.
- **Date:** 2026-11-28/29 (+08:00).
- **Inputs (all match REPORT.md):**
  `Overnight19222.json.gz` = `11caf3a22e894ddd669cd454fa8b1f3aa0e864894bd48ba17dd2760e49dd831b`,
  128533 bytes; `VerifyBounds19222.py` = `c8a764da…3d180`;
  `CheckBounds19222.py` = `14183d36…fc519`.  Packet fields: frozen baseline
  `495c59f5…`, `B = 10^2400`, status
  `BEST_VERIFIED_SEALED_MACHINERY_BOUNDS_NOT_CLOSED`, five branches with
  `closed = false`.

## VERDICT: ACCEPT WITH SCOPE (NON_CLOSED is honest)

The five claimed open branches are genuine: with my own implementation of the two
accepted forest recurrences I reproduce exactly the packet's bounds
**10^1605, 10^2224, 10^1714, 10^2189, 10^2311**, both recurrences agreeing and both
**strictly below 10^2400** (unrounded integer comparisons), so this packet closes
nothing and overclaims nothing.  The exact first/second/third domains, the reduction
to the five residual branches, the 409 embedded ECPP chains (independently replayed,
each consumed once) and the conditional parity-amplification lemma with its
thresholds all check out.  The scope caveats (frozen accepted dependencies at the
first/second levels and the frozen-split children; "best possible" is a
discovery-side statement) are listed in §6.

## 1. Exact commands and exit statuses

From the repository root (all stdlib, `python -I -S -B -X int_max_str_digits=0`):

```
python ... Research/AstraFinalAfternoon2400/Overnight19-222/VerifyBounds19222.py
    -> EXIT 0  (prints domains, REDUCTION lines, five BRANCH bounds,
                two CONDITIONAL lines, final "VERDICT NON_CLOSED")
python ... Research/AstraFinalAfternoon2400/Overnight19-222/CheckBounds19222.py
    -> EXIT 0  (independent DP: five "OPEN … floor … (<2400)" lines + PASS)
```

My own audit:

```
python ... Research/AstraFinalAfternoon2400/OvernightAudit/audit_19x222.py
    -> EXIT 0  ("AUDIT 19x222: ALL 197 INDEPENDENT CHECKS PASSED")
```

Logs: `OvernightAudit/audit_19x222_output.txt`,
`OvernightAudit/worker_19x222_verify_output.txt`,
`OvernightAudit/worker_19x222_check_output.txt`.  The fresh outputs reproduce the
recorded `verify.out.txt` / `check.out.txt` lines.

## 2. What I recomputed independently (no worker code imported)

I re-used only my own primitives/transcriptions from the earlier audits (own
deterministic MR and ECPP verifier; own `State`/`Forest`/`exact_leaf` written from the
frozen `Nov25/Compose` and `Session20261126/PivotCheck` conventions; own
Pocklington replay).  The frozen conventions themselves (Compose/PivotCheck,
`Check31Domains`-style domain rule) are the accepted arithmetic input, as the report
states.

1. **Pivot constants.**  `t = 7579985624053`, `r = 3705121363`,
   `U = 3789992812027` are prime by deterministic MR; `V =
   108501737266216818637411` is prime by replaying its embedded ECPP chain with my
   own elliptic-curve arithmetic.  `t = 1 mod 4`; `t | sigma(19^222)`,
   `r | sigma(19^222)`, `U | t+1`, `V | sigma(t^18)` — all exact.
2. **Exact domains** (geometric sums + lcm + Euler legality + strict monotone size
   tail, my own loop): first **53 values / tail 144**; second for f=1
   **47 / 192**, for f=18 **36 / 146**; third for (1,22) **28 / 113**, (18,2)
   **14 / 60**, (18,22) **10 / 44**.  Every count and tail equals the report's §3
   table and the verifier's printed values.
3. **Reduction to five branches.**  All six sealed artifacts were SHA-256-checked
   (`ThirdForests.json.gz` `5482cb10…`, plus `Forest222`, `Forest222Stage2`,
   `Last18And1222`, `Extra18x222`, `First1Minor222`).  The frozen tertiary
   partitions are exact (`children ⊔ left = recomputed domain`: 24+4, 7+7, 4+6) and
   the pinned overlay exclusions were applied from the artifacts, leaving exactly
   `(1,22) → {2,16}`, `(18,2) → {10}`, `(18,22) → {6,10}` — i.e. exactly the five
   packet branches.  **All 12 overlay exclusions actually used were independently
   re-priced**: for each I rebuilt the exact prefix state, validated the
   single-parent forest, and recomputed both recurrences with my own code
   (> 10^2400 each, floors match the artifact's `floor10`).  The two overlay forests
   whose node primes are not in the artifact's ECPP book are certified by the
   artifact's embedded Pocklington data, which I replayed recursively (my own
   verifier) — both are prime.
4. **Five branch forests.**  For each of `(1,22;2)`, `(1,22;16)`, `(18,2;10)`,
   `(18,22;6)`, `(18,22;10)`: prefix is an exact legal state with `gcd(X,D)=1`,
   `X*D <= B`; forest structure (single-parent, acyclic, roots divide `D`, every node
   prime) valid; my `Forest.lower` and my `exact_leaf` both give the floors
   **1605 / 2224 / 1714 / 2189 / 2311**, equal to the packet's `floor10` and
   `floor2_floor10`; both are **strictly < 10^2400** (and not equal to it).  The
   unrounded comparisons are strict, so the NON_CLOSED status is honest.
5. **409 ECPP chains.**  I replayed all 409 embedded chains with my own
   elliptic-curve ECPP verifier (0 failures) and confirmed the five branches consume
   **every chain exactly once** (`used == set(packet["ecpp"])`, 409 = 409).
6. **Conditional parity lemma.**  The statement
   `D = k·g²` (`k` squarefree), Euler prime ∤ `D` ⇒ `N >= X·D²/g²` is correct: `D | N`,
   `gcd(X,D)=1`; for `p | k` (odd `v_p(D)`) the base `p` is not Euler, so `v_p(N)` is
   even `>= v_p(D)+1`; for `p | g²`, `v_p(N) >= v_p(D)`; multiplying with `X` gives
   `X·D·k = X·D²/g²`.  Computed exactly on the two branches:
   `(18,22;6)`: `X·D² > B·10^102` (digits 2503); `(18,22;10)`: `X·D² > B·10^378`
   (digits 2779) — i.e. `G = 10^51` / `10^189` are admissible, and they are
   essentially the maximal integer thresholds (`Gmax` has decimal floor 51 / 189).
   The hypothesis is genuinely needed: for f=18 all four prefix exponents are even,
   so the Euler prime is external and may or may not divide `D`; the lemma therefore
   yields "Euler | D or g > G" only, exactly as the report states (a conditional
   exclusion, not a closure).  For the three other branches `X·D² <= B`, so no
   conditional exclusion exists at all — matching the report's restriction to the two
   largest forced masses.
7. **Report arithmetic.**  Table bases `X*D` have 1030/1382/1485/1684/1868 digits
   (match).  `Phi_3(U) = U²+U+1 = 3·7·313·P` with
   `P = 2185310438950268819209`, and `P` is prime by deterministic 12-base MR
   (`P < 3.317·10^24`).  Each prime named in REPORT §4
   (`3,7,11,29,127,139,307,313,2677,9181,629311,130817,P`) divides at least one of the
   five `D` — consistent with the obstruction description.

## 3. Logic review of `VerifyBounds19222.py`

Load-bearing and correct: frozen-file SHA-256s; t/r/U/V primality and compulsions;
first domain 53/144 (asserted); state legality and `(X,D)` cross-check against the
frozen Compose `State`; forest structure/prime validation; both recurrences; branch
bound check and floor equality; reduction from the recomputed third domains through
the SHA-pinned frozen partition and overlay exclusions; `used == set(book)` for the
409 chains; the two conditional `X·D² > B·G²` checks; final NON_CLOSED verdict.
`CheckBounds19222.py` is a genuinely separate DP (it does not import the forest code)
and agrees on every floor.

## 4. Vacuous / non-load-bearing checks and trust points found

1. **Second/third domain counts are printed but never asserted.**  Only the first
   domain (`53/144`) is asserted; the 47/192, 36/146, 28/113, 14/60, 10/44 counts are
   not checked against their reported values (the third domains are only tied to the
   frozen partition's `children+left`).  My audit adds these assertions (§2.2) and
   they pass.
2. **`need(a <= B and b <= B, "unexpected closure")` is non-strict**; an exactly-
   10^2400 bound would pass.  In practice the floors are compared against the packet
   (1605 … 2311), so the actual values are pinned, but the "strictly below" wording in
   REPORT §1 is established by the floor equality, not by this check.
3. **Overlay exclusion content is trusted** (`accepted dependency`): the verifier only
   SHA-pins the overlay artifacts and reads their exclusion lists; it does not verify
   that the excluded branches are really closed.  My audit closes this gap for the 12
   exclusions that are actually used (all re-priced > 10^2400, §2.3).
4. **The frozen-split third-level children (24/7/4 = 35 branches) are accepted frozen
   data**, not re-priced here (their forests in `ThirdForests.json.gz` carry no
   `head` field, so the accepted recurrence cannot be re-run from that artifact
   alone).  Likewise the higher-level reduction (53 firsts → 9 → 7; 42 second pairs →
   28 residual second prefixes, `Firsts.md`/`Two.md`/`Thirds.md`) is inherited frozen
   status: the packet and verifier only re-derive the tertiary domains for the three
   surviving second prefixes and the reduction inside them.  So "exactly five branches
   remained open at the start" rests on previously accepted frozen evidence; the
   report's `accepted dependency` wording covers the overlays but not explicitly the
   first/second-level inherited status (minor scope transparency gap).
5. **Discovery-side statements not machine-checked** (correctly labelled): "the bounds
   are the best that could be constructed from the entire sealed forest corpus plus
   fresh extension", the corpus-size counts (213,251 / 3,923 primes) and REPORT §4's
   "consequence (verified numerically, not a proof)".  These are applicant-side
   statements, not acceptance inputs.
6. The conditional lemma's actual square-part root `g` of `D` is **not computable**
   from the available data (it needs the factorisation of the 500–850-digit `D`), so
   the hypotheses `g <= 10^51` / `10^189` cannot be decided; the report correctly
   presents the result as conditional and states the forced alternative
   (`Euler | D` or `g > G`).  No closure is claimed.

## 5. Scope of acceptance

- **ACCEPT:** the NON_CLOSED status (five exact branches, no closure); the five strict
  lower bounds (reproduced with both accepted recurrences, all < 10^2400); the exact
  first/second/third domains (53/144, 47/192, 36/146, 28/113, 14/60, 10/44); the
  reduction to the five branches from the SHA-pinned tertiary partition + overlays
  (with all 12 used overlay exclusions independently re-priced); the 409 ECPP chains
  (independently replayed, consumed exactly once); the conditional parity lemma and
  both threshold inequalities (with honest hypotheses and no closure claim).
- **DEPENDENCIES (not defects of this packet):** frozen accepted first/second-level
  reduction and frozen-split children; the frozen Compose/PivotCheck/parity-DP
  recurrence conventions themselves (my audit re-implements and reproduces them but
  does not re-prove them from OPN theory).
- No overclaim of a closed key/shard/first fiber was found; REPORT.md's
  `Status: NON_CLOSED (no key closure, no shard closure, no closure claim)` is
  consistent with the packet.

## 6. Single most important checked fact

With my own parity-capacity DP and direct `exact_leaf` recurrence, the five open
branches have strict lower bounds **10^1605, 10^2224, 10^1714, 10^2189, 10^2311**
(both recurrences agree, all strictly below 10^2400), and every one of the 409
embedded ECPP chains replays and is consumed exactly once — so the result is honestly
**NON_CLOSED**, not a hidden closure.  The conditional parity lemma is correctly
conditional: it excludes `(18,22;6)`/`(18,22;10)` only when the Euler prime avoids
`D` and the square-part root is at most `10^51`/`10^189`, and the exact thresholds are
essentially maximal.

- **Verdict: ACCEPT WITH SCOPE.**
