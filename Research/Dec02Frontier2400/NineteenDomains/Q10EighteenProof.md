# Additive exclusion of the entire q^10, v_A10=18 row

This is disjoint from the 381 earlier all-Euler exclusions in [Q10Cells.json.gz](<Q10Cells.json.gz>). It requires that predecessor to have passed [VerifyQ10.py](<VerifyQ10.py>) against the same frozen baseline. The exact `f=18` row had 113 directly live `h=2,4,…,226` values; the pinned predecessor disposed of 25. The new [delta data](<Q10Eighteen.json.gz>) cover the remaining **88** values, 50 by dual plain forests, 37 by strengthened forests, and `(18,2)` by a complete 16-mask paid-support cube. Every upper and lower integer bound is applied to all Euler exponents and locations; there is no inherited `alpha>=5` assumption.

Run the additive receipt after the predecessor has independently passed:

```text
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/NineteenDomains/VerifyQ10Eighteen.py --repo .
```

The verifier checks the predecessor gzip SHA-256 `ca2b4a32496615cccd486dd646e56e5b60c8cebc65f30d90452768ec4327ee55`, certifies the relevant frozen primes and re-enumerates the exact necessary row from the frozen all-Euler direct projection. It replays every new forest and all support masks; no missing row is accepted. The new gzip is 281114 bytes, SHA-256 `4144e0a54667e5027546883703c7b031d29bbfc872eb64cbb3dbbb8d271530e4`. No duplicate copy of the existing gzip, historical proofs, or generator is required.

Together these prove `1534 = 469 excluded + 1065 open` in the full inherited q^10 joint grid, with second-coordinate rows `f=14,18,20` empty. **The first fibre `v_q=10` stays open**. This does not change the closed `v_q=6` fibre, the open `v_q=12` fibre, the full `(19,46)` key, or any shard.
