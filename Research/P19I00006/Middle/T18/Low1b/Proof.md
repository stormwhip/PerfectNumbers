# Low f=1 continuation for `v_7(N) >= 4`

These certificates apply only to the exact prefix `19^18 || N`, `Q^18 || N`, `S^1 || N`, so the Euler prime is already `S=682621057`; every other prime has even exponent. The fixed odd sigma quotient forces `7` and `U=103963`. This packet series also assumes `v_7(N)>=4`. It does not replace the separate `v_7=2` or `v_U=2` analyses.

The checker [ReplayLow1b.py](ReplayLow1b.py) constructs exact states, proves named prime labels, checks any bans by rational abundancy, and verifies strict `N>10^2400` under two forest recurrences. Saturated fixed rows are filtered only after checking that the fixed odd sigma product already supplies their complete exponent. The arithmetic domain is `v_U=2,4,...,154`, with a raw size tail from `310`. The checker derives it from compulsory divisibility of the odd sigma quotient and Euler parity, then recomputes exact-prefix oversupply, abundancy and size. The same computation is repeated at these nested pivots:

| Exact `v_U` | Forced prime | Arithmetic-live exponents | Raw size tail |
|---:|---:|---|---:|
| 4 | 3979363572241 | `2,4,...,60` | 122 |
| 6 | 1887831687491 | `2,4,...,60` | 122 |
| 52 | 5707787089 | `2,4,...,52` | 106 |

For `v_U=22` a direct forest supersedes its earlier partial nested split. A whole-cell claim for each of the three nested axes requires all of its arithmetic-live leaves.

Run from the worktree root:

```powershell
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Middle/T18/Low1b/ReplayLow1b.py
```

The final JSON receipt enumerates the excluded `v_U` cells. Earlier receipt lines enumerate the remaining exponents inside each nested axis. No packet here is counted as a whole `f=1` proof. Use `replay()` for a programmatic receipt or pass positional `e` values to the command to check just those cells. The full current scope is `v_U=4,6,8,10,12,14,16,18,20,22,24,28,30,36,40,42,46,52,58,60`; the separate `v_U=2` and higher-exponent coverage belongs to the other series.

For resumption, first factor `sigma(U^e)` after stripping every known fixed divisor and named root. A returned factor is only a discovery hint: `ReplayLow1b.py` verifies each promoted root and its exact divisibility without a network or factoring service. If the unconditioned forest stalls, split on a large proved root and compute the exact surviving even exponent domain. Use each minimum-forest witness to choose a few further sigma factorizations; this is more effective than repeatedly scanning the same unresolved composite. The 246-digit residue of `sigma(U^52)` need not be split for the e52 continuation; local ECM factors of smaller fixed sigma outputs in its nested branches are enough.
