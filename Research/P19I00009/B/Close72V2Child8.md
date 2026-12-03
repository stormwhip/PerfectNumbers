# h72 primary 2: secondary height 8 closed

[Close72V2Child8.py](Close72V2Child8.py) independently replays the [exact placement partition](H72V2Child8Roles.md), then excludes its sole surviving role with [the carrier verifier](H72V2Child8Carrier.py).

Write `Z` for the peeled `Φ13(T)` block, `q` for the exterior Euler prime, `W=r^e` for the ordinary emitter input, and `H` for its return. For every one of the 2,294 matched return pairs the preceding budget implies `qW≤U`, while `qH<3W/2` forces `W>Z`. Since `r|Z` and `W>Z`, `e>v_r(Z)`, so `qrZ≤U`: the primary size budget contains the full `Z` and at least one extra `r`. The merged minimum necessary Euler endpoint per exact emitter return yields a conservative upper bound on `r` below `H` for all 141 merged returns. Thus only the least CRT representative per root tuple can occur.

Each active target is too large for a ramified exponent `e+1`; its order is odd, at least 3, divides its target prime minus one, and fits the emitter's input budget. Each order tuple bounds `e` below by its least common multiple minus one. The replay enumerates all lifted root tuples, pruning a partial CRT residue only when its least nonnegative representative already exceeds the size bound. There are 3,898 affordable order shapes and 140,526 CRT attempts, with zero complete in-range least residues, even before checking divisibility by `Z`.

**Secondary height 8 is excluded.** The result does not exclude primary height 2 or the whole h72 cell.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/Close72V2Child8.py
```
