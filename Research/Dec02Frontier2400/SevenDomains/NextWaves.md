# Thirty forest closures and twelve certified-atom closures

This follows the [22 exact domains](Proof.md), [45 compact cells](CompactProof.md), and [10 forest cells](ForestProof.md). The packets here are disjoint from both earlier batches and from each other, as checked by [ReplayAll](ReplayAll.py). No entire parent or shard closes.

| Certificate | Distinct exact cells | Parent prefixes touched | Exact decimal floor range | SHA-256 |
|---|---:|---:|---:|---|
| [ForestWave3a](ForestWave3a.json.gz) | 30 | 14 | 2470–3904 | `45d95e5f719e87d59ea9a97f1a0a8c775a25ed933d67febe251fbaf72e7ce0e8` |
| [CompactAtom](CompactAtom.json.gz) | 12 | 9 | 2430–2603 | `c51f72cfbc845b3d676b4f837a51f767d4e75ec34d28b9ed5fd5a20f90847a4f` |

The first packet uses the same independently validated, capacity-aware recurrence as the [second wave](ForestProof.md). The second uses the [one-root compact pricing](CompactProof.md) with newly identified factors of cyclotomic divisors of the exact pivot-row sigma. When a prime exceeds `2^64`, an elliptic primality chain is packaged and independently replayed by [forest core](ForestCore.py); the factor must also divide the exact `D` before pricing. The proof imports no PARI, ECM, external factor database, discovery rank, or probable-prime labels. The same `v_8576317=80` closure applies to all three `42,6,{12,16,18}` parents. Each target is separately repriced, including its own Euler case.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/Verify.py
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/ReplayAll.py
```

Cumulative result on these 22 parents: **97** exact child closures from the **1,069** explicit obligations; **972** remain. The other 154 previously expanded cells are disjoint and not modified by this packet.
