# Operational extension of the paid-multiplier chain

At `a=15,j=10`, charge the odd Euler multiplier only after extending the deterministic roughness of `Φ13(q)` to `3,132,664,618,244`. The exact unfactored thresholds in the Φ5 and Φ7 emitter cases are 1073 and 3,132,664,618,243, respectively, strictly less than the new roughness floor. With the disjoint multiplier included, the exact caps are 65 and 64,557,423. Neither an unfinished prime scan nor a partial emitter type is a proof.

The prime sieve uses the same checked [source](<Q12PrimeRoughPlus.cpp>) as the trillion replay, with a wider input guard and the same safe unsigned 128-bit modular arithmetic. To avoid replaying the old range yet again, [VerifyQ12RoughPlus.py](<VerifyQ12RoughPlus.py>) only runs the contiguous uncovered tail, explicitly pinning each first/last progression index. The previous range must already have been independently checked. [VerifyQ12MassPlus.py](<VerifyQ12MassPlus.py>) then verifies both types using the existing mass argument and exact [GMP Fermat filter](<Q12EulerSieve.cpp>). Both a=15 cold runs passed with exit 0. The contiguous rough tail checked 81,140,817,991 index positions (6,209,512,891 prime tests). The exact paid filter checked all 5 Φ5 multipliers (4 small divisors, 1 Fermat failure), and 4,368,547 Φ7 multipliers (3,930,874 small divisors, 430,046 Fermat failures and 7,627 exact root cuts). This proves `(15,10)` and gives 26 exclusions, 196 open in the full q^12 level domain. It adds no outside-source-only exclusion.

```text
g++ -O3 -std=c++17 Q12PrimeRoughPlus.cpp -o q12_prime_rough
g++ -O3 -std=c++17 Q12EulerSieve.cpp -lgmpxx -lgmp -o q12_euler_sieve
python -I -S -B -X int_max_str_digits=0 VerifyQ12RoughPlus.py --scanner ./q12_prime_rough --workers 4 --level 15
python -I -S -B -X int_max_str_digits=0 VerifyQ12MassPlus.py --scanner ./q12_euler_sieve --workers 4 --level 15
```

## Additional complete layer `(14,10)`

Both independent cold checks now pass. The [roughness receipt](Q12Rough14Coverage.json) covers 638,372,712,548 additional progression positions, with 46,177,879,266 prime tests, giving roughness through `19,730,355,144,495`. The exact raw and paid caps for Φ5 are 5,980 and 184, leaving 18 eligible multipliers (15 small divisors and 3 Fermat failures). For Φ7 the caps are 19,730,355,144,494 and 203,919,761; the 13,799,081 eligible multipliers partition into 12,417,838 exact small divisors, 1,357,340 Fermat failures, and 23,903 exact root checks. Thus the unrestricted level ledger is **27/222 excluded, 195 open**, exhausting all `j=10,a=14,…,40`. Replay both commands above with `--level 14`, after the independent level-15 roughness replay. `--run-bound` enforces Beijing 07:20 for the overnight run; omit it for future independent replay.
