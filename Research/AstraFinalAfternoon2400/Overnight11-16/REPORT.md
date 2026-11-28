# REPORT — canonical (11,16): 29/47 first fibers, corrected external-Euler `i`-branch, and the exact obstruction for the residual 18

Worker: `root31-268`. Branch `overnight-frontier-2400` (not switched, nothing
committed). All new files are under
`Research/AstraFinalAfternoon2400/Overnight11-16/`.

> **CORRECTION (v2, 2026-11-28).** An independent audit of the earlier v1
> report rejected the two claimed closures `f = 52` and `f = 60`. The v1
> argument used the ported weight-two `t`-price in its **fixed-Euler** form, but
> for even `f` the Euler prime is **external**, so `i = v_t(q+1)` can be
> nonzero. The correct inequality is
> `11^16 · t^f · Q(i) · t^(2(d-i)) / F > 10^2400` with
> `Q(i) = max(5, 2t^i-1)`, `d = f-1`, and the Euler-exponent split
> `alpha = 1` vs `alpha >= 5`. This inequality only closes `i <= 11` at `f=52`
> and `i <= 35` at `f=60` in the `alpha=1` branch (and all `i` for
> `alpha >= 5`). The cases `alpha = 1` with `i in [12,51]` (`f=52`) and
> `i in [36,59]` (`f=60`) remain **open**. The corrected scope is
> **29/47 covered, 18 residual**, and `f = 52, 60` are **NOT closed**.
> See `RETRACTION.md`. The certificate is now v2 and the verifier re-derives
> the i-branch from scratch.

---

## 0. Result and exact scope (corrected)

Target: odd perfect `N < 10^2400`, canonical root `11` (`19, 7 ∤ N`), `v_11(N) = 16`.
The first pivot is forced: `t = sigma(11^16) = 50544702849929377` (prime, `t = 1 mod 4`).

| item | value |
|---|---|
| first-pivot domain (canonically live exponents `v_t(N)`) | **47**, raw strict size tail 143 |
| prior accepted first fibers (frozen `Forests.json.gz`) | **25** (independently replayed here) |
| nested supplement closures already present in the frozen repo (`Nested.md`) | **4** (f = 10, 13, 25, 26; independently replayed here) |
| new full-fiber closures obtained here | **0** (the v1 claim for 52, 60 is retracted) |
| total covered / re-verified | **29 of 47** |
| residual open first exponents | **18**: `1, 2, 4, 6, 8, 12, 16, 18, 22, 24, 28, 30, 36, 40, 42, 46, 52, 60` |
| `f = 52` subcase exclusions (external-Euler i-branch) | all `alpha >= 5`; `alpha = 1` with `i <= 11`; **open**: `alpha = 1`, `i in [12,51]` |
| `f = 60` subcase exclusions | all `alpha >= 5`; `alpha = 1` with `i <= 35`; **open**: `alpha = 1`, `i in [36,59]` |
| key `(11,16)` / singleton shard `P11_I00005` | **NOT closed** |

**Honest count correction (pre-existing).** The frozen
`ElevenThirteen/ForestCoverage.json` lists **22** residual first exponents
(47 − 25). The frozen `ElevenThirteen/Nested.md` supplement already excludes
**4** of those 22 (`f = 10, 13, 25, 26`) with complete nested packets present
in the repository. So the honest pre-existing residual was **18**; this work
adds **no** new full-fiber closure and reduces nothing, leaving **18**.

**Status: VERIFIED CONDITIONAL (partial).** `verify11x16.py` exits 0 with
**15,803 machine checks**. The i-branch exclusions are unconditional finite
integer/rational arguments (no factorisation of `sigma(t^f)`, no probabilistic
primality). The key/shard is explicitly *not* closed; §4 states the exact
obstruction for the residual 18.

---

## 1. Files, commands, exit status

| file | role |
|---|---|
| `verify11x16.py` | **independent stdlib-only acceptance verifier** (self-contained; re-implements domain, State/Forest/exact-leaf, nested split/forest DP, Seal25 price, ECPP replay, and the corrected external-Euler `i`-branch) |
| `certificate_11x16.json` | claims bundle (v2): scope, hashes, Pratt data, domain, accepted/nested sets, residual 18, retraction record, `price_ibranch` data, obstruction data |
| `build_certificate_11x16.py` | discovery/packaging only (recovers lists from frozen evidence; writes the bundle) |
| `price_11x16.py` | discovery implementation of the weight-two `t`-price loss enumeration (re-implemented inside the verifier for acceptance) |
| `discover_forests.py`, `bank_probe.py` | discovery-only exploration of the read-only WSL factor bank (not used by acceptance) |
| `tamper11x16.py` | negative control: 11 certificate mutations, all rejected |
| `RETRACTION.md` | explicit record of the audit finding and the corrected status |
| `verify_output.txt`, `tamper_output.txt` | captured outputs |

Commands (from this directory, or any directory; paths are absolute from `__file__`):

```powershell
python -I -S -B -X int_max_str_digits=0 verify11x16.py --quiet   # exit 0, 15803 checks
python tamper11x16.py                                          # exit 0, 11/11 mutations rejected
```

Environment: CPython 3.11.9, stdlib only, `-I -S -B` (isolated, no site
packages, no bytecode). Runtime ~10 s.

SHA-256 of the frozen inputs checked by the verifier:

```
141fa902e99953ad720e34360ed7e456a83c90133be31b092fcbfec4029f978f  ElevenThirteen/Forests.json.gz
77618e12e17c01c99fb4b8f899641dee2763b4c9baef9aa1011230bd7c8f3f04  Second-11-16-10.json.gz
a7b772587e78e66d57060cb99f25b52ab052e84ded7a64987f31eb677b0a0b10  Second-11-16-13.json.gz
76d740a16a12f33694491bc7d043cee8e4de829372fbf5242fb2b55183c9ad9a  Second-11-16-25.json.gz
49d9f7a2ed23a932c6306e5cfb1fd2321c6906b19bfe70d9e0c91846ff2cdef1  Second-11-16-26.json.gz
```

`certificate_11x16.json` SHA-256 is given in the final answer line; the bundle
is regenerated deterministically by `build_certificate_11x16.py`.

---

## 2. What `verify11x16.py` machine-checks

**A0/A1 — input integrity and the pivot.** Frozen-file SHA-256 checks.
`sigma(11^16) = 50544702849929377` exactly. `t` is proved prime by a complete
Pratt/Pocklington certificate from `t−1 = 2^5·3·11·17·61·7321·6304673` (full
factorisation in the bundle; every factor proved prime; per-factor witnesses
checked by exact modular exponentiation and gcd). `t = 1 mod 4`. Schema is v2;
the scope records 29 covered / 18 residual and the 52/60 retraction.

**A2 — exact first-pivot domain.** Independent re-implementation of the frozen
`Coverage.domain` rule reconstructs the live set: exactly **47** exponents, raw
strict size tail **143**, 95 rejections in `1..142`, and the adjacent strict
inequalities `11^16·t^142 <= 10^2400 < 11^16·t^143`. The live set equals the
certificate list (which itself equals the frozen `accepted ∪ remaining` lists).

**A3 — 25 accepted first-fiber forests** (`ElevenThirteen/Forests.json.gz`).
For each accepted `f`: independent `State`, forest validation
(`validate_forest`), and both integer recurrences (`Forest.lower` branch-aware
outgoing forest plus the independent `exact_leaf`); both must be **strictly >
10^2400**; decimal floor reported. Every node `>= 2^64` is authenticated by an
exact ECPP chain from the packet; small nodes by the deterministic 64-bit
primitive. Minimum floor = 2400. 45 distinct ECPP chains used.

**A4 — 4 nested packets** (`Second-11-16-{10,13,25,26}.json.gz`). At each split
node the compulsory prime is authenticated, the exact child set is re-derived
from `lcm(X, S_odd)` and the strict monotone size tail, every live child must be
present, and each forest leaf is re-priced by an independent parity-capacity DP
with strict > 10^2400. The `f = 25` packet's single priced terminal (Seal25) is
re-derived independently: exact order only `107`, exact primitive-root lifts at
every depth 1..15, loss exceptions and the exact rational inequality
`11^16 t^25 s^16 · s^(106·15) > 10^2400 · U`. Counts match the frozen receipts
exactly: `f=10: 1 split + 4 forests`, `f=13: 1+4`, `f=25: 3+56+1 price`,
`f=26: 2+57`. All packet ECPP chains are bound to actual subjects
(`used == keys`).

**A4b — corrected external-Euler `i`-branch for `f = 52, 60`.**
The Euler prime `q` is external for even `f` (it cannot be `11` or `t`), so
`i = v_t(q+1) >= 0` is an extra branch parameter. The verifier recomputes from
`t−1` alone:

* the odd order domain `{3,11,17,33,51,61,183,187,561,671,1037,2013,3111}` of
  `3` modulo `t`;
* `v_t(sigma(11^16)) = 1` and `t ∤ sigma(t^f)`, so the `t`-supply identity is
  `f = 1 + e + Σ_atoms b` with `e = v_t(sigma(q^alpha))`;
* Euler exponent bound: `q^alpha | N < 10^2400` and `q >= 5` give
  `alpha <= 3433` (`5^3433 < 10^2400 < 5^3434`); since
  `(alpha+1)/2 <= 1717 < t`, LTE gives `v_t((alpha+1)/2) = 0`, hence
  **`e = i` exactly** for both `alpha = 1` and `alpha >= 5`;
* `i`-domain: `0 <= i <= d = f-1` (otherwise `Σ_atoms b = d-i < 0`);
* Euler mass lower bound: `q = 1 mod 4` and `q = -1 mod t^i` give
  `q >= Q(i) = max(5, 2t^i - 1)`; for `alpha >= 5`, `q^alpha >= Q(i)^5`;
* atom price (weight-two, same loss enumeration as the audited `(11,48)` price,
  conservative composite/square filter retained): every atom costs at least
  `t^(2b)/F`, so the atom base values multiply to at least `t^(2(d-i))/F`;
* therefore
  `alpha = 1 :  N >= 11^16 · t^f · Q(i)   · t^(2(d-i)) / F`
  `alpha >= 5:  N >= 11^16 · t^f · Q(i)^5 · t^(2(d-i)) / F`.

The verifier checks, for every `i = 0..d`, the exact integer inequality
`11^16 · t^f · Q(i) · t^(2(d-i)) · F_num > 10^2400 · F_den` (resp. with
`Q(i)^5`), and the decimal floors recorded in the certificate. Results:

| f | d | `alpha=1` closed | `alpha=1` OPEN | `alpha>=5` closed |
|---:|---:|---|---|---|
| 52 | 51 | `i <= 11` | `i in [12,51]` | all `i = 0..51` |
| 60 | 59 | `i <= 35` | `i in [36,59]` | all `i = 0..59` |

So the whole first fiber is **not** excluded: the `alpha = 1` families with
`i in [12,51]` (f=52) and `i in [36,59]` (f=60) are open. The v1 statement that
`f = 52, 60` are closed is **retracted**; what survives is the above subcase
exclusion. No factorisation of `D = sigma(t^f)` is used. The method is a port of
the audited `(11,48)` price (`Price48.md`, `PivotPrice48.py`) with the corrected
external-Euler branch.

**A5/A6 — exact residual and obstruction.** The verifier recomputes
`47 − 25 − 4 = 18` residual exponents from the reconstructed domain (never from
a hard-coded list), and checks the frozen `ForestCoverage.json` arithmetic
`22 − 4 = 18`. For every residual `f` (including 52, 60) it re-checks the state
and the frozen-evidence factor status (§4).

**A7 — conclusion scope.** Exactly 18 residual exponents; 29 of 47 first fibers
covered; key/shard remains open; the 52/60 full closures are retracted and their
open `alpha=1` i-ranges recorded.

Negative control: `tamper11x16.py` mutates the certificate (residual list,
`price_closed`, the i-branch closed/open lists, `alpha>=5` list, accepted list,
frozen hash, Pratt factor, `F`, retraction status, obstruction data) and all 11
mutations are rejected with non-zero verifier exit.

---

## 3. Conditional inputs (the only non-machine steps)

* **H0 (frozen)** — canonical `(11,16)`: `19, 7 ∤ N`, `11^16 || N`,
  `N < 10^2400`, and the frozen frontier/forest data in the hashed files.
  Project-side audited input.
* **H1** — the first-pivot domain rule (`Coverage.domain` semantics: banned
  primes, at most one odd exponent with Euler parity, `sigma(N)` size and
  abundancy filters, strict size tail). Re-implemented in the verifier.
* **H2** — forest arithmetic conventions (branch-aware outgoing forest;
  parity-capacity DP; ECPP chain primitive). Independently transcribed; every
  arithmetic bound is recomputed.
* **H3 (corrected weight-two `t`-price / external-Euler `i`-branch lemma)** —
  for a fixed state and Euler prime `q` external to the prefix with
  `i = v_t(q+1)`, `alpha = 1 mod 4`, one has `e = v_t(sigma(q^alpha)) = i`
  (because `(alpha+1)/2 < t`), so `Σ_atoms b = f-1-i`; every ordinary atom
  costs at least `t^(2b)/F`; `q >= Q(i)` and for `alpha >= 5` `q^alpha >=
  Q(i)^5`. This yields the two inequalities in A4b. Order-one suppliers cannot
  supply `t` (`h+1 <= 143 < t` after the size tail), so `o > 1` for every atom.
  The loss enumeration `F` is the audited `(11,48)` enumeration (the only
  deficit candidate is the conservative composite/square `r = 121`).

No probabilistic primality: `< 2^64` primes use the project's fixed-base
deterministic Miller–Rabin primitive (a theorem, not a probability claim);
`>= 2^64` primes require exact ECPP chains; `t` has an exact Pratt certificate.
No GMP, PARI, Factordb, sympy or network access in acceptance.

---

## 4. The exact obstruction for the residual 18

