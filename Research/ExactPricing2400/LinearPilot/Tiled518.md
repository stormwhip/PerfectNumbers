# Large-Euler endpoint 518, without changing the 525 predecessor

For the same two-block (31,268) large-Euler scope as [the Q520 bridge](Dual520.md), suppose `q≥10^518`. This implies `q≥10^510`, so [the independent 190 mass](Mass190.py) applies: 527 source rows, 251 marked exterior ordinary satellites, 2,404,232 DFS nodes. Only actual ordinary input powers, disjoint from the compulsory blocks and the large Euler, are counted; these are **not** a separately stackable joint net premium. The [additional hints](Mass190Boost.json) are verified for primality, sigma divisibility and disjointness; the two true prime factors of `σ(1093^18)` are independently Pocklington certified.

[Tiled518.py](Tiled518.py) repeats both actual block censuses, each with its own roughness and its opposite block charged once, directly against the strict 525 predecessor. There are 12 resulting shapes and 11 new intervals. Each of the two difficult `c=13,19` new intervals is partitioned into four closed integer tiles; other new intervals remain single. Thus [17 tests](Scope190Q518.json) in total, not 17 independent shapes. Each tile is tested with a canonical two-list CRT join and exact final division; for `c=19` its full modulus-361 unit image requires the same proof as in [the Q520 bridge](Dual520.md). Splitting may change CRT density and primary trial counts and does not change the underlying interval union.

```
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/Mass190.py
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/Tiled518.py --workers 3 --compare Research/ExactPricing2400/LinearPilot/Scope190Q518.json
```

Both outputs and the predecessor proofs are required. A 518 coordinate consequence requires a full multiplier scan or a direct cut; neither positions nor endpoints are additive with earlier budgets. This does not close the root key.
