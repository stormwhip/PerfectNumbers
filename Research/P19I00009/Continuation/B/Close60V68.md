# h60: whole mandatory primary heights 6 and 8

The [whole-primary checker](Close60V68.py) verifies the [five prior mixed-owner cuts](Mixed60.md), then discharges the two secondary-exponent-2 leaves, without replaying the full continuation. The original scope is `(12,60)`, exact outer key `(19,30)`, cutoff `10^2400`, primary compulsory owner `P=854308671269`.

For both last leaves, price only `(T,S,P)`; the large secondary owner is still fixed and paid in the arithmetic. Named or nonlinear Euler is excluded strictly, as is interior linear Euler. The exterior mass reserve uses the independent odd top-up of every disjoint peeled carrier. In the `v_P=8` leaf, the sharpened price and mass windows are already empty for all three exterior emitter roles. In the `v_P=6` leaf, the named and free roles are empty; the compulsory carrier roles at indices `13,61,3` have 192,125, 11,562, and 0 projected pairs, respectively. The tightened return/size constraints reduce these to 888, 300, and 0 tested CRT steps, with no remaining divisor window. No complete factorization of the secondary output is needed.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Close60V68.py --check
```

The entire primary heights **6 and 8** are excluded. Against the separately checked [first](Mid.py) and [second](MidNext.py) h60 packets, the exact primary complement is **`{1,2,4,10,12}`**. There is no whole second-cell or shard closure.
