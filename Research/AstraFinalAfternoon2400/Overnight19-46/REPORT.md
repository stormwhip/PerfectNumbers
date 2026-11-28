# (19,46) triage: remaining first values 6, 10, 12 -- exact domain, verified increments, obstruction map

**Task:** team task board `task-15`, owner `root3-856`, branch `overnight-frontier-2400` (no commits).
All new files are confined to `Research/AstraFinalAfternoon2400/Overnight19-46/`.

**Status: triage complete; no key or shard is closed.**
Reconstructed from the frozen repository packets: canonical root 19, `v_19(N)=46`, `19^46 || N`,
`N` odd perfect <= 10^2400, `q = sigma(19^46) = 70169234660105574400577005075855017842743056666917902427141`
(a certified 196-bit prime). The exact first q-fibers 6, 10 and 12 remain open; their current
domains are reconstructed below and two new *rigorous* increments are proved:

1. **New forced small primes / roughness** (exact, by complete trial division <= 10^6):
   `sigma(q^6) = Phi_7(q)` is divisible by exactly the primes **43, 71** below 10^6 (in addition
   to the known A6 = 2247860239402417332211 and D = 1252106774386973);
   `sigma(q^10) = Phi_11(q)` is divisible by exactly **23** below 10^6 (in addition to
   A10 = 4098026841288271); `sigma(q^12) = Phi_13(q)` has **no prime factor <= 10^6**, hence all
   prime factors of `C = sigma(q^12)` exceed 10^6. Since each `sigma(q^k)` is odd, coprime to
   `19^46 q^k`, and divides `2N`, all of these primes lie in `N`; the ones `= 3 mod 4`
   (43, 71, 23) therefore satisfy `43^2, 71^2, 23^2 | N`.
2. **New joint price exclusion in the q^6 fiber**: of the 238 even pairs
   `(f,g) = (v_A6, v_D)` with `f in 2..28`, `g in 2..34`, exactly **81** are impossible by the
   reviewed weighted integer-price lemma (strict bound `V > 10^2400`), with weights
   `(w_19, w_q, w_A6, w_D) = (1,2,1,1)`. This refines the joint domain to 157 pairs. It does
   **not** shrink the published projections (`v_A6 in 2..28`, `v_D in 2..34` remain).

No new large factorization, no GRH and no squarefreeness assumption is used anywhere.
This report does **not** close `(19,46)` and does **not** close any shard.

---

## 1. Exact current domain (independently reconstructed)

### 1.1 Inputs

* `q = sigma(19^46) = (19^47-1)/18` is prime; its primality is replayed from the pinned
  `Research/Night2400/C11/DeepLeaves.json.gz` ECPP book
  (SHA-256 `ba8eefff35a63aa1dc0c45fb0cd29d565d4f017ed9a2caa200f5930599a5d72b`), as are the
  primes A6; A10 and D are below 2^64 and are checked by the deterministic 64-bit kernel.
* `A6 = 2247860239402417332211 = 1 mod 7`, prime, `A6 | sigma(q^6)`, `A6 = 3 mod 4`;
  `A10 = 4098026841288271`, prime, `A10 | sigma(q^10)`, `A10 = 3 mod 4`;
  `D = 1252106774386973`, prime, `D | sigma(q^6)`, `D = 1 mod 4`.
  (`sigma(q^6) = Phi_7(q)`, `sigma(q^10) = Phi_11(q)`; the divisibilities are exact integer
  divisions.)
* Inputs read: `FinalNight2400/Results.json` entry (19,46); `TenNext/Proof46.md`,
  `TenNext/Alternate.md`; verifiers `TenNext/Verify46.py`, `VerifyAlternate.py`, `VerifyDOne.py`;
  reviews `Eleven/TenReview46.md`, `Audit/AlternateReceipt.md`; `Night2400/C11/README.md`.
  The PR#15 branch documents named in the task (`Nineteen.md`, `First19.md`, `Second19.md`,
  `VectorMasks.md`, `SquareCertification.md`, `Euler445.md`) concern the **(19,222) five-prefix**
  and contain no direct (19,46) packet; they only supplied method background.

The base reduction was replayed in this session: `python -I -S -B
Research/FinalNight2400/TenNext/Verify46.py` exited 0 (13 exact second-children excluded; the
q^12 level set reduced to 222 necessary pairs as reported), and the reconstruction below was
re-derived independently by the acceptance verifier of this packet.

### 1.2 The three open first values

* **First value 6** (`v_q(N) = 6`): the direct exponent domains are
  `v_A6 in {2,4,...,38}` (19 values; first raw overflow index 78) and
  `v_D in 41 listed values` (first raw overflow index 110). The published exclusions remove
  `v_A6 in {30,32,34,36,38}` and, for D, `D^1` (finite tree `VerifyDOne.py`) and all odd values
  and the even values 36..54 (`VerifyAlternate.py`). Remaining: **`v_A6` even 2..28 and `v_D`
  even 2..34**.
* **First value 10** (`v_q(N) = 10`): direct domain `v_A10 in {2,4,...,36}` (18 values; first raw
  overflow 76). Published exclusions remove `v_A10 in {22,24,...,36}`. Remaining:
  **`v_A10` even 2..20**. New: `23 | sigma(q^10)` and `23^2 | N`.
* **First value 12** (q^12): the Euler prime `pi` is exterior to `C = sigma(q^12)` with exponent
  one. For `a = v_19(pi+1)`, `j = v_q(pi+1)` the exact necessary level set is
  `j = 6: a = 7..46`, `j = 7,8,9: a = 0..46`, `j = 10: a = 0..40`, i.e. **222 level pairs**
  (out of 47*12 = 564 raw `(a,j)` vectors: 289 fail the weighted price and 53 have neither a
  possible outside emitter nor an admissible inside emitter). For **141** of the 222 no outside
  ordinary emitter is possible (the mass bound `X C pi (2pi/3) > B`), so the Euler prime would
  have to be emitted by an ordinary row whose base divides `C`; for the other **81** the outside
  mass test passes.

The reconstructed lists are stored in `certificate.json` and re-derived by the verifier.

---

## 2. New verified increments

### 2.1 Forced primes and roughness (exact trial division)

Complete trial division of `Phi_7(q)`, `Phi_11(q)`, `Phi_13(q)` by every prime <= 10^6 (the
acceptance verifier re-runs it) gives:

| integer | prime factors <= 10^6 | consequence |
|---|---|---|
| `sigma(q^6) = Phi_7(q)` (353 digits) | **43, 71** (each once) | `43,71 = 3 mod 4`, so `43^2, 71^2 | N` |
| `sigma(q^10) = Phi_11(q)` (590 digits) | **23** (once) | `23 = 3 mod 4`, so `23^2 | N` |
| `sigma(q^12) = Phi_13(q)` (707 digits) | **none** | every prime factor of `C` exceeds 10^6 |

The forcing logic is exact: `sigma(q^k)` is odd and coprime to `19^46 q^k` (checked by exact
`gcd`), and `sigma(q^k) | sigma(N) = 2N` because distinct prime rows multiply; hence
`sigma(q^k) | N`. This adds no assumption on the Euler position and no squarefreeness. The
roughness of `C` restricts any inside-C emitter base `r` (which divides `C`) to `r > 10^6`.

For the q^6 fiber this also shows the known `sigma(q^6) = A6 * D * 43 * 71 * T6` with a composite
cofactor `T6` of about 313 digits whose factorization is not available (and is not required here).

### 2.2 Joint (v_A6, v_D) weighted-price exclusions

Method. For the prefix `X = 19^46 q^6 A6^f D^g` use the reviewed integer-weighted supplier price
(`Research/FinalNight2400/Ten/Weighted.py` via `TenNext/Price46.py`, lemma proved in
`Ten/ProofFull.md`): giving weights `(w_19,w_q,w_A6,w_D) = (1,2,1,1)`, the demand
`M = prod p^{w_p c_p}` (`c_p = v_p(X) - v_p(sigma(X))`) must be supplied by the remaining
components, and each component `r^h` contributes at most the loss factor
`E_r = max(1, prod p^{w_p v_p(sigma(r^h))} / r^h)`. The exact CRT enumeration over all possible
rows gives the rigorous lower bound `N >= V = X*M / prod E_r`; `V > 10^2400` is a contradiction.
The verifier re-runs `Price46.price` for every excluded pair and re-checks `V > 10^2400`.

Result. 81 of the 238 even pairs are impossible; the excluded `g` values per `f` are:

| v_A6 = f | excluded v_D = g (even) | remaining g |
|---:|---|---|
| 2,4,6,8 | none | all 2..34 |
| 10 | 32, 34 | 2..30 |
| 12 | 30, 32, 34 | 2..28 |
| 14 | 26, 28, 30, 32, 34 | 2..24 |
| 16 | 24, 26, 28, 30, 32, 34 | 2..22 |
| 18 | 22, 24, 26, 28, 30, 32, 34 | 2..20 |
| 20 | 18, 20, 22, 24, 26, 28, 30, 32, 34 | 2..16 |
| 22 | 16, 18, 20, 22, 24, 26, 28, 30, 32, 34 | 2..14 |
| 24 | 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34 | 2..10 |
| 26 | 10, 12, ..., 34 | 2..8 |
| 28 | 8, 10, ..., 34 | 2, 4, 6 |

