# `(19,46)`, `q^6`: proof dependencies and ownership of counts

The frozen checkout is `b432094fc9f9811f2a35c4e36bad1884f19ba519`; [Q6Pins.json](<Q6Pins.json>) supplies SHA-256 for the frozen proof inputs and the three new proof datasets. The code verifies those hashes locally; ordinary mathematical replay is still required. Authorship labels below are the existing research packet names, not new credit.

| Stage | Frozen/our proof dependency | Exact liability discharged |
|---|---|---|
| Prime forcing | Night2400/C11 `DeepLeaves.json.gz`, SHA-256 `ba8eefff35a63aa1dc0c45fb0cd29d565d4f017ed9a2caa200f5930599a5d72b` + RootFiveNext kernel | ECPP for `q,A6`; deterministic primality for `D`; exact divisibilities. |
| True projections | FinalNight2400/TenNext `Verify46.py → VerifyAlternate.py → VerifyDOne.py` | 13 exact high second-children closed in original data, of which 5 belong to q^6 and 8 to q^10; all Euler cases. D raw domain 41: 23 excluded by alternate proofs, then D=1 excluded via 140 splits, 201 net-price terminals, 11 abundance terminals and 41 ECPP chains. Complete q^6 projection becomes 14×17. |
| Frozen rectangular enumeration | DualKeyBreakthrough2400/F `Forest238.json` + Conserved2400/C/Phase2 `Other46.py` and certified graph | 238 = 38 direct + 143 strict dual-forest + 57 open. No conditional price exclusions credited. |
| Frozen later roots | FlashOvernight2400/Batch `cert46_q6_closed.json` | 57 = 12 late root proofs, dual cold replay + 45 open. |
| New initial root bank | [Certificates.json](<Certificates.json>) | 45 = 4 + 41; disjoint exact same-grid pairs. |
| New witness growth | [GrowthCertsV2.json](<GrowthCertsV2.json>) | 41 = 24 + 17, 18 dual-forest + 6 strong exact-forest restrictions. |
| New truth cubes and exact splits | [Q6Final.json.gz](<Q6Final.json.gz>) | 17 = 17 + 0, every Boolean support mask closed with owner forests, exact abundance, rough parity or recursively exhaustive further valuations. |

One command runs the entire DAG and asserts the empty remainder. `VerifyQ6.py` does not accept a gap in inherited or new grid arithmetic, left out masks/values, probable primes, equality with the size threshold, or a partial cube:

```text
python -I -S -B -X int_max_str_digits=0 VerifyQ6.py --repo <frozen-baseline-checkout>
```

No other historical reports, alternate cube data, exploratory files or generated caches should be copied. The frozen checkout is a dependency, not another copy of the new data. The only named claim is `PROVED FULL FIRST FIBRE (19,46) v_q=6`; q^10 and q^12 remain and the containing shard is not closed. The condition fibre is distinct from a canonical shard.
