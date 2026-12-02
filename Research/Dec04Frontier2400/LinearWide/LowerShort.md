# Re-enter the small-multiplier linear grid below `10^550`

The [corrected endpoint](../../ExactPricing2400/LinearPilot/FinalSatelliteProof.md) excludes `q≥10^550` in the fixed canonical `(31,268),3229^102` fiber. The complete higher-Euler analysis leaves only exponent one. The frozen order scan required `q≥10^550`, so the endpoint itself does not justify calling that scan at smaller bases. This packet supplies a separate exact lower guard.

Write `L=XAC`, and let `F=max(1+max(A,C),6001,1+floor_sqrt(floor(3B/(2L))))` for `B=10^2400`. For `q≥F`, neither fixed row emits `q` and `q∤L`. If its ordinary emitter `r^h` is external to `AC`, then `Lqr^h|N` and `q≤σ(r^h)<3r^h/2`; hence `N>2Lq²/3>B`. The emitter must therefore be a prime factor of `A` or `C`. The replay checks their prime-index structure, coprimality, and every possible roughness endpoint up to `10^8` by order-class divisibility. Thus `r>10^8`, `h<6000<q` and `ord_q(r)` is a nontrivial odd divisor of `h+1`. The affordable-order cap in the inherited [order checker](OrderProof.py) uses `r>2^26` and `Xqr^h≤B`, which is unchanged. Exact order generation failure leaves the coordinate open rather than silently omitting it.

For all positive `i,j`, use `m=31^i·3229^j`; the least base is `2m−1`, and the exact strict upper multiplier is `⌊10^550/(2m)⌋`. The [new replay](LowerShort.py) takes precisely the coordinates with `F≤2m−1<10^550` and `1≤kmax≤8003`. All 157 coordinates close. There are 69 base-2 Fermat survivors checked for possible emitters, none viable under the necessary order test. A finite generator search is not used as evidence of primality. These coordinates are strictly below the old direct cutoff and disjoint from the named historical aligned and wide packets; this is not a whole key or either axis.

The [wider replay](LowerBands.py) uses the same guard for the next three complete `kmax` bands, `(8003,25000]`, `(25000,80000]`, and `(80000,250000]`. It verifies 22, 17, and 21 further positions respectively. The pure-Python scan is the default; `--cpp-prefilter` may use a local build of the [exact GMP sieve](../../Dec02Frontier2400/GridPrefilter31.cpp). The [historical union](Union.py) checks exact sets before deducting the 60 extra coordinates, leaving 22,763 at the `10^550` cutoff.

The [corrected `10^546` cutoff](../../ExactPricing2400/LinearPilot/FinalSatelliteProof.md) can be composed with these packets. The 161 coordinates between the two caps are already covered by those 217 low bands, so tightening the cap by itself adds no credit relative to that ledger. The [new projected scan](Projected546.py) excludes 105 additional complete windows with `kmax≤8003`; the exact disjoint count after this scan is **22,658**. It verifies that the 56 inherited low-band coordinates below `10^546` are removed exactly once. A second [pinned band](Projected546-250000.json) covers 61 additional complete windows (2,624 Fermat survivors, zero admissible emitters) through `kmax=250000`; the enlarged disjoint residual is **22,597**. Replay it with `Projected546.py --through 250000`, using the same optional source-built GMP sieve. The origin and axes are not part of these claims.

```text
python -I -S -B Research/Dec04Frontier2400/LinearWide/LowerShort.py
python -I -S -B Research/Dec04Frontier2400/LinearWide/LowerBands.py --band 1
python -I -S -B Research/Dec04Frontier2400/LinearWide/LowerBands.py --band 2
python -I -S -B Research/Dec04Frontier2400/LinearWide/LowerBands.py --band 3
```
