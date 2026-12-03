# Complete first fiber `(13,4):138`

For an odd perfect number at `N ≤ 10^2400` with canonical root 13 and exact `30941^138`, the [checker](Check.py) certifies the three distinct prime factors `130553249`, `34440401339604773`, and `Q=5819952044318223488626319858442305327` of the compulsory output `σ(30941^138)`. They each occur once in that output; their actual exponents in `N` need not be one. The source hints were obtained read-only from FactorDB, but the checker proves every prime and divisibility independently. The residual 559-digit quotient is never treated as prime or assigned a factor structure.

The regenerated exact `v_Q` domain is `{6,10,12,16}`. The bare monotone tail starts at 33 with one prepaid copy of `Q`. The [packet](Packet.json) excludes all four children, with no nested split. The two integer recurrences agree strictly above the cap for every forest:

| Exact `v_Q` | Roots | Owner edges | Base-10 floor |
|---:|---:|---:|---:|
| 6 | 5 | 76 | 2403 |
| 10 | 3 | 67 | 2454 |
| 12 | 5 | 18 | 2400 |
| 16 | 4 | 0 | 2452 |

The floor of 2400 is a rounded-down report; the exact integer exceeds `10^2400`. Twelve ECPP subjects are checked, including the pivot, with no unused subjects. The [receipt](Receipt.json) records exactly one new complete first fiber, and no key or shard. The [tests](Tests.py) cover the pinned domain, an out-of-domain child and the empty-witness control.

```sh
python -I -S -B Research/Dec04Frontier2400/Root1304/F138/Check.py
python -I -S -B Research/Dec04Frontier2400/Root1304/F138/Tests.py -v
```
