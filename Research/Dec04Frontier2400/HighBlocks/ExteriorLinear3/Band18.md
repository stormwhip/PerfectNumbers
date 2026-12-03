# Complete height-four upper band starting at 1.8·10^25

In the [small exterior zero-return linear emitter subcase](Proof.md), **`q<1.8·10^25`**. The new certificate covers `1.8·10^25≤q<2·10^25`, disjoint from the [previous upper certificate](Band20.md). The [height subdivision](HeightSix.md) leaves only `h=4` throughout the new interval. No broader Euler origin or key is claimed closed.

With `L=1.8·10^25` and `R=floor((W/L)^(1/4))`, the cofactor satisfies `m=Φ₅(r)/q≤floor(Φ₅(R)/L)<41`. The only allowed possibilities are 1 and 5: LTE permits 5 at most once, and every other factor is `1 mod 10`, the first allowed prime being 41 after excluding banned 11 and fixed-target return at 31. Since a genuine `q>5`, the test `5|Φ₅(r)` also determines which cofactor is possible. The [cold replay](Band18.py) independently bisects the output and joint size bounds for each of these two cofactors and checks every prime base in the resulting windows. All 1,822 scoped rows matched the earlier segmented residue reconstruction exactly.

Of these rows, 1,644 fail by explicit compositeness witnesses. The remaining 178 are all excluded by exact disjoint prices: 175 by one large exterior prime from `(q+1)/2`, and three by charging its fully factored small ordinary owners after dropping the whole small premium. Large satellite primality uses the deterministic 64-bit theorem or recursive Pocklington; the Euler candidates passing strong tests are not taken as proved primes. The [pinned ledger](Band18Ledger.json) needs only one large prime divisor per large-satellite row, not a complete factorization of the Euler output. Its LF-normalized SHA-256 is `4f2152e244be28c68d27880d3b071378f279e34022502b72c867e05cd1d4c76c`.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/Band18.py
```
