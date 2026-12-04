# h72 primary height two: secondary 2 role-only cut

[H72V2Child2.py](H72V2Child2.py) regenerates the [compulsory split](H72V2Split.md) at `Q=40043070799` and fixes its exponent at 2. The [source discovery](https://factordb.com/index.php?id=1100000001058468731) is not required to replay: deterministic 64-bit checks establish the primality of `3, 7, 21621577, 3531409562053`, and their product is checked against the entire exact `σ(Q²)`. The recomputed demand valuations are `(1,2,1,1)`.

The direct mass reserve has decimal floor 1795. Exact three-target price bounds have decimal floors 2594 and 2196. The former excludes named/nonlinear Euler, but the latter is insufficient at the `10^2400` cap. Unnamed linear Euler remains open; no secondary height or whole h72 cell is excluded.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V2Child2.py
```
