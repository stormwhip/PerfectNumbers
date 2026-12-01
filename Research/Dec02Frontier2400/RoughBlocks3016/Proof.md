# `(7,12)`: closure of `42,10,30#16` by two rough nonsquare blocks

**New:** exclude the exact cell `42,10,30#16` under the canonical `(7,12)` assumptions. **Previously proved locally:** `42,10,30#18`, whose checkpoint forest is bundled and replayed below. The frozen `Residual4.json` restricts this parent to exactly `[16,18]`, so the parent `42,10,30` is now closed. This does not close the `(7,12)` key, its containing shard, or any other parent. This result does not duplicate the public `GeminiAppRevision20261201` closures `42,10,96#4` and `42,10,48#16`.

## Exact assumptions and forest

Let `N <= B = 10^2400` be an odd perfect number in the canonical `(7,12)` key (`19 ∤ N`). The exact rows for this cell are `(7,12), (16148168401,42), (173,10), (3,30), (1050148826719336195721,16)`, from `Domain.py` and `Residual4.json` at baseline `b432094fc9f9811f2a35c4e36bad1884f19ba519`. All five exponents are even. `[Verify.py](<Verify.py>)` proves the additional absences of `5,11,13` by exact integer abundancy comparisons before using them.

The bundled 5-root, 983-edge forest with head 64 yields the same exact integer `L` in the independently implemented `Verify7x12.forest_lower_indep` and the existing `Compose.Forest`. The verifier checks every vertex deterministically, including two bundled Pocklington proofs for newly used factors above `2^64`. It compares the exact integer with the bundled value and checks `floor(log10 L)=2389`, `R=floor(B/L)=34894973940`. Neither the serialized number, floor, nor certificate status flag is accepted in place of recomputation.

Put `x=Φ_43(16148168401)/7439`, `y=Φ_17(1050148826719336195721)`, and `U=xy`. The replay checks that `x,y>1` are coprime and nonsquare, that `D=xy·23·43·683·102673·4404047`, and that `U` is coprime to the fixed rows and to every forest vertex. The forest's baseline factor is exactly `XU`, with `X` the product of the fixed exact prime powers.

## Why roughness supplies a new factor (no squarefreeness assumption)

Write `N_{∥U}` for the part of `N` supported on the primes of `U`. The forest prices its vertices and the odd residual factors of the active vertex sigmas after stripping the entire support of `X D ∏owners`. Thus those factors price the complementary part, not `N_{∥U}`. In particular the proof of the forest recurrence, with `U` omitted from the baseline factor, yields `N/N_{∥U} >= L/U`. This is a bound from disjoint prime support in the *actual branch*, not an inference from the numerical gcd of two lower bounds. The recurrence permits at most one Euler exponent in the forest; it remains valid whether or not the actual Euler prime is among its vertices.

Since `x` and `y` are coprime and there is only one Euler prime, at least one of the two blocks, say `w`, has no Euler prime in its support. Its nonsquareness gives some prime `r` with odd `v_r(w)`. Because `w | N` and `r` is not the Euler prime, `v_r(N)` is even, so `v_r(N) >= v_r(w)+1`. The other block already divides `N_{∥U}` on disjoint support. Therefore `N_{∥U} >= U*r`. Both blocks have no prime divisor `<=R`, hence `N >= (L/U)·U*r >= L(R+1) > B`. This works even if either block contains repeated prime factors.

## Exhaustive arithmetic receipts

For a prime divisor `q` of `Φ_d(a)` with `d` an odd prime, `q` does not divide `a` because the geometric sum is 1 modulo `q` if `q|a`. If `q|a−1`, then `q|d`; otherwise `a` has exact order `d` modulo `q`. The exceptional primes `2,d` are checked directly for the quotient blocks. All other candidates are exactly covered by `q=1+2dk`, `1<=k<=floor((R−1)/(2d))`.

- [Segmented sieve plus exact GMP reduction](<Rough.cpp>): sieve primes through `floor(sqrt(R))`; for each such prime coprime to `2d`, strike the progression of solutions to `1+2dk≡0 (mod p)` starting at `q>=p²`. Each composite in the candidate progression is struck by its smallest prime factor, and no prime is struck. Test every surviving prime by an exact division remainder of the full quotient. Results: `d=43`: `K=405755510`, `35767957` primes; `d=17`: `K=1026322762`, `93892229` primes. No factor.
- [Independent direct scanner](<RoughIndependent.cpp>): no GMP, no sieve, no primality routine. Visit every `k` in both progressions, keeping an exact count. If `a^d != 1 (mod q)`, the candidate cannot divide the full geometric sum. Otherwise evaluate the geometric sum modulo `c*q` by Horner arithmetic (`c=7439` or `1`). Given `c|Φ_d(a)`, a zero is equivalent to `q|Φ_d(a)/c`, including composites and without a modular inverse. Both full scans completed with no divisor (`405755510`, `1026322762` candidates). Any hit, interrupted scan, or mismatched receipt rejects.

## Replay

Requires Python 3.11+ and the frozen repository's published forest/primality code and data (not the overnight cache). The two data files [new forest](<Forest16.json>) and [Pocklington](<PrimeCertificates.json>), plus the [old sibling forest](<Forest18Baseline.json>), are bundled. The new proof does not depend on local `run_overnight` files except that the helper auto-discovers that path when run in the original research workspace without `--repo`. Windows users can run the same commands inside Ubuntu WSL, using `/mnt/e/...` in place of `E:\...`. No network or Python third-party library is used for replay.

```sh
# In this packet's directory, Linux or WSL:
g++ -O3 -std=c++17 Rough.cpp -lgmp -o Rough
g++ -O3 -std=c++17 -fopenmp RoughIndependent.cpp -o RoughIndependent
python3 -I -S -B Verify.py --repo /path/to/PerfectNumbers \
  --rough ./Rough --independent-rough ./RoughIndependent --workers 5
```

The `--independent-rough` option is an additional check and may be omitted; the segmented scan remains mandatory. The segmented scanner has a 180-second internal budget per block; the direct scanner defaults to 300 seconds per block, configurable with `--independent-seconds`. Exceeding a budget is failure, never partial credit. The bundled sibling checks `floor=2426` in both integer recurrences and is not counted as a new cell.
