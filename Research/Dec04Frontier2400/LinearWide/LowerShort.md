# Re-enter the small-multiplier linear grid below `10^550`

The [corrected endpoint](../../ExactPricing2400/LinearPilot/FinalSatelliteProof.md) excludes `q≥10^550` in the fixed canonical `(31,268),3229^102` fiber. The complete higher-Euler analysis leaves only exponent one. The frozen order scan required `q≥10^550`, so the endpoint itself does not justify calling that scan at smaller bases. This packet supplies a separate exact lower guard.

Write `L=XAC`, and let `F=max(1+max(A,C),6001,1+floor_sqrt(floor(3B/(2L))))` for `B=10^2400`. For `q≥F`, neither fixed row emits `q` and `q∤L`. If its ordinary emitter `r^h` is external to `AC`, then `Lqr^h|N` and `q≤σ(r^h)<3r^h/2`; hence `N>2Lq²/3>B`. The emitter must therefore be a prime factor of `A` or `C`. The replay checks their prime-index structure, coprimality, and every possible roughness endpoint up to `10^8` by order-class divisibility. Thus `r>10^8`, `h<6000<q` and `ord_q(r)` is a nontrivial odd divisor of `h+1`. The affordable-order cap in the inherited [order checker](OrderProof.py) uses `r>2^26` and `Xqr^h≤B`, which is unchanged. Exact order generation failure leaves the coordinate open rather than silently omitting it.

For all positive `i,j`, use `m=31^i·3229^j`; the least base is `2m−1`, and the exact strict upper multiplier is `⌊10^550/(2m)⌋`. The [new replay](LowerShort.py) takes precisely the coordinates with `F≤2m−1<10^550` and `1≤kmax≤8003`. All 157 coordinates close. There are 69 base-2 Fermat survivors checked for possible emitters, none viable under the necessary order test. A finite generator search is not used as evidence of primality. These coordinates are strictly below the old direct cutoff and disjoint from the named historical aligned and wide packets; this is not a whole key or either axis.

```text
python -I -S -B Research/Dec04Frontier2400/LinearWide/LowerShort.py
```
