# Keys312 — exact canonical key `(31,2)`: rebuilt residual domain + 3 new exact-valuation exclusions

**Status: `NON_CLOSED` for the key, `PROVED` for three new exact second-level exclusions.**
Shard `P31_I00000` is **unchanged** (still one open key). No ledger, frontier, frozen file or
other directory was modified; nothing was committed.

## 1. Hypotheses fixed by frozen evidence

Let `N` be odd perfect with `N ≤ B = 10^2400` and canonical root order `(19,7,11,31,13,3,5,17)`,
i.e. `p = 31` is the first prime of that order dividing `N` (so `19,7,11 ∤ N`), and let the exact
valuation be `v_31(N) = 2`.

`σ(31^2) = 993 = 3·331`, so `331 | N`, `3 | N`. Put `h = v_331(N)`. The frozen programme excludes
131 of the 143 direct first values and closes the two whole-first fibres `h = 172` (floor 2404) and
`h = 280` (floor 2401) by whole-first forests; its own report lists the remaining ten firsts
`4, 6, 130, 150, 178, 192, 222, 240, 250, 282`. **Those historical exclusions are inputs here, not
re-verified.** All ten have `h` even and `h+1` prime.

## 2. Rebuilt exact domain (independent implementation)

For even `h`: `X = 31^2·331^h`, `Φ_{h+1}(331) = σ(331^h) = (331^{h+1}−1)/330`,
`A = 3·Φ_{h+1}(331) = 3·σ(331^h)`, `gcd(X,A) = 1`, and `X·A | N`.

`A` is split by the *certified* prime divisors `rs` (frozen bank: `ResidualTable.json`, plus
`rs = {3}` for `h = 192`, where no factor of `Φ_193(331)` is known) into `A = ∏_{r∈rs} r^{v_r(A)} · Z`.
The second-level pivot is `p = max(rs)`, `c = v_p(A)`; the exact second-level coordinates are the
admissible exact exponents `e = v_p(N)`, enumerated with the parity/Euler rule (`e ≡ c mod 2`
ordinarily, `e ≡ c mod 4` only when `p^e` may be the Euler prime) and the capacity rules
`v_{31}(σ_odd(p^e)) ≤ 2`, `v_{331}(σ_odd(p^e)) < h`, `gcd(σ_odd(p^e), 7·11·19) = 1`; each live
coordinate carries the forced prefix

```
L(h,e) = X · p^e · D,   D = (A/p^c) · nonsupport(σ_odd(p^e), 31·331),   keep L ≤ B.
```

`Verify312.py` rebuilds every domain from `A` and checks it equals the disjoint union of the frozen
`closed`/`open` lists:

| h | pivot p | A digits | Z digits | direct | open | third-row floor | frozen floor |
|--:|--:|--:|--:|--:|--:|--:|--:|
|4|63601|10|—|123|45|51|1560|
|6|604842197|15|—|61|17|56|1995|
|130|77291|328|316|47|18|849|1967|
|150|2204509363082628799|378|346|12|10|1008|1600|
|178|3972766097|449|427|28|13|1138|1796|
|192|3|484|483|598|**410**|1220|1220|
|222|80623421|559|551|26|23|1430|1440|
|240|30849553487|605|594|14|13|1576|1593|
|250|39851392489|630|610|27|18|1592|1592|
|282|1830611537|711|701|26|15|1798|2041|

Totals reproduced exactly: **962 direct coordinates, 380 closed by frozen evidence, 582 open**
(`Residual.json` has every open coordinate, its pivot, forced-prefix digits, third-row bound and
remaining digit gap). The third-row floor is `L·max(h0, Z^λ/(2·31^2·p^{e−c}))`, with `h0` the parity
completion price of the forced product (one Euler coupon, `v_{331} < h` refunds, `10^8+1` for a
non-square rough block `Z`) and `λ = 24/47` (frozen coupled weight; `13/25` recorded where its own
receipt passes). All 1012 arithmetic floors agree with `Root31Ablate.json` (4 rows closed there are
recorded as > B).

