# Progress · Keys312 `(31,2)` (+ `(31,456)`/`(31,466)`)

Worker `keys-312`, branch `research/flash-overnight-2400`, frozen baseline `4793cb5a`.
Write scope only `Research/FlashOvernight2400/Keys312/`. Nothing committed.

## Delivered (verified)

1. **Independent rebuild of the exact `(31,2)` residual domain** (`Core312.py`, `BuildCert.py`,
   `Residual.json`): the ten open first values `h = 4,6,130,150,178,192,222,240,250,282`, each with
   its pivot `p = max(rs)`, `A = 3·Φ_{h+1}(331)`, unfactored rough block `Z`, and the full direct
   second-level coordinate set — **962 coordinates**, of which the frozen evidence closes 380 and
   **582 remain open**. Every coordinate stores its exact forced prefix `L`, forced product `D`,
   residual output digits, Euler position and current digit gap. All 1012 recomputed third-row
   floors agree cell by cell with `Root31Ablate.json`.
2. **Three new exact-valuation exclusions in the first fibre `v_331(N) = 192`**:
   exact `v_3(N) = 1482`, `1488`, `1492` are impossible (`N ≤ 10^2400`).
   New certified prime roots: `7967233609`, `30036109`, `3708613`.
   Branches: `a = v_r(N) = 1` (r forced to be Euler, `(r+1)/2` forced) or `a ≥ 2`
   (`r^a·σ_odd(r^a)` forced); each branch merged by exact `lcm` and parity-completed; certificate
   bound is the minimum over branches, all `> 10^2400` (2414 / 2408 / 2419 digits). Open residual:
   **582 → 579** coordinates.
3. **`certs/NewRoots312.json`** — full domain + the three closure certificates (prime labels,
   exact multiplicities, branch bounds). **`certs/Blocks456_466.json`** — see §5.
4. **`Verify312.py`** — offline stdlib, self-contained re-derivation of everything above; exits 0:
   `python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys312/Verify312.py`.
   `Blocks.py` likewise exits 0.
5. `Proof.md` (proof text), `Summary.json` (machine summary), `NearMiss.json` (per-first best/worst
   bounds after the harvest).

## Honest status

* `(31,2)`: **NON_CLOSED**. No first value closed, no whole key, no shard change
  (`P31_I00000` keeps its single open key). Ten open firsts, 579 open second-level coordinates.
* Obstruction measured, not guessed: third-row floors only reach 1220–2041 in the ten open firsts;
  the gap to 2400 is `6–1180` digits. The cheapest remaining targets are `h = 192` coordinates with
  exact `e` near the top of its domain (floor 2394 at `e = 1492`), each needing one more certified
  odd-multiplicity prime factor of `σ(3^e)` of `6–60` digits. Larger gaps require either much larger
  new factors of the 483-digit rough block `Z(h=192)` or a stronger coupled block-emit weight than
  the frozen `24/47`.
* Trial-division sweeps used: `r ≡ 1 mod lcm(2,e+1)` up to `10^10` (extended to `2·10^11` for the
  closest coordinates) plus bounded Brent rho; whole-first donor-graph transplants between firsts
  were measured and **rejected** (they lower the bound: `h=282` union graph floor 1524 vs 2059).
* `(31,456)` / `(31,466)`: **NON_CLOSED**. Only the block facts were independently re-proved
  (non-square, composite, no prime factor in the complete `1 mod 2ℓ` progression up to `10^8`).
  The `α = 1` Euler case and small `j = v_31(q+1)` are untouched; no new exclusion claimed.

## Next steps that would actually help

1. ECM (B1 ≥ 10^6) on `σ_odd(3^e)` for `h = 192`, `e ∈ {1486, 1460, 1458, 1446, 1432, ...}` to
   add roots with `10–25` digits; each `a = 2` branch then multiplies the prefix by ≈`r^4`.
2. For `h ∈ {4,6,130,150,178,222,240,250,282}` the binding object is the whole-first donor forest,
   not the third row: growing the frozen `Best{h}.json` owner graphs (Hybrid `Grow31.py` loop,
   ≈ +100 edges reached +273 digits for `h=280`) is the only measured path; head must be re-tuned
   (the bound is not monotone in `head` or in added edges).
3. `(31,456)/(31,466)`: the Euler `α = 1` branch needs the EulerCuts/AnonymousEuler machine adapted
   to a *single* anonymous block (one `1 mod 2ℓ` class, no second pivot), with the `s ≤ 401`
   linear cap; not attempted here.
