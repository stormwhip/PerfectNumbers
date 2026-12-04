# h72 primary 4 / secondary 2: exterior carrier roles excluded

This is only the original h72 cell, `v_854308671269=4`, `v_2381199103376877204150795161=2`. [H72V4Carrier.py](H72V4Carrier.py) reuses the verified [authenticated three-target state and ordinary budgets](H72V4Free.md). After named and fixed prime powers are peeled, the replay exactly reconstructs two pairwise coprime pieces with indices `Φ13(T)` and `Φ73(130027)` and decimal floors 433 and 361. It verifies their exact product is the unnamed unmet demand. Consequently a compulsory anonymous ordinary emitter lies in exactly one piece, never two. The Euler prime is assumed exterior and consumes neither piece itself.

For each of the two roles, hold out the emitter's whole carrier block and its whole odd top-up, but retain the other block and independently required ordinary odd top-up in the input reserve. Named ordinary inputs and their top-ups are still paid. The resulting exact cap `qW≤U` combines with `qH<3W/2`, hence `2q²H<3U`; the independent normalized payment gives `N>raw·2q²/(3M²H)`. At the least Euler endpoint the two inequalities give a strict integer window for `H`. An exact binary search in the `130027`-power slice checks all compatible return powers without a factor, Euler or CRT scan. As before, the Euler prime alone fits under the cap retaining both blocks and both parity top-ups, and its single-row price also bounds its size.

Holding out **both** blocks as a deliberately weaker comparison leaves 1,039 Euler-coordinate/return pairs. Holding out **only the actual carrier** gives **zero pairs for either block**. Combined with the already verified [named emitter](H72V4Named.md) and [genuinely free emitter](H72V4Free.md) exclusions, **no exterior linear Euler role remains** in this exact child. Only unnamed interior linear Euler remains open. This is not exclusion of the child, primary height 4, or the whole h72 cell.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V4Carrier.py
```
