# Delta audit — `(7,34)` v2 sealed packet: **VERIFIED_CONDITIONAL (11/21)**

**Verdict: VERIFIED_CONDITIONAL for the delivered v2 scope (11 of the 21 residual first
exponents), no regression from v1, no unsupported claim.** Packet
`Sealed7x34v2.json.gz`, SHA-256 `aaed0fcdc5b9b2be1f149a028caafeb7626fb2add6475a7e12ef54c5e64f86a9`
(1,480,696 B) matches the report. Open set is exactly
`{1,4,6,10,16,18,22,24,28,30}` (10 firsts). This is not a key closure; `KeyToShards["7,34"] =
[P7_I00002, P7_I00003]` with remainders containing 7,4/7,24/7,6, so even a full closure empties
**0 shards**. Reviewer `root19-222` (task-32, second reviewer; not the builder). No shared
ledger/doc edited, nothing committed; writes only under `OvernightAudit/` + this receipt.

## 1. Commands and exit status

| command | exit |
|---|---|
| worker `Verify.py Sealed7x34v2.json.gz` | **0** (11/21, OPEN 10, min floor 10^2402, ECPP 1883 / Pocklington 121) |
| worker `Recheck.py Sealed7x34v2.json.gz` | **0** (same floors/open set, sha `aaed0fcd…f86a9`) |
| my delta audit `OvernightAudit/audit_7x34_v2.py` | **0** (299,147 checks) |

Logs: `OvernightAudit/worker_7x34v2_{verify,recheck}.txt`, `audit_7x34_v2_output.txt`.

## 2. What I recomputed (delta over my v1 audit)

Using my own v1 kernels (my state/domain reimplementation, and **two independently written
recurrences** — branch-aware forest DP and absence/product DP; no worker code imported):

| new/changed fiber | head | my recurrence A | my recurrence B | strict? |
|---:|---:|---:|---:|---|
| 34 (new) | 64 | 10^2477 | 10^2477 | yes |
| 36 (new) | 64 | 10^2455 | 10^2455 | yes |
| 40 (new) | 64 | 10^2411 | 10^2411 | yes |
| 42 (new) | 64 | 10^2406 | 10^2406 | yes |
| 52 (new, head 96) | 96 | 10^2417 | 10^2417 | yes |
| 60 (new, head 96) | 96 | 10^2402 | 10^2402 | yes |

and the five v1 fibers 46/58/66/72/78 retain their v1 floors (10^2473/2415/2440/2551/2682) — exact
match with the worker tables and with my v1 audit, so v2 is a **strict superset with no
regression**. Every record prefix equals my re-derived exact state (78-live domain, raw strict tail
217); forests are valid (roots certified and dividing `D`, owners outside `D`, unique parent,
acyclic, reachable; heads 64 or 96); each bound is a strict unrounded integer `> 10^2400`.
`covered ∪ open = the 21 residual`, disjoint; open = the claimed 10-element set.

## 3. Prime authentication (no PRP-only input)

* **1883 ECPP chains** shipped and exactly consumed: every chain replayed with the frozen
  projective `PrimeCheck.level` primitive to a deterministic `<2^64` MR terminus.
* **121 Pocklington/Lucas rows used** (134 shipped): 115 rows with complete factorisation of
  `n−1`; 6 partial-factor rows verified with `F | n−1`, `F² > n`, per-factor Fermat and
  `gcd(x^{(n−1)/p}−1, n)=1` witnesses, and every listed factor recursively authenticated (ECPP
  or another Pocklington row, `<2^64` by deterministic MR). No probabilistic-only primality is
  accepted anywhere.
* 13 shipped Pocklington rows are surplus (not reached from any used prime) — harmless extra
  evidence (finding F2).

## 4. Honesty / no double counting

* **f = 18 is left OPEN**, matching the report's pruning narrative (a 584-bit RootBank-discovered
  compelled prime of f=18 plus a 216-bit leaf lacked in-repo certificates and were removed; f=18
  then fell below target). The *detail* is prose and not re-derivable from the sealed packet, but
  it is consistent with what is machine-checked: no sealed tree contains an uncertified label and
  all 11 bounds survive pruning.
* No cross-row multiplication of mass: each fiber is evaluated independently from its own exact
  state. Some root sets recur across fibers, but the trees differ and both recurrences are
  re-evaluated per row (activation facts `q | sigma(z,e)` are row-independent) — legitimate.
  v1→v2 delta adds coverage only; the old five floors are unchanged.

## 5. Findings (none affects the verified scope)

1. F1: 13 of the 134 shipped Pocklington rows are unused surplus evidence.
2. F2: root-set reuse across fibers (per-row re-evaluation verified, hence legitimate).
3. F3: the pruning narrative (584-bit f=18 prime etc.) is prose; only its consistency is
   machine-checkable (all used labels certified, f=18 open).

## 6. Files

`OvernightAudit/audit_7x34_v2.py` (SHA-256 `079801441cdf25a8a9de9d2d557f5ff43f8f8099658869b5f4317edf49c77cbe`)
and its output; worker logs; this receipt `Audit/OvernightAudit7x34v2.md`.
