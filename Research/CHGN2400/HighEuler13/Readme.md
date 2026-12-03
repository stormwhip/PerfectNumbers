# A sparse high-Euler exclusion for both exact root-13 keys

Let `e=612` or `618`, `13^e∥N` in the canonical odd-perfect-number key, with `N≤10^2400` and `7,11,19,31∤N`. Write `X=13^e`, `A=Φ_(e+1)(13)`, and `q^α∥N` for the Euler component. **If `A` has at most two distinct prime factors, then `α=1`.** This applies to both Euler locations, every `v13(q+1)` including zero, and all multiplicities of `A`. It does not prove that `A` has at most two distinct prime factors.

The [exact replay](Verify.py) checks the whole argument and cold-replays the relevant [cubic divisor bounds at 612](../Repeated612/Readme.md), [cubic divisor bound at 618](../Readme.md), and [repeated divisor bound at 618](../Followup/Readme.md). The earlier [all-position high-Euler tail](../../LiteratureBreakthrough2400/Thirteen.md#L12-L18) forces `α=1` for `v13(q+1)≥160` without sparsity. Our statement covers the low range as well, **only** with the sparse hypothesis. It does not supersede that unrestricted theorem. In combination with the existing sparse linear results, it covers the missing exponent case, not the remaining linear heights.

## Proof

**Order and one low row.** Every prime factor of `A` is `1 mod 2(e+1)` by the prime cyclotomic index and `13≢1 mod (e+1)`. Since `α≡1 mod4`, the possible nontrivial orders at 13 of a positive return are `2,3,6` for Euler, and only `3` for an ordinary row. Let `t` be the primitive valuation `v13(r^o−1)` for actual contributing order `o>1`; use `t=0` for order one or no return. LTE gives true flow `t+v13(h+1)` at nontrivial contributing order, and only the index valuation at order one. For every internal row `v13(h+1)≤2`, by `X(2(e+1)+1)^(13^3−1)>B`. If all block primes were of orders dividing six with primitive valuation ≥2, their product with arbitrary multiplicities would give `A^6≡1 mod169`; replay checks the contrary. Thus at least one actual internal row contributes at most `1+2=3`. Exact deficiencies concern actual `σ`-flow; an unused nontrivial order is not counted as positive flow.

Designate a second row if present. It is either ordinary or Euler, and may contribute no flow. Relax generously by allowing the low row three units, and adding two length units for the second row, without pricing either inside paid `A`. The checker reserves **seven** units in total rather than the sufficient five, leaving slack rather than counting the same length price twice. The fixed root row contributes zero. If the second row is absent, use its zero-depth comparison.

**Disjoint exterior price.** For any subset of ordinary rows at bases outside `A`, product size is at least `13^(2·flow)/U`, with `U=2771`. Each deficient ordinary cubic base is a least nontrivial Hensel representative below `13^t`; the checker retains a maximum rational loss per base after only safe nonprimality tests, and bounds the product of all retained ratios. Length-only flow and cubic index corrections are paid by the applicable actual length. For an exterior Euler row with `α≥5`, the checker verifies the same weight **without** an additional loss: the only possible deficient bases for orders 2, 3, or 6 are least Hensel residues `q`, and each eligible `q` with `q^5<13^(2t)` fails Fermat. A positive index correction `k` satisfies `α−5≥o·13^k−6`, which pays `13^(2k)` independently of the first five powers. For total order-one flow, `α≥13^k−1` suffices. Large shifts are precluded by the bare budget. All exterior prices are on actual distinct components not in `XA`.

**Top-up and exhaustive check.** For a positive primitive depth `t` of the second row, take `r0` to be the minimum positive representative among the exact-order CRT roots with `r≡1 mod 2(e+1)`, including `r≡1 mod4` for Euler. Every candidate base is at least `r0`. The paid multiplicity `c=v_r(A)` is at most the largest integer `c0` with `r0^c0≤A`. In an ordinary cubic row, `c≤1` also holds for `t≥90` by the cold repeated-divisor certificates. Thus an extra factor at least `r0^max(0,w−c0)` is due, where `w=2` for ordinary and `w=5` for high Euler, and where `c0` is tightened to one when appropriate. This factor is not a charge on the exponent already paid in `A`. The exact necessary product is then bounded below by

```
X A · r0^max(0,w−c0) · 13^(2max(0,e−7−t)) / U.
```

When the second row has zero flow, or is absent, omit the extra factor and take `t=0`. In each case the replay shows a strict contradiction to `N≤B`. For ordinary positive depths use the previously certified simple-divisor ceilings 163 and 165, respectively. For high Euler positive depths cover **all** `3e` order/depth pairs (orders 2, 3, 6 and `1≤t≤e`); neither a new order-six lattice nor a repeated-divisor theorem is invoked in this Euler part. If the Euler prime is the low internal row, the other ordinary row is covered by the ordinary calculation; if exterior, its high contribution is already included in the exterior price. This exhausts all placements.

## Matched controls

| Exact key | Positive internal Euler order/depth pairs, all excluded by direct CRT top-up | Selected-ordinary depths unexcluded without any square cap, retaining simple cap | Selected-ordinary depths unexcluded without simple cap, retaining square threshold 90 |
|---|---:|---:|---:|
| `(13,612)` | 1,836 | 25 | 331 |
| `(13,618)` | 1,854 | 15 | 313 |

Restoring just the **historical** repeated-divisor depth threshold (124 at 612 and 125 at 618) in the ordinary price already suffices when retaining the modern simple cubic bounds. Thus the new repeated depth 90 is convenient for cold replay but not a necessary numerical improvement for this theorem. The counts are relaxed proof cases, not witnesses, Euler bases, or closed key cells. An initial order-six lattice discovery was stopped when the direct CRT ablation passed every internal Euler order-six case. No independent order-six divisor claim is made here.

```text
python -I -S -B Research/CHGN2400/HighEuler13/Verify.py
```
