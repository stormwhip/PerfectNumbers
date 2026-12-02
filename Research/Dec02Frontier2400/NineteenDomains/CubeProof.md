# Complete small-prime support cubes in `(19,46), v_q=6`

The reference rectangle and arithmetic assumptions are those of [Proof.md](<Proof.md>). This pack applies to the 17 exact cells still open in [GrowthCertsV2.json](<GrowthCertsV2.json>), the updated growth data (`VerifyGrow.py GrowthCertsV2.json`). The two additional closed cells relative to the older growth pack are `(4,12)` and `(12,10)`; the `(19,30)` scope is unchanged.

For each exact `(v_A6,v_D)` under consideration, take `P={3,5,7,11,13}` minus the exact support and forced prime divisors of `D`. The prime presence possibilities are exactly the `2^|P|` Boolean masks; no assumptions about an unlisted prime are made. Each branch uses independently checked state equations and either the exact abundance comparison or two exact integer forest recurrences. Forced present primes join the root set; the presence alone supplies exactly one guaranteed valuation unit. Absence excludes all local sigma rows that would emit that base. The only Euler discount in the lower bound on abundance is the smallest of the per-root odd/even ratios, or 1 if no Euler is placed there. Only an exact lower bound strictly above 2 closes an abundance leaf. All reachability, pairwise ownership, root divisibility or hypothesized presence, and every primality assertion are checked before arithmetic closure. In a forest leaf, an owner edge is counted only after exact row divisibility and true valuation. A stored bound never substitutes for recomputation in either recurrence.

The verifier checks enumeration of every mask of each included cell, independent membership in the prior residual, strict inequalities in every branch, and exact set difference to the delivered residual. It never treats partially closed cubes as closed cells. The proof does not rely on discovery checkpoints or network access.

```text
python -I -S -B -X int_max_str_digits=0 VerifyCubes.py --repo <frozen-baseline-checkout>
```

Add [VerifyCubes.py](<VerifyCubes.py>) and [CubeCerts.json](<CubeCerts.json>) to the initial packet plus the updated growth data. No whole key or shard is claimed. See the verifier's exact residual printout and [CubeCerts.json](<CubeCerts.json>) for the included tags and remainder.
