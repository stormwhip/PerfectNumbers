# `(31,268)`: exact exclusion of Euler exponent nine on both axes

Here axes refer to valuations of **`q+1`**, not the whole Euler divisor sum. On the 31-axis, the order filter at 3229 and the origin of that coordinate give no 3229 return; LTE at 31 gives its exact `q+1` valuation. On the 3229-axis, LTE determines the 3229 supply, but the 31 return can be positive even when `31∤q+1`: retain the order-5 and order-10 cases and their actual valuations. Across both axes no `α=9` case remains.

The [certified 1/8 reserve](Reserve8Proof.md) supplies the `D^(1/8)` term. Use the [frozen ordinary premiums](../DualKeyBreakthrough2400/Literature/Report.md) for census cutoffs only. The 31-axis excludes its high tail even with the internal-safe exponent `63/8`. For the 3229-axis the inherited loose `31^i≤31²·10·q` converts its high tail into a monotone bound as well. The possible internal-base gap consists only of finitely many exact odd multipliers: each is tested for divisibility into the rough block product `D`. No such multiplier survives. For the remainder, below the roughness threshold or after rejecting internal bases, the full Euler price is valid.

Both checkers rebuild each census, apply the exact canonical bans, certify all charged roots, and recompute disjoint supply-adjusted prices without charging the preliminary premium a second time. The [31-axis ledger](Axis31NineFactors.json) covers **2,293** exact candidates. The [3229-axis ledger](Axis3229NineFactors.json) covers **60**; 14 have a positive crossed return at 31. These are high-exponent cases, not subtractions from the linear grid. The [origin](Origin09Proof.md) and [doubly-positive region](Reserve8Proof.md) independently exclude the same exponent, so **exponent nine is excluded throughout the key**; this does not close the key.

## All exponents above nine

The [higher-axis verifier](VerifyAxisHigh.py) bounds the positive `q+1` valuation and the possible crossed return before enumerating each remaining finite band. The own-axis valuation is `h+v_p(α+1)`, while the inherited Nielsen bound controls the crossed supply even when its order exceeds two. All surviving bands lie below the roughness floor, so the full Euler price applies to them. It checks the exact 196 candidates against the [certified higher-axis ledger](AxisHighFactors.json), using disjoint ordinary owners and complete even-exponent partitions when necessary. The strict minimum floor is 2402. In total **no `α≥9` remains anywhere in `(31,268)`**; `α=5` and `α=1` are not globally excluded.

At `α=5`, the [outer-window verifier](VerifyAxisFiveOuter.py) closes five more whole single-axis locations: 31-heights `5,6,7` and 3229-heights `2,3`. It uses the improved frozen supply bank and exact Hensel/CRT returns at the other prime, explicitly testing internal-base divisibility where the loose internal bound can still apply. No internal base survives; the [22 exterior candidates](AxisFiveOuterFactors.json) all have strict floor at least 2427. The [middle-window replay](VerifyAxisFiveMiddle.py) similarly closes 31-heights `3,4`, retaining the untaxed small interval at height 3 and closing all [385 exterior candidates](AxisFiveMiddleFactors.json) at strict floor 2421 or higher. Remaining exponent-five axis heights are **1 or 2 on the 31-axis, and 1 on the 3229-axis**.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/VerifyAxis31Nine.py
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/VerifyAxis3229Nine.py
```
