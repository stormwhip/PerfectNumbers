# Assisted `(7,24):f2:g1` heights 46 and 60

This batch works only on exact third heights 46 and 60 of the already published `18041773231` outer split, whose domain has 56 compatible heights and bare tail 225, at original bound `10^2400` and absent 19. It is manually directed; no whole second, first, key or shard follows from this batch by itself.

The compulsory sigma remainders at these heights (1555 and 2023 bits) resisted the short GMP-ECM tests (125 curves, B1=115000, Linux timeouts 30 and 28 s). No new narrow exact split was found; the most economical known next pivot `563514557` still had widths 35/27, so there was no bulk split. Instead [the producer](TwoEulerMid.py) factored only a small number of actual minimizing-witness residuals and grew forests on the same two prefixes.

- `h=60`: floor 2258→2421 (strict) in 3.37 s direct growth after changing the factor seed. The mandatory miss took 28.15 s; all actual witness probes together took about 2.75 s.
- `h=46`: floor 1981→2387 in 77.29 s direct growth after the first profile. The next profile used the new actual witnesses, producing labels from the exponents of `1042231887382483241`, `3106735073785722881`, `11596803025459` and `1434165642859`. One targeted direct pass reached strict floor 2402 in 7.79 s. This did not require a new generalized inference rule.

The [packet](TwoEulerMidPacket.json) and [receipt](TwoEulerMidReceipt.json) independently accept both requested heights, cold floors **2402 / 2403** respectively, with 469 ECPP chains and 102.13 s packaging/replay. SHA-256 `6e95a5c096d898cfa513a88c99f5023a03ccc8d1578dc6354936ea0bbd2edb85`. Both are exact leaves on the existing same pivot; no extra whole second is claimed.

The final acceptance uses the unchanged [LowTwo cold verifier](../Round6/LowTwo.py), including dual equal exact integer bounds, verified primes, and the existing exact outer pivot domain. Factor hints are not inputs to cold replay.
