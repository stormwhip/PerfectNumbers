# Anchor 2, secondary exponents 40 and 42: paid emitter projection

This projection alone does not close either original triple. Both are subsequently closed by the separate [grouped CRT replay](Anchor2X40CRT.md). The [integer replay](HighAnchor2.py) reconstructs the exact h6 rows and uses only authenticated named factors and the existing unramified return-price relaxation. No new factor was found by bounded trial and Pollard p−1 (`B1=150000`); no ECM was run.

| Secondary exponent | Named owners | Nonlinear floor | Exterior paid Euler cap floor | Internal positions / named Euler / named emitter / free emitter | Block-emitter envelopes | Single-residue subwindows |
|---|---:|---:|---:|---|---|---|
| 40 | 12 | 2615 | 544 | 0 / 0 / 0 / 0 | `Φ7: 17,249; Φ41: 7,256` | `13,974; 3,981` |
| 42 | 10 | 2613 | 536 | 0 / 0 / 0 / 0 | `Φ7: 18,269; Φ43: 11,484` | `15,499; 8,714` |

The two peeled blocks are pairwise coprime and exhaust the unnamed forced product. Every prime divisor of a peeled block is `1 mod 2k` for its prime index `k`; each block is nonsquare and a progression scan bounds the smallest prime that can supply the odd top-up. Only one emitter block is excluded from the paid balance, and its own parity reserve is likewise waived. For a linear Euler base `q` with exact return mass `M`, the ordinary emitter must satisfy `qH | σ(r^e)` for its exact joint return `H`. Taking the relaxed `q₀≥max(5,2M−1)`, the pre-price and disjoint paid size constraints imply `H≥2q₀²·raw/(3BM²)` and `2q₀²H<3U`. These bound the explicit return-vector search by an exact sorted integer interval, without dropping any simultaneous return allocations.

For the tabulated single-residue subset, `2q₀H>3Z` forces `r^e>Z` in its peeled block `Z`, hence `e>v_r(Z)`. The prepaid balance then gives `r≤floor(U/(q₀Z))<H`. These are eligible windows, **not** tested root classes or exclusions of their emitters. The other windows still require direct/reciprocal checks or a stronger bound. Nothing is added to whole-triple closure accounting.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/A/HighAnchor2.py
```
