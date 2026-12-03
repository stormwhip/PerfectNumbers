# Exterior linear Euler: structural origin and low-axis cutoffs

Scope: `(31,268):f102`, `N≤B=10^2400`, bans 7, 11 and 19, Euler `q∥N` with `q∤D=AC` and `q>10^8`. Use `P=31`, `S=3229`, and `X,A,C,R` from the [frozen input](../BaselineAndLTE.md). Let `Y=P^268 S^101`, `M=P^i S^j` from the two valuations of `q+1`. Because the Euler exponent is one, these are also its true output valuations. This study neither changes the global Euler cutoff nor enumerates an improved linear grid. It assumes the [historical 1/8 reserve](../../../Dec02Frontier2400/Reserve8Proof.md), [39/20 price and net premium](../../../Conserved2400/D/Proof.md#L13-L23), and where stated the [mixed reserve](../MixedReserve.md).

## Named baseline and exact comparison

The [older output comparison](../../../JointConservation2400/GeneralizedBackEdge.md#L30-L40) yields `q<10^430` at origin, and does not use the `1/8` plus net-premium account. Using those historical components gives the considerably stronger **baseline scalar** at origin:

```
F q^40 ≤ B^40·2^474,  F = X^40 D^5 Y^78 10^1680.
```

The exact old cap is `1571667106210709147465544288920934815352`. Its constant 237 is computed at scale 20 by the [two rebates](../../../DualKeyBreakthrough2400/B/Rebate.py#L15-L29). All four named rebate owners are exterior and greater than `10^8`, so are disjoint from both the internal reserve and the small premium. Of the four, the only one congruent to 1 mod 4 has `11|(q+1)/2`; thus none is the Euler row under the stated conditions. The checker independently tests those assertions, including for the axes. At nonzero coordinates replace `Y` by `Y/M`; the low coordinates sampled below are not the [high linear grid](../../LinearWide/) and the result involves emitter conditions, not a whole coordinate removal.

## A charge for the unique emitter, without purchasing the same row twice

The fixed rows do not supply an exterior `q`, and the Euler row cannot supply itself. Because its actual exponent is exactly one, a **unique** nonfixed ordinary row `r^h` emits `q` with multiplicity one. Define `c=v_r(D)`, and let `K=P^a S^b` be that row's actual return mass. Use the raw loss ceiling `2^297` at scale 20 instead of the improved rebates; then it is valid for any subset of the other exterior ordinary rows, even if `r` is a rebate owner. Remove the entire emitter row from the ordinary-price calculation; the remaining requested flow mass is exactly `Y/(MK)`. If `r` is inside `D`, maintain its paid `r^(c/8)` in the reserve and charge only `r^(h−c/8)` for its input. All other internal ordinary supports remain in the `1/8` reserve. If `r≤10^8` is exterior, **drop** the net premium, which might already charge `r`; if `r>10^8`, keep the premium because the removed row is outside it. An internal emitter always has `r≥R>10^8`.

Since `q` and `K` are coprime and divide the same output, `qK≤σ(r^h)<3r^h/2`. With `c≤h` the remaining input is strictly greater than `(2qK/3)^(7/8)` internally, and `(2qK/3)` externally. At scale 40 let `t=35` internally and `t=40` externally. Then the new strict necessary inequality is

```
F q^(40+t) < B^40·2^594 (3/2)^t M^78 K^(78−t) P_drop,
P_drop = 10^1680 if r is exterior and ≤10^8, else 1.
```

The use of `K` in the output lower bound is essential: it changes the power of `K` from 78 to `78−t`. This is a *single* combined charge on disjoint input rows; it is not a product of independent lower bounds that might overlap. At origin, exact caps for a zero-return emitter are:

| Emitter location | Safe upper cap on `q` |
|---|---:|
| Exterior but `r≤10^8` (premium dropped) | `137331734404428570042027078755200218537903` |
| Internal | `2941369250888762793672` |
| Exterior and `r>10^8` | `137331734404428570042` |

The small-exterior row is weaker than the old baseline and earns no exclusion; use the better of the inequalities, not their product. For `K≤10^10`, the internal and large exterior caps are still below `10^28`, `10^25`, respectively. The [receipt](Receipt.json) gives comparable exact caps at `(1,0),(2,0),(0,1),(0,2)` and contains no high-coordinate census. More generally invert the inequality to force a minimum `K` once `q` and its position are known. Establishing a sufficiently low `K` for every emitter, or an exterior premium that excludes the small emitter, is an independent unsolved obligation here.

## Separate consequence on the disjoint good ordinary share

For exterior Euler, `q` consumes no part of `D`. Let `G` be the qualifying *ordinary* prepaid mass in the mixed reserve. At the origin,

```
X^280 D^35 Y^546 10^11760 q^280 G^5 ≤ B^280·2^(14·237).
```

This is a separate necessary test, not another factor to multiply into the emitter charge. `G=D` if all internal ordinary owners qualify, giving the exact cap `53705410177480933220956314`. Partial thresholds: `G≥10^515`, `10^235`, `10^67`, `10^11` already exclude `q≥10^30`, `10^35`, `10^38`, `10^39`, respectively; each threshold is the least integer power of ten with this monotone comparison at its stated endpoint. Since `R>10^11`, the last threshold in particular follows from the presence of any one qualifying internal owner. None is assumed mandatory by this argument.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear/Verify.py
```

The [checker](Verify.py) reproduces the historical bank ceilings, rebate exclusion guards, exact roots, and endpoint comparisons. No origin or axis cell, key, or shard is claimed closed.
