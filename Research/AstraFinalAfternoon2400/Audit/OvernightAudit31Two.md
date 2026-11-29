# Independent audit 鈥?canonical (31,2) worker outcome (task-31)

**Auditor:** `root31-268` (independent of worker `root31-two`).
**Target:** `Research/AstraFinalAfternoon2400/Overnight31Two/` 鈥?the closing
attempt for exact key `(31,2)`, pivot `t=331`, residual 12 first fibers; if all
12 are closed this **would close singleton shard `P31_I00000`**, the only shard
in reach tonight.

**Status: WORKER OUTCOME AUDITED — NO-GO ACCEPTED (0/12 closed).** The 143-value domain
and the 131 previously accepted entries are independently reproduced (搂1鈥撀?).
The worker's final outcome is audited in section 5: NO-GO, 0/12 closed,
no sealed closure packet. Hard stop 06:15.

---

## 1. Pivot, factorization and exact domain 鈥?independently rebuilt

Script: `OvernightAudit/Audit31TwoFrozen.py` (stdlib only; own kernels
`OvernightAudit/Audit7X34Lib.py`, no worker/frozen verifier imported as
evidence).

* `sigma(31^2) = 993 = 3路331` exactly; `331` prime (deterministic `<2^64`),
  `v_331(sigma(31^2)) = 1`; canonical bans `19,7,11 鈭?N`.
* Exact first domain: **143 live first exponents**, strict raw tail **952**,
  maximum live first **474**; every live first is even (331 鈮?3 mod 4, so no
  odd Euler assignment at this pivot).
* Residual for the worker to close:
  `{4,6,130,150,172,178,192,222,240,250,280,282}` (12 fibers).

## 2. Frozen accepted certificates 鈥?packet identity

| packet | sha256 | scope |
|---|---|---|
| `Certificate2More.json.gz` | `e6955d8768ac33b917343eab41e0540bf8b4b73e53935b38f249fbb673cdfc9e` | 117/143 closed, 26 open |
| `Certificate2Followup131.json.gz` | `327683e54e81452029ee229a33346de4649f8445a82908510a2194437b978c5e` | 131/143 closed, 12 open |

The consolidated 131 packet is the union of the immutable base 117 packet plus
14 disjoint single-first supplements
`{12,24,40,48,156,162,196,226,268,276,316,382,388,400}` (independently
recomputed as a set difference, no double counting).

## 3. Independent replay of the 131 accepted entries

My replay (`Audit31TwoFrozen.py`) re-derives each packet from the 143-value
domain:

* **split nodes:** child domain recomputed from first principles
  (`child_domain`), exact key-set equality with the packet (26 splits in the
  117 packet, 60 in the 131 packet);
* **forest nodes:** exact state, structural validation (roots compelled by
  `D`, owners not compelled, single parent, reachability), and **both
  independent recurrences** (`Forest.lower` and the masked-support absence
  bound) recomputed per row, both strictly `>10^2400` (808 forest leaves for
  117, 1585 for 131; minimum strict decimal floor `10^2400` in both packets);
* **prime authentication:** packet ECPP chains replayed level-by-level to
  deterministic `<2^64` primes; used subjects exactly the declared rosters
  (3,945 and 6,058);
* **coverage:** 117/143 and 131/143 closed respectively; union exact; residual
  exactly `{4,6,130,150,172,178,192,222,240,250,280,282}`; 131 + 12 = 143 with
  no duplicate fiber.

Result: `FROZEN (31,2) REPLAY` passed **4,983** checks (two failures are the
separate price-checker imports in 搂4, not replay failures).

## 4. Analytic price leaves and the independent-rechecker gap (concern)

The consolidated 131 packet contains **3 analytic price leaves** (not forest
DP leaves), at exactly the declared rows:

1. `((31,2),(331,316),(1510189,52),(3,2),(13,2),(61,1))` 鈥?`price2_316`
2. `((31,2),(331,316),(1510189,58),(3,2),(13,2),(61,1))` 鈥?`price2_316`
3. `((31,2),(331,400))` 鈥?`price2_400`

The frozen primary verifier `ThirtyOne/ForestVerify.py --details` replays the
whole consolidated packet with exit 0 (534 s; closed 131, open exactly the 12
residuals). However, the designated **independent** recheckers are currently
broken by missing repository files:

* `Audit/Check31Forest.py` exits **1** on the consolidated packet at the first
  `price2_316` leaf: `ModuleNotFoundError: No module named 'Check31Masks'`
  (the module does not exist anywhere in the working tree);
* `Audit/Check31Price316.py` and `Audit/Check31Price400.py` likewise fail to
  import `Check31Masks` (`prime`, `block`, `internal`, `R`), so the analytic
  leaves currently have **no reproducible independent checker** 鈥?only the
  frozen primary verifier.

Consequence for this audit: 128 of the 131 accepted fibers are independently
machine-replayed by my own forest/split DP; the closures of fibers 316 and 400
additionally rest on the 3 analytic price leaves, which I accept only with this
scope caveat. This is a pre-existing evidence-integrity gap (a known
`Check31Masks.py`-style missing-file risk), **not** a new failure of the
(31,2) base certificates; it does not affect the 12 open residuals.

## 5. Worker outcome audit (final; the worker reported NO-GO, no packet)

