# Full closure of the frozen `42,2,66` parent of canonical `(7,12)`

Assume an odd perfect `N ≤ 10^2400` in this frozen parent, with exact rows `(7,12)`, `(16148168401,42)`, `(173,2)`, `(3,66)` and canonical `19∤N`. This is one of the 22 `null` entries in [Residual4](../../GeminiMorning2400/Key7x12/Residual4.json). The independently regenerated [parent domain](Domains.json) forces the prime `475384700124973 | N` with incoming valuation at least one, excludes all first exponents `h ≥ 101` by a strict size tail, and proves 77 of the 100 pre-tail exponents impossible by integer parity, capacity, abundancy or mass. It leaves exactly 23 first exponents. The following table reconciles all 23 against disjoint, read-only, independently replayed proofs.

| Exact first exponent(s) | Certificate |
|---|---|
| 1 | [Euler66Exact](Euler66Exact.json.gz), complete nested split |
| 4, 6, 9 | [AdaptiveShort2](AdaptiveShort2.json.gz) |
| 10, 25, 28, 30, 36 | [AdaptiveShort](AdaptiveShort.json.gz) |
| 12, 16 | [Public66Ordinary](Public66Ordinary.json.gz), new direct forests |
| 13 | [ShortDeep](ShortDeep.json.gz) |
| 18 | [OrdinaryShort](OrdinaryShort.json.gz) |
| 22 | [AdaptiveShort3b](AdaptiveShort3b.json.gz) |
| 24, 33, 34, 37, 40, 42 | [ShortParents](ShortParents.json.gz) |
| 45, 46 | [ForestWave3a](ForestWave3a.json.gz) |
| 48 | [ForestWave2](ForestWave2.json.gz) |

## Closing the final three first exponents

The direct witnesses at `h=12,16` certify integer lower bounds with decimal floors **2544** and **2952**. Large roots originally found from public factor hints are accepted only after exact divisibility and locally replayed elliptic primality chains, embedded in the certificate. No online service is used by the checker.

At `h=1` the first pivot is Euler, so all other exponents are ordinary. The proof splits on the independently proved compulsory prime `441019876741`, whose additional exponent `k` has a strict raw tail `k ≥ 126`. The offline replay classifies 105 of its 125 pre-tail exponents as infeasible by integer tests, and replays strict forests for **all 20** arithmetic survivors. There are **zero** unproved nested siblings. The last exact leaf `k=10` has strict lower-bound decimal floor **2646**, using both newly certified large factors of `sigma(441019876741^10)/(2179·2922613)`. Those newly certified factors are not assumed additive to a separate forest; the certificate explicitly accounts for their root multiplicities within the recurrence.

| New receipt | SHA-256 |
|---|---|
| [Public66Ordinary](Public66Ordinary.json.gz) | `0c9ef8fbae3782f3d1f13569cbf5782d90cb75ea6b5b1668c765688ce63eccb9` |
| [Euler66Exact](Euler66Exact.json.gz) | `2375a6d4c84bf040fc0e9dd2056d4b8b9b8e79a71631468ad8a9218a536ecf2e` |

## Replay and ledger effect

```powershell
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/VerifyParent66.py
```

[VerifyParent66.py](VerifyParent66.py) regenerates the SHA-locked baseline domains, runs exact forest checks on the 22 directly covered first exponents, runs the [nested checker](ShortSplit.py) for `h=1`, rejects any duplicate or unproved exponent, and checks the sorted coverage against the independently derived list. This proves **one complete parent**, not the canonical key or a shard. Its second coordinate is the exact exponent `v_173=2`; it is not the distinct `42,10,66` parent with `v_173=10`, nor does this proof transfer to that parent. Relative to the [259-cell packet](MoreForests.md), the two new direct forests and the one fully exhausted Euler fiber add **3** distinct top-level exclusions to yield **262** out of **1,069**, leaving **807** across the other **21** expanded former-null parents. All previously enumerated 154 baseline cells are outside this packet. In particular the sibling `42,2,72` is still open here, with exact first exponents `{2,6,10,18}` at pivot `9460375336977361` in the receipts covered through this ledger.
