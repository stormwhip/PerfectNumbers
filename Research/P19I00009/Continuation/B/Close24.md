# Whole secondary cell `(f,h)=(12,24)`

The exact seed `19^30·T^12·130027^24` has no completion with `N ≤ 10^2400`. Run `python -I -S -B -X int_max_str_digits=0 Close24.py --check`. The last JSON must match the [cold receipt](Close24Receipt.json). No previous h24 cuts are assumed.

The [checker](Close24.py) authenticates the complete `Φ₅(130027)` and `Φ₂₅(130027)` products using [the exact h24 branch code](H24Joint.py) and [the root ECPP chain](H24RootPrime.json). The 91-digit factor `A` appears to valuation one in the residual demand, is `3 mod 4`, and has exact exponent set `[2,4,6]`. The A⁴ and A⁶ cases have zero exterior pair counts and strict rational lower-bound floors 2741 and 3309.

For A² the entire `σ(A²)` product is independently authenticated using [the secondary ECPP chains](H24SecondaryPrimes.json). Its 145-digit prime `D` has demand valuation one and exact exponent set `[2]`. Under D², targets `(T,S,D)` yield decimal floor 2644, zero free, named and interior roles, and carrier pair counts `[120,0]` with no remaining windows. Thus the secondary branch and initial three-height spectrum are both exhausted.
