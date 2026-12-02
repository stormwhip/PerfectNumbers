# Deeper complete doubly-positive linear windows at `q<10^578`

Use the [strict upper cutoff](../../ExactPricing2400/LinearPilot/Proof.md) for canonical `(31,268),3229^102` and the [complete fifth-layer exclusion](../FifthLayer.md), so the only remaining Euler exponent is one. Write `m=31^i·3229^j` and `q=2mk−1` for positive `i,j`, positive odd `k` and `gcd(k,7·11·19·31·3229)=1`. These are Euler return coordinates, not first fibers or whole keys.

The [replay](Replay.py) reconstructs four adjacent bands of the old half-index at `10^583`, with endpoints `300,000,000`, `1,000,000,000`, `3,000,000,000`, `10,000,000,000`, `30,000,000,000`. It requires the exact lower bound `2m−1≥10^550` of the frozen [emitter-order check](../../DualKeyBreakthrough2400/Theory/OrderSlit.py#L8-L29), and deliberately omits everything already eligible for the new 4,001 short-window rule. Each band checks **all** admissible `k` up through `⌊10^578/(2m)⌋`. After the necessary small-divisor and Fermat tests, the frozen theorem tests all primitive roots of each affordable odd order of a possible emitter. A survivor, absent generator, or resource failure is a refusal to prove the window. The optional source-built GMP prefilter uses exact modular arithmetic, not a probable-prime claim; the default standard-library loop independently recomputes it.

[Union replay](Union.py) validates the historical archive digests against the pinned receipts, tests disjointness from the earlier 166 wide windows and the six newly closed short windows, and checks band cardinalities and arithmetic endpoints. The complete bands exclude 13, 18, 18, and 16 windows (65 total), with 81, 388, 1,189, and 2,996 bases passing the necessary modular prefilter before the emitter check. The two increments combine as **71** disjoint complete windows relative to the prior 23,881 comparison, leaving **23,810**. This only updates the historical doubly-positive comparison; it is not a reconstruction of all global shard obligations.

```sh
c++ -O3 -std=c++17 Research/Dec02Frontier2400/GridPrefilter31.cpp -lgmp -o /tmp/PNGridPrefilter31
for b in 1 2 3 4; do
    python -I -S -B Research/Dec04Frontier2400/LinearWide/Replay.py --band "$b" --scanner /tmp/PNGridPrefilter31
done
python -I -S -B Research/Dec04Frontier2400/LinearWide/Union.py
```

Omit `--scanner` and its path for the slower independent standard-library replay. All archived rows must be checked, not accepted from their status strings.
