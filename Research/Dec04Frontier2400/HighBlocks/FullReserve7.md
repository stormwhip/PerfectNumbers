# Every ordinary internal row has a 1/7 reserve

For `(31,268), v₃₂₂₉(N)=102`, retain the disjoint non-prime-power blocks `A,C`, each rough to `R=10^11+1`. Set `D=AC`. If an ordinary `r^h` with `c=v_r(D)>0` returns `m=31^a3229^b`, then **`r^(h−c/7) ≥ m^(39/20)`**. Unlike the [older mixed result](MixedReserve.md), the conclusion applies to *all* square rows, including `m>10^54`. The factor `D^(1/7)` follows when the Euler prime is exterior (now proved separately); if internal instead, remove the Euler-controlled valuation. This reserve does not license counting a second copy of an internal supplier's mass.

The [checker](FullReserve7.py) uses the old universal [1/8 reserve](../../Dec02Frontier2400/Reserve8Proof.md); the previous [four high-height categories](VerifyMixedReserve.py) already prove 1/7 above squares. For `h=2`, `c=1,2`. In block `Z` the inputs obey `r^c R≤Z` (there is another prime), `r≡1 mod 2ℓ`, and `r²+r+1≡0 mod m`. We enumerate every pair `0≤a≤268, 0≤b≤101`. The CHGN single-S bound permits `b≤29` in both blocks (we deliberately relax 26 on C). The [joint cubic bound](BaselineAndLTE.md) for `a,b>0` implies `10^4(206m)^3≤max(A,C)`. Bounds are applied only to actual prime owners, not to arbitrary lattice roots. `m=1` is immediate. Up to `10^54`, 2,591 historical intervals run afresh.

The deficient shell begins one above the largest integer satisfying `r^(20(16−c)) < m^312` and ends at the largest integer satisfying `r^(20(14−c)) < m^273`, inclusive, clipped by roughness. For each of the 20,457 nonempty residue intervals, enumerate the shortest of direct `r`, reciprocal `Z/r`, and reciprocal `Z/r^c` when its length is ≤500,000 (146,736,836 divisions total). In the remaining 7,190 intervals, we actually rule out even `r|Z` via short polynomial certificates in [A](FullReserve7-269.json.gz) and [C](FullReserve7-103.json.gz); exact triangular lattice membership and strict integer norm, then all integer roots are checked. No LLL library, network, probable-prime test or rebuilding required:

```
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/HighBlocks/FullReserve7.py
```

Separate inequalities for any special source, and the corresponding charge to that source's residual budget, remain necessary if used. This is a full block inequality, not closure of the linear Euler layer or of a shard.
