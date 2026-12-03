# Verified residual of `(7,24):66:2`

The [cold checker](Check.py) replays [Novel's immutable `f=66` packet](../Novel/Split66.json) and confirms that `v_1081537858538993882401847=2` is its only open second value. Within that exact child, the certified forced prime `595311860829152636957` has direct domain `{1,2,4,5,6,8,9,10,12,13}` and bare tail 27. The [standalone packet](Third66.json) closes `{5,8,9,10,12,13}` by exact forest bounds with base-10 floors 2402–2510.

A separate [deeper packet](E1.json) splits the still-open third exponent `1` on certified forced prime `99218643471525439493`. Its exact domain is `{2,4,6,10,12}`, bare tail 26. Four leaves `{2,4,6,10}` close with floors 2401, 2402, 2407, and 2421 across the set; exponent `12` remains open. The attained exploratory floor 2390 for that branch is a bound from one search control, not a claim that better methods cannot close it. No comparable improvement from the f72-style minimum-abundance control was found there (the selected forced small-prime product is below 2).

Thus the residual consists of third exponents `{2,4,6}` and the single fourth exponent `12` under third exponent `1`. There is **no new complete first fiber, key, or shard**, and no overlap with the six exact leaves counted at depth three. Every accepted forest recomputes both integer bounds and checks embedded ECPP chains. All inputs and exact accepted leaves are bound in the [pinned receipt](Receipt.json).

```sh
python -I -S -B Research/Dec04Frontier2400/Root724/Deep66/Check.py
python -I -S -B Research/Dec04Frontier2400/Root724/Deep66/Tests.py -v
```
