# h60: whole fixed-Euler primary height 1

[Close60V1.py](Close60V1.py) reconstructs `19^30`, `T^12`, `130027^60`, and the compulsory Euler component `P^1`, with `P=854308671269`. The also compulsory `Q=28476955709` can have exactly the 19 heights `2,4,…,38`; the checker verifies this complete spectrum from the original state rather than assuming it. At `v_Q=2` it verifies `σ(Q²)=19·373·114425992166053993` exactly, then only pays owners from the recomputed unmet demand, yielding strict normalized lower-bound floor 2403. At `4,14,24,34` exact rational abundance is greater than 2, with `P` already the unique Euler prime. The other 14 exact ordinary heights use strict fixed-Euler pricing; their lower-bound floors are each at least 2489.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Close60V1.py --check
```

Combined with the [P10/P12 continuation](Close60V1012.md) and its verified ancestors, the exact primary complement in h60 is **`{2,4}`**. Neither even primary height nor the whole original second cell is claimed closed by this packet.
