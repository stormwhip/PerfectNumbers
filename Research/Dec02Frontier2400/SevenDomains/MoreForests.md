# Additional isolated forest batches

The [first four waves](NextWaves.md) prove 97 strict exact cell exclusions from 1,069 explicit obligations in 22 formerly unexpanded parents. This note records a disjoint fifth wave and the focused short-parent wave. No entire parent or key closes.

| Certificate | Exact cells | Parents touched | Decimal floors of strict lower bounds | SHA-256 |
|---|---:|---:|---:|---|
| [ForestWave4](ForestWave4.json.gz) | 40 | 19 | 2451–4253 | `cde403c35baa62db731c4824350e923378c07c68dc030f19ef91d07e4961cf28` |
| [ShortParents](ShortParents.json.gz) | 14 | 2 | 2435–2928 | `4521afd5bead30154c20b673f1da4d53fd2e295e3c00929fbd41b14a910ea87d` |
| [ShortDeep](ShortDeep.json.gz) | 5 | 2 | 2476–2803 | `97db69252e13cc01e7e7976dc0e93ffc846041d0d56222527c74a2a36b7d4f9c` |
| [AdaptiveShort](AdaptiveShort.json.gz) | 5 | 1 | 2443–2518 | `4662b1616ab0bc8c06424fc46d5555e1bf1610eb27e1c47f95b13b6efdc72376` |
| [AdaptiveShort2](AdaptiveShort2.json.gz) | 4 | 2 | 2442–2644 | `fbcc5d326ec11bc3065782a032af46919b2fcc34a5f72c285f0e202b5dc8b210` |
| [AdaptiveShort3a](AdaptiveShort3a.json.gz) | 1 | 1 (`42,2,72`, h=12) | 2445 | `6a8f2dab65d6f1c1445ae9dac23eeb4b283a781692b5bbdceb2df63eaf3dbedb` |
| [AdaptiveShort3b](AdaptiveShort3b.json.gz) | 1 | 1 (`42,2,66`, h=22) | 2438 | `11f17572fe0bcb3d4c25514d957f7f281dad63d1357adf30a2e15206a960b000` |
| [ForestWave5](ForestWave5.json.gz) | 40 | 20 | 2462–4206 | `e3199e7eba511a08b60e6154d4e8dd5c40281cab15f0270a531d0c66ae3e6ed3` |
| [Euler72](Euler72.json.gz) | 1 | 1 (`42,2,72`, h=1) | 2453 | `f5908cd17bbdd01cba6ae901ce75e0922d77fdadbf7ad701f3d2b18197c95517` |
| [OrdinaryShort](OrdinaryShort.json.gz) | 3 | 2 | 2450–2496 | `fb5f00ad5e162d6e1f37e06be397cb712038505bca17cdec7730f85e34990849` |
| [ForestWave6](ForestWave6.json.gz) | 48 | 15 | 2498–4026 | `0f169d0cb14023ea671f1566deccd642347ad600992f285ffa3a895610123fd6` |

As explained for [the earlier forest wave](ForestProof.md), forest edges are hints unless activated by actual divisibility. Cold replay authenticates every vertex, its ownership, the finite head and tail, exact row capacities, abundance-proved absences and all possible Euler placements.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/ReplayAll.py ForestWave2.json.gz ForestWave3a.json.gz CompactAtom.json.gz ForestWave4.json.gz ShortParents.json.gz ShortDeep.json.gz AdaptiveShort.json.gz AdaptiveShort2.json.gz AdaptiveShort3a.json.gz AdaptiveShort3b.json.gz ForestWave5.json.gz Euler72.json.gz OrdinaryShort.json.gz ForestWave6.json.gz
```

Through `ForestWave6`, the disjoint packets give **259** excluded and **810** retained (740 ordinary, 70 Euler), with zero full parents excluded. The targeted parents have only `{1,12,16}` (`42,2,66`) and `{2,6,10,18}` (`42,2,72`) left, from their initial 23 and 25 respectively. Newly expanded children are not part of the baseline's 154 already explicit obligations.
