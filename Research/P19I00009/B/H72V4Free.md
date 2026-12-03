# h72 primary 4 / secondary 2: no genuinely free exterior emitter

Scope: original `h72`, exact `v_854308671269=4`, exact `v_2381199103376877204150795161=2`. [H72V4Free.py](H72V4Free.py) reuses the [authenticated fixed source](H72V4Child.md) and the exact three-target capacities `(11,71,3)`. Its new conclusion is only that an exterior unnamed linear Euler prime cannot have a genuinely free ordinary emitter (a prime outside the fixed rows and not dividing their unmet output `D`). The [named-emitter exclusion](H72V4Named.md) is distinct.

For a genuinely free emitter with input `W=r^e`, the product of `qW`, the full fixed input `X`, the full demand `D`, named owners' smallest even input top-ups, and each coprime anonymous block's independently necessary odd top-up is at most `10^2400`. Each term is prepaid in disjoint rows. The verifier reconstructs the exact peeled blocks and checks their product and coprimality before using their odd top-ups. Call the remaining cap on `qW` `U`. As `qH<3W/2` for emitter return `H`, this gives `2q²H<3U`. Independently the two normalized rows give `N>raw·2q²/(3M²H)`, where `M` is the exact Euler return and `raw` uses the ordinary rebate bank and named minima. The emitter's generic rebate is not recovered, so this only weakens the bound.

At the least Euler endpoint `q0=max(5,2M−1)`, the resulting necessary integer interval is computed by strict integer comparisons on the endpoints. All compatible powers of `T,S,854308671269` are located by binary search in the `S`-power slice, not by scanning any Euler candidate or CRT class. Of the **360** coordinates passing the individual Euler size/price caps, no compatible emitter-return pair survives. Thus the **genuinely free exterior role is excluded**. Exterior anonymous emitters dividing a fixed-demand block, and interior unnamed linear Euler, remain open. The child, primary height 4, and h72 are not closed.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V4Free.py
```