For each residual `f`, `D = sigma(t^f)` (with the `2` removed for odd `f`, and
the row-support stripped). Any forest leaf wants primes dividing `D` as roots,
and any nested split must be at a certified prime `z | s.D`; owner recursion
then needs explicit factorisations of `sigma(z^c)`. The frozen evidence supplies
(all ECPP chain subjects in the 17801-chain frozen corpus) ∪ (all primes
`<= 10^6` by trial division):

| f | D digits | known prime factors | largest known | unfactored cofactor digits | forced mass `X·D` digits | full-split level-1 `X·D²` digits |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 17 | 3 | 12 | 1 | 50 | 67 |
| 2 | 34 | 5 | 6 | 22 | 84 | 117 |
| 4 | 67 | 2 | 43 | 1 | 151 | 218 |
| 6 | 101 | 4 | 82 | 1 | 218 | 318 |
| 8 | 134 | 7 | 6 | 113 | 284 | 418 |
| 12 | 201 | 4 | 190 | 1 | 418 | 618 |
| 16 | 268 | 8 | 171 | 1 | 552 | 819 |
| 18 | 301 | 1 | 3 | 299 | 618 | 919 |
| 22 | 368 | 1 | 6 | 362 | 752 | 1120 |
| 24 | 401 | 3 | 43 | 331 | 819 | 1220 |
| 28 | 468 | 1 | 2 | 466 | 953 | 1420 |
| 30 | 502 | 0 | 0 | 502 | 1019 | 1520 |
| 36 | 602 | 1 | 5 | 597 | 1220 | 1821 |
| 40 | 669 | 1 | 4 | 665 | 1353 | 2022 |
| 42 | 702 | 0 | 0 | 702 | 1420 | 2122 |
| 46 | 769 | 0 | 0 | 769 | 1554 | 2322 |
| 52 | 869 | 2 | 6 | 859 | 1754 | 2623 |
| 60 | 1003 | 2 | 3 | 998 | 2022 | 3024 |

Consequences, all machine-checked in A6:

* for every residual `f`, even the *total forced first-fiber mass* `X·D` is far
  below `10^2400` (max 2022 digits at `f = 60`), so no size-only argument closes
  any of them;
* `f = 1, 4, 6, 12, 16` have `D` completely factored in the frozen ECPP corpus,
  but even a complete level-1 split would give only `X·D²` (67–819 digits), and
  owner recursion would need explicit factorisations of `sigma(q)` for
  36–190-digit primes, which are absent from the frozen corpora;
* for `f = 1, 2, 8, 18, 22, 24, 28, 30, 36, 40, 42, 46` the cofactor of `D`
  itself (22–769 digits) is not factored anywhere in the frozen evidence, so no
  root/split prime beyond the listed small ones can be certified;
* for `f = 52, 60` even a complete level-1 split would be enough by size
  (`X·D²` = 2623/3024 digits), and here `D`'s cofactors are 859/998 digits. The
  corrected external-Euler i-branch only excludes subcases (all `alpha >= 5`,
  and `alpha = 1` with `i <= 11`/`i <= 35`); the `alpha = 1` ranges
  `i in [12,51]` and `i in [36,59]` remain open, and a full-fiber closure of
  these two fibers would still need the missing factorisations or a genuinely
  stronger price argument.

**Discovery attempts (not part of acceptance).** Conditional forests were
attempted with the read-only WSL factor bank `/home/storm/opn`
(`facts.idx`/`facts.dat`), frozen packet node data and `sympy` factorisation of
manageable witnesses. The best bank-only forest bounds found were, e.g.,
`f=60: 2150`, `f=52: 1858`, `f=46: 1768`, `f=42: 1711`, `f=30: 1661`,
`f=2: 1482` digits — all `< 2400` — so the forest route cannot close these
without the missing factorisations. This is the exact obstruction: closing them
needs new explicit large factorisations (ECM/NFS) and their ECPP chains, or a
stronger price/lattice argument; neither is available from the frozen data.

---

## 5. Honesty notes

* This does **not** close key `(11,16)` or shard `P11_I00005`; **18** first
  exponents remain open. No ledger/shard/frontier file was modified.
* The four nested closures (10, 13, 25, 26) were already present in the frozen
  repository; this work independently re-verifies them and recovers the exact
  residual list. **No new full-fiber closure is claimed.**
* The v1 claim that `f = 52` and `f = 60` are closed is **retracted** (see
  `RETRACTION.md`): the external-Euler `i`-branch only excludes the subcases
  listed in §0/§2.
* The acceptance verifier uses only frozen repository data. The WSL factor bank
  and `sympy` were used for discovery only and are never read by
  `verify11x16.py`.
* The weight-two price is a port of the audited `(11,48)` method
  (`Price48.md`); the enumeration, orders, deficits, correction product and
  exact inequalities are re-derived by the verifier, and the one discovered
  deficit candidate (`r = 121`) is retained conservatively.
