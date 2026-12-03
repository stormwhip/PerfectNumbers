# Exact α173 census at canonical (3,6) heights 102 and 108

Scope: `N≤10^2400`, exact rows `(3,6),(1093,2),(398581,h),(q,173)` and canonical bans `7,11,13,19,31`. The [incoming cap](../Euler36177/CapIndependent173.json) bounds `α≤173` at the two heights, but this census alone does not lower that cap.

| Height | Euler-base cutoff | Admitted before scalar prices | Scalar closure | Historical q=5 closure | Exact residual |
|---:|---:|---:|---:|---:|---|
| 102 | 12197 | 14 | 8 | 0 | 421, 1009, 1597, 2017, 2437, 2689 |
| 108 | 3138 | 10 | 5 | 0 | 421, 1009, 1597, 2017, 2437 |

The [arithmetical census](Census.py) uses integer ordinary prices and the inherited Hensel return, checks archived dependency hashes, and reproduces empty 197 and 209 controls. Its [exact output](Census.json) records the scalar and residual base lists. The size cutoff is not itself a list of feasible bases.

At `q=5` the length 174 is divisible by 3 and 6, so the odd part of `σ(5^173)` contains the odd factors `Φ3(5)=31` and `Φ6(5)=21`, both incompatible with canonical bans. The exact odd part is divisible by 7 and 31 (not removed by division by 2). Therefore q=5 is absent at both heights for this exponent, independently of either historical cap or an earlier q5 tariff argument.

Nine of the eleven exact residual `(h,q)` coordinates match the [α177 stock scope](../Euler36177/ReceiptExceptQ5.jsonl) and can reuse discovery templates, but not certificates. The two new height/base pairs are `(102,2689)` and `(108,2437)`. The [strict stock replay](Replay.py) cold-verified all 11 independent exact α173 certificates in 86.221 seconds. The [stock receipt](Receipt.jsonl) records nine `joint-cyclo` and two `price` terminals and zero residual at both heights. The [composition](ComposeCap.py) cold-verifies this new layer and pins the inherited cap by exact scope and SHA-256; `--full` optionally cold-replays the inherited chain as well. The default bridge passed in 85.978 seconds and published the [conditional `α≤169` cap at both heights](CapIndependent169.json); this does not resolve either whole height branch or the key.
