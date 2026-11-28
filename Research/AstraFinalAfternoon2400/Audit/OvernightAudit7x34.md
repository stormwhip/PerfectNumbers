# Independent audit 鈥?canonical (7,34) complete-key attempt (task-23)

**Auditor:** `root31-268` (delegated by `lead`; independent of worker
`root7-thirtyfour`). **Branch:** `overnight-frontier-2400` (no commits).
**Target:** `Research/AstraFinalAfternoon2400/Overnight7ThirtyFour/` 鈥?the worker's complete-key attempt for canonical `(7,34)`.

**Status: PARTIAL SEAL AUDITED 鈥?VERIFIED_CONDITIONAL (7,34), 5/21 fibers.**
The frozen-domain half is independently reproduced (搂1鈥撀?), and the sealed
PARTIAL packet `Sealed7x34.json.gz`
(sha256 `b3ad1d54993975ea415682cb03ff0b2b8387e64e293176b5b0f04e51afc429f4`)
is audited in 搂5. The complete-key claim is **not** established; the worker
continues on the remaining 16 fibers. Hard stop 06:15.

---

## 0. Declared scope of the claim to be audited

For odd perfect `N < 10^2400`, canonical root `7` (`19 鈭?N`), exact
`v_7(N) = 34`, the first pivot is forced:
`sigma(7^34) = 29路2801路4733路2127431041路t` with `t = 77192844961`.
The frozen evidence already excludes **57 of the 78** directly live first
exponents of `v_t(N)`; the worker claims to close the remaining **21**:
`{1,4,6,10,16,18,22,24,28,30,34,36,40,42,46,52,58,60,66,72,78}`.
Expected packet: `REPORT.md` + a sealed JSON (gzip) with keys
`key, ban, head, records, ecpp, pocklington`.

**Shard accounting (expected, must stay honest):** `(7,34)` is incident to
`P7_I00002` (also `7,4` / `7,24`) and `P7_I00003` (also `7,6`), so even a
complete `(7,34)` closure **closes no shard**: 0 new closed shards is correct.

---

## 1. Pivot and factorization 鈥?independently recomputed

Script: `OvernightAudit/audit7x34_domain.py` (stdlib only; imports only my own
`audit7x34_lib.py`, no worker/discovery code).

* `sigma(7^34) = (7^35鈭?)/6 = 29路2801路4733路2127431041路77192844961` exactly
  (exact product equality, not a claimed factor list).
* all five factors are prime (deterministic fixed-base MR for `<2^64`);
  `t = 77192844961 鈮?1 (mod 4)`; `19 鈭?sigma(7^34)`; `v_t(sigma(7^34)) = 1`.
