# `(19,46):q^12`: overlap-safe payments for exterior-only emitters

The exact rough cutoff `R=19,730,355,144,496` follows from the contiguous [prime progression](VerifyQ12RoughPlus.py) replay at levels 15 and 14. It does not require the paid arithmetic for `(14,10)`. This proof treats only situations in which the exponent-1 Euler prime `π=2·19^a·q^7·t−1` and its ordinary source are outside `Z=Φ13(q)`. Nothing is subtracted from the full `q^12` grid.

For an overlap `r^e || t` with an emitter `r^h` and `h≥e`, write `σ(r^h)=πw`. Reducing modulo `r^e` gives `w≡−(r^e−1)/(r−1)`. The least positive residue implies `r^h>πw(r−1)/r>πr^e(r−2)/r≥πr^e/3`. Charge `t/r^e` disjointly, as every multiplier prime is outside `Z` and the fixed bases. With a disjoint emitter, `r^h>2π/3` and the entire `t` is disjoint. The same strictly monotone necessary inequality, `XZ R π²t<3·10^2400`, therefore holds in either case. At `(29,7)` it improves the complete cap from 369,379,576 to 648,622; at `(28,7)` the cap is 4,618,429.

All remaining candidates are exact: deterministic small divisors, then exact Fermat failures, then all overlapping emitter exponents and disjoint multiplicative-order roots. Fermat passes are never treated as prime certificates. The disjoint interval has `3≤r<π`; conditional on π being prime the roots of `r^(h+1)=1` are exhausted by the verified generator of order `gcd(h+1,π−1)` (the base `r=1` cannot occur). Each submitted row must fail; no result depends on skipping a pseudoprime.

| `a` at `j=7` | Complete multiplier cap | Eligible | Exact divisor / Fermat failure / full checks | Disjoint root rows |
|---:|---:|---:|---:|---:|
| 31 | 1,023,212 | 484,679 | 443,049 / 40,674 / 956 | 3 |
| 30 | 19,441,030 | 9,208,909 | 8,419,028 / 771,369 / 18,512 | 3 |
| 29 | 648,622 | 307,242 | 280,702 / 25,892 / 648 | 28 |
| 28 | 4,618,429 | 2,187,677 | 1,999,777 / 183,536 / 4,364 | 122 |
| 27 | 32,884,914 | 15,577,065 | 14,240,990 / 1,304,585 / 31,490 | 501 |

From this directory, compile the [GMP scanner](Q12EulerExteriorSieve.cpp) and run the [original bounded verifier](VerifyQ12Exterior31.py) on levels 31 and 30, and the [overlap-safe verifier](VerifyQ12ExteriorOverlap.py) on 29, 28 and 27:

```sh
c++ -O3 -std=c++17 Q12EulerExteriorSieve.cpp -lgmp -o /tmp/PNQ12EulerExteriorSieve
python -I -S -B VerifyQ12Exterior31.py --scanner /tmp/PNQ12EulerExteriorSieve --level 31 --workers 2
python -I -S -B VerifyQ12Exterior31.py --scanner /tmp/PNQ12EulerExteriorSieve --level 30 --workers 2
python -I -S -B VerifyQ12ExteriorOverlap.py --scanner /tmp/PNQ12EulerExteriorSieve --level 29 --workers 2
python -I -S -B VerifyQ12ExteriorOverlap.py --scanner /tmp/PNQ12EulerExteriorSieve --level 28 --workers 2
python -I -S -B VerifyQ12ExteriorOverlap.py --scanner /tmp/PNQ12EulerExteriorSieve --level 27 --workers 3
```

Relative to the earlier 72 exterior-only levels, this leaves **67**: 40 at `j=6` and `a=0,…,26` at `j=7`. The unrestricted level ledger is unaffected.
