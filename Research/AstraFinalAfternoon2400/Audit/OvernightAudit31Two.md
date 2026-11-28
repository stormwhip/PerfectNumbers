# Independent audit 鈥?canonical (31,2) worker outcome (task-31)

**Auditor:** `root31-268` (independent of worker `root31-two`).
**Target:** `Research/AstraFinalAfternoon2400/Overnight31Two/` 鈥?the closing
attempt for exact key `(31,2)`, pivot `t=331`, residual 12 first fibers; if all
12 are closed this **would close singleton shard `P31_I00000`**, the only shard
in reach tonight.

**Status: FROZEN SIDE AUDITED / WORKER PACKET PENDING.** The 143-value domain
and the 131 previously accepted entries are independently reproduced (搂1鈥撀?).
The worker is still running (sealed partial expected ~03:30鈥?4:00); 搂5 receives
the packet audit and verdict. Hard stop 06:15.

---

## 1. Pivot, factorization and exact domain 鈥?independently rebuilt

Script: `OvernightAudit/audit31two_frozen.py` (stdlib only; own kernels
`OvernightAudit/audit7x34_lib.py`, no worker/frozen verifier imported as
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

My replay (`audit31two_frozen.py`) re-derives each packet from the 143-value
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

## 5. Worker status pre-audit (02:00) and packet plan (pending)

The worker's live `Work/best_<h>.json` trees for the 12 residual fibers were
scored with my own kernels (claimed floor vs recomputed floor; both recurrences
agree exactly with the worker's `digits` field on all 11 files present):

| h | roots | owners | head | my floor A/B | >2400 |
|---:|---:|---:|---:|---:|:--:|
| 4 | 4 | 23,651 | 256 | 10^1589 | no |
| 6 | 3 | 13,563 | 256 | 10^2042 | no |
| 130 | 4 | 12,208 | 256 | 10^1972 | no |
| 150 | 3 | 11,917 | 256 | 10^2040 | no |
| 172 | 4 | 11,275 | 128 | 10^2334 | no |
| 178 | 4 | 10,152 | 128 | 10^1796 | no |
| 192 | — | — | — | (no best tree yet) | — |
| 222 | 2 | 10,344 | 256 | 10^1466 | no |
| 240 | 2 | 9,485 | 256 | 10^1458 | no |
| 250 | 3 | 9,603 | 256 | 10^1811 | no |
| 280 | 3 | 10,781 | 256 | 10^2128 | no |
| 282 | 2 | 11,905 | 128 | 10^2059 | no |

Structural checks on all 11: exact state legal, roots compelled by `D`,
owners not compelled, no duplicate parents; both recurrences recomputed
independently. **No residual fiber is currently strict** (best h=172 at
10^2334, still 66 digits short), so a full-key/sealed closure by the expected
time would require a qualitatively new tree; this is a cross-check only, the
verdict waits for the sealed packet.

When `Overnight31Two` seals (`Sealed*.json.gz` / `REPORT.md`), the audit will,
with the same independent kernels:

1. reconstruct the 143-value domain (tail 952) and the residual 12 set;
2. verify every claimed fiber's split/forest leaves with **both recurrences
   > 10^2400** under each row's own state; primes authenticated from the
   packet's ECPP/Pocklington rows (reject PRP-only);
3. check per-row re-evaluation of any transplanted/universal tree, no double
   counting, no vacuous checks, and the exact obstruction map / hypothetical
   certification bounds if supplied;
4. run the worker verifier and independent rechecker; record exits;
5. **adversarial closure standard:** `P31_I00000` is singleton, so the key may
   be accepted **only** if all 12 residuals are covered with complete,
   independently checked leaves; any partial packet gets
   `VERIFIED_CONDITIONAL` on the actually covered fibers and its exact residual
   set, never a full-key claim.
## 6. Shard accounting

`FinalNight2400/OpenFrontier.json` (and the Astra copy): `P31_I00000` is a
**singleton shard** whose only key is `(31,2)`; closing all 12 residual firsts
would close it. Until then the shard stays open and **no closure may be
reported**.

