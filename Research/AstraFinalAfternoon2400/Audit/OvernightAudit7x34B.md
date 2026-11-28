# Second independent review — canonical `(7,34)` sealed packet: **PARTIAL** (as delivered)

**Verdict: PARTIAL — the delivered scope is verified exactly.** 5 of the 21 residual first
exponents (`46, 58, 66, 72, 78`) are strictly excluded under two independently written recurrence
implementations, every bound is a strict integer `> 10^2400`, all prime labels are authenticated by
exact ECpp chains or verified Pocklington/Lucas rows (no probabilistic-only primality), and the
open set is correctly stated as
`{1,4,6,10,16,18,22,24,28,30,34,36,40,42,52,60}` (16 open). This is **not** a key closure; even a
complete closure would empty 0 shards. Packet SHA-256
`b3ad1d54993975ea415682cb03ff0b2b8387e64e293176b5b0f04e51afc429f4` (901818 B) matches the
report. Reviewer: `root19-222` (task-27, second reviewer; not the builder). No shared ledger/doc
edited, nothing committed; new files only under `OvernightAudit/` and this receipt.

## 1. Commands and exit status

| command | exit |
|---|---|
| `python -I -S -B -X int_max_str_digits=0 .../Overnight7ThirtyFour/Verify.py .../Sealed7x34.json.gz` (worker) | **0** (96.6 s) |
| `python -I -S -B -X int_max_str_digits=0 .../Overnight7ThirtyFour/Recheck.py .../Sealed7x34.json.gz` (worker) | **0** (108.3 s) |
| `python -I -S -B -X int_max_str_digits=0 .../OvernightAudit/audit_7x34_packet.py` (mine, packet) | **0** (132,536 checks) |
| `python -I -S -B -X int_max_str_digits=0 .../OvernightAudit/audit_7x34_frozen.py` (mine, frozen 57) | **0** (278,124 checks) |
| frozen replays `Propagation/Verify34Forest.py` (packets a–f, a replayed in chunks) and `Verify34Masks.py` | **0** (all 52 frozen forests = 25+18+5+2+1+1, both recurrences, ECPP labels; masks 6 records → 5 firsts) |

Captured logs: `OvernightAudit/worker_7x34_{verify,recheck}.txt`,
`OvernightAudit/audit_7x34_{packet,frozen}_output.txt`,
`OvernightAudit/frozen_7x34_replay_*.txt`, `frozen_7x34_masks.txt`.

## 2. What I recomputed independently (frozen side first)

* `sigma(7^34) = 29*2801*4733*2127431041*77192844961` exactly (the brief's "`t=sigma(7^34)`
  prime" is inaccurate: `sigma(7^34)` is composite; `77192844961` is the forced pivot prime `q`,
  appearing once, `q = 1 mod 4`). All five factors prime by deterministic 64-bit MR.
* Own reimplementation of the frozen `Seven/VerifyForest` state/domain kernel: exactly **78**
  directly live first exponents, raw strict tail **217**, max 108, strict adjacent size
  `7^34*D*q^215 <= B < 7^34*D*q^216`.
* Frozen accepted 57: six `Reserved438x12-orbit48root34{a..f}` packets carry 52 record exponents
  (every record prefix equals the re-derived exact state) and the masks packet `root34m`/abundance
  cut covers `{2,8,9,14,21}`; total 57, disjoint; 2103 in-repo chains replay to a `<2^64`
  deterministic terminus. Residual = the 21-element set. (The frozen `Project34.py` cold replay
  kept being OOM-killed by the shared host after partial progress; I reproduced its full content
  via `Verify34Forest.py` per packet — including a chunked replayer for the 25-forest packet a —
  and `Verify34Masks.py`, all PASS with both recurrences, floors 2401–3740.)
* First pivot domain, frozen coverage arithmetic, and the 21-residual set all match the packet.

## 3. Packet audit (my own DP, both recurrences)

