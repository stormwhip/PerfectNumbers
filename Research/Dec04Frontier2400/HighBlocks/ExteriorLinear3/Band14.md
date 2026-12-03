# Complete height-four band from 1.4·10^25 to 1.6·10^25

In the [small exterior zero-return linear emitter subcase](Proof.md), **`q<1.4·10^25`**. The new certificate closes `1.4·10^25≤q<1.6·10^25`, disjoint from the [prior upper band](Band16.md); the [height subdivision](HeightSix.md) leaves only `h=4` here. No broader origin or key is closed.

At the lower endpoint `Q=1.4·10^25`, let `R=floor((W/Q)^(1/4))=5474325`. The cofactor `m=Φ₅(r)/q` satisfies `m≤floor(Φ₅(R)/Q)=64`. The only permitted unramified primes at most 64 are 41 and 61: they must be `1 mod10` and neither banned nor fixed. The ramified prime 5 has multiplicity at most one by LTE. No product of two of these permitted factors fits the bound, so the complete list is `1,5,41,61`.

The [cold replay](Band14.py) independently generates the base window for each cofactor by monotone integer bisection and checks exact set equality of `(r,q,m)` with the segmented strip reconstruction. The breakdown is:

| Cofactor | Scoped rows | Strong-test passes |
|---:|---:|---:|
| 1 | 1,359 | 201 |
| 5 | 476 | 80 |
| 41 | 315 | 42 |
| 61 | 30 | 4 |
| Total | 2,180 | 327 |

The other 1,853 rows fail by explicit compositeness witnesses. Every strong-test pass is excluded by exact ordinary-satellite pricing: 318 by one certified exterior prime above `10^8` from `(q+1)/2`, and nine by its complete smooth factorization with the entire small premium dropped before pricing the forced owners. No cofactor owner is separately charged. Strong-test passes are not claimed prime; certified satellite primes use deterministic 64-bit primality or recursive Pocklington. The [ledger](Band14Ledger.json) has LF-normalized SHA-256 `0ae430edd1cf1db8e7383993e6b537b8f119fc4360947e3986dfee39025457fb`.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/Band14.py
```
