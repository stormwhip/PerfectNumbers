# Independent audit — REVISED `(11,16)` v2 (external-Euler `i`-branch correction)

**Verdict: ACCEPT WITH SCOPE.** The v1 claim that first exponents `f = 52` and `f = 60` are closed
is correctly retracted; the corrected scoped claim is exactly what the packet proves and it is
independently reproduced here. Only cosmetic corrections remain (three findings below, none
touching a number or an exclusion). The result is scoped: it is conditional on the frozen
`(11,16)` inputs and on the ported audited `(11,48)` weight-two price lemma; it is **not** a
closure of the key, and `f = 52, 60` are **not** closed (`alpha = 1` windows remain open).

Auditor: `root19-222` (task-25; not the builder). Branch `overnight-frontier-2400`, nothing
committed, no shared ledger/doc edited. New files only under
`Research/AstraFinalAfternoon2400/OvernightAudit/` and this receipt. Environment: CPython 3.11.9,
stdlib only, `python -I -S -B -X int_max_str_digits=0`.

Audited artefacts: `Overnight11-16/{RETRACTION.md, REPORT.md, certificate_11x16.json,
verify11x16.py}` — certificate SHA-256 `a09c84085acc812ec246a6e5d637e52d6e953c96e1907ef1e4e4f1d279a9af93`,
verifier `201c2de19cd4fb22d66480d6bd9e62f939da3a8c755e1d2b9e257857ad5a0756`,
RETRACTION `9070a774…db0802`, REPORT `d5867227…99bc3`. Builder/discovery scripts were not read
as evidence (`build_certificate_11x16.py`, `price_11x16.py`, `discover_forests.py`,
`bank_probe.py`); the WSL factor bank and `sympy` are never used in acceptance.

## 1. Commands and exit status

| command | exit |
|---|---|
| `python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Overnight11-16/verify11x16.py --quiet` | **0** (`ALL CHECKS PASSED (15803 machine checks)`) |
| `python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Overnight11-16/tamper11x16.py` | **0** (`PASS (all 11 mutations detected)`) |
| `python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/OvernightAudit/audit_11x16_v2.py` | **0** (402 independent checks, 3 findings) |

Captured outputs: `OvernightAudit/applicant_11x16_v2_{verify,tamper}.txt`,
`OvernightAudit/audit_11x16_v2_output.txt` (auditor script `10a865cf…bf960e`). The packet's own
`verify_output.txt` / `tamper_output.txt` agree with the fresh runs.

## 2. What I recomputed independently (no applicant code imported)

1. **Frozen inputs.** All five SHA-256 hashes in `certificate.frozen_inputs` re-hash correctly
   (`ElevenThirteen/Forests.json.gz` + `Second-11-16-{10,13,25,26}.json.gz`).
2. **Pivot.** `sigma(11^16) = 50544702849929377 = t` exactly; `t < 2^64`, so determinism is a
   theorem: `t` prime by the fixed-base 64-bit MR; `t = 1 mod 4`;
   `t-1 = 2^5·3·11·17·61·7321·6304673`, every factor prime (independent factorisation + MR);
   odd divisors of `t-1` up to 5100 are exactly the 13 orders
   `3,11,17,33,51,61,183,187,561,671,1037,2013,3111`.
3. **Weight-two correction `F` (audited `(11,48)` exact-depth semantics, re-implemented).**
   For each order, primitive roots mod `t` are lifted by flat Hensel (`z + m·k`,
   `k = -((z^o-1)/m)·(o·z^{o-1})^{-1} mod t`); at depth `j = 1..d` candidates are filtered by
   `3 <= r <= t^{2j//(o-1)+1}`, odd, `r ∉ {7,19,11,t}`, small-prime-square exception, deficit
   `r^{o-1} < t^{2j}`, exact depth (`pow(r,o,t^{j+1}) != 1`), composite-non-square Fermat filter;
   loss factor `t^{2j}/r^{o-1}`. Result is identical to the certificate for both demands:
   **`F = t^2/121^16 = 2554766986187658885401253887608129 / 2111377674535255285545615254209921
   ≈ 1.2103`, sole deficit candidate `r = 121`** (`d = 51` and `d = 59`). This independently
   certifies the exact `F` used at the small-margin boundaries (see §3).
4. **External-Euler `i`-branch.** From `t` alone: `sigma(t^f) ≡ 1 mod t` for `f = 52, 60`, so all
   `t`-supply is external; `5^3433 < 10^2400 < 5^3434` gives `alpha <= 3433`, and
   `(alpha+1)/2 <= 1717 < t` gives `v_t(alpha+1) = 0`, hence `e = v_t(sigma(q^alpha)) = i`
   exactly; the supply identity `f = 1 + e + sum_atoms b` gives `0 <= i <= d = f-1`.
   `Q(i) = max(5, 2t^i-1)` is checked to be `1 mod 4` and `-1 mod t^i` (minimal CRT solution), so
   `q >= Q(i)`; for `alpha >= 5`, `q^alpha >= Q(i)^5`.
   For every `i = 0..d` I evaluated the exact integer cross-multiplications
   `11^16 · t^f · Q(i) · t^{2(d-i)} · F_num > 10^2400 · F_den` (and the `Q(i)^5` form) and
   recomputed every decimal floor:

   | f | d | `alpha=1` closed | `alpha=1` OPEN | `alpha>=5` |
   |---:|---:|---|---|---|
   | 52 | 51 | `i <= 11` (floor at i=11: **2405**) | `i in [12,51]`; floor at i=12: **2388** | all `i` closed |
   | 60 | 59 | `i <= 35` (floor at i=35: **2405**) | `i in [36,59]`; floor at i=36: **2388** | all `i` closed |

   Boundary strictness is exact (2405/2388), all open `i` have floors < 2400, and the
   certified lists/floors are identical to `price_ibranch`. (The shared boundary value follows
   from the closed form `LB(i) ∝ t^{3f-2-i}` with `3·52-2-11 = 3·60-2-35 = 143`.)
