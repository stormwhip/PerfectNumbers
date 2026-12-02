# Full closure of the frozen `42,2,24` parent of canonical `(7,12)`

Assume an odd perfect number `N ≤ 10^2400` with exact rows `(7,12)`, `(16148168401,42)`, `(173,2)`, `(3,24)` and the canonical exclusion `19∤N`. The [frozen null parent](../../GeminiMorning2400/Key7x12/Residual4.json) is distinct from the two previously closed parents [`42,2,66`](Parent66Proof.md) and [`42,2,72`](Parent72Proof.md).

The [exact domain](Domains.json) certifies `391151` as compulsory. The first exponent `h` has a strict tail `h ≥ 270`; of the 269 pre-tail exponents, 235 have exact arithmetic contradictions. All 34 residues are ordinary; the required prime is `3 mod 4`, so it cannot carry Euler's component. The other 34 exponents are reconciled as follows:

| Exact `h` | Certificate |
|---|---|
| `2` | [Nested24H2Exact](Nested24H2Exact.json.gz) |
| `6,18,20,28,30,36,40,42,46,48,52,58,60,66,70,72,78,82,86,88,92,96,100,102` | [SupportFamily24Exact](SupportFamily24Exact.json.gz) |
| `106,108,110,112` | [ForestWave6](ForestWave6.json.gz) |
| `122` | [ForestWave5](ForestWave5.json.gz) |
| `126` | [ForestWave3a](ForestWave3a.json.gz) |
| `128` | [ForestWave2](ForestWave2.json.gz) |
| `130,132` | [Compact45](Compact45.json.gz) |

For every listed support case, `11` is compulsory, so the eight effective masks distinguish presence or absence of `13,17,23`. Exact size/abundancy inequalities rule out every mask except the all-absent one; the companion verifier derives any further small-prime bans from exact integer comparisons. Each all-absent case is then excluded by a verified strict forest.

For `h=2`, split on `488816281`, exactly dividing the first pivot's emission. The verifier proves the strict tail `k ≥ 172` and rejects 144 pre-tail values by exact arithmetic; of the 27 remaining values, ten are unconditionally excluded by the authenticated abundancy witnesses and 17 by strict forests. This includes the once-hard `k=18` (floor **2754**) and `k=2` (floor **2474**). The latter does not require factoring the 184-digit block in the emission of the next forced prime.

[VerifyParent24.py](VerifyParent24.py) regenerates the [domain arithmetic](DomainCore.py), then cold-replays the seven packet entries above and requires equality with the exact residual exponent set and no overlaps. It needs no network, factoring tool, discovery file, or external library. SHA-256: [SupportFamily24Exact](SupportFamily24Exact.json.gz), `2c3ee4d2f5013ac3b026fdf3a7a10669582996f02d3f2ebf2558e2cebff41c90`; [Nested24H2Exact](Nested24H2Exact.json.gz), `2f1f4ff9a56b0df6e12f7cbf5e85b47c5f73b6f83491981d98d209630e2ade90`.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/VerifyParent24.py
```

This adds 25 exclusions relative to the verified 266-cell ledger. The combined exact domain has **291 of 1,069 excluded and 778 retained** (709 ordinary, 69 Euler), **three** whole parents closed, and 19 of the former 22 still open. This is not a closure of `(7,12)` or of a shard.
