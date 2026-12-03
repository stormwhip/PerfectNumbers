# Paired exact-key research (baseline ee73fc8c, PR #33)

Only the canonical singleton shards `(19,30): P19_I00009` and `(31,268): P31_I00055` are in scope. The [frozen baseline counter](CheckBaseline.py) reports 3,039 closed / 33 open, 40 distinct open keys. Neither singleton is closed. No other key, global lower bound, or shard status changes here.

## Complete second cells of the first key

Start with the [pinned 118-cell complement](Root1930/Proof.md). The [local cold replay](Root1930/LeadCells/Check.py) rebuilds the exact input `19^30, T^f, S_f^h`, not a seed with guessed divisors or extra exclusions. A split on a forced prime in stock V22 covers all affordable exact heights with the monotone tail; a prime candidate must verify via deterministic 64-bit arithmetic or the offline ECPP registry. The output counts exclude open leaves. New trees at `(f,h)=(18,37),(18,84),(18,100)` give respectively 4,318, 4 and 34 closed leaves. In `h=37` the specified second pivot is itself the Euler prime; the other two cells do not fix the Euler prime. The 45-digit donor in `h=84` is independently ECPP-checked. None is credited against the separate `f=2` packet.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1930/LeadCells/Check.py
```

## Review note on the historical 536 candidate

The resident CRT group of modulus `b` had an incorrect wrap correction. Reducing its CRT sum by `b` does not subtract one from the key `y/a mod b`. With streaming modulus 2, resident moduli 3 and 5, all residues 1 and interval `[1,1]`, the old traversal misses the true candidate 1. The fix uses the canonical resident `y` and computes `y/a mod b` directly. Old native counts and producer receipts are not accepted. Rebuild, independent full c7 traversal, all 14 auxiliary intervals, fresh ordinary mass and predecessor comparisons must be distinguished from self-tests and coordinate-set arithmetic. See [prior endpoint](../ExactPricing2400/LinearPilot/Integer537.md). No origin or axis is closed merely by an upper bound.
