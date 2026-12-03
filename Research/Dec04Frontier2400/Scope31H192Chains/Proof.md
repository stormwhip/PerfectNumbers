# Three additional exact exclusions under `(31,2):h192`

The [read-only replay](Replay.py) starts from the [401-cell owner-ledger residual](../Scope31H192Owners/Receipt.json). The three closest remaining root-only floors were selected, without starting a generic growth round. For each of those exact `v₃` cells it verifies a short forest of named roots and conditional owner edges, with all labels deterministic 64-bit primes. An edge is charged only at an actual owner exponent that emits its child, with the actual valuation. The [receipt](Receipt.json) lists exact example emissions and the independently recomputed minimizing exponents; these need not coincide.

| Exact `v₃` | Earlier same-cell floor reproduced | Root-only floor | Owner edges | Strict new floor |
|---:|---:|---:|---:|---:|
| 1470 | 2385 | 2377 | 2 | **2408** |
| 1320 | 2230 | 2368 | 2 | **2414** |
| 1370 | 2280 | 2363 | 5 | **2407** |

The earlier discovery ledger separately reports 2387, 2230 and 2279 for those rows. The table uses the reproduced exact LCM baseline where the ledger used a discovery Euler expression, or the stronger frozen arithmetic comparison if available. The two independent new forest recurrences agree strictly above `10^2400` without separately charging a parity reserve.

The resulting scoped residual is **398 cells**, down from 401, and no other cells are credited. The first fiber `h192`, the key and the shard remain open. The [tests](Tests.py) check the pinned exact union, missing-cell handling, and a corrupted emitter premise.

```sh
python -I -S -B Research/Dec04Frontier2400/Scope31H192Chains/Replay.py
python -I -S -B Research/Dec04Frontier2400/Scope31H192Chains/Tests.py -v
```
