# High T-return from a square ordinary owner

In the exact `f=18,h=1,v3=0` layer, let `q²` be an ordinary power with `j=v_T(σ(q²))≥9`. The [carrier tail](H1CarrierTail.md) excludes `q|Z`; a direct modular calculation excludes `q=5,4241`. Therefore `q` is disjoint from the entire initial uncompensated output `D=5·4241·Z`. The initial fixed product is `X=19^30 T^18 42409`, and each valid square must satisfy two separate size bounds:

1. `X D q²≤10^2400` (no overlap of `D` and `q`).
2. `X q² σ(q²)/(T^j 19^29)≤10^2400`. No power of 42409 can be in `σ(q²)` because the initial seed has already fulfilled that receiver. The output does not divide `q` and has no factor 2 or 3. Removing the exact `T^j` and the full maximum allowance at 19 can only weaken the bound. No part of `D` is multiplied into this second payment.

Since `σ(q²)>q²`, the second bound implies `q^4<(10^2400/X)T^j 19^29`. Take both integral ceilings, plus the required congruences `q≡5 mod6` and `q≡r mod T^j`, where `r` is a primitive cube-root class. The [checker](H1DominantSquare.py) leaves long windows open and sweeps only bounded short windows. Failed Fermat tests only discard composites. The [receipt](H1DominantSquareReceipt.json) verifies that **both CRT windows are empty for each `j=13,14,15,16,17`**. At `j=9,10,11,12` there are eight unresolved long windows, and no scanning was needed for this receipt. Thus every square emitter has `j≤12`. Higher even exponents or several smaller returns can still supply the deficit.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/E/H1DominantSquare.py --check
```