Frozen re-derivation: packet `key=[7,34]`, `ban=[19]`, `head=64`; each record `P` equals the
re-derived exact prefix `[(7,34),(77192844961,f)]`; trees are valid (roots are certified primes
dividing `D = lcm(X,Sodd)/X`, owners are certified primes not dividing `D`, unique parent,
acyclic, every node reachable, head 64). Per-fiber values from **two independently written**
recurrences (branch-aware forest DP; absence/product DP, transcribed from accepted conventions):

| f | my recurrence A | my recurrence B | strict? |
|---:|---:|---:|---|
| 46 | 10^2473 | 10^2473 | yes |
| 58 | 10^2415 | 10^2415 | yes |
| 66 | 10^2440 | 10^2440 | yes |
| 72 | 10^2551 | 10^2551 | yes |
| 78 | 10^2682 | 10^2682 | yes |

These equal the report table exactly and are strict unrounded `> 10^2400` comparisons.
`open = residual(21) - covered(5) = {1,4,6,10,16,18,22,24,28,30,34,36,40,42,52,60}` — matches
the packet, the report, and my frozen reconstruction.

**Prime evidence.** 1638 ECpp chains are shipped and exactly consumed (each chain replayed with the
frozen projective `PrimeCheck.level` primitive to a `<2^64` deterministic-MR terminus). 36
Pocklington/Lucas rows are shipped; 34 are consumed by the proof closure: 33 with complete
factorisation of `n-1` and 1 partial-factor row (`F | n-1`, `F^2 > n`), each with per-factor
Fermat + gcd witnesses and recursively authenticated prime factors. No PRP-only acceptance; no
missing certificate. The 2 unconsumed rows are surplus evidence (harmless).
The three previously-missing primes are certified: `5984571544004354307481` (73-bit) now via an
in-repo ECpp chain (not Pocklington), `359355797199781214642629` (79-bit) and
`6189078585133998184601941` (83-bit) via Pocklington with `p-1` fully factored — all verified.

**No double counting / per-row evaluation.** Each fiber is evaluated independently from its own
exact state; there is no multiplication of mass across rows. The root set `[29,2801,4733,
2127431041]` is reused for f=72 and f=78, with different owner trees and different recomputed
bounds (2551 vs 2682); reuse of activation facts `q | sigma(z,e)` is row-independent and the
recurrences gate activation by the actual divisibility, so this is legitimate.

**Scope / shard impact.** `OpenFrontier.json` has `KeyToShards["7,34"] = [P7_I00002, P7_I00003]`
with remainders `P7_I00002: [7,4],[7,24],[7,34]`, `P7_I00003: [7,6],[7,34]`; even a full `(7,34)`
closure empties 0 shards. The packet claims PARTIAL and does not claim key/shard closure — correct.

## 4. Findings / concerns (none affects the verified partial claim)

1. Two of the 36 shipped Pocklington rows are not reached from any used prime (surplus evidence,
   harmless; listed in the audit log).
2. The report's "4 pruned uncertifiable leaves" narrative is prose and cannot be re-derived from
   the sealed packet; what *is* verified is that no sealed tree contains an uncertified label and
   all bounds hold after pruning. This is consistent with an honest pruning, not evidence of one.
3. `sigma(7^34)` is composite (see §2) and one of the three "Pocklington" primes is actually
   ECpp-certified — please fix these two statements when registering; the mathematics is unaffected.
4. Worker `Verify.py` contains no vacuous `check(True)` patterns and asserts the 78/217 domain,
   the residual partition and `F*F > p` for Pocklington; `Recheck.py` imports only frozen
   machinery. My independent numbers agree, so the shipped verifiers are non-vacuous on the
   load-bearing checks.

## 5. Files

`OvernightAudit/audit_7x34_packet.py`, `audit_7x34_frozen.py`, `replay_34_chunk.py` and their
output/logs; this receipt `Audit/OvernightAudit7x34B.md`.
