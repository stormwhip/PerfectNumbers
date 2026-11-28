# (3,6) — Overnight3-6 triage report: exact domain, evidence audit, obstruction

**Status: PARTIAL / blocked for full closure. No branch, exact key `(3,6)` or
shard `P3_I00005` is closed. The frontier is unchanged.**

Task: task-10. Domain: odd perfect `N <= B = 10^2400`, canonical root `3`,
`v_3(N)=6`, absent `19,7,11,31,13`. Everything below is exact integer/rational
arithmetic from frozen repository inputs; no shared file, ledger or doc was
edited and nothing was committed. Working tree branch unchanged.

## 1. Exact remaining domain (independently reconstructed)

`sigma(3^6) = 1093` (prime), `sigma(1093) = 2*547`, `sigma(1093^2) = 3*398581`
(398581 prime). The frozen frontier chain (`FinalNight2400/Results.json` key
`[3,6]`, seven chronological entries; `Report.md`; `UnitBalance2400/Inventory.md`;
`ProofSix.md`, `ProofFullSix.md`, `ProofNext.md`, `ProofFirstTwo.md`;
`AuditNext/Partial156.md`) leaves exactly:

| branch | exact prefix components | frozen open state |
|---|---|---|
| B2-102 | `3^6, 1093^2, 398581^102` | open, external Euler prime |
| B2-108 | `3^6, 1093^2, 398581^108` | open, external Euler prime |
| B2-150 | `3^6, 1093^2, 398581^150` | Euler >=5 excluded; Euler=1: 795/1800 supply cells excluded, **1005 remain** (j = v_398581(q+1) >= 22), must contain a new high base z <= 10^8 |
| B156 | `3^6, 1093^156, 2035349^46` | 1510/7176 linear Euler-supply windows excluded, **5666 remain** (v_2035349(q+1) >= 2); must contain a 4th ordinary high base z <= 10^8 |
| B256 | `3^6, 1093^256` | Euler=1: j = v_1093(q+1) in [198,255] excluded (58 windows), **j in [0,197] remain**; Euler >= 5 open; only conditional trade bounds |

The 23 historical first exponents of 1093 reduce to `{2,156,256}` because 20 are
closed: `{1,5,8,16,18,22,96,102,106,126,130,148,166,180,190,192,196,226,240,250}`.
Nineteen of them have committed `Full{f}.json.gz` packets; `f=1` has
`JoinOne.py` + `OneComplete.json.gz`. All are asserted present and structurally
valid (`tree` and `ecpp` keys).

Computed branch sizes (`XD` vs remaining budget `B/(XD)`):

| branch | `XD` digits | budget digits |
|---|---|---|
| B2-102 | 1152 | 1249 |
| B2-108 | 1219 | 1182 |
| B2-150 | 1690 | 711 |
| B156 | 1525 | 876 |
| B256 | 1559 | 842 |

with exact residuals (3, 1093, 398581/2035349): B2 = `(5,1,h-1)`,
B156 = `(6,155,45)`, B256 = `(6,255)`. All compulsory blocks `D=S/gcd(S,X)` are
nonsquare and coprime to the fixed primes (verified).

## 2. What is machine-verified (exit 0 in 5.7 s)

Command: `python -I -S -B -X int_max_str_digits=0 Verify.py` (also replayed cold
from the repository root, exit 0).

1. **`Reconstruct.py`** — sigma/prime facts; the frozen seven-entry ledger chain
   asserted verbatim (`v_1093 in {2,156,256}`, `398581 in {102,108,150}` under 2,
   `2035349 = 46` under 156); four Astra conditional entries asserted; five
   branches' `X`, `D`, `XD` digits and budgets; `2035349 | sigma(1093^156)` and
   `Q-1 = 4*7*157*463`, allowed odd orders `{7,157,463,1099}` (the larger odd
   divisors `3241, 72691, 508837` exceed `hmax+1 = 2337`); `sigma(Q^46)` is
   coprime to 1093; the B256 trade constant: `floor(log10 C) = 1486` is
   equivalent to `1 < U < 1.65` (`log10 C|U=1 = 1486.220090`, U from the
   missing Rough256.py is not recomputed), and the exact b bounds
   `{0:117, 16:109, 32:101, 64:85, 100:67}` are re-derived from it.
2. **`EvidenceAudit.py`** — 30 cited certificate/verifier files are present and
   hashed; **3 committed-doc citations are missing from the whole repository**:
   `FinalNight2400/Three/Rough256.py`, `FinalNight2400/Three/Inverse256.py`
   (both cited by `Rough256.md`) and `FinalNight2400/Three/TopBlocks.md`
   (cited by `ProofFirstTwo.md`). Frozen acceptance numbers asserted
   (1005 / 5666 / j>=198 windows).
