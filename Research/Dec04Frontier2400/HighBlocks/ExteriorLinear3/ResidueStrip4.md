# Segmented height-four residue census; composite-length obstruction

Within the [small exterior zero-return emitter origin subcase](Proof.md), this is a census and a separate length exclusion, **not a new cutoff on `q`**.

The [segmented checker](ResidueStrip4.py) specializes [small-factor stripping](Band20.md) to `h=4`, so `σ(r^4)=Φ₅(r)`. For each potential factor `p` up to `M=⌊Φ₅(R₄)/Q⌋`, the restriction `p=5` or `p≡1 mod 10` is necessary. For `p=5` the only root is `r≡1 mod 5`. For a prime `p≡1 mod 10`, exponentiation by `(p−1)/5` finds a nonidentity fifth root `u`; `u,u²,u³,u⁴` are four distinct roots of the monic degree-four polynomial, so they exhaust the roots. A segment has independent exact prime-ownership flags from sieving base multiples of primes through `sqrt(R₄)`. Only the root progressions for `p` are visited, and all powers of `p` are removed. Thus a base is not tested by division against every eligible prime. Removing a factor does not change divisibility at any other prime.

In `10^24≤q<2·10^25`, there are **24,059** scoped height-four rows over 203 realized cofactors, and **7,253** strong-test passes. The SHA-256 of the ordered ASCII lines `r,q,cofactor\n` for these passes is `79c4bc897755ce888dfe75c714deb2aedabb5c43700b36730bc6623eaaab7a07`. The checker can stream these lines with `--print-survivors`; no ledger is necessary for the census. Strong-test passes need not be prime. The narrow interval `1.99·10^25≤q<2·10^25` gave identical lists of 91 scoped rows by direct division and by the segmented checker (with segment length 17,777).

Separately, the [composite-length check](Composite23.py) proves that **`h+1` must be prime for `q≥10^23`**. Of all composite lengths and divisor orders, only `(h,d)=(24,25)` has a joint monotone envelope reaching that endpoint. The exact geometric base window is `[15,16]`, which contains no prime. This proof does not depend on the height-four census or any satellite price.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/ResidueStrip4.py
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/Composite23.py
```
