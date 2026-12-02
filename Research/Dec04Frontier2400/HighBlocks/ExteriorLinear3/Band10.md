# Complete height-four band from 10^25 to 1.2·10^25

Under exactly the [small exterior zero-return linear emitter hypotheses](Proof.md), **`q<10^25`**. This certificate closes the disjoint interval `10^25≤q<1.2·10^25`. The [height subdivision](HeightSix.md) leaves only `h=4` there, and the [prior upper certificate](Band12.md) covers the upper endpoint and beyond. No broader origin is closed.

At `L=10^25`, the integer base bound `R=floor((W/L)^(1/4))` is 5,954,737. Thus the full-output cofactor `m=Φ₅(r)/q` satisfies `m≤floor(Φ₅(R)/L)=125`. The sole ramified factor 5 occurs at most once by LTE. The only allowed unramified primes at most 125, all `1 mod 10`, are 41, 61, 71 and 101. No product of two eligible factors fits. Since `r` is odd and `Φ₅(r)≡q≡1 mod4`, `m=71` is impossible. The complete list is `1,5,41,61,101`.

The [cold verifier](Band10.py) independently constructs monotone base windows for every cofactor and checks exact equality of its `(r,q,m)` set against the segmented strip reconstruction.

| Cofactor | Scoped rows | Strong-test passes |
|---:|---:|---:|
| 1 | 1,525 | 243 |
| 5 | 544 | 94 |
| 41 | 352 | 34 |
| 61 | 193 | 22 |
| 101 | 96 | 10 |
| Total | 2,710 | 403 |

Explicit strong compositeness witnesses exclude the other 2,307 rows. All 403 passes fail the exact disjoint budget: 389 by one proved exterior ordinary prime above `10^8` from `(q+1)/2`, 14 by its fully factored small output after dropping the small premium. In the latter group each forced owner is priced once at its exact net minimum. No separate cofactor owner is purchased. The [ledger](Band10Ledger.json) has LF-normalized SHA-256 `e2faa35f1a712b44dc69a0f1f9eccf0cfab0d0ef6b1489785eee9ca91c7a4d2f`.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/Band10.py
```