* base prefix `(7,34)` is exact-state legal (`19 鈭 support, abundancy and size
  conditions hold).

## 2. Exact direct first domain 鈥?independently rebuilt

Same script. Reimplemented from first principles: `X=7^34`, `S` = odd part of
`鈭弒igma`, `D` = `S` stripped of the row support, Euler legality (at most one odd
exponent, `p 鈮?e 鈮?1 mod 4`), banned support `19`, strict `S % p^{e+1} 鈮?0`,
`X路D 鈮?10^2400`, `鈭弒igma 鈮?2X`; the live `f` are the child exponents obtained by
the exact `v_t(D)` start and monotone size tail.

Reproduced: **78 live first exponents**, **strict raw tail 217**, maximum live
value **108**; live list matches the frozen 78 list (including
`{1,2,4,5,6,8,9,10,12,13,14,鈥`).

## 3. The 57 previously accepted first fibers 鈥?independently replayed

Same script, two independent recurrences per forest:
`Forest.lower` (branch-aware Euler-capacity DP, reimplemented) and
`exact_absence_bound` (masked-support recurrence, reimplemented); every used
prime is authenticated from the packet's own ECPP chains (projective level
replay) down to a deterministic `<2^64` prime.

* Six frozen forest packets (`Reserved438x12-orbit48root34{a..f}.json.gz`,
  SHA-256 pinned in `Propagation/Root34.md`): **52 exact firsts**, both
  recurrences strictly `> 10^2400`; weakest decimal floors by packet:
  a 2401, b 2406, c 2401, d 2404, e 2429, f 2401. Each record's rows equal the
  independently rebuilt domain case; ECPP subject sets equal exactly the used
  rosters (995 / 1275 / 1300 / 1285 / 1000 / 1177).
* Masked-support packet (`Reserved438x12-orbit48root34m.json.gz`, SHA-256
  pinned): the five late firsts `{2,8,9,14,21}`; exact masked states, six
  support scopes `(2,2),(2,4),(8,2),(8,4),(9,0),(21,0)`, direct abundance cuts
  for `9,14,21`, masked ECPP 1579, both recurrences strictly `> 10^2400`
  (weakest floor 2401).
* Union **57/78, disjoint**; residual exactly
  `{1,4,6,10,16,18,22,24,28,30,34,36,40,42,46,52,58,60,66,72,78}` 鈥?the 21 first
  exponents the worker must cover.

Script/result hashes (current):
`audit7x34_lib.py` `d94b98f60e9d23d993da9943e649fedd9c4ce2665f71a2fd394101d8cf58b404`;
`audit7x34_domain.py` `5d5f68f6051d1e124b8387d6cc68f17a455e3f42a3703208209caed2473bb576`;
`audit7x34_domain_out.txt` `e8e1c58032f7845dd6444518383f990ae0b2124e60cf3bc85e602d5738b9222d`.

Commands:
```
python -I -S -B -X int_max_str_digits=0 OvernightAudit/audit7x34_domain.py
```
Result: `FROZEN DOMAIN REPLAY: PASS (550 checks)`; runtime ~7.8 min.

---

## 4. Packet audit plan (executed when the sealed packet lands)

Independent auditor: `OvernightAudit/audit7x34_packet.py` (to be run on the
sealed file; no worker code imported).

Checklist:
1. **Schema/scope.** gzip JSON keys exactly `{key,ban,head,records,ecpp,
   pocklington}`; `key=(7,34)`, `ban=(19,)`, `head` a valid positive int; the
   frozen `sigma(7^34)` factorization re-checked.
2. **Domain.** Independently rebuild the 78-value domain / tail 217 / max 108
   (same kernel as 搂2); every record's rows must equal
   `((7,34),(t,f))` and my domain case for that `f`.
3. **Coverage.** Exactly the 21 target firsts, each once, no extras/duplicates;
   `done == {1,4,6,10,16,18,22,24,28,30,34,36,40,42,46,52,58,60,66,72,78}`.
4. **Strict bounds.** For every record, recompute *both* recurrences from
   scratch under that record's own state; both must be strictly `> 10^2400`
   (report floors). No cached/shared values.
5. **Prime authentication.** Every prime appearing in a tree (roots, owners and
   any nested node) certified: deterministic `<2^64` MR, or projective ECPP
   chain from the packet, or Pocklington `p鈭?` with all factor primes
   recursively certified. Chains terminate at deterministic `<2^64` primes;
   used ECPP/Pocklington subject sets recorded.
6. **Universal tree reuse legitimacy.** A single "universal" tree may be reused
   across rows only if for *each* row it is re-validated against that row's own
   exact state: roots compelled by that state's `D`, every owner conflict check,
   single parent, reachability, and both recurrences recomputed under that
   state. The audit evaluates independently per row; it will report how many
   distinct tree shapes were reused and confirm the per-row re-evaluation is
   the load-bearing step (no transference of one row's bound to another).
7. **No double counting.** Rows are disjoint first-exponent branches; check no
   shared row is charged twice, no record duplicates another, and that packet
   "head"/root/owner mass is not reused to cover two different rows through a
   single arithmetic value (independent per-row recomputation makes this
   explicit).
8. **No vacuous checks.** Inspect the worker verifier for checks that cannot
   fail or that trust unverified inputs; compare with my independent results.
9. **Run the worker acceptances.** `Verify.py <sealed>` and the worker's
   independent `Recheck.py`; record exit codes and outputs.
10. **Honesty.** No key/shard closure claimed beyond `(7,34)`; state the shard
    accounting (`P7_I00002`/`P7_I00003` remain open via `7,4`/`7,24`/`7,6`).
11. **Verdict.** `VERIFIED_FULL (7,34)` only if every one of the 21 rows is
    covered with both recurrences strictly `> 10^2400`, all primes
    authenticated, reuse legitimate and counting honest. If the packet is
    partial: `VERIFIED_CONDITIONAL` on the covered rows + exact residual set.
    Any failure/gap is a `REJECT` for the complete-key claim, with reasons.

---

## 5. Packet audit result 鈥?PARTIAL SEAL: VERIFIED_CONDITIONAL (5/21)

**Packet audited:** `Overnight7ThirtyFour/Sealed7x34.json.gz`, 901,818 B,
head=64, sha256
`b3ad1d54993975ea415682cb03ff0b2b8387e64e293176b5b0f04e51afc429f4`.
Schema is the declared PARTIAL form: keys `{key,ban,head,open,records,ecpp,
pocklington}`, `key=(7,34)`, `ban=(19,)`, records for
`{46,58,66,72,78}`, `open` = `{1,4,6,10,16,18,22,24,28,30,34,36,40,42,52,60}`.

Earlier seals were rejected and not treated as claims: 00:56 seal
(`09bfb1fc鈥) failed the worker's own `Verify.py` (owner child `2`, outside the
odd-prime forest scope); 00:59 seal failed `Verify.py` on an uncertified
249-bit prime (missing Pocklington/ECPP row). Both are intermediate working
artefacts; the 01:08 seal above is the first valid partial seal.

