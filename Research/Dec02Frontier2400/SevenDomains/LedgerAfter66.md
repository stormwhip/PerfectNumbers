# Expansion ledger after the first complete parent and a sibling cut

The [22 original domains](Proof.md) comprise 1,069 exact obligations and 22 strict tails. The [cumulative 259-cell packet](MoreForests.md) is disjoint. The [complete `42,2,66` receipt](Parent66Proof.md) adds two direct first exponents and one complete nested Euler first exponent, covering all 23 of that parent's original obligations. The distinct parent `42,10,66` is not part of this proof.

The [additional strict forest for `42,2,72|10`](Public72H10.json.gz) has decimal floor 2505 and SHA-256 `6e754576b3b001e2174c90a11612721b886174e0d0d02a101ae370849f72a15b`. Its pivot is `9460375336977361`. The [complete split for `42,2,72|6`](Nested72Complete.json.gz) uses compulsory 86-digit prime `65415293913810879186763765258759024743242170438623241990848261877725852093371788013473`. It rejects the strict tail `k ≥ 16`, 10 finite exponents by the arithmetic packet, Euler subcases `k=1,5` by exact abundancy, and all three remaining exponents `k=2,4,6` by strict forests. SHA-256 `bd560faaf6571836cca25c08c282231af9e79432c0f874eae917b5553ba0447d`. These two receipts leave `{2,18}` in that sibling.

Cumulative total (distinct, expressly excluding the previous 154 exact baseline cells): **264 excluded, 805 retained, one complete parent closed**. Among the 805 retained exponents are 736 ordinary and 69 Euler. The former 22 unresolved parents are now 21 open; no canonical key or shard closure is claimed.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/VerifyParent66.py
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/ReplayAll.py ForestWave2.json.gz ForestWave3a.json.gz CompactAtom.json.gz ForestWave4.json.gz ShortParents.json.gz ShortDeep.json.gz AdaptiveShort.json.gz AdaptiveShort2.json.gz AdaptiveShort3a.json.gz AdaptiveShort3b.json.gz ForestWave5.json.gz Euler72.json.gz OrdinaryShort.json.gz ForestWave6.json.gz Public66Ordinary.json.gz Euler66Exact.json.gz Public72H10.json.gz Nested72Complete.json.gz
```
