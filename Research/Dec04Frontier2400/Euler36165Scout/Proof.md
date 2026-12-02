# Exact α165 and α161 arithmetic scout

Scope: `N≤10^2400`, canonical exact rows `(3,6),(1093,2),(398581,h),(q,α)` at `h=102,108`, with bans `7,11,13,19,31`. The [incoming composed cap](../Euler36169/CapIndependent165.json) bounds `α≤165` at these heights. This scout does not lower that cap.

The [exact census](Census.py) checks archived dependency hashes, reproduces empty 197 and 209 controls, and applies ordinary-price and Hensel-return bounds. The [full lists](Census.json) give:

| α | Height | Base cutoff | Admitted before scalar prices | Scalar | Historical q5 | Exact residual before new guard |
|---:|---:|---:|---:|---:|---:|---:|
|165|102|19355|245|153|0|92|
|165|108|4659|159|83|0|76|
|161|102|24811|3|1|0|2|
|161|108|5762|1|0|0|1|

At α165 the odd q5 output is coprime to all canonical bans and is `53941 mod 398581`, so the 398581-adic return is zero. Both height-specific historical upper bounds are non-exclusions: 165 is below the h102 cap 193 and equal to the h108 cap 165. At α161, q5 is excluded directly by the banned factors 7, 19, and 31. The α161 stock residual is exactly h102 q=1597/4789 and h108 q=1597, but these disjoint exact cases cannot bridge the still-open α165 layer.

## Independent α165 q5 pricing

The candidate forced factors come from `Φ166(5)` and are `167`, `4029666108840585686296627`, and `2560787702841639767474730913969`. Their residues modulo 5 are 2, 2, and 4 and their exact orders modulo 398581 are 30660, 79716, and 56940, respectively. Their ordinary even-exponent divisor sums thus supply neither target, so their squares may be charged separately. The [guard](GuardedQ5.py) checks divisibility in the exact forced output, deterministic or offline [ECPP primality](Q5Registry.json), and these orders by excluding every prime-divisor reduction. It checks the row tariff for actual deficits `(165,h−1)` and independently counts the possible odd representatives both by direct enumeration and by integer inclusive upper bounds. The resulting product has floor-log 2402 at h102 and 2503 at h108, compared strictly to `10^2400` in integers. Regrouping the three factors as `(5^83+1)/6` gives the same lower bound independently; at h102 it lies strictly between `416·10^2400` and `417·10^2400`. The [cold guard receipt](Q5Receipt.json) confirms both exact exclusions, leaving 91 h102 and 75 h108 stock residuals. This guard is not a stock V22 certificate.
