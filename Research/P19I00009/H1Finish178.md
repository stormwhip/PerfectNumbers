# Exact exponent refinement on the remaining labels at height 178

[The verifier](H1Finish178.py) binds the 19 surviving least-extra-prime labels at `v3=178` from the [variable-height screen](H1Top178.md). It exhausts their affordable even exponents and applies the independent [coupled fixed-receiver test](H1Top192.md) to each surviving exact pair. No other positive height is consumed or subtracted.

The [receipt](H1Finish178Receipt.json) checks **3,763** exact exponents, leaving 112 before the coupled test and **12 exact pairs on nine labels** afterward. The ten fully excluded labels are recorded individually. The total bounded-label complement decreases from 62,588 to **62,578**; height 178 and the parent cell both remain open.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H1Finish178.py --check
```