5. **Retraction accuracy.** `price_closed == []`; the retraction record withdraws the v1 claim
   for `[52, 60]`; `residual_18 = residual_16_retracted ∪ {52,60}` exactly; the v1 fixed-Euler
   (`Q`-less) floors are **2588 / 2989**, and the corrected `i = 0` (`Q(0)=5`) slices are
   **2589 / 2990** (see finding F1).
6. **Domain / coverage / residual.** Independent re-implementation of the frozen
   `Coverage.domain` rule (banned `19,7`; one odd exponent with Euler parity; abundancy
   `sigma <= 2X`; no row-prime divisor of the odd sigma part; strict size `X·D <= 10^2400`; raw
   tail) gives **47 live exponents, raw strict tail 143, 95 rejections**, identical to the
   certificate; adjacent strict tail `11^16·t^142 <= 10^2400 < 11^16·t^143`. Frozen
   `ForestCoverage.json` has 25 accepted and 22 remaining; the four nested packets
   `{10,13,25,26}` are present; hence **25 + 4 = 29 covered, 47 − 29 = 18 residual**, and the
   18-element residual list recomputed from the domain equals
   `[1,2,4,6,8,12,16,18,22,24,28,30,36,40,42,46,52,60]` (52 and 60 back in the open set).
7. **No remaining overclaim.** The certificate's `price_closed` is empty, 52/60 are in
   `residual_18`, `scope.key_status`/`scope.not_closed` and the `REPORT.md`/`RETRACTION.md`
   texts all state the key is NOT closed and 52/60 are NOT closed; A4b prints the corrected
   conclusion and `NOT CLOSED`; the 29/47 + 18 accounting is consistent everywhere.

## 3. Findings (all cosmetic; none affects a number, an exclusion, or the scope)

* **F1 — RETRACTION prose floors.** `RETRACTION.md` says "The v1 floors 2588 / 2989 are exactly
  the `i = 0` (`Q(0) = 5`) slices of the `alpha = 1` bound". Numerically the `Q(0)=5` slices are
  **2589 / 2990**; 2588/2989 are the `i = 0` slices of the *`Q`-less* fixed-Euler expression
  (`Q = 1`). The retraction's status and scope are correct; only this parenthetical equivalence
  is off by the factor `Q(0)=5`. Suggested fix: "the v1 floors are the `i = 0` slices without
  the Euler-base factor `Q(0)=5`".
* **F2 — one non-graded check (pre-existing).** `verify11x16.py` uses `CK.check(True, "Seal25 …")`
  at the Seal25 priced terminal; the strict bound is enforced by `assert lb > B` inside
  `seal25_price` (a failure exits non-zero), so acceptance is not vacuous, but that terminal is
  not counted as a graded check. This was already flagged by auditor-one and is unrelated to the
  52/60 fix; recommended to convert to a graded `CK.check(lb > B, …)`.
* **F3 — stale section label.** `verify11x16.py` section A6 is titled "obstruction for the
  residual 16" while it iterates the full **18**-element residual list; the certificate and
  REPORT state 18 and the historical `residual_16_retracted` record is correct. Print-only
  cosmetic issue.

## 4. Scope of acceptance

* The corrected result remains **conditional** on the frozen `(11,16)` structure and on the
  ported audited `(11,48)` weight-two price lemma (external-Euler `i`-allocation, atom price
  `t^{2b}/F`, loss enumeration `F`); the verifier re-derives `F`, the orders, `Q(i)`, the
  `alpha` split and every inequality from `t`, `11^16` and the frozen hashes.
* The A4b checks are not vacuous: the 11-mutation tamper test includes three mutations of the
  `i`-branch lists (`alpha=1` closed set extended to `i=12`, open range truncated,
  `alpha>=5` list truncated) and all are rejected; the auditor's independent F and boundary
  recomputations agree.
* No claim beyond a scoped subcase exclusion survives for `f = 52, 60`; the key `(11,16)` and
  shard `P11_I00005` remain OPEN with 18 open first exponents. This is the honest status
  requested.

## 5. Files

`OvernightAudit/audit_11x16_v2.py` (+ `audit_11x16_v2_output.txt`), captured fresh runs
`applicant_11x16_v2_verify.txt`, `applicant_11x16_v2_tamper.txt`; this receipt
`Audit/OvernightAudit11x16v2.md`.
