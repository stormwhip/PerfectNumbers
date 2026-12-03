# Independent product-lift check on the final 22 Φ13 windows

[This verifier](H72V2Child2Phi13Square.py) reconstructs and digest-checks all 22 exact windows of the [carrier projector](H72V2Child2Phi13.md). Write their two progressions as `r = lo + m*x` and `Z/r = cl + m*y`, for `0≤x<n`, `0≤y<k`. The exact product equation implies `(lo*y + cl*x) ≡ (Z−lo*cl)/m (mod m)`. The first coefficient is invertible, so `y ≡ a*x+b (mod m)` with canonical `y<k≤m`.

For each `x`, the indicator for that condition is `floor((a*x+b)/m) − floor((a*x+b−k)/m)`. Euclidean descent sums these exactly without enumerating an interval. All **22** counts are zero in the [receipt](H72V2Child2Phi13SquareReceipt.json), so no divisor pair is possible. This check uses the same preceding window projection but an independently written floor-sum routine. The routine was also compared with direct summation on 76,176 signed test inputs.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V2Child2Phi13Square.py --check
```
