# Deeper complete doubly-positive linear windows

Use the [strict upper cutoff](../../ExactPricing2400/LinearPilot/Proof.md) for canonical `(31,268),3229^102` and the [complete fifth-layer exclusion](../FifthLayer.md), so the only remaining Euler exponent is one. Write `m=31^i·3229^j` and `q=2mk−1` for positive `i,j`, positive odd `k` and `gcd(k,7·11·19·31·3229)=1`. These are Euler return coordinates, not first fibers or whole keys.

The [replay](Replay.py) reconstructs ten adjacent bands of the old half-index at `10^583`, with endpoints `300,000,000`, `1,000,000,000`, `3,000,000,000`, `10,000,000,000`, `30,000,000,000`, `100,000,000,000`, `300,000,000,000`, `1,000,000,000,000`, `3,000,000,000,000`, `10,000,000,000,000`, `30,000,000,000,000`. Bands 1–4 use `Q=10^578`, bands 5–6 `Q=10^577`, bands 7–8 `Q=10^576`, and bands 9–10 `Q=10^575`. It requires the exact lower bound `2m−1≥10^550` of the frozen [emitter-order check](../../DualKeyBreakthrough2400/Theory/OrderSlit.py#L8-L29), and deliberately omits everything already eligible for the 4,001 short-window rule **at that band's own cutoff**. A smaller cutoff may later make a previously wide window short, so the ledger unions the exact sets. Each band checks **all** admissible `k` up through `⌊Q/(2m)⌋`. After the necessary small-divisor and Fermat tests, the frozen theorem tests all primitive roots of each affordable odd order of a possible emitter. A survivor, absent generator, or resource failure is a refusal to prove the window. The optional source-built GMP prefilter uses exact modular arithmetic, not a probable-prime claim; the default standard-library loop independently recomputes it.

[Union replay](Union.py) checks historical pins, disjointness from the earlier 166 wide windows, band cardinalities, and arithmetic endpoints. The ten complete bands exclude 13, 18, 18, 16, 19, 18, 19, 16, 18, and 16 windows (171 total). The matched short-window policy at the [stronger `10^573` cutoff](../../ExactPricing2400/LinearPilot/RoughCutoff.md) excludes 183 coordinates, including all 171 from these bands. **183** distinct complete windows are therefore new relative to the prior 23,881 comparison, leaving **23,698**. The older matched census at `5·10^574` closed 121 short coordinates and intersected these bands in 115, for a union of 177. This only updates the historical doubly-positive comparison; it is not a reconstruction of all global shard obligations.

```sh
c++ -O3 -std=c++17 Research/Dec02Frontier2400/GridPrefilter31.cpp -lgmp -o /tmp/PNGridPrefilter31
for b in 1 2 3 4 5 6 7 8 9 10; do
    python -I -S -B Research/Dec04Frontier2400/LinearWide/Replay.py --band "$b" --scanner /tmp/PNGridPrefilter31
done
python -I -S -B Research/Dec04Frontier2400/LinearWide/Union.py
```

Omit `--scanner` and its path for the slower independent standard-library replay. All archived rows must be checked, not accepted from their status strings.
