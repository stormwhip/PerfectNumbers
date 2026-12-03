# f18.h28: bounded anonymous exterior projection

This treats only unnamed exterior linear Euler, after the [factor and role proof](H28Price.md) excludes every named emitter. The sole anonymous compulsory block `Z` is the peeled `Φ19(T)`. An anonymous emitter whose base does not divide `Z` must pay all of `Z` separately, plus an exact lower bound on a parity supplement when `Z` is nonsquare. The [checker](H28Exterior.py) separately exhausts this disjoint-emitter input bound and the case in which the emitter base divides `Z`. For each possible emitter return `H`, the input bound on `qW`, the strict inequality `qH<3W/2`, and the independent joint price give two simultaneous integral ceilings on `q`. The union retains only actual odd multiplier endpoints for each role.

From the matched 237-pair solo-price envelope, the projection excludes **68** and proves that any remaining emitter base divides `Z`, hence is `1 mod 38`. Every short complete window of width at most 512 is then tested. Fermat failures only exclude composites; each passing candidate is checked via all affordable primitive multiplicative orders and exact bounded lifts in the emitter residue class. Long lifts are retained unresolved. Of eight short windows, **seven** close, leaving **162** pairs in the [exact complement](H28ExteriorReceipt.json), including `(5,18)` from the short scan. The exterior alternative as a whole and the original cell remain open. This packet does not modify or count [interior exclusions](H28Interior.md).

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/H28Exterior.py --check
```