The worker's final `REPORT.md` verdict is: **NO-GO, zero of the 12 residual
first fibers certified, no sealed packet, `(31,2)` and `P31_I00000` stay
OPEN.** That is the outcome audited here; there is no closure claim to accept.

### 5.1 Pre-audit of the saved best forests (all 11 attempted fibers)

Scored with my independent kernels (claimed floor vs recomputed floor; both
recurrences agree exactly with the worker's `digits` field on every file):

| h | roots | owners | head | my floor A/B | strict |
|---:|---:|---:|---:|---:|:--:|
| 4 | 4 | 23,651 | 256 | 10^1589 | no |
| 6 | 3 | 13,563 | 256 | 10^2042 | no |
| 130 | 4 | 12,208 | 256 | 10^1972 | no |
| 150 | 3 | 11,917 | 256 | 10^2040 | no |
| 172 | 4 | 11,275 | 128 | 10^2334 | no |
| 178 | 4 | 10,152 | 128 | 10^1796 | no |
| 192 | — | — | — | (no tree) | — |
| 222 | 2 | 10,344 | 256 | 10^1466 | no |
| 240 | 2 | 9,485 | 256 | 10^1458 | no |
| 250 | 3 | 9,603 | 256 | 10^1850 | no |
| 280 | 3 | 10,781 | 256 | 10^2128 | no |
| 282 | 2 | 11,905 | 128 | 10^2059 | no |

Structural checks on all 11: exact state legal, roots compelled by `D`,
owners not compelled, no duplicate parents; both recurrences recomputed per
row. No residual fiber is strict (best h=172, 66 digits short).

### 5.2 `ResidualTable.json` audit — PASS (533 checks)

Every machine-readable row (h != 192) was independently re-derived:
`base10`, `needed_gain10`, `file`, roots/owners/head metadata, both recurrence
floors, strict flags and gaps all match my recomputation exactly; all flags are
`both_strict=false`. Note the table file hash changed after the repository
PascalCase rename (its `file` fields were updated from `best_h.json` to
`BestH.json`); the worker REPORT quotes the pre-rename hash.

### 5.3 `Obstruction.json` audit — PASS with scope warnings

For all 11 rows present, the root-cap arithmetic is exact: each root divides
`D` with the claimed valuation `v`, the permitted tail exponent from `head`
candidates is reproduced, `node_cap_extra10=(tail-v)*(digits-1)`,
`root_capsum10=base10+sum extras`, and the witness entries are structurally
valid. Warnings (honest scope):
* **h=192 is absent from both machine-readable files**, although REPORT §2/§4
  discusses it (see 5.4); the obstruction map is therefore 11/12, not 12/12.
* witness `C_prime` flags are `sympy` discovery-side probable-prime flags on
  **truncated z strings** (40 chars), so they are explanatory, not reproducible
  acceptance evidence; and the obstruction for the ten capacity-feasible
  residuals is search-capped ("engineering, not a mathematical obstruction"),
  not a proof of impossibility.
* no analytic `price2`/`price6`-type leaf is claimed for these rows.

### 5.4 h=192 obstruction arithmetic — correct, conditional

`D(h)=3*Phi_{h+1}(331)` for every residual (verified for h=192:
`D = 3*Phi_193(331)` exactly, `v_3(D)=1`). `Phi_193(331)` is a 484-digit
**composite** (Fermat base-2 witness verified) with no prime factor
`< 2*10^5` in my trial scan (worker used the Ochem bank/ECM and reports none up
to `4*10^5`). Hence the only certifiable root is 3 and
`node(3,1) <= 3^(1+2*1024) = 3^2049` (977 digits). With `X*D` at 971/972
digits (floor/length convention; worker's needed gain 1428 vs my 1429), the
resulting upper bound is 1948 digits `< 10^2400`, so h=192 is impossible with
root 3 only and `head <= 1024`. This is **conditional on no additional
certified factor of `Phi_193(331)`**; a newly certified factor would be a new
root and could change the bound.

### 5.5 Pipeline-proof packet `Test16.json.gz` — PASS

The worker's only sealed packet is the pipeline proof for the already accepted
first 16. Independently verified:
* my packet audit: PASS 53 checks, closed = {16} only, residual 12 still open
  (so it is not a closure packet);
* `ThirtyOne/ForestVerify.py`: exit 0, `closed=[16]`, 142 open, 191 ECPP,
  sha256 `04a67d514cf490638626850e4e7fb479af093d9d477cb4c3e358198754dada29`;
* `Audit/Check31Forest.py`: exit 0, independent parity-capacity DP, floor 2411.
This confirms the worker's pipeline claim but closes nothing new.

**Verdict: `NO-GO` ACCEPTED (honest).** 0 of 12 residual first fibers closed;
no sealed closure packet; the residual set is exactly
`{4,6,130,150,172,178,192,222,240,250,280,282}`; no key/shard change; the
singleton shard `P31_I00000` remains OPEN. The reusable assets (bank access,
harvested ECPP, ECPP generator, obstruction data) are discovery-side only and
carry no acceptance claim.

## 6. Shard accounting

`FinalNight2400/OpenFrontier.json` (and the Astra copy): `P31_I00000` is a
**singleton shard** whose only key is `(31,2)`; closing all 12 residual firsts
would close it. Until then the shard stays open and **no closure may be
reported**.

