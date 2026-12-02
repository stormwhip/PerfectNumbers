# Exhaustion of the previously expanded, still-open `42,2,42` parent

The [frozen residual](../../GeminiMorning2400/Key7x12/Residual4.json) originally had `h∈{4,6,12,16,18}` for pivot `380808546861411923`. Independently accepted prior [SevenCoverage](../SevenCoverage.json) and [RoughBlocks](../RoughBlocks3016/Manifest.json) reduce it to exactly `{4,6}`. The live correction introduces no new published credit for prior closures. These are two of the 106 **old-explicit** cells, disjoint from the 1,069 obligations reconstructed from null markers.

Under canonical `(7,12)`, the fixed rows are `(7,12),(16148168401,42),(173,2),(3,42)`. The new [certificate](Old42Exact.json.gz) (SHA-256 `f34097f809b907b7d86be03625c34306ff5719054768429bfbced98e9ebc3b71`) checks the authenticated first pivot and both retained exact exponents. For each, exact sigma divisibility identifies the next required prime:

| `h` | Second pivot | Strict tail starts | Exact arithmetic rejects | Remaining finite fibers all closed by |
|---|---|---:|---:|---|
| 4 | `26431239645132182318301507785895061` | 41 | 33 | `1,6,10,12,13,16,18`: strict forests |
| 6 | `4792881804275694874167415536606781918946151397147` | 28 | 23 | `4,10,12`: strict forests; `6`: full optional-support split |

The nested `h=6,k=6` proof partitions all 16 masks for optional support of `(11,13,17,23)`. Exactly six masks receive a strict forest and the other ten are excluded by exact mode-aware integer abundancy. The smallest forest floor in this leaf is 2457. No factorization claim is made for its 287-digit anonymous block. The forest and support verifier independently rederive exact divisibility, size/abundancy bills, and all relevant witnesses; no discovery job is an acceptance dependency.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/VerifyOldLive.py Old42Exact.json.gz
```

[VerifyOldLive.py](VerifyOldLive.py) reconciles the prior publications with the [106-cell baseline](FrozenOld106.json), checks the new packet and proves disjointness before credit. This proof closes exactly one additional previously-expanded parent, reducing the old-explicit ledger **106 → 104**. It does not change the new-domain 317 or optional 358 quotas, and does not close a key or shard.
