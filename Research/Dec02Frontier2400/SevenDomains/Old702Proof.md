# Complete old-explicit parent `42,2,70`

After deducting both pinned prior manifests, the [frozen old ledger](FrozenOld106.json) retains exactly `h=2,4,6` for this parent. The already-closed sibling `42,10,70` has a different exact 173-valuation; its closure is not assumed for this result.

| First exponent `h` | Secondary pivot | Strict second tail | Finite arithmetic rejects | Exact second exponents |
|---|---|---:|---:|---|
| 2 | `93953407627827115729` | 70 | 56 | `2,4,6,10,12,14,16,18,20,22,24,28,30` |
| 4 | `184698586706856691434955983289673492975739491185119889510493525871720901` | 19 | 13 | `1,2,5,6,8` |
| 6 | `9586633553170280539820358887014876990683792710889476169498440329` | 19 | 15 | `2,4,6` |

At `h=2`, the deep branches `k=2,6,12,16` have strict floors `2469,2730,2488,2490` respectively. At `h=4`, the branches `k=1,2` have strict floors `2928,2861`. These forests grow only along independently certified factors of active minimizing recurrence states, avoiding dependence on a complete factorization of any large anonymous atom. Discovery involved adaptive search; replay uses just the exact recurrence and locally authenticated forest receipt.

Run [VerifyOldLive.py](VerifyOldLive.py) with the prior proofs from [OldMoreProof.md](OldMoreProof.md) plus [Old52Exact](Old52Exact.json.gz) and [Old702Exact](Old702Exact.json.gz) (SHA-256 `8f4d8183dc1b1d643a3702e88d6a00925338d83d6f02625546ba9bcb9efb2477`). After all seven parents, the [88-cell old-explicit residual](ResidualOld88.json) (SHA-256 `143e8e05e1eb877cb4dbfcc25ae713ec5e93f71caac8a560ffeccfbc70bedf34`) is separate from the new-null ledger. No key or shard is closed.
