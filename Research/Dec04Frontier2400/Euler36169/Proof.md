# Exact α169 census at the canonical (3,6) heights

Scope: `N≤10^2400`, exact rows `(3,6),(1093,2),(398581,h),(q,169)` and canonical bans `7,11,13,19,31`. The [incoming cap](../Euler36173/CapIndependent169.json) gives `α≤169` at `h=102,108`; this arithmetic census does not lower that cap.

| Height | Euler-base cutoff | Admitted before scalar prices | Scalar closure | Historical q=5 closure | Exact residual |
|---:|---:|---:|---:|---:|---|
| 102 | 15280 | 15 | 10 | 0 | 397, 661, 1321, 2377, 3169 |
| 108 | 3806 | 9 | 5 | 0 | 397, 661, 1321, 2377 |

The [arithmetic](Census.py) applies exact integer ordinary-price and Hensel-return tests, checks archived dependency hashes, and reproduces empty 197 and 209 controls. The [census output](Census.json) lists scalar and residual bases. Seven residual `(h,q)` coordinates have nearby-layer discovery templates; the new coordinates are `(102,3169)` and `(108,2377)`. Only these nine exact seeds were searched; the earlier templates supplied discovery hints, not recycled proof certificates. The [strict stock replay](Replay.py) requires every residual coordinate and rejects any certificate outside the census. The [cold stock receipt](Receipt.jsonl) verifies all nine cells (five at h102 and four at h108), with seven `joint-cyclo` and two `price` single terminals. The [cap bridge](ComposeCap.py) passed cold in 69.783 seconds, replaying this layer and pinning the incoming receipt by normalized SHA-256 and exact scope. It published [conditional `α≤165` at both heights](CapIndependent165.json). The inherited full replay remains opt-in via `--full` and was not duplicated here.

For `q=5`, the length 170 is divisible by 5 and forces `Φ5(5)=781=11·71` into the odd part of the output. The canonical ban on 11 therefore excludes q=5 at both heights without relying on a historical cap, factor discovery, or return pricing. The exact odd output `(5^170−1)/8` is also `232399 mod 398581`, so its 398581-adic return is zero.
