# Only height four can emit in the remaining q ≥ 10^23 tail

In the [small exterior zero-return, linear Euler emitter subcase](Proof.md), **if `q≥10^23`, then `h=4`**. This subdivides the tail by height; it does not exclude height four or improve the unconditional `q<2·10^25` cutoff in this subcase.

The [existing upper certificate](Band20.md) covers `q≥2·10^25`; the [height cap](Proof.md) gives `h≤38`. Height 2 cannot occur at `q≥10^23` because `σ(r²)≤Φ₃(10^8)<10^23`. The new [verifier](HeightSix.py) covers the remaining rectangle `10^23≤q<2·10^25`, `6≤h≤38`. It regenerates all actual-order possibilities using [cyclotomic stripping](StripBand.py), including orders of composite lengths, with no height-four scan. It strips a single factor `Φ_d` per possible order, uses the cofactor bound for that factor, and deduplicates `(r,h,q)` across the relaxation. The exact order property for a genuine `q>d` makes this covering even if relaxed composite remainder candidates are ambiguous.

| Emitter height | Scoped rows | Composite by witness | Large satellite | Smooth small satellites |
|---:|---:|---:|---:|---:|
| 6 | 283 | 143 | 134 | 6 |
| 10 | 3 | 2 | 1 | 0 |
| 36 | 1 | 1 | 0 | 0 |
| Total | 287 | 146 | 135 | 6 |

After stripping, a relaxed remainder can still be composite; consequently a lower endpoint changes the relaxed census. The table uses one stripping bound per `(h,d)` for the entire rectangle. There were no scoped rows for any other height at that bound. Every strong-test pass is excluded by the same disjoint pricing as the upper band: one proved large exterior prime from `(q+1)/2`, or full smooth Euler output priced after dropping the small premium. The [receipt](HeightSixLedger.json) has LF-normalized SHA-256 `64501b513e77b4e22d52b923d8df07211a3f05764da40092927890cb56a8c44b`.

The [published low-end linear grid](../../LinearWide/LowerShort.md) uses positive target valuations and a lower guard that forces an **internal** emitter. Its domain is different: neither that grid nor the `10^550` upper cutoff closes this external small-emitter origin.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/HeightSix.py
```