**Independent audit (`OvernightAudit/audit7x34_packet.py`, no worker code
imported).** PASS: 99 checks without the worker verifiers, 101 with them.
Independently rebuilt the exact 78-value domain / tail 217 / max 108; every
record's rows equal `((7,34),(t,f))` and the exact domain case for its `f`;
every record re-validated under its own state; **both recurrences recomputed
from scratch per row**:

| covered f | recurrence A (`Forest.lower`) | recurrence B (absence bound) | strict > 10^2400 |
|---:|---:|---:|:--:|
| 46 | 10^2473 | 10^2473 | yes |
| 58 | 10^2415 | 10^2415 | yes |
| 66 | 10^2440 | 10^2440 | yes |
| 72 | 10^2551 | 10^2551 | yes |
| 78 | 10^2682 | 10^2682 | yes |

Minimum strict floor 10^2415.

**Prime authentication (no probabilistic-only prime accepted).** Every forest
node prime is certified: 1,638 ECPP subjects used (all declared chains replayed
level-by-level to deterministic `<2^64` termini) and 34 Pocklington rows used
(each checked with exact `n鈭?` factor product `F`, `F虏 > n`, Fermat
`a^(n鈭?) 鈮?1`, `gcd(a^((n鈭?)/q)鈭?, n)=1` for every prime factor `q`, and
recursive certification of every factor). No `probable_prime`-style input is
used anywhere in the audit. (2 declared Pocklington rows are unused; harmless.)

**Universal tree / per-row re-evaluation.** The 5 records use 4 distinct tree
signatures (one is reused for `f=66,72`). Each signature is *re-validated and
re-scored under that row's own state*: roots compelled by that state's `D`,
owners not compelled, single parent, full reachability, and both recurrences
recomputed (table above). No bound is transferred between rows; the 5 records
are disjoint first-exponent branches, so there is no double counting.

**Pruning of the 4 uncertifiable large leaves 鈥?honest.** `Work/badprimes.json`
contains 4 primes of 261, 306, 347, 358 bits. None is certifiable even from the
packet's own pools (my PrimeBook raises `uncertified prime` for each; two appear
in the declared Pocklington roster but their rows do not complete a Pocklington
proof). **None of the 4 appears anywhere in the sealed trees.** The worker logs
show the dropped leaves and the re-grow: `f=46` first dropped to `C10 2346
PASS False`, then was re-grown (`f46b.log`) to `C10 2473 abs10 2473 PASS True`;
the final `clean2.log`/`prunecerts3.log` PASS floors are exactly the independent
floors above. So no uncertified prime carries any accepted bound.

