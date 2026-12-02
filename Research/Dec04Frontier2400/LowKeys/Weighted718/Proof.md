# Three same-forest multi-target checks under `(7,18)`

The [checker](Check.py) replays the frozen 44-value first-axis history (32 excluded, 12 open). It evaluates only the top three still-open exact first exponents ranked by bare size, `58,46,42`, at the forced prime `4534166740403`. Each [fixed forest](Forests.json) has 252 owner edges, and all labels are deterministically certified below `2^64`. Two integer implementations must agree on the ordinary/Euler-aware baseline. The comparison then uses the [existing reduced-cost pricing kernel](../../../ExactPricing2400/Pricing.py) with exact fixed targets `7` and `4534166740403`; the forest does not change between trials.

| First exponent | Integer forest floor | Best exact log₁₀ gain, rounded | Remaining log₁₀ gap to cap, rounded |
|---:|---:|---:|---:|
| 58 | 1503 | +1.672098 | 895.273559 |
| 46 | 1240 | 0 | 1159.640132 |
| 42 | 1151 | +1.770852 | 1246.850237 |

The best gains are from mod-8 completion with banned-prime characters, **not** from simultaneous target fees. The larger tested flow pair does not fit the exterior budget; two smaller pairs fit. At the same discounted exterior coefficient, these pairs give positive differences over their zero-flow controls (at most 0.251077 log₁₀ units), but neither beats the full-budget character-only score. The [receipt](Receipt.json) encloses all comparisons in exact integer millionths. This is a comparison on three selected forests, not a comparison to global historical maxima. In particular no progress is claimed on the separate prior Euler-window restriction at 58.

```sh
python -I -S -B Research/Dec04Frontier2400/LowKeys/Weighted718/Check.py
```

No first fiber, key, or shard closes, and no other scope is modified.
