# PROGRESS — root3-twelve, task-6, key (3,12)

Started 2026-11-28 22:17 (+08). Working only inside
`Research/AstraFinalAfternoon2400/Overnight3-12/`. Branch untouched
(`overnight-frontier-2400`); no commits; shared files not edited.

## 22:30 — recon status

* Claimed task-6 on the team board.
* Read the frozen frontier: `FinalNight2400/Results.json` (key `[3,12]`),
  `FinalNight2400/Report.md`, `UnitBalance2400/Inventory.md`, and the
  `FinalNight2400/Three/*` papers (ProofR, Proof12, ProofHard66, ProofAtoms,
  Abundance.py).
* Read the PR #15 theory input on branch `pr15branch` (head `8579958e`):
  `ThreePivotSet.md`, `FinalAudit.md` (section 一), `Classification.md`,
  `VerificationPlan.md`, `Kernels.md`, `Residual.md`, `MultiplierWindows.md`,
  `OtherKeys.md`, and the current-round `AstraFinalAfternoon2400/Three/*`
  conventions (`Explore.py`, `Prices.py`, `CleanPrice.py`, `Emitters.py`,
  `KernelBounds.md`, `KernelTrade12.py`, `AuditKernel12.py`).
* **Recon conclusion.** The frozen remaining domain is exactly the three
  branches stated in the task: `v_797161=1` with `v_398581 in {102,108}` (there
  the Euler prime is forced to be 797161), or `v_797161=96` (Euler exterior).
  This is confirmed independently from `sigma(3^12)=797161`,
  `sigma(797161)=2*398581` and the frozen ledger text.
* **Feasibility.** The PR #15/FinalAudit tables are *coverage* bounds: they
  prove a surviving N must contain a **new high ordinary base z in S(K)**
  (z^4 | N, z not Euler, z not a fixed base). They are not branch exclusions.
  Closing a branch needs elimination of every candidate (z, e) with e>=4,
  which is a genuinely open problem: the exponent e is free and no chain
  argument survives once the high base is known to exist. Plan: machine-verify
  the reduction, enumerate the three tables exactly, verify every chain
  identity, then write the obstruction report.

## 22:35 — verified artefacts (first pass, all exit 0)

* `Reconstruct.py` — exact reconstruction of the three branches; XD > 10^1120
  and N/(XD) < 10^1280 for all three; D nonsquare and coprime to the fixed
  bases; exact `I(M^2) = 3^12*398581^(h-1)/D ~ 1.333329152` for h=102,108;
  marking constants (213/199/177 external rows, interior <= 171) and all three
  rational cost sums verified below 2/7, 2/7, 2/19 < log(10/9).
* `Chains.py` — all 63 audited base exclusions below 401 re-verified
  arrow-by-arrow (F(x) divisibility), full coverage of non-survivor odd primes
  <401, 30 intermediate nodes, Pocklington rows re-evaluated exactly, 5^alpha
  table and the six large labels verified.
* `Candidates.py` — exact enumeration of the three tables:
  `|S(1200)|=257 <= 614`, `|S(1700)|=347 <= 562`, `|S(4400)|=801 <= 1723`
  (A/B/C breakdown in Certificate.json). Per-candidate `Bad(z)` exponent filter
  computed (new necessary condition only; see below).
* `AtomRough.py` — the three anonymous blocks `Phi_103(398581)`,
  `Phi_109(398581)`, `Phi_97(797161)` have no prime divisor `= 1 mod 2n`
  below 2*10^7 (97087 / 91743 / 103092 wheel points), i.e. no prime factor
  <= 2*10^7.
* `BranchB_Replay.py` — replay of the frozen h=108 square-kernel bound:
  84858 bounded candidates, none gives `K*g^2 = D` with `K <= 1.2*10^11`,
  hence `K >= 120000000001`; and `V*D*K > B*p^4` at that endpoint.

## 22:45 — obstruction identified

For every candidate z the exponent `e = v_z(N) >= 4` is free. The only general
tool is: for every prime `l | e+1`, `Phi_l(z) | sigma(z^e) | 2N`, so a banned
prime factor of `Phi_l(z)` is a contradiction. But for every z and every prime
`l > 31`, `Phi_l(z)` has **no** factor in {7,11,13,19,31} (a banned p would need
`ord_p(z) = l`, impossible since `ord_p(z) | p-1 <= 30`). Hence `e+1 = 37`
(e=36) is compatible with every candidate: the banned-factor filter can never
eliminate a high base. This is the structural obstruction; recorded in the
report. Remaining work is new mathematics (bounding/eliminating the high-base
exponent), not replay.

## 23:00 — final verified package (exit 0)

Added the decisive negative module and the baseline replays:

* `ExponentSurvivors.py` — for **every** candidate of all three tables there are
  at least 22 exponents `e = l-1` (l prime > 73, `z^(l-1) <= 10^2400`) that pass
  every local generic test (no banned root divides `Phi_l(z)`, no second Euler
  copy, zero 3-supply, size). Admissible `(z,e)` pairs: 32052 / 41297 / 83180.
  This machine-checks that the three tables cannot be converted into branch
  exclusions by the available machinery.
* `AtomRough.py` — three anonymous blocks have no prime factor `<= 2*10^7`.
* `BranchB_Replay.py` — h=108 kernel `>= 120000000001` (84858 bounded
  candidates) and `V*D*K > B*p^4` (at least three internal Q-units).
* PR #15's own hand-off (`Checkpoint.md` final section, `ResearchReport.md`
  line 15) classes the 614/562/1723 tables as a *necessary condition*, not a
  whole-key disproof — consistent with the conclusion here.

Final status: **PARTIAL / blocked for full closure**. The exact remaining
subdomain is: one of the three exact branches plus a new high ordinary base
`z` in the corresponding enumerated table with unknown even exponent
`e = v_z(N) >= 4` subject to `gcd(e+1, L(z)) = 1` (`L(z)` the product of
`Bad(z)`); no such pair is excluded. `Report.md` records the obstruction and
the concrete obligations that would close each branch.

Reproduce everything: `python -I -S -B -X int_max_str_digits=0 Verify.py`
(exit 0, writes `Certificate.json`).

## Working-tree status
All artefacts under `Research/AstraFinalAfternoon2400/Overnight3-12/`:
Reconstruct.py, Chains.py, Candidates.py, ExponentSurvivors.py, AtomRough.py,
BranchB_Replay.py, Verify.py, Certificate.json, candidates_dump.json,
PROGRESS.md, Report.md. No shared file edited; nothing committed.
