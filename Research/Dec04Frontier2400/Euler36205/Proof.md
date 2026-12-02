# Conditional Euler ceiling via contiguous exact slices of (3,6)

Every claim here is for the exact canonical prefix `3^6,1093^2,398581^h`, with `h∈{102,108}`, canonical bans `7,11,13,19,31`, and `N≤10^2400`. Neither `h` branch is closed, and this is not a cap for the whole `(3,6)` key.

## Composition to 205

The [historical high-layer argument](../../DualKeyBreakthrough2400/B/36/ProofHighTwo.md) reduces `α>225` to the exact 13 and 6 pairs in the two [h102](../../DualKeyBreakthrough2400/B/36/LateHeights-102.json) and [h108](../../DualKeyBreakthrough2400/B/36/LateHeights-108.json) tables. This high-layer **arithmetic reduction is inherited**, not recomputed by this packet. [ComposeCap.py](ComposeCap.py) uses stock Frontier to hash-check these tables, verify they exactly match the historical Flash residuals, and cold-replays all 19 V22 trees on the exact listed seeds. With that historical reduction, the resulting cap is 225.

An Euler exponent is `1 mod 4`. Thus `α≤225` can decrease only by eliminating exact successive levels, with no interpolation from sampled exponents. The next five levels are exactly `225,221,217,213,209`: [225](../Euler36225/Replay.py), [217](../Euler36217/Replay.py), and [213](../Euler36213/Replay.py) independently replay the previously open exact cases, while [stock historical replay](../../ProofTreeV22/Euler36Lower.py) proves the two `221` slices and verifies that `209` has an empty census at both heights. No `209` search is required. Consequently **α≤205** conditional on the exact prefix; the [composition receipt](Cap205.json) records that the cold V22 checks and exact recurrence passed. Existing exclusions of `197,189,185` do not lower that ceiling while `205` or `201` is unresolved. The [machine composition](ComposeCap.py) verifies exact layer and height matching and walks down by 4 only over proved-empty levels.

## Exact endpoint censuses

[Census.py](Census.py) applies the same historical ordinary-price and Hensel return tests as the stock census. It authenticates the frozen arithmetic source chain and matches the archived empty `197` and `209` control slices. After removing the complete Euler row, for `u=v_398581(σ(q^α))` the price gives `N≥V q^α/398581^(2u)`; the historical Hensel estimate `398581^u≤132861q` gives the exact finite `q` cutoff. Euler parity, banned factors, fixed-row oversupply and the complete forced-divisor size are checked using exact integers. The scalar supply check is used only when the fixed rows emit no `q`, so the remaining ordinary rows must supply all `α` units. The inherited `q=5` cap is verified and kept separate.

| α | h | Base cutoff | Exact census before price | Scalar exclusions | Inherited q=5 | Residual before V22 trees |
|---:|---:|---:|---:|---:|---:|---:|
|205|102|2767|55|34|1|20|
|205|108|882|39|21|1|17|
|201|102|3245|65|42|1|22|
|201|108|1010|45|25|1|19|

The scalar column includes a separate `q=17` argument wherever the strict test passes. An ordinary emitter has odd length, so it can emit 17 only at order one (since `17−1=16`). Its odd prime base is at least 103 (`35` and `69` are composite), and supplying `j=v₁₇(e+1)` requires `e≥17ʲ−1≥16j`. The fixed rows emit no 17 in these checked cases. Thus `N≥X·17^α·103^(16α)`; strict comparison closes all four `q=17` cells. The lower bound's floor in base ten is respectively `7434,7468` for `205` and `7300,7334` for `201` at `h=102,108`.

The full coordinate lists are in [Census.json](Census.json). This is a fresh census, so these price closures were derived separately from the V22 trees; only the `q=5` entries are inherited exclusions within these new slices. All **37** V22 residuals of `205` verify (20 at `h=102`, 17 at `h=108`), each with one closed terminal. Together with 55 scalar exclusions and the two inherited `q=5` exclusions, the `205` slices are complete. The [endpoint receipt](Receipt.jsonl) gives the exact union and empty residual. Thus the recurrence yields **α≤201** for each height ([extended composition receipt](Cap201.json), cold exit 0 in 319.265 s), not 193: the `201` layer is census-only, and remains the next unresolved level despite the empty `197` census.

```text
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Euler36205/ComposeCap.py
```

The default composition deliberately stops at 205. `ComposeCap.py --endpoint` instead demands the strict stock replay of every exact `205` residual before emitting the conditional 201 ceiling.