## 3. New certified roots and the three new exclusions

Trial division of the unresolved output `σ_odd(p^e)` was run along the **only** admissible
progression: for `m | e+1`, `m > 2`, every prime factor of `Φ_m(p)` is `1 mod m`. The search used a
segmented sieve on `r ≡ 1 mod lcm(2,e+1)`, `r ≤ 10^10` (extended to `2·10^11` for the closest
coordinates), plus a bounded Brent rho. Each emitted label is `< 2^64` and re-proved prime by the
seven-base deterministic test at replay.

For a prime `r` with `v_r(D) = 1` (odd) the exact valuation `a = v_r(N) ≥ 1` is a genuine branch;
`a = 1` forces `r` to be the Euler prime, and `a ≥ 2` forces `r^a·σ_odd(r^a) | N`. Every branch is
merged into the prefix by exact `lcm`, and each branch is parity-completed by the coprime completion
product of its known odd-multiplicity primes (no coupon is spent twice; `Z` contributes `10^8+1`
once the Euler position is fixed). A coordinate is excluded only when **every** branch bound is
`> B` — the minimum over branches is the certificate.

| h | exact `e = v_3(N)` | new root `r` | binding branch | verified bound |
|--:|--:|--:|--:|--:|
|192|1492|3708613|`a = 2`|`L·… > 10^2419`|
|192|1488|30036109|`a = 1` (r is Euler)|`L·… > 10^2408`|
|192|1482|7967233609|`a = 2`|`L·… > 10^2414`|

Witnesses (all exact integers): `3708613 | σ(3^1492)`, `30036109 | σ(3^1488)`,
`7967233609 | σ(3^1482)`, each with exact multiplicity 1 in `D`; the three verdicts are
`v_3(N) ∉ {1482,1488,1492}` inside the first fibre `v_331(N) = 192`. Nothing is claimed for the
other 579 open coordinates.

Near misses (exact, reproducible): `h = 192, e = 1460` now reaches floor 2398 with two roots; the
hardest open coordinate is still `h = 192, e = 2` at floor 1220 (the rough block `Z` of 484 digits
dominates). No whole first value and no whole key is closed; the key remains `NON_CLOSED`.

## 4. Verification

```powershell
python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys312/Verify312.py   # exit 0
python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys312/Blocks.py      # exit 0
```

`Verify312.py` is stdlib-only and self-contained: it rebuilds `A`, `Z`, the pivot and the whole
962-cell domain, recomputes all 1012 third-row bounds, re-proves every new prime, re-derives each
branch bound with exact integers, and exits non-zero on any failure. Certified data:
`certs/NewRoots312.json` (domain + 3 closure certificates), `certs/Blocks456_466.json`,
`Residual.json`, `Summary.json`.

## 5. `(31,456)` / `(31,466)` — re-verified block facts only

Independently re-proved here (`Blocks.py`, exit 0): for `ℓ ∈ {457,467}` the anonymous block
`Φ_ℓ(31)` (680 / 694 digits) is **not a square** and is **composite** (Fermat witness 2), and it has
**no prime factor `≤ 10^8`** — exhaustively, every `r ≡ 1 mod 2ℓ`, `r ≤ 10^8` (12,538 / 12,446
candidates) fails to divide, and `ℓ ∤ Φ_ℓ(31)`; every other prime factor has `ord_r(31) = ℓ`, hence
`r ≡ 1 mod 2ℓ`, so the sweep is complete. This reproduces the frozen roughness claim only.

The frozen receipts further give, for the true Euler prime `q` with `v_31(q+1) = j`: all exponent
branches `α ≥ 5` excluded for `j ≥ 140` (`(31,456)`) and `j ≥ 136` (`(31,466)`), and the linear
bound `s ≤ 401`. **The `α = 1` case and small `j` are not closed by anything verified here**, so
both keys remain `NON_CLOSED`; no claim is made and the ledger is untouched.
