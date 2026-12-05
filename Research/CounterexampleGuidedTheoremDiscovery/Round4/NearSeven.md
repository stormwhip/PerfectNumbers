# Round4: the two near-complete canonical (7,24) first fibres

Scope: odd perfect `N <= 10^2400`, exact `v_7(N)=24`, `19 ∤ N`, and first valuation `f=v_31280679788951(N)`. Only the precise complements from [Round3 Seven](../Round3/Seven.md#verified-delivery) were searched: `f=8: g={1,2}`, `f=52: g={4,10,12}`. Round3 artifacts are read-only. The new packets are supplements, not standalone whole-first claims; the whole-first result comes from cold-joining the matching exact pivot/domain/tail against the inherited packet.

## Provenance and bounded experiments

[Stage manifest](NearSevenStages.json) records input digests, per-stage parameters and factor source names, exact pivots/domains, floor sequences, and ECM component/hint receipts. Discovery scripts [search](NearSevenSearch.py), [ECM](NearSevenECM.py), and [packing](NearSevenPack.py) keep reproducible intermediate checkpoints outside Round3. Floors below are discovery floors, not substitutes for verification.

| Exact prefix | Preserved Round3 → Round4 discovery | Stopping reason |
|---|---|---|
| `f8:g1` | 2250 → 2323 (Grow); new compulsory `114199120421` from `Phi2` → 2353 → 2404 (Enrich) | strict forest |
| `f8:g2` | 2043 → 2115 (Grow); new compulsory `43999986643651693` from `Phi3` → 2276 (Enrich); 6 witness components gave 11 prime hints → 2298/2339/2360/2384/2390/2403 (Final) | strict forest |
| `f52:g4` | 2049 → 2083 (Grow); mandatory `Phi5` factoring found `210946119732892811` and `7011270029642455563620777521693681515020373625391`. The latter is a forced third pivot; compatible exact heights `{2,4,6}`, strict bare tail at 19; hints 2425/2796/4595. | all third heights strict |
| `f52:g10` | 2244 → 2283 (Grow); mandatory `Phi11` ECM added no label; 5 actual-witness components gave 6 prime hints → 2400 (exactly strict, Enrich) | strict forest |
| `f52:g12` | 2309 → 2347 (Grow); new compulsory `6057484215667` from `Phi13` → 2385 → 2436 (Enrich) | strict forest |

The original `f8:g2` third pivot `4272842480606632570224757` (tail 79) had 20/26 strict hints, with six open `{1,2,4,12,16,18}`. The original `f52:g4` pivot `1470729418008197` (tail 58) had 12/19 strict hints, with seven open `{1,2,4,6,8,10,12}`. Neither incomplete exploratory subtree contributes to coverage. The mandatory common `f52` component `Phi53` remained composite at 2226 bits with no new prime hint in its bounded ECM batch. No additional iterations were run once each selected path became strict.

## Cold replay

The [joined cold receipt](NearSevenJoinReceipt.json) reports `whole_first: true` and `open_paths: []` for **both `f=8` and `f=52`**. No full key or shard is claimed.

| New exact path(s) | Supplement | Cold receipt | Verified floors |
|---|---|---|---|
| `f8:g1` | [packet](NearSevenF8G1.json) | [receipt](NearSevenF8G1Receipt.json) | 2404 |
| `f8:g2` | [packet](NearSevenF8G2.json) | [receipt](NearSevenF8G2Receipt.json) | 2403 |
| `f52:g4:h={2,4,6}`, `f52:g12` | [packet](NearSevenF52.json) | [receipt](NearSevenF52Receipt.json) | 2424, 2403, 2405; 2406 |
| `f52:g10` | [packet](NearSevenF52G10.json) | [receipt](NearSevenF52G10Receipt.json) | 2400 (strict) |

Run from the repository root. Every proof leaf must make Compose and MaskedForest return the same integer, strictly greater than `10^2400`; every used ECPP subject must pass the frozen verifier. No scratch files or discovery libraries are used here.

```powershell
$r3='Research/CounterexampleGuidedTheoremDiscovery/Round3'
$r4='Research/CounterexampleGuidedTheoremDiscovery/Round4'
python -I -S -B "$r4/JoinSeven.py" "$r3/SevenF8.json" "$r4/NearSevenF8G1.json" "$r4/NearSevenF8G2.json" "$r3/SevenF52.json" "$r4/NearSevenF52.json" "$r4/NearSevenF52G10.json"
```
