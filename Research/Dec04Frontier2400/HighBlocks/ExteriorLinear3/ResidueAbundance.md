# A forbidden CRT class for the height-four cofactor-five emitter

Under the [small exterior zero-return emitter origin hypotheses](Proof.md), suppose `h=4` and `σ(r^4)=5q`. Then **`r≢32 mod 39`**. This exclusion does not need a `q+1` factorization or a net-price certificate, and does not change the [published cutoff](Band20.md).

The identity `5(q+1)=Φ₅(r)+5` gives the result from two constant-size screens. The roots of `Φ₅(r)+5` modulo 3 are 0 and 2; modulo 13 the unique root is 6. The CRT class `r≡32 mod39` satisfies both. Hence `3·13|(q+1)/2`. Those two distinct bases occur as ordinary components, so their exponents are at least 2. The separate ordinary owner 5 is forced by `σ(r^4)=5q`. These three bases are distinct from the two fixed bases, and none can be the large Euler prime.

Writing `I(t^a)=σ(t^a)/t^a`, multiplicativity and monotonicity in each exponent give the exact contradiction

```
I(N) ≥ I(31^268) I(3229^102) (13/9)(31/25)(183/169) > 501/250 > 2.
```

No ordinary input is charged twice. The [replay](ResidueAbundance.py) checks the root lists and inequality exactly, and certifies a concrete relaxed pair `(r,q)=(1542521,1132282038905548962025841)` that passes size, Euler residue, exteriority and bans but fails this CRT class. In particular the new filter removes at least one pair with both bases proved prime; it is not detecting only composites. The optional `--count` check applies it to the [existing height-four census](ResidueStrip4.md) in `10^24≤q<2·10^25` and removes 158 scoped pairs, including 44 strong-test passes across that interval. These counts do not prove that the other passes survive perfection, nor that any entire intervening band is closed.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/ResidueAbundance.py --count
```
