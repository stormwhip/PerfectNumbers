# h72 primary 2 / secondary 8: only the Φ13(T) exterior carrier remains

[H72V2Child8Roles.py](H72V2Child8Roles.py) reuses the [authenticated height-eight output](H72V2Child8.md). It independently verifies the complete [factorization of Φ3(Q)](H72V2Child2.md), its exact divisibility into the height-eight output, and the extra known prime's participation in the fixed demand. Thus exactly three pairwise coprime blocks remain in the unnamed demand: `Φ13(T)`, `Φ73(130027)`, and the peeled `Φ9(Q)`. For `Φ9`, an unramified prime has order 9 and hence is 1 modulo 9; the only ramified prime 3 fails Euler parity.

The strict three-target price removes named and nonlinear Euler; among the unnamed linear cases the named exterior emitter leaves zero coordinates, the genuinely free exterior emitter leaves no pairs after 608 initial Euler coordinates, and all three interior blocks leave zero windows after 1,284 price coordinates per block. Paying the other two blocks in the exterior carrier budget excludes the `Φ73` and `Φ9` emitters completely.

The **only unresolved role** is an unnamed linear exterior Euler prime supplied by an ordinary prime in the peeled `Φ13(T)` block. This placement leaves **2,294** return pairs at **72** Euler coordinates and **141** merged emitter returns. All 2,294 pairs satisfy the existing single-representative test. The hash of the ordered remaining Euler-coordinate list is `ae954515b3912c187768c6fa928af32ab35d7e6290a9ddd08bcfb42a8d105a54`. These are necessary-condition survivors, not witnessed solutions. Neither secondary height 8, primary height 2, nor h72 is closed here.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V2Child8Roles.py
```

Add `--windows` to emit the exact remaining coordinate list.
