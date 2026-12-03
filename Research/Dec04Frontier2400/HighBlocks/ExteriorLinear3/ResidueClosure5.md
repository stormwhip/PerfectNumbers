# Additional disjoint CRT exclusions in the cofactor-five family

Assume the [small exterior zero-return emitter origin scope](Proof.md), `h=4` and `Φ₅(r)=5q`. In addition to the [old class modulo 39](ResidueAbundance.md), exclude **`r≡53 mod 69`**. Also exclude the classes specified by `r≡2 mod3`, `r≡19 mod37`, and any one of the following root conditions:

| Modulus | Residues |
|---:|---|
| 59 | 18, 27 |
| 61 | 7 |
| 67 | 41 |
| 71 | 8, 49 |
| 79 | 35 |

Indeed the emitter forces 5. If 3 is present then its ordinary exponent cannot be 2: `σ(3²)=13` would force 13, and the two fixed powers with `3²,5²,13²` already have abundancy greater than 2. The exponent cannot be 4 either, because `11|σ(3⁴)`. Thus **any occurrence of 3 forces an exponent of at least 6**, even if only one factor of 3 is required by `q+1`. On the Euler-output side, `r≡2 mod3` forces 3, while `r≡7 mod23` forces 23. Exponent 2 at 23 emits banned 7, so the ordinary exponent there is at least 4. The fixed two powers and `3⁶,5²,23⁴` have abundancy greater than `2009/1000`. This gives the class modulo 69 without factoring `q+1`.

Likewise `r≡19 mod37` forces 37, whose exponents 2 and 4 emit banned primes 7 and 11 respectively. Thus `3⁶,5²,37⁶` and any one of the five listed extra prime squares have abundancy above 2 together with the fixed powers. The [arithmetic replay](ResidueClosure5.py) verifies all roots of `Φ₅(r)+5` for the named primes, the exponent gaps, and all six exact rational comparisons. It uses no satellite factorization or pricing ledger.

For the optional count, first remove the old class, then take the modulo-69 class, then the first applicable row of the table in ascending order. This makes the removals disjoint. In the [height-four census](ResidueStrip4.md) for `10^24≤q<2·10^25`, the new filter removes 95 scoped rows and 27 strong-test passes: 89/26 from modulo 69 and 6/1 from the table. These figures are a diagnostic, not a lower cutoff on `q`.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/ResidueClosure5.py
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/ResidueClosure5.py --count
```
