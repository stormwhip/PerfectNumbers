# `(31,268)`: no doubly-positive high Euler exponent

The [1/8 reserve plus the final exponent-9 proof](Reserve8Proof.md) left three exponent-5 coordinates, `(1,1),(2,1),(3,1)`. The [new verifier](VerifyReserve8Five.py) closes all three. It uses the same integer reserve bounds as the frozen grid, the already verified piecewise small-prime premium, and exact primality, satisfying both conditions `q≡1 mod 4` and `q+1=2·31^i·3229·k` with the exact valuations. Since `q≡−1 mod 31`, an internal Euler base can only lie in `C`; if so its prime order also forces `q≡1 mod 206`. The exhaustive finite scan finds no such candidate and exactly **155, 17, 4** exterior candidates in the three respective coordinates.

For each exterior candidate, the [factor ledger](Reserve8FiveFactors.json) supplies distinct ordinary roots outside the rough blocks and all fixed rows. Its exact supply-adjusted mass replaces the preliminary small-prime premium; the two prices are not multiplied. One tight candidate, `q=2602573`, uses a separate forced child bundle at ordinary exponent 2 of `6773383617757`. The alternative covers every larger even exponent with its own minimum price. The strict floors are at least 2400, 2405, 2403 in coordinate order, and the checker compares exact integer cross-products rather than rounded logarithms.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/VerifyReserve8Five.py
```

Consequently `(31,268)` has **no doubly-positive `α≥5` case** under the assumed size bound. This does not remove any additional coordinate from the separate linear-Euler grid, does not exhaust either single axis or the origin, and does not close the key or shard.
