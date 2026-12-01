# Operational extension of the paid-multiplier chain

At `a=15,j=10`, charge the odd Euler multiplier only after extending the deterministic roughness of `Φ13(q)` to `3,132,664,618,244`. The exact unfactored thresholds in the Φ5 and Φ7 emitter cases are 1073 and 3,132,664,618,243, respectively, strictly less than the new roughness floor. With the disjoint multiplier included, the exact caps are 65 and 64,557,423. Neither an unfinished prime scan nor a partial emitter type is a proof.

The prime sieve uses the same checked [source](<Q12PrimeRoughPlus.cpp>) as the trillion replay, with a wider input guard and the same safe unsigned 128-bit modular arithmetic. To avoid replaying the old range yet again, [VerifyQ12RoughPlus.py](<VerifyQ12RoughPlus.py>) only runs the contiguous uncovered tail, explicitly pinning each first/last progression index. The previous range must already have been independently checked. [VerifyQ12MassPlus.py](<VerifyQ12MassPlus.py>) then verifies both types using the existing mass argument and exact [GMP Fermat filter](<Q12EulerSieve.cpp>). Both a=15 cold runs passed with exit 0. The contiguous rough tail checked 81,140,817,991 index positions (6,209,512,891 prime tests). The exact paid filter checked all 5 Φ5 multipliers (4 small divisors, 1 Fermat failure), and 4,368,547 Φ7 multipliers (3,930,874 small divisors, 430,046 Fermat failures and 7,627 exact root cuts). This proves `(15,10)` and gives 26 exclusions, 196 open in the full q^12 level domain. It adds no outside-source-only exclusion.

```text
g++ -O3 -std=c++17 Q12PrimeRoughPlus.cpp -o q12_prime_rough
g++ -O3 -std=c++17 Q12EulerSieve.cpp -lgmpxx -lgmp -o q12_euler_sieve
python -I -S -B -X int_max_str_digits=0 VerifyQ12RoughPlus.py --scanner ./q12_prime_rough --workers 4 --level 15
python -I -S -B -X int_max_str_digits=0 VerifyQ12MassPlus.py --scanner ./q12_euler_sieve --workers 4 --level 15
```

A subsequent level 14 requires roughness through `19,730,355,144,495`, about 638 billion additional progression terms. Its two paid caps would be 184 and 203,919,761. It is not included without independent full cold replay of both level-14 stages. `--run-bound` enforces Beijing 07:20 for the overnight run; omit it for future independent replay.
