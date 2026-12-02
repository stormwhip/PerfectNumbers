# Complete height-four band from 1.6·10^25 to 1.8·10^25

In the [small exterior zero-return linear emitter subcase](Proof.md), **`q<1.6·10^25`**. The new certificate covers `1.6·10^25≤q<1.8·10^25`, disjoint from the [prior upper band](Band18.md); the [height subdivision](HeightSix.md) leaves only `h=4` throughout. No broader Euler origin is closed.

At `Q=1.6·10^25`, the exact cofactor cap `floor(Φ₅(floor((W/Q)^(1/4)))/Q)` is 49. The ramified prime 5 has multiplicity at most one by LTE, and the only unramified allowed prime at most 49 that is `1 mod 10` is 41. Neither `5·41` nor `41²` fits. Thus the entire cofactor list is `1,5,41`; in particular the monotone envelope for 41 is `q≤17511899107383722371277422`.

The [cold verifier](Band16.py) independently generates exact integer base windows for all three cofactors and checks full set equality of `(r,q,m)` with the segmented strip reconstruction. It covers all 1,991 scoped rows: 1,723 fail strong compositeness witnesses, and all 268 remaining rows fail exact ordinary-satellite pricing. One certified exterior prime `t>10^8` from `(q+1)/2` suffices in 256 cases; the remaining 12 use the full smooth Euler output after dropping the entire small premium. No cofactor owner is separately charged, and no Euler candidate is taken to be prime merely because it passes the strong test. The [exact ledger](Band16Ledger.json) is pinned at SHA-256 `f04aad446e1aa6552824ab15621a4843da28c4e989291b2b3cba8f553811c5db` after LF normalization.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/Band16.py
```
