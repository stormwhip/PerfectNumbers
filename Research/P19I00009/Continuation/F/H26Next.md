# Additional h26 whole-prefix exclusions

These are independent additions to the [31-height h26 cover](H26.md), not a whole-cell claim.

- At `P=854308671269` height 16, the [singleton checker](H26Sixteen.py) and [receipt](H26SixteenReceipt.json) verify the full `σ(P¹⁶)`, using two local ECPP certificates. Its largest mandatory owner has exact singleton height 2 (first raw unaffordability 7). Named/nonlinear bank floor 3043 and empty interior, named exterior, free exterior, and carrier roles close that only leaf.
- At height 20, the [conditioned verifier](H26Twenty.py) and [receipt](H26TwentyReceipt.json) derive seven unconditional support bans from a strict rational abundance comparison. With these applied to each possible emitting row, the named/nonlinear bank is strict and no interior, named exterior, or free exterior role remains. The sole nonempty anonymous carrier family is `Φ13(T)`, with 1250 order shapes and 672 CRT positions, all eliminated by exact integer checks. The composite remainder of `Φ21(P)` need not be factored.

The combined exact complement is `[2,6,8,18]`: 33 of 37 primary heights have been ruled out, and h26 remains open.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/F/H26Sixteen.py --check
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/F/H26Twenty.py --check
```