Hence the joint domain shrinks from 238 to 157 pairs. The projections are *not* improved:
`f = 2` survives with every `g`, and `g = 2` survives with every `f`. Stronger weight vectors
(e.g. `(1,2,2,2)`) exclude additional pairs, but each additional pair costs minutes to replay
(see the obstruction map); the certificate deliberately records only the `(1,2,1,1)` set so the
acceptance replay stays bounded.

---

## 3. Obstruction map (why nothing more was closed here)

* **First value 6, small exponents (`v_A6` 2..8 and `v_D` 2..6).** The weighted price is a
  lower bound on `N` driven by the missing demand `A6^{f-1}`, `D^{g-1}`, `q^5`, `19^46`. For
  small `f,g` the demand is small and the bound is far below `10^2400` (e.g. `(A6,D) = (2,2)`
  gives V of about 2041 decimal digits with weights (2,4,2,2) and far less below B). Closing them
  requires the exhaustive historical C11 forest on the *exact* structure of `sigma(q^6)`
  (C11 reports 22 of 36 fiber-6 discovery paths still open) and/or a complete factorization of
  the ~313-digit cofactor `T6`, both out of scope ("no new large factorizations").
* **First value 10 (`v_A10` 2..20).** Same obstruction: the price only removes large exponents
  (>=22). The new forced prime 23 gives a second compulsory component, but its direct domain is
  `v_23 in {2,4,...,426}` and no strict bound arises at the minimal exponent 23^2 for any
  `f in 2..20`; shrinking the projection would require the C11 fiber-10 forest (82 of 92
  discovery paths open) or factorization of the ~588-digit cofactor of `sigma(q^10)`.
* **First value 12.** Of the 222 necessary `(a,j)` pairs: the 141 inside-C pairs are not closed
  by the balanced-emitter bound: with `low = Balance.lower(q,13,j,lo,12)` the exact slack
  `B / (X C pi max(1,low))` ranges from ~10^2 to ~10^35. The new roughness `r > 10^6` improves an
  inside emitter's excess mass only in the subcase `h > c` and only by at most 10^6; just 2 of
  the 141 levels have slack below 10^6, and even for them the `h = c` subcase (emitter base row
  entirely inside `C`'s r-part) is not excluded. The 81 outside-possible levels pass the crude
  outside-emitter mass bound by construction; a closure would need a stronger source bound than
  the balanced-emitter lemma (or factorization of `C`, prohibited).
* **Other values/keys.** First value 4 is closed historically (`Night2400/C11`); other first
  values are handled by earlier packets and were not re-audited. The full key `(19,46)` and every
  shard remain open.

---

## 4. Machine verification

Acceptance command (stdlib only, from this directory):

    python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate.json

It re-derives: q and the ECPP chains (pinned DeepLeaves book), the A6/A10/D divisibilities and
domains, the 13 published second-child exclusions (strict price `V > B`), the new trial-division
facts (complete up to 10^6), every new joint exclusion (strict weighted price `V > B`, with the
certified weight vector `(1,2,1,1)`), and the q^12 564 -> 222 level split with the 81/141
outside-emitter classification (including the reviewed interior Euler-window checks). A fast
partial run is available with `--no-q12`.

Observed output: exit status 0 in about 183 s; see `verify_out.txt`. The verifier prints the
SHA-256 of the certificate file bytes it read (`b22f39d4b22ab28c080aacaad8ae98649840eadaec87a815
ff1794dd8d3e2d47`); the file is written with CRLF line endings, so this is the digest of the
on-disk bytes (identical to `Get-FileHash`), not of the LF-normalised text.

---

## 5. Files, reproduction

| file | role |
|---|---|
| `certificate.json` | triage certificate (domains, forced facts, 81 joint exclusions, q^12 level list) |
| `verify_certificate.py` | acceptance verifier (stdlib only) |
| `assemble_certificate.py` | fast certificate generation from the discovery JSONs |
| `joint_price_grid.py`, `joint_price_1211.json` | discovery of the joint exclusions (discovery only) |
| `q12_level_dump.py`, `q12_levels_dump.json` | discovery dump of the q^12 levels (discovery only) |
| `PROGRESS.md` | running log |
| `verify_out.txt` | captured acceptance run (exit 0) |

Reproduce:

    cd Research/AstraFinalAfternoon2400/Overnight19-46
    python assemble_certificate.py
    python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate.json

(The heavy discovery scripts `joint_price_grid.py` and `q12_level_dump.py` are not needed for
acceptance and take several minutes each.)

## 6. What is not established

* `(19,46)` is not closed: first values 6, 10, 12 all remain open, with the joint q^6 domain
  refined to 157 pairs and the q^12 branch at 222 level pairs.
* No shard is closed and no ledger entry changes.
* The projections `v_A6 in 2..28`, `v_D in 2..34`, `v_A10 in 2..20` are unchanged.
* No factorization of any large integer is claimed; the forced-prime facts are only those found
  by complete trial division up to 10^6.