3. **`Obstruction.py`** — the witness family below, verified on 9585 primes
   `z <= 10^5` against 98 primes `l in (31,600]` (838930 size-feasible pairs,
   no banned root, no 3), and exactly for `Phi_37(z)` over 1222 primes.
4. **`Replay.py`** — the committed prior verifiers re-run and their published
   digests reproduced: `Audit150.py` (partition 545/631/390/217/17, digest
   `7918cc63...`), `Audit156.py` (1510 excluded, digest `667992a7...`),
   `Valuation256.py` (58 windows, digest `8235eb4c...`, remaining j in [0,197]).

## 3. Obstruction (why this is out of reach, and why it is worse than (3,12))

The 150 and 156 reductions only prove the **existence** of a new high ordinary
base `z` with `z^4 | N` and `z <= 10^8` (OtherKeys.md); the 102/108/256 branches
have no covering reduction at all. Converting such a reduction into a
contradiction needs the exponent `e = v_z(N)`, which is free (`e >= 4` even).
The following witness family always passes every local test:

> For any permitted `z` and any prime `l > 31` with `z^(l-1) <= N`, put
> `e = l-1`. Then `Phi_l(z) | sigma(N) = 2N`, and every prime divisor of
> `Phi_l(z)` is `l` or `= 1 mod 2l > 62`. In particular
> (a) no banned root divides `Phi_l(z)`: a banned `p` would need
> `ord_p(z) = l`, but `ord_p(z) | p-1 <= 30 < l`;
> (b) `3` does not divide `Phi_l(z)` (mod-3 check, both classes);
> (c) the fixed primes `1093, 2035349, 398581` are only ever hit as a legal
> supply (order `l` impossible because `l` does not divide `p-1`; `z = 1 mod p`
> would only supply, never contradict);
> (d) all forced primes are new ordinary primes, not banned, not fixed.

`e = 36` (`l = 37`) is even, `>= 4`, size-feasible for every `z <= 10^8`
(`(10^8)^36 = 10^288 <= 10^2400`) and passes (a)-(d) for **every** `z`; the
machine check confirms it for large samples. Square-row chain arguments require
exactly `e = 2` and are void once the high base is known to exist; the supply
budgets (`v_3 = 6`, `v_1093 = 2/156/256`, `v_398581 = 150/102/108`,
`v_2035349 = 46`) are necessary conditions but yield no contradiction.

Comparison with the `(3,12)` result: there, all three terminal branches at least
had an explicit finite candidate table (actual sizes 257/347/801, verified), and
only the conversion to contradictions was blocked. Here two branches
(B2-102, B2-108) have **no covering reduction at all** (external Euler prime;
the same anonymous blocks `Phi_103(398581)`, `Phi_109(398581)` as the open
`(3,12)` A/B fixed-Euler branches, so strictly harder), and the other two only
produce an unenumerated `10^8`-candidate set. `B256` has only conditional trade
bounds with free high Euler open.

## 4. What would close each branch

* B2-102, B2-108: a free-Euler covering reduction (existence of a finite
  candidate set for a high base) plus an exponent exclusion — not in the
  repository.
* B2-150: close the remaining 1005 exact `(i,j,a)` supply cells and exclude
  every `(z,e)` for the forced `z <= 10^8`; the witness family shows local
  tests are insufficient.
* B156: same for the 5666 windows and the 4th high base.
* B256: a free-high-Euler exclusion (currently floor 2330 does not exclude) and
  the missing `Rough256.py` / `Inverse256.py` replays.

## 5. Files

| file | role |
|---|---|
| `Reconstruct.py` | exact remaining domain, branch algebra, B256 trade arithmetic |
| `EvidenceAudit.py` | cited-file audit (3 missing), frozen acceptance state, packet inventory |
| `Obstruction.py` | witness family (machine-checked) and branch covering status |
| `Replay.py` | replay of committed Audit150 / Audit156 / Valuation256 verifiers |
| `Verify.py` | single-entry verifier; writes `Certificate.json` |

Reproduce: `cd Research/AstraFinalAfternoon2400/Overnight3-6` and run
`python -I -S -B -X int_max_str_digits=0 Verify.py` (exit 0).
Certificate: `Certificate.json` (includes all counts, the exact frozen-input and
script SHA-256 digests, and the obstruction record).
