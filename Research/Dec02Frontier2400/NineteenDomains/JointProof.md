# Feedback of parity reserve into the q^12 source budget

An extension of [the power-gap proof](<PowerProof.md>): the 222 inherited exterior linear Euler levels now admit **15 distinct exclusions** at `j=10,a=26..40`. The five newly excluded relative to the power-gap supplement are `a=26,27,28,29,30`. Thus **207** levels remain. If the optional large exact roughness scan is omitted, the smaller stand-alone result instead has **14** distinct exclusions (`a=27..40`) and **208** remaining.

## Disjoint reserve and arithmetic feedback

Continue with `X=19^46 q^12`, `Z=Φ13(q)`, `ell=2*19^a*q^10−1`, `c=v_r(Z)`, and `k=h−c` for the required internal emitter `r^h`. For `a=26..30`, the power gap leaves only `k=2`. With `h` ordinary and even, `c` must be even. Exact interval checks enforce `r^c<=Z` and `r^(c+k)>2ell/3` (since `σ(r^h)<3r^h/2` but `π|σ(r^h)`). They leave only `c=4`. Evenness is enough for the next step: `Z` is nonsquare, so `Z/r^c` is also nonsquare and has an odd exact valuation at some prime `s!=r` in `Z`. Since Euler is exterior, that prime takes one extra exponent in `N`, costing at least `R+1` for a complete roughness threshold `R`. The extra factor is disjoint from the emitter excess `t=r^k`. Hence the actual budget becomes

```
cap = floor(B/(X*Z*ell*(R+1))).
```

Substitute this **same** stricter `cap` into all three of `r>=ceil(Y/(H*cap))−2`, `r<=1+floor(W/(Y−3H*cap/2))` when the denominator is positive, and `r^k<=cap`. Intersect with the old interval already proved using `r^k>=t_min`, the primality-independent cyclotomic size bound, and the source mass constraint. The closed intervals are empty for each of the five specified levels. Every comparison is exact integer/rational and rounds conservatively.

## Roughness and replay

`Φ13(q)` is coprime to `q−1`, odd, and not divisible by 13. Every prime factor therefore has exact order 13 for `q`, and is `1 mod 26`. The verifier tests every candidate integer of that form (including composites), which is exhaustive for possible prime factors. Thresholds and the number of tested progression terms are:

| `a` | `R` | terms |
|---:|---:|---:|
| 26 | 7,561,728,052 | 290,835,694 |
| 27 | 56,000,000 | 2,153,846 |
| 28,29,30 (shared scan) | 1,000,000 | 38,461 |

For the largest threshold, the bundled exact C++ scanner computes `q^13 mod d` for every `d=1+26k` in the window; if not 1 then `d` cannot divide `Φ13(q)`, and if 1 it checks the entire `Φ13(q)` by ordinary base-10^9 Horner reduction. All products are within the selected integer width, including unsigned 128-bit operations above the simple limit. This is deterministic and has neither primality guesses nor a skipped endpoint. A hit, timeout, or wrong number of scanned terms fails the proof replay. Both the standalone scan and integrated cold replay of the largest cutoff passed.

```text
python -I -S -B -X int_max_str_digits=0 VerifyJoint.py --repo <frozen-baseline-checkout>
# optional largest scope (POSIX/WSL; build the bundled source):
g++ -O3 -std=c++17 RoughScanner.cpp -o q12_scanner
python3 -I -S -B -X int_max_str_digits=0 VerifyJoint.py --repo <frozen-baseline-checkout> --large --scanner ./q12_scanner
```

Co-locate [VerifyJoint.py](<VerifyJoint.py>), [JointLevels.json](<JointLevels.json>), [JointLevelsLarge.json](<JointLevelsLarge.json>), [JointCore.py](<JointCore.py>), [RoughCore.py](<RoughCore.py>), and [RoughScanner.cpp](<RoughScanner.cpp>) with the initial and power-gap files. No new complete first valuation, whole key or shard follows. The five pairs are disjoint from the 10 already counted, and neither subtotal is added to the unrelated `q^6` exact grid.
