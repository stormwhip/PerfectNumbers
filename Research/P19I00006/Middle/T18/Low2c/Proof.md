# Exact 3739 axis inside `f=2`, `v40214467387=28`

Let `S=682621057`, `U=40214467387` and `Z=3739`. Under `19^18 || N`, `Q^18 || N`, `S^2 || N`, the odd fixed sigma quotient forces `U`. With `U^28 || N`, the updated quotient forces `Z`. The verified prime `Z` is `3 mod 4`, so its exponent is even. The strict raw size tail starts at `264`. After recomputing fixed-prime oversupply, abundancy and the exact lcm lower bound, its surviving exact exponents are the 65 even integers `2,4,...,130`.

[ReplayLow2c.py](ReplayLow2c.py) checks every promoted leaf with independent ordinary/optional-Euler forest recurrences, exact sigma/LCM arithmetic, proof of each named prime, and rational verification of any scoped bans. An exact fixed-prime output filter is activated only when the fixed sigma product has already supplied that valuation in full. The script reports precisely its `closed_v3739` values. The ten local exact leaves are `2,4,...,20`. The [sibling replay](../Low/JoinLow2.py) combines these with its independently checked exact `v3739=22,24,...,130` leaves. These disjoint sets comprise all 65 arithmetic-live exponents in this exact `v40214467387=28` cell. The [cold receipt](Receipt.jsonl) records the local replay only; the sibling replay checks the larger `f=2` join separately.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Middle/T18/Low2c/ReplayLow2c.py
```

For discovery, the missing fixed sigma block in `v3739=8` is `12476382363157611799 = 3032551 * 4114154176849`; both factors and their exact divisor relationships are independently replayed via the forest root checks. The `v3739=2` and `4` fixed sigma blocks are already completely named, so additional improvement requires downstream sigma factorization or an additional exact exponent axis.