# Exact joint T/19 pricing for five low no-three coordinates

The [reusable checker](H1ZeroMarket.py) works only with the five `v5` labels `2,4,6,10,12` in the exact `(18,1,v3=0)` conditional partition. It does not factor the common Φ19 carrier or replace the earlier no-three mask.

Let an ordinary row `p^u` return `j,b` into `T,19`, and price its square by `p^(2u)/(T^j·19^b)^4`. The only unnamed rows that must be enumerated are those with price below one; omitting other rows can only weaken the lower bound. For `j>0`, `u+1<T` makes order one at `T` impossible, and the exact odd order `dT` divides both `T−1` and `u+1`. Its lifted primitive classes modulo `T^j` are complete and verified.

For `b>0` and `p≡1 mod19`, LTE gives `b=v19(u+1)`, so the minimal row height is at least `19^b−1≥2b`, and the CRT modulus needs only a factor `19`. Otherwise for `b>0`, the order `d` modulo 19 must be 3 or 9. Put `r=v19(u+1)`. LTE gives `b=r+v19(p^d−1)`, hence the exact lifted class modulo `19^(b−r)`, and `u≥d·19^r−1≥2(r+1)`. Since `b≤(r+1)(b−r)`, the combined modulus `M=T^j·19^(b−r)` satisfies `M^(2u)≥(T^j·19^b)^4`. This also holds for `p≡1 mod19` using `M=T^j·19`, and for `b=0` using `M=T^j`. Thus every discounted candidate lies **strictly below its CRT period**, including the ramified cases. There is no affine multiplier scan. To enumerate census bases use the least even height compatible with the index divisors; then verify all actual affordable heights and exact receiver valuations separately. A proof-free composite filter only rejects impossible bases, and a Fermat pass is not a prime certificate.

The named compulsory rows include the two larger proven factors of `σ(5^10)` and `σ(5^12)` when applicable. At one exact joint return vector the denominator is common, so the DP minimizes the product of underlying integer inputs. Every named column must be chosen; each exceptional unnamed base can be omitted or included once. Other fixed capacity guards are imposed only per row. The raw anonymous block and each disjoint odd valuation repayment restrict affordability but are never multiplied into the normalized price. A candidate overlapping the original carrier is allowed the raw budget, not the reduced one.

The frozen census visits **2,714** lifting representatives and retains 8 bases before branch-local affordability and sigma checks. No entire coordinate is eliminated. The exact lower logarithmic floors are:

| `v5` | Earlier T-only | This T/19 market |
|---:|---:|---:|
| 2 | 2053 | 2123 |
| 4 | 2054 | 2122 |
| 6 | 2067 | 2137 |
| 10 | 2053 | 2151 |
| 12 | 2054 | 2158 |

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/E/H1ZeroMarket.py --check
```

A positive-three extension would additionally require `p≡1 mod3` and the index divisor `3^a`. That extension is not used in the replay or its coverage counts.
