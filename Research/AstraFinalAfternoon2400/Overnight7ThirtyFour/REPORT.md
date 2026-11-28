# REPORT — canonical key (7,34), partial covering certificate (v2)

Worker: `root7-thirtyfour` (task-2). Branch `overnight-frontier-2400`, no commits.
All new files under `Research/AstraFinalAfternoon2400/Overnight7ThirtyFour/`.

## Result (honest scope)

**PARTIAL.** Under the canonical hypotheses

* `N` odd perfect, `N <= 10^2400`;
* `19 ∤ N`;
* `v_7(N) = 34` exactly (so `7^34 || N`);

with the exact forced geometric output

`sigma(7^34) = 29 · 2801 · 4733 · 2127431041 · 77192844961`

(the prime `77192844961` is the forced pivot; the listed primes all divide `N`),
the pivot has exactly **78** directly live exact first exponents (strict raw size
tail 217, max 108). After the prior 57 accepted firsts, 21 residual firsts
remained open. This packet **strictly excludes 11 of those 21**:

| first `f` | `head` | `C.Forest`/Compose lower bound | `exact_absence_bound` lower bound |
|---:|---:|---:|---:|
| 34 | 64 | `10^2477` | `10^2477` |
| 36 | 64 | `10^2455` | `10^2455` |
| 40 | 64 | `10^2411` | `10^2411` |
| 42 | 64 | `10^2406` | `10^2406` |
| 46 | 64 | `10^2473` | `10^2473` |
| 52 | 96 | `10^2417` | `10^2417` |
| 58 | 64 | `10^2415` | `10^2415` |
| 60 | 96 | `10^2402` | `10^2402` |
| 66 | 64 | `10^2440` | `10^2440` |
| 72 | 64 | `10^2551` | `10^2551` |
| 78 | 64 | `10^2682` | `10^2682` |

Every value is strictly `> 10^2400` under **two independent integer
recurrences**; the minimum strict floor of the packet is `10^2402`.

**Open firsts (not claimed):** `1, 4, 6, 10, 16, 18, 22, 24, 28, 30`.

**Consequence for the ledger:** this does **not** close the exact key (7,34),
and therefore changes no shard. Even a complete closure of (7,34) would empty
**0** shards: `OpenFrontier.json` has `KeyToShards["7,34"] = [
P7_I00002, P7_I00003]` with `ShardRemainders` `P7_I00002: [7,4],[7,24],[7,34]`
and `P7_I00003: [7,6],[7,34]`; keys (7,4),(7,24),(7,6) remain open. The
previous 5-fiber packet `Sealed7x34.json.gz` remains valid and is superseded by
this v2 packet (v2 covers a strict superset).

## Sealed packet (v2, final for this round)

* Path: `Research/AstraFinalAfternoon2400/Overnight7ThirtyFour/Sealed7x34v2.json.gz`
* Bytes: 1480696 (gzip). Per-record `head` (64 or 96) in the tree descriptor;
  no packet-level head.
* **SHA-256 `aaed0fcdc5b9b2be1f149a028caafeb7626fb2add6475a7e12ef54c5e64f86a9`**
* Authentication material: **1883** ECPP chain subjects (project-frozen
  `PrimeCheck.level` projective-chain format, harvested from committed sealed
  packets) + **134** Pocklington/Lucas rows (top level and recursive; 121 are
  actually used) for primes `>= 2^64` with no committed ECPP chain.
* Exact prefix rows: `[(7,34),(77192844961,f)]`, `bad=[19]`, one strict forest
  per covered first exponent. Roots are certified compelled primes dividing
  `D = lcm(X, Sodd)/X` of the exact prefix (some compelled primes are left in
  the base `D` instead of being roots, which only strengthens the size term);
  every other vertex has a unique parent, is reachable/acyclic, and does not
  divide `D`.
* Example of an ECPP-only large prime that is certified inside the packet
  material: `5984571544004354307481` (subject chain committed in the packet).
  Every prime `>= 2^64` used by a forest is accepted only through an exact
  chain or Pocklington row; there is no probabilistic-only primality in
  acceptance.

## Verification (acceptance inputs)

Stdlib-only, from repository root:

