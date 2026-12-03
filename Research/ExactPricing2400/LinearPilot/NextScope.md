# Historical carry-forward study below 10^572 (not a cutoff)

**Scope correction.** The A-only census used the opposite-block parity factor at A’s stronger floor. The table’s two square intervals remain unchanged, but the full old A-only endpoint is not certified by that receipt. Reuse is limited to the named, directly checked arithmetic ranges and the independently checked roughness strip. The planner now uses `K_A=floor(K·R_C/R_A)` with original `R_C`; use its output rather than this historical census for obligation counts. The analytic caps below were sensitivity diagnostics at the old equal-floor model, not corrections.

The [A-only 10^572 replay](Budget75Q572.json) certifies no divisor on the entire A progression from `10^11+1` through `7.9·10^12−1`. For a future `10^571` search at proposed A roughness `1.3·10^13`, the exact adjacent progression interval needing proof is `[7.9·10^12, 1.3·10^13−1]`; none of the certified prefix needs rescanning. The `C` block must still be treated at its original roughness, by independently verifying its full cofactor census remains empty. A higher A roughness floor is not inferred from the smaller cutoff.

Similarly, each certified cofactor interval belongs to a definite `(ℓ,c,a)` and direction. For `(269,11,2)` and `(269,17,2)` the frozen `10^572` proof tests the `y` direction against the same block, powers, and congruences. Their corresponding `10^571` windows have the following upper tails after reusing the old tested interval and intersecting with new roughness:

| key | newly required inclusive lower | upper |
| --- | ---: | ---: |
| `(269,11,2)` | 207622967049026362957770 | 419595622424778007685019 |
| `(269,17,2)` | 2832670292830297355801446 | 5698590589325385079267421 |

These are still billions of necessary CRT pairs. Reuse requires exact prior key, checked power, search orientation, interval, and pinned complete result. It is invalid to reuse a bound from a different orientation by comparing only cofactor endpoint numbers, or to treat a budget failure as a closed interval. The pending tails contain respectively 50.51% and 50.29% of the new full integer interval widths. Those exact width ratios are not measured primary pair ratios: CRT pair density need not be uniform on finite intervals. [ReusePlan.py](ReusePlan.py) cold-checks these endpoints against the exact pinned Q572 certificate and recomputes the future bounded census. No new trial or CRT window has been run; its output is a plan only.

## Analytic alternative and its limitation

The c11 square census at `10^571` and proposed `1.3·10^13` roughness has unique `(h,d)=(18,19)`. Its upper bound on `k=Φ19(r)/q` falls from `1,867,000,971,306,217,338` at small-owner budget `10^75`, to `5,008,595,655,506,353` at `10^76`, `36,046,145,351` at `10^78`, `259,418` at `10^80`, and `1` at `10^82`. These are budget sensitivity calculations, **not** proofs of those stronger small-owner budgets. The approximate geometric ratio per proved budget decade is `10^(18/7)`.

For `10^572` the full output bill requires `i≥83`, `j≥23` even at minimum `r,k`; multiplying `A C·Φ19(r)·(q+1)/2` counts different actual output rows, while overlap with the fixed input rows and any internal `r` return must be refunded. Since `k<r−1` in this scope, `r∤q+1`. As `11` is invertible modulo both fixed targets' unit group orders, `A=r^11 y²` expresses `r` uniquely as a function of `y` modulo either target. But then `k≡−Φ19(r)` is a modular relation on two unknowns, not a certified exact one-variable root enumeration. The [finite repeated-power tile](FactorTile.md) verifies one local bound but not enough tiles to avoid the large CRT windows. No `10^571` run is claimed.