# Second wave: ten more exact cell exclusions

The [domain certificate](Proof.md) expands 22 frozen `null` parents. The [first compact batch](CompactProof.md) excludes 45 distinct children. The [second wave](ForestWave2.json.gz) excludes **10 more** disjoint exact children of nine parents:

| Parent | Exact pivot exponent(s) |
|---|---|
| `42,2,6` | 162 |
| `42,2,8` | 162 |
| `42,2,10` | 162, 166 |
| `42,2,18` | 130 |
| `42,2,20` | 130 |
| `42,2,24` | 128 |
| `42,2,30` | 108 |
| `42,2,66` | 48 |
| `42,6,12` | 106 |

After this wave there are **55** exact cell exclusions and **1,014** explicit obligations among the formerly unexpanded parents, with **zero** entire parent closures. The other 154 previously expanded cells are out of scope for this packet.

## Replay

```powershell
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/Verify.py
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/VerifyCompact.py
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/VerifyBatch.py --name ForestWave2.json.gz
```

[VerifyBatch.py](VerifyBatch.py) cold-replays the coefficient bounds with [ForestCore.py](ForestCore.py), only standard-library arithmetic, and the SHA-locked domain package. The target's fixed rows first certify additional absences by exact abundancy inequalities, without charging any compulsory root twice. The forest verifier authenticates every vertex by deterministic sub-64-bit testing or the attached elliptic chains and checks forced roots, a unique owner per nonroot, reachability, and no cycles. All edges advance the lower bound only when the child's prime actually divides the parent's odd geometric sum at the exact exponent evaluated. For anonymous cofactors it strips all fixed/root/owner support; residual valuations then add across distinct sigma sources. It checks all compatible exponent slots to the finite head and takes the next raw power as a strict-coverage monotone tail bound; no named Euler and every allowed single Euler placement are priced. Source trees from the baseline are discovery hints only; the certificate is self-contained except for the independently reproducible initial domain. The final floor range is **2416–2980**. Certificate SHA-256: `508fddabf007c92e143ce463c3495e5f34b187eca57a54a25b6542f4756007bd`.
