# Whole second cell `(f,h)=(12,12)`

At `N ≤ 10^2400`, no completion contains the exact seed `19^30·T^12·130027^12`. Neither the broader `f=12` fiber nor adjacent second cells are counted here.

Use `python -I -S -B -X int_max_str_digits=0 Close12.py --check`. The [checker](Close12.py) independently checks the final subaxis and cold replays the eleven required prior checkers against their exact last-JSON receipts. A verifier which already cold checked the eleven prerequisites may instead run `Close12.py --last`; that receipt is intentionally typed as final nested scope, not a whole-cell assertion.

The fixed sigma factorization of `130027^12` gives a compulsory `A=323382274313407144048000796065811867181823`, of valuation one and `3 mod 4`; its exact exponent spectrum is `[2,4,6,8,10,12,14,16]`. The [upper checker](Part12Upper.py) covers the five highest heights (A¹⁶ by reserve just above the cap). A² closes via the exact D `[2,4,6,8]`, a four-height Y split under D², and a 23-height P split under D⁴. A⁶ closes via the exact K `[1,2,4,5,6,8,9,10,12,13,14]`, including two compulsory nested L splits.

On A⁴ the exact J spectrum is all even heights from 2 through 20. Its high complement, J⁶ and J⁴ close separately. In the final J² state, `N=6613315088549458614727082179` has the eight even heights from 2 to 16. N⁶ uses five receivers, 220563 pairs, 27504 CRT shapes and no survivors, while N⁸ has zero pairs. N⁴ uses the complete U `[1,2,4,5]` split, including a fixed-Euler price floor of 2671 at U¹. N² uses exact M `[2,4,6,8,10,12,14]`; M² has six exact O heights, all excluded independently by [Cut12M2.py](Cut12M2.py). M⁶ has zero surviving roles with targets `(T,S,A,M)`.

All comparisons are rational against the exact bound; decimal floors just describe the estimates. A timeout, incomplete window, or unauthenticated cofactor is never a proof of exclusion.
