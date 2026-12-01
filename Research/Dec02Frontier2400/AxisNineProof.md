# `(31,268)`: exact exclusion of Euler exponent nine on both axes

Here axes refer to valuations of **`q+1`**, not the whole Euler divisor sum. On the 31-axis, the order filter at 3229 and the origin of that coordinate give no 3229 return; LTE at 31 gives its exact `q+1` valuation. On the 3229-axis, LTE determines the 3229 supply, but the 31 return can be positive even when `31∤q+1`: retain the order-5 and order-10 cases and their actual valuations. Across both axes no `α=9` case remains.

The [certified 1/8 reserve](Reserve8Proof.md) supplies the `D^(1/8)` term. Use the [frozen ordinary premiums](../DualKeyBreakthrough2400/Literature/Report.md) for census cutoffs only. The 31-axis excludes its high tail even with the internal-safe exponent `63/8`. For the 3229-axis the inherited loose `31^i≤31²·10·q` converts its high tail into a monotone bound as well. The possible internal-base gap consists only of finitely many exact odd multipliers: each is tested for divisibility into the rough block product `D`. No such multiplier survives. For the remainder, below the roughness threshold or after rejecting internal bases, the full Euler price is valid.

Both checkers rebuild each census, apply the exact canonical bans, certify all charged roots, and recompute disjoint supply-adjusted prices without charging the preliminary premium a second time. The [31-axis ledger](Axis31NineFactors.json) covers **2,293** exact candidates. The [3229-axis ledger](Axis3229NineFactors.json) covers **60**; 14 have a positive crossed return at 31. These are high-exponent cases, not subtractions from the linear grid. The [origin](Origin09Proof.md) and [doubly-positive region](Reserve8Proof.md) independently exclude the same exponent, so **exponent nine is excluded throughout the key**; this does not close the key or prove that both axes have no larger exponent.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/VerifyAxis31Nine.py
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/VerifyAxis3229Nine.py
```
