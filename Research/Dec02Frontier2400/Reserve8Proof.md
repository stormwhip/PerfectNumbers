# `(31,268)`: exact 1/8 rough-block reserve

The [frozen capacity verifier](../GeminiMorning2400/Key31x268/Verify31x268.py) already implements the parameterized capacity inequalities, exact weighted residue classes and two-sided affine box search. Feeding it `f=8` now completes all 126,454 queries (446,716 direct checks; 26,041 affine windows; 1,182,973,909 affine boxes and 19,509,691,773 affine trials). Every tested window returned with no unresolved branch. The replay uses the original integer predicates, not a speed estimate, approximate logarithms, or a learned predictor.

With the stronger reserve, the [receipt](Reserve8Coverage.json) leaves only `(1,1),(2,1),(3,1)` at Euler exponent 5 and `(1,1)` at 9 in the double-positive region, versus `7+1+1` at exponents `5,9,13` for the frozen `1/9` layer. No double-positive `α≥13` remains. The 31-axis still allows `h=1..7` for exponent 5 and `h=1..9` for exponent 9; the 3229-axis still allows `h=1..3` for both. These are high-exponent conditions, not further subtractions from the overall linear-Euler residual grid. The generic large-origin estimate likewise does not supersede the sharper, separate [origin cap of 37](Origin61Proof.md).

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/VerifyReserve8.py --workers 5
```

On the overnight machine, the capacity pass took about 4 hours 18 minutes with five workers. `--consequences-only` verifies the axis, origin estimate and high-exponent grid conditional on that completed capacity lemma; it deliberately does not replay the capacity work.

## Exact residual exponent 9

The [residual verifier](VerifyReserve8Nine.py) rederives the only surviving coordinate `(1,1)`. The inherited net tax excludes all `q>10^8`; exhaustive odd multiplier, ban and deterministic prime checks then leave only `q=21821581`. It lies below both rough blocks. Four ordinary output primes, chosen outside the already charged rows, give a strict floor of **2415** without charging the tax a second time. Thus no doubly positive Euler exponent `α≥9` remains; the three exponent-5 coordinates are not affected.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/VerifyReserve8Nine.py
```
