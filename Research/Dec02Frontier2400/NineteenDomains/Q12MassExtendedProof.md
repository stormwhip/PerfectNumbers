# Paid-multiplier extension to `(a,j)=(16,10),(17,10),(18,10)`

The exact disjoint-payment lemma is unchanged from [Q12MassProof.md](<Q12MassProof.md>). All three extra levels use only the already verified roughness through `1,023,003,350,461`; no larger roughness claim is required. The conservative raw caps are all strictly smaller than `1,023,003,350,462`, so every true odd multiplier remains coprime to `Z`. The exact paid caps and arithmetic replay counts are:

| `a` | `(k,c)` | paid cap | exact eligible `t` | small divisor | failed Fermat | explicit roots checked |
|---:|:---:|---:|---:|---:|---:|---:|
| 18 | (2,4) | 393139 | 26603 | 23907 | 2638 | 58 |
| 17 | (2,2) | 3 | 0 | 0 | 0 | 0 |
| 17 | (2,4) | 2476098 | 167556 | 150912 | 16385 | 259 |
| 16 | (2,2) | 17 | 2 | 2 | 0 | 0 |
| 16 | (2,4) | 15595130 | 1055309 | 949764 | 103768 | 1777 |

At `c=2`, the exact ordinary exponent `h=4` gives `π|Φ5(r)` and order 5 modulo a viable `π`; at `c=4` the analogous prime order is 7. The smaller Φ5 cases use direct Python integer divisibility. The accelerated GMP-backed [filter](<Q12EulerSieve.cpp>) marks only exact congruence classes of divisible candidates and computes exact modular powers on every unmarked candidate. Python verifies complete scope, all output endpoints, counts and potentially viable roots using divisibility `r^c|Z` and the exact moving interval. This checks the entire necessary `(k,c)` set at each of the three levels.

```text
g++ -O3 -std=c++17 Q12EulerSieve.cpp -lgmpxx -lgmp -o q12_euler_sieve
python -I -S -B -X int_max_str_digits=0 VerifyQ12Mass.py --repo <frozen-checkout> --min-a 16 --scanner ./q12_euler_sieve --workers 3
```

This invocation replayed the whole mass layer `a=16..24` and exited 0. Combined with the frozen, joint, and trillion progression evidence, it gives **25 full-level exclusions, 197 open**, excluding precisely `(16,10)…(40,10)`. The stricter exterior-source-only eligible count remains 77. This is not a q^12 fibre, key, or shard closure.