**Worker verifiers (run, not trusted):** `Verify.py` exit 0, `Recheck.py`
exit 0 on this packet; both report the same floors and the same OPEN set
(outputs captured in `OvernightAudit/worker_verify_7x34_try3.txt` and
`audit7x34_packet_out.txt`).

**Verdict: `VERIFIED_CONDITIONAL (7,34)` 鈥?PARTIAL 5/21.** The five first
exponents `{46,58,66,72,78}` are strictly excluded; the complete-key claim is
**not** established. Residual/OPEN set is exactly
`{1,4,6,10,16,18,22,24,28,30,34,36,40,42,52,60}`. Shard accounting: `(7,34)` is
incident to `P7_I00002` (also `7,4`, `7,24`) and `P7_I00003` (also `7,6`), so
even a full `(7,34)` closure would **not** close a shard 鈥?**0 new closed
shards**, as expected. The worker is still pushing the other 16 fibers; a later
complete packet is re-auditable with the same script.

---

## 6. Shard accounting (pre-stated, to be re-confirmed at verdict)

`OpenFrontier.json`: `KeyToShards["7,34"] = [P7_I00002, P7_I00003]`;
`ShardRemainders` list `P7_I00002: [7,4],[7,24],[7,34]`,
`P7_I00003: [7,6],[7,34]`. So a complete `(7,34)` closure leaves both shards
non-empty 鈥?**0 new closed shards expected**, and that is not a defect.

---

## 7. Auditor artefacts (all stdlib, no worker code imported)

| file | sha256 |
|---|---|
| `OvernightAudit/audit7x34_lib.py` | `02fdaa191fdae0aa3550f6c9e8dc418b5fbf7cf04404c0e017453fed286d9fcb` |
| `OvernightAudit/audit7x34_domain.py` | `5d5f68f6051d1e124b8387d6cc68f17a455e3f42a3703208209caed2473bb576` |
| `OvernightAudit/audit7x34_domain_out.txt` | `e8e1c58032f7845dd6444518383f990ae0b2124e60cf3bc85e602d5738b9222d` |
| `OvernightAudit/audit7x34_packet.py` | `abab943f7fe0c3846f184fa221cf0138e27d5bfa6d6ed7684480192c66fef6bf` |
| `OvernightAudit/audit7x34_packet_out.txt` | `e52385f4064d929597bb1c0c13ad35d19b812eb690dafc53880ded25087edc7b` |
| `OvernightAudit/sealed_audit_floors.txt` | `45371eabaf6cc531792acb8057c45ec613acdbd9e95016c4b88469c9203d05ab` |
| `OvernightAudit/worker_verify_7x34_try3.txt` | `56a5660f7664bd92d854aa72f92a2941759e07416553c343befbdfa019804b99` |
| `OvernightAudit/audit7x34_packet_early.txt` | `1cc3590357fed894efdb28bf414db5c165f6e7ef017a9e3eebcdba1e97a85d9f` |

Audited packet: `Overnight7ThirtyFour/Sealed7x34.json.gz`
sha256 `b3ad1d54993975ea415682cb03ff0b2b8387e64e293176b5b0f04e51afc429f4`.

Commands:
```
python -I -S -B -X int_max_str_digits=0 OvernightAudit/audit7x34_domain.py
python -I -S -B -X int_max_str_digits=0 OvernightAudit/audit7x34_packet.py \
    Overnight7ThirtyFour/Sealed7x34.json.gz            # full (runs worker verifiers too)
python -I -S -B -X int_max_str_digits=0 OvernightAudit/audit7x34_packet.py \
    Overnight7ThirtyFour/Sealed7x34.json.gz --no-workers  # per-row floors only
```
