# Complete height-four band from 1.2·10^25 to 1.4·10^25

In the [small exterior zero-return linear emitter subcase](Proof.md), **`q<1.2·10^25`**. The new certificate closes `1.2·10^25≤q<1.4·10^25`, disjoint from the [prior upper band](Band14.md). The [height subdivision](HeightSix.md) leaves only `h=4` in this interval. No broader origin or key is closed.

At the lower endpoint the full-output cofactor cap is exactly 87. The unramified allowed primes at most 87 are 41, 61 and 71, and ramified 5 may appear only once by LTE. No product of two eligible factors fits the cap. Since `Φ₅(r)≡q≡1 mod4` for odd `r`, cofactor 71 is impossible; the complete list is `1,5,41,61`.

The [cold replay](Band12.py) independently bisects exact base windows and verifies complete set equality with the segmented strip reconstruction:

| Cofactor | Scoped rows | Strong-test passes |
|---:|---:|---:|
| 1 | 1,462 | 212 |
| 5 | 517 | 74 |
| 41 | 294 | 52 |
| 61 | 153 | 24 |
| Total | 2,426 | 362 |

The other 2,064 rows fail explicit strong compositeness witnesses. Exact ordinary-satellite prices exclude every pass: 348 by one certified exterior prime from `(q+1)/2`, and 14 by its complete smooth factorization after dropping the small premium. No separately forced cofactor owner is charged. The [ledger](Band12Ledger.json) has LF-normalized SHA-256 `e9914ad79effc35b601d28bd7a8511c5dfbc0c3a29219fdd79d11194ec129dc4`.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/Band12.py
```
