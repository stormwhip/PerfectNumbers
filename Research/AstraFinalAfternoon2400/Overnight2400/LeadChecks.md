# Lead verification log (overnight 2026-11-28/29)

This log records what the lead independently ran or recomputed for each worker
deliverable before any ledger entry is proposed. It is not a second
re-implementation of the workers' verifiers; it is the acceptance gate for
promotion while an independent auditor is assigned.

## R1. (3,856) E3 alpha=1, m=1 window, task-5 / worker root3-856

Scope claimed: for canonical root (3,856), external Euler, alpha=1, multiplier
m=1, every depth 680 <= s <= 856 has Q_s = 2*3^s - 1 composite, so no Euler
prime exists in that window. Conditional only; no key/shard closure.

Lead checks (2026-11-28):

* `python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate.json`
  -> exit 0. PASS lines: 177 indices re-derived; 90 family/87 remainder; every
  Q_s composite; 81 explicit prime divisors; 87 base-2 Fermat witnesses.
* `python tamper_test.py` -> exit 0, all 10 mutations rejected.
* Independent lead recomputation (plain Python, not worker code) for a sample:
  * s in {680,691,692,740,743,800}: `pow(2,Q_s-1,Q_s) != 1` (all True).
  * (683,29), (684,127), (699,189571801), (710,33413134491943),
    (824,14531328624666239): exact divisibility True, divisor primality by
    trial division True.
  * family members 681,685 (5), 697 (5,23), 730 (7,23), 696 (31): all exact.
* The 177 = 856-680+1 count is consistent; family union count 44+30+(16-4-2)+6
  = 90 checked arithmetically by the lead.

Verdict: ACCEPT as VERIFIED_CONDITIONAL (scoped), pending independent auditor
receipt. Citation inputs are the repo's Proof856/Proof856Prefix lower bounds
and the upper v3 balance, as stated in the worker report.

## R2. (31,268) h=102, task-3 / worker root31-268

Scope claimed: (a) machine-verified conditional exclusion of the H=3,
3 | e_3+1, Euler=61 subdomain of the open first fiber v_3229=102 under the
paper hypotheses H0,H1,H2 and lemmas L1-L4; (b) unconditional integer
statement that no divisor x of A = Phi_269(31)/3229 has 3229^58 | F(x) and
none of C = Phi_103(3229) has 3229^53 | F(x); (c) honest open map. No key or
shard closure.

Lead checks (2026-11-28):

* `python -I -S -B -X int_max_str_digits=0 verify.py --quiet` -> exit 0
  (2526 machine checks; conclusion printed).
* `python -I -S -B -X int_max_str_digits=0 verify_deep_cofactor.py` -> exit 0
  (66 machine checks).
* `python tamper_test.py` -> exit 0, 9/9 mutations rejected.
* Independent lead recomputation (plain Python) of the paper-level finite
  facts: A has 397 decimal digits, C has 358, D = A*C 755, X*D > 10^1508;
  61^499 < 10^892 < 61^500; all nine (ell,t,sign) rows satisfy
  61^ell = +-1 (mod t), t does not divide 60, t prime (trial division), and
  every chain arrow b | F(a) = a^2+a+1 with terminal 7/19 in
  {7,11,19}. Result: ALL9 True.

Verdict: ACCEPT (a) as VERIFIED_CONDITIONAL on the explicitly listed paper
hypotheses, (b) as unconditional integer statement, (c) as an accurate open
map. Pending independent auditor receipt.

## R0. Baseline defects found (not caused by this branch)

* `python -I -S -B Research/AstraFinalAfternoon2400/Verify.py` FAILS on the
  frozen main baseline (exit 1 after 862 s): `Audit/Check31Price316.py` and
  `Audit/Check31LastPrices.py` do `from Check31Masks import prime` and
  `Audit/Check31Price400.py` does `from Check31Masks import block,internal,prime,R`,
  but `Audit/Check31Masks.py` does not exist in the working tree nor in ANY
  local or remote git ref (checked `git rev-list --all` and all 19 remote
  heads after a full `git fetch`). The advertised unified replay entry point is
  therefore broken on main; this is a pre-existing reproducibility defect.
* `python -I -S -B Sources/Python/RepositoryStructureChecks.py` FAILS on the
  frozen baseline with 58 missing-local-link issues (pre-existing).
* Neither defect is introduced or repaired by this branch; the Astra ledger
  projection itself still passes (`VerifyLedger.py` and `ProjectionAudit.py`
  exit 0). Overnight results are accepted through their own self-contained
  verifiers plus independent audit receipts, not through the broken entry
  point.

## Open integration policy

* No shard/key count changes unless a worker supplies a complete-key packet
  whose verifier covers every branch and the independent auditor reproduces it.
* Conditional entries may be registered in
  `Research/AstraFinalAfternoon2400/Results.json` only after an independent
  auditor writes the review receipt; the auditor must not read the worker's
  discovery code.
