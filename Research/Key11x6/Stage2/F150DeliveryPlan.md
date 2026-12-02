# f150 isolated delivery

The one-shot [cold receipt](F150CompleteReplay.json) labels `[11,6],[45319,150]` `VERIFIED_COMPLETE_FIBER` after 6826.406 seconds. Both `3∤N` and `3∣N` branches have empty residual. The receipt uses the frozen first-batch count 63; its independent sibling `f=52` is already published. The union is **65/98 complete, 33 open**.

Minimal add-on in the published Stage 2 directory:

1. [F150Complete.json.gz](F150Complete.json.gz), 8,778,677 bytes, SHA-256 `f4fcabd15f6e87cd66019aad360317c666a55dd8fe7b2e57f7c4fc8afaffff0c`.
2. `F150CompleteReplay.json`, the actual one-shot receipt; it binds the decompressed 22,547,008 bytes by SHA-256 `049c74b15bdfc583a09675445139770c66ae9478aacd2f74ad9e38b910942145`.
3. [CheckF150Gzip.py](CheckF150Gzip.py), isolated standard-library adapter. Existing [VerifyStage2.py](VerifyStage2.py) and the unchanged frozen dependencies remain prerequisites.
4. This delivery note. Do not copy discovery scripts, raw JSON, or logs. Separate optional no-3 material is not a runtime dependency of the full packet and remains retained locally unchanged.

From the publication checkout root:

```powershell
python -I -S -B Research/Key11x6/Stage2/CheckF150Gzip.py --repo . --seconds 11000
```

The adapter binds both hashes and unpacks into a temporary private-name JSON next to the verifier so its existing scope restriction stays intact. The uncompressed bytes were compared exactly to the cold replay input. The full tree verifies the partition `3∤N` versus `3∣N`; the second clause certifies its exclusion of 5 before using any such hypothesis. A verified full fiber increments the canonical `(11,6)` ledger by exactly one, not two for the two hypotheses.
