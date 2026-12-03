# No-q-scan h48 emitter masks

This is a necessary-condition projection for the six independently surviving exterior Euler coordinates, not a new finite search or a closure. It uses the [10-billion cyclotomic parity windows](Exterior48Cyclo10BReceipt.json) and the [anonymous reserve](ReserveMethod.md). The checker repeats large-block confinement from the reserve premise. It proves that the peeled `Φ19(T)` is prime-factor rough above `10^7` by checking all possible divisors 1 mod 38 below `10^7`. This is ordinary divisibility, separate from the non-square parity bound.

For an actual prime Euler `q=2M m−1`, write `W=r^e`, with `e` even, for its unique ordinary emitter. Let `H` be that row's exact `T,S` return. Then:

- `H | Y/M`; the paid input reserve gives `q W ≤ U`, while `qH < 3W/2` and the independent joint-price inequality give lower and upper bounds on `H` at the left endpoint of the Euler window.
- For each proposed `e`, the exact integer root of `U/q0` bounds `r`; its lower endpoint is bounded by `r^e > 2q0 H/3`. A positive return at `T` or `S` requires a nontrivial order dividing `e+1` and the target minus one. All targets exceed the full affordable exponent range, so there is no ramified order-one contribution.
- The order `d=ord_q(r)>1` also divides `e+1`, is odd, and implies `q | Φ_d(r)`. Every complex root of this polynomial has absolute value one, hence `q≤(r+1)^φ(d)`. The checker also rejects a proposed `d` if no odd multiplier in the given window solves `M m=1 (mod d)`. No `q` is individually tested.
- The remaining congruences have the same right side 1. If an admitted modulus is a multiple of another admitted modulus, its congruence is already contained in the smaller one. Drop the redundant modulus to obtain the masks below.

| Coordinates | Necessary mask for `M m−1` |
|---|---|
| `(5,41),(6,33),(7,25)` | divisible by some one of `3,5,7,11,19,31,61` |
| `(8,16),(9,8),(10,0)` | divisible by some one of `3,19,31` |

For the second group this rejects roughly 61% of the odd multipliers over a complete modulus cycle, before any Fermat or subgroup test. Small-prime wheel effects may change that proportion of actual Fermat inputs. For the first group, the filtering gain is smaller. Direct global enumeration of `r` from the `T,S` Hensel classes is still unattractive: even with the usable CRT residue `r=1 mod38`, the unfiltered candidate-count upper bounds have orders `10^20`–`10^22`. These are cost estimates, not lower bounds or viable prime counts. The receipt records `H` shapes and affordable exponent summaries. No stock GMP kernel is altered.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/Emitter48Plan.py --check --masks
```

The [plan script](Emitter48Plan.py) also exports `necessary_masks()` for an opt-in consumer. It recomputes the masks and does not consume a producer's heuristic assertion. Apply only within the matched priced windows and only to the six stated coordinates.
