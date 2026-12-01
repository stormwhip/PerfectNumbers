# Additional isolated forest batches

The [first four waves](NextWaves.md) prove 97 strict exact cell exclusions from 1,069 explicit obligations in 22 formerly unexpanded parents. This note records a disjoint fifth wave and the focused short-parent wave. No entire parent or key closes.

| Certificate | Exact cells | Parents touched | Decimal floors of strict lower bounds | SHA-256 |
|---|---:|---:|---:|---|
| [ForestWave4](ForestWave4.json.gz) | 40 | 19 | 2451–4253 | `cde403c35baa62db731c4824350e923378c07c68dc030f19ef91d07e4961cf28` |
| [ShortParents](ShortParents.json.gz) | 14 | 2 | 2435–2928 | `4521afd5bead30154c20b673f1da4d53fd2e295e3c00929fbd41b14a910ea87d` |
| [ShortDeep](ShortDeep.json.gz) | 5 | 2 | 2476–2803 | `97db69252e13cc01e7e7976dc0e93ffc846041d0d56222527c74a2a36b7d4f9c` |
| [AdaptiveShort](AdaptiveShort.json.gz) | 5 | 1 | 2443–2518 | `4662b1616ab0bc8c06424fc46d5555e1bf1610eb27e1c47f95b13b6efdc72376` |
| [AdaptiveShort2](AdaptiveShort2.json.gz) | 4 | 2 | 2442–2644 | `fbcc5d326ec11bc3065782a032af46919b2fcc34a5f72c285f0e202b5dc8b210` |

As explained for [the earlier forest wave](ForestProof.md), forest edges are hints unless activated by actual divisibility. Cold replay authenticates every vertex, its ownership, the finite head and tail, exact row capacities, abundance-proved absences and all possible Euler placements.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/ReplayAll.py ForestWave2.json.gz ForestWave3a.json.gz CompactAtom.json.gz ForestWave4.json.gz ShortParents.json.gz ShortDeep.json.gz AdaptiveShort.json.gz AdaptiveShort2.json.gz
```

Together the nine waves give **165** excluded and **904** retained, with zero full parents excluded. The two targeted parents have five (`42,2,66`) and eight (`42,2,72`) residual obligations, from their initial 23 and 25 respectively. Newly expanded children are not part of the baseline's 154 already explicit obligations.
