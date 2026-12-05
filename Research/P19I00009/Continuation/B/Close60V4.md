# h60: whole primary height four

The [checker](Close60V4.py) starts in the original second cell, confirms `P=854308671269` and exact `v_P=4`, and proves that `Q=2381199103376877204150795161` is compulsory with its exact split `1,2,4,5,6,8,9,10,12,13,14`. Ten children are excluded by strict receiver pricing or exact compulsory-owner reserve. At `v_Q=2`, pairwise coprime anonymous carriers have indices 13 and 61. The four-target pricing excludes interior linear Euler, named/nonlinear Euler, the named exterior emitter and free exterior emitters, and projects 106,107 and 0 return pairs on the two carriers. The only nonempty carrier projection is exhausted in 798 lifted CRT steps, with no remaining divisor window.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Close60V4.py --check
```

This excludes the entire exact primary height 4. Combining it with the [prior P1 proof](Close60V1.md) and its independently checked ancestors leaves only **`v_P=2`** in h60. The whole original h60 second cell is still open.
