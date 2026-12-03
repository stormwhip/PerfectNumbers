# Exact h6 anchor 2 / secondary exponent 40 excluded

The [cold replay](Anchor2X40CRT.py) starts from the original exact five-row state and reconstructs the paid emitter projection in [HighAnchor2.py](HighAnchor2.py). The nonlinear, named-Euler, internal-linear, named-emitter and fresh-emitter alternatives are empty. Thus any remaining linear Euler base must be supplied by an ordinary emitter dividing one of two disjoint peeled cyclotomic blocks.

For each block and exact ordinary-emitter return vector, merge the projection's admissible envelopes by keeping the smallest Euler lower endpoint `q₀`. This only enlarges the interval. With `Z` the block, `U` its paid budget, `H` the ordinary-emitter return mass, and `e` the exact even ordinary exponent, we have `r^e>2q₀H/3`, `r^e≤U/q₀`. Moreover for the actual `c=v_r(Z)`, `1≤c≤e`, both `r^c≤Z` and `r^(e−c)≤floor(U/(q₀Z))` must hold. Take the maximum of compatible upper caps over `c`, and use the smaller direct (`r`) or reciprocal (`Z/r`) representative progression for each full CRT class. A verified rough lower bound of 1,000,001 holds for both blocks by checking every possible prime divisor in their index progression below that threshold. The scan allows composite representatives, so no probable-prime test is needed to reject any class.

| Peeled block | Merged return vectors | Exponent boxes | Lifted CRT classes | Exact divisions | Unresolved / matching / guarded |
|---|---:|---:|---:|---:|---|
| `Φ7` | 516 | 10,245 | 1,912,498 | 7 | 0 / 0 / 0 |
| `Φ41` | 303 | 5,142 | 1,027,992 | 15 | 0 / 0 / 0 |

The [receipt](Anchor2X40CRT.json) records all residual arrays explicitly. The guard permits 4,000,000 classes per block and 64 divisions per class; hitting a guard or finding a divisor is not accepted as closure. The separate h6 anchor 2 / exponent 42 branch remains open.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/A/Anchor2X40CRT.py --check
```
