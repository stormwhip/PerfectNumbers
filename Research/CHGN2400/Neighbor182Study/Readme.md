# h182 exact nonlinear lane; h182/h174 bottleneck measurements

**No exact height is closed.** For the exact `(19,46).q10.f16.h182` seed at `N ≤ 10^2400`, the [nonlinear receipt](Nonlinear182.py) reconstructs the prime-certified seed and excludes every nonlinear Euler case. It checks 1,153 lifted roots, 16 internal windows, 34,352 direct/complement probes, zero raw nonlinear exterior candidates, and two remaining intervals with the [pinned centered witness](Nonlinear182.json.gz). Each uses one dimension-three window; the cold standard-library check took about 4.8 seconds. The h182 linear exterior and interior remain unproved.

## h182 exterior threshold

The [exact budget comparison](PriceGap.py) gives 3,662,354,606,381,362,346,330 raw linear exterior terms, at depths 117 through 99. Holding all other current bounds fixed, the independently certified ordinary square-completion premium would need an additional multiplicative gain of **3,706,262,913,248,447,004,051,800** to make all raw windows empty. Depth 99 is the tightest; the depth with the largest term count is 101. The extra multiplier may not be charged if its support is already priced. For example, on a block currently priced at 200,001, one newly proved mandatory odd-valuation prime must replace that old price, not multiply it.

The primary 272-bit target `5284152176857789149025639141509422879157026349918193094415193838259547412834660401` comes from `Φ61(23)`. Earlier roughness evidence exists in the [historical ledger](../../NightUniform/ThreeAvoid.json). FLINT trial factoring to 4,000,000 and bounded ECM (32 curves, `B1=60,000`, `B2=400,000`) did not split it; this is a negative search result, not a proof of roughness at those thresholds. The other 535-bit tail after removing 367 also did not split. The [reserve comparison](Reserve.py) tries 22 checked profiles: `(9,9)` minimizes the h182 exterior count among admitted profiles; all tested larger weights fail the existing ordinary owner-window limits. The best available h182 internal forecast remains 24 Φ11 gaps, maximum width 451 index bits, 4,081 tiles already counted with seven windows truncated at the 512-tile per-gap cap. No linear discovery was started.

## h174 affine normalization

The [rectangle counter](Rectangle.py) considers the 31 outstanding h174 gaps from the [pinned manifest](../NeighborScreen/Open174.json). For a hypothetical divisor `q=r+mx` and complement `c=s+my`, the product forces `s≡Z/r (mod m)` and `sx+ry≡(Z−rs)/m (mod m)`. The checker counts pairs satisfying the latter congruence in the exact divisor/complement rectangle, using a Euclidean floor-sum and testing it against direct enumeration on small signed examples. It rules out **none** of the 31 rectangles. Their congruence-compatible pair counts range from 411 to 1,029 bits. These affine pairs are not divisor hits; enforcing the full bilinear equality or a stronger independent reduction is necessary. The first product lift is therefore insufficient to finish h174, and no huge tiling was launched.

```text
python -I -S -B Research/CHGN2400/Neighbor182Study/Nonlinear182.py
python -I -S -B Research/CHGN2400/Neighbor182Study/PriceGap.py
python -I -S -B Research/CHGN2400/Neighbor182Study/Rectangle.py
```