```text
python -I -S -B -X int_max_str_digits=0 \
  Research/AstraFinalAfternoon2400/Overnight7ThirtyFour/Verify.py \
  Research/AstraFinalAfternoon2400/Overnight7ThirtyFour/Sealed7x34v2.json.gz
-> exit 0   (170.7 s)
   11 per-fiber PASS lines with BOTH recurrence floors as tabled above
   PASS PARTIAL key (7,34): 11/21 residual firsts strictly excluded;
   OPEN = [1,4,6,10,16,18,22,24,28,30]; minimum strict floor 10^2402
   ECPP subjects used 1883, Pocklington subjects used 121

python -I -S -B -X int_max_str_digits=0 \
  Research/AstraFinalAfternoon2400/Overnight7ThirtyFour/Recheck.py \
  Research/AstraFinalAfternoon2400/Overnight7ThirtyFour/Sealed7x34v2.json.gz
-> exit 0   (186.5 s)
   RECHECK PASS PARTIAL (7,34): 11/21 strict, same OPEN set, minimum floor
   10^2402; ECPP 1883 Pocklington 121;
   sha256 aaed0fcdc5b9b2be1f149a028caafeb7626fb2add6475a7e12ef54c5e64f86a9
```

`Verify.py` is the primary verifier: it reconstructs the exact first-valuation
domain of `t` from the frozen inputs with an independent `lcm(X,Sodd)` kernel
(78 live firsts, strict raw tail 217), and implements **two independently
written** strict recurrences (a parity-capacity DP and a two-state
product/absence DP), plus deterministic Miller-Rabin below `2^64` and
ECPP/Pocklington authentication above. It imports no discovery code.

`Recheck.py` is a second, independent replay built on the repository's frozen
sealed machinery (`Seven/VerifyForest` domain kernel, `Session20261126/
PivotCheck` `Compose.Forest` recurrence, `Night2400/A/MaskedForest`
`exact_absence_bound` recurrence, `NightSevenForest/Release/PrimeCheck`
primitives) with its own Pocklington checker.

The primary recurrences were cross-checked bit-identical to the frozen
reference implementations on the sealed prior (7,34) packets and on the new
forests (e.g. f=78: `C.Forest == FastForest == exact_absence_bound`).

## Hypotheses and inputs (explicit)

1. `N` is odd perfect and `N <= 10^2400` (the frontier bound in use).
2. `19 ∤ N` and canonical root `p = 7` with `v_7(N) = 34` exactly (inherited
   from the ledger's existing accepted (7,34) first-fiber work; nothing
   stronger is assumed).
3. `sigma(7^34) = 29·2801·4733·2127431041·77192844961` exactly; hence
   `t = 77192844961` is forced and all five primes divide `N`.
4. Euler bookkeeping is the sealed one: at most one odd exponent, it must be
   `≡ 1 mod 4` at a prime `≡ 1 mod 4`, all other exponents even; forests
   evaluate the single Euler coupon exactly, and every fresh residual only
   credits prime factors of an actual `sigma(p^e)` emission (multiplicity is
   valid because `sigma(N) = 2N` is a product).
5. Every prime label `>= 2^64` used is authenticated by a committed projective
   ECPP chain or a Pocklington/Lucas row whose prime factors are themselves
   authenticated; no probabilistic-only primality is used in acceptance.

## Honest exclusions from the discovered trees

Large prime leaves that appeared in earlier discovery trees but had no
in-repository primality certificate within the time budget were removed and the
forests re-scored (the tabled bounds are the re-scored values):

* two ~347/358-bit factors of `sigma(2127431041^16)`;
* a 306-bit factor of `sigma(2127431041^12)` and a 249-bit factor of its `p-1`;
* a 213-bit, a 262-bit, a 303-bit, a 383-bit and a 489-bit leaf factor;
* the 584-bit RootBank-discovered compelled prime of f=18 and a 216-bit leaf
  factor (f=18 fell below the target after removing them and is therefore
  OPEN in this packet, not trimmed to a claim).

No claimed fibre depends on any of these. The nine remaining open firsts are
open because their certified forests are short of `10^2400` (e.g. f=30 reached
`10^2116`, f=10 `10^2352`) or their needed large leaves cannot be certified.

## Files

| file | role |
|---|---|
| `Sealed7x34v2.json.gz` | sealed partial packet, 11 covered fibrs (SHA above) |
| `Sealed7x34.json.gz` | earlier 5-fiber partial (`b3ad1d54...`), superseded |
| `Verify.py` | primary stdlib-only verifier (independent domain + 2 recurrences + authentication) |
| `Recheck.py` | independent second replay on frozen sealed machinery |
| `Work/certs/*.json` | per-fiber forest certificates (roots/owners/head/bounds) |
| `Work/Verifyv2.log`, `Work/Recheckv2.log` | exact v2 acceptance logs (exit 0) |
| `Work/Verify6.log`, `Work/Recheck4.log` | v1 acceptance logs (exit 0) |
| `Harvest.py`/`Harvest3.py` + `union_edges*.json` | harvested activation-edge / ECPP pools (discovery only) |
| `FastGrow.py`, `FastForest.py`, `FactorOracle.py`, `RootBank.py`, `Pock.py`, `Sealer.py` | discovery/sealing (never used by acceptance) |
| `PROGRESS.md` | running progress log |
