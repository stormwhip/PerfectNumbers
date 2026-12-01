# Three further complete old-explicit parents

Deduplicated against the [106-cell pinned old ledger](FrozenOld106.json), these proofs remove exactly five more cells, closing the three named old-explicit parents. They do not alter the newly expanded null-domain ledger.

| Parent | Remaining first exponent | Secondary pivot | Strict tail | Finite rejects | Exact remaining second exponents, all closed |
|---|---:|---|---:|---:|---|
| `42,2,36` | 6 | `3729028273377384104094212939` | 51 | 39 | `2,4,6,8,10,12,14,16,18,20,22` |
| `42,2,36` | 10 | `66163334257012730378508537760704662266671664609573541447323022441211497` | 20 | 16 | `1,4,6` |
| `42,2,36` | 16 | `824391365363154276751258397475936875998964569839376974755665290159146997557646839328824826444145889` | 13 | 10 | `2,4` |
| `42,10,52` | 16 | `3747607031112307667` | 44 | 34 | `2,4,6,8,10,12,14,16,18` |
| `42,10,36` | 16 | `17189128703` | 80 | 68 | `4,6,10,12,16,18,22,24,28,30,34` |

[Old36Exact](Old36Exact.json.gz) SHA-256: `e713df064e35d978c39d283306c793c5f760e7abd659f022dba9e176dcfbac43`. The four last strict leaf floors for `h,k=(6,2),(6,12),(10,4),(16,2)` are `2493,2436,2474,2730`.

[Old5216Exact](Old5216Exact.json.gz) SHA-256: `5dc51a1b4c95bd12636cdc98a6af075a722a86eb5fcba61e989e2d412cf013d6`. The last forks `k=2,16` have floors `2571,2453`. The split pivot is a certified exact divisor of `sigma(3^52)`, not a factor of the unresolved 337-digit cofactor from the first pivot's `h=16` emission. The already proved q2-f52 whole graph donated useful edges, which were rechecked for the different q10 target.

[Old3616Exact](Old3616Exact.json.gz) SHA-256: `79a9fc534065b19204ca858c79d12ad31fc0353ce7f1930ccc1a3a3ab1dfabc6`. All eleven retained nested exponents close by strict forests. As above, its chosen secondary pivot is compulsory from the exact `3` row, allowing exact replay without fully factoring the shared first pivot's emission.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/VerifyOldLive.py Old42Exact.json.gz Old58Exact.json.gz Old7010Exact.json.gz Old10210Exact.json.gz Old1022H1Exact.json.gz Old1022SupportExact.json.gz Old52Exact.json.gz Old702Exact.json.gz Old36Exact.json.gz Old5216Exact.json.gz Old3616Exact.json.gz
```

The 23 disjoint old-explicit exclusions leave [83 cells over 15 old parents](ResidualOld83.json), SHA-256 `edaada58ec9861ab034b1a07cfd4b6a5f4fa723855449f0e1c756f13a54ccabb`. The separate [old `12,2,12|4` cell](Old124Exact.json.gz) has 28 finite rejects, a strict tail at 37, and all eight remaining secondary exponents independently excluded. Add `Old124Exact.json.gz` to the replay command to obtain the [82-cell residual](ResidualOld82.json); `12,2,12|2` still remains, so this final added cell is not counted as a whole parent. No key or shard is closed.
