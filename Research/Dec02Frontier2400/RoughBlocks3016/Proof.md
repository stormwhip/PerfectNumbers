# `(7,12)`: exact-cell closure by rough nonsquare blocks

**New:** exclude ten exact cells under the canonical `(7,12)` assumptions, completing five parents. The newly completed parents are `42,10,30`, `42,2,96`, `42,10,46`, `42,2,60`, and `42,10,60`. The other five new exact closures (`42,10,52#18`, `42,10,28#18`, `42,10,16#18`, `42,2,42#16`, and `42,2,36#18`) do not finish their parents. **Previously proved locally:** `42,10,30#18`, whose checkpoint forest is bundled and replayed below. The frozen `Residual4.json` restricts this parent to exactly `[16,18]`, so the parent `42,10,30` is now closed. The parents `42,10,52`, `42,10,28`, and `42,10,16` remain open at `#16`. Previously closed siblings of `42,2,96` and `42,10,46` are also bundled and replayed; prior proofs are not counted as new cells. These results do not close the `(7,12)` key, its containing shard, or any other parent. None duplicates the public `GeminiAppRevision20261201` closures `42,10,96#4` and `42,10,48#16`.

[Machine-readable coverage manifest](<Manifest.json>). Terms such as “closed parent” are relative to the previously covered exponents of frozen `Residual4.json`; bundled old exact proofs are explicitly separate from new credit.

## `42,10,30#16`: exact assumptions and forest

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

## `42,10,52#18`: conditioning on where the Euler prime occurs

The five exact rows are `(7,12), (16148168401,42), (173,10), (3,52), (1050148826719336195721,18)`. The same canonical and independently checked abundance exclusions apply. The [bundled forest](<Forest5218.json>) has 5 roots and 781 edges, head 64. Both integer engines agree exactly on the usual lower bound `L` (decimal floor 2359) and on the all-even forest bound `L0` (decimal floor 2444).

Let `V` be the set of forest vertices. If the actual Euler prime is not in `V`, every forest vertex that occurs has even exponent; the all-even forest recurrence applies and `N>=L0>B`. This case includes any Euler prime in a residual sigma factor or in an unpriced block; neither a residual factor nor a bare exponent tail asserts that the Euler prime is in the tree. If the actual Euler prime is in `V`, then all of the following disjoint nonsquare blocks are outside the Euler support: `Φ43(16148168401)/7439`, `Φ19(1050148826719336195721)/95975126171`, and `q=3747607031112307667` (the deterministically proved 64-bit prime satisfying `Φ53(3)=2586083 q`). Their product `U` is the exact unrooted part of `D`, and is coprime to exact rows and forest vertices. Thus `L/U` bounds the complementary support just as above. The prime block contributes one extra factor `q`; the two anonymous blocks both contribute one extra prime `>80000000000`. This gives `N >= L*q*(80000000001)^2 > B` by exact integer arithmetic. No assumption of squarefreeness on either anonymous block is used.

For the 80-billion screens, the GMP scanner visits 79,167,829 surviving `d=43` primes (`K=930232558`) and 184,721,104 surviving `d=19` primes (`K=2105263157`), with zero hits. [Verify5218.py](<Verify5218.py>) separately recomputes the forest, both Euler cases, and these scans. Only the exact cell `42,10,52#18` is new here; even with the already verified `#2`, the parent `42,10,52` remains open at `#16`.

## `42,10,28#18`: reusing the certified `Φ43` and `Φ19` blocks

The same argument applies with exact row `3^28` in place of `3^52`. The [6-root, 740-edge forest](<Forest2818.json>) has all-even lower bound with floor 2454, so it excludes the Euler-outside-forest case. The usual bound `L` has floor 2387. In this exact state the unrooted `D` is the product of precisely the same coprime nonsquare `Φ43` and `Φ19` quotient blocks as above. For Euler inside the forest, their extra prime multipliers are greater than `34894973940` and `80000000000`, respectively. [Verify2818.py](<Verify2818.py>) checks the full-support disjointness, both recurrence equalities, both quotient roughness scans, and `L*34894973941*80000000001 > B`. The parent is still open at `#16` relative to previous coverage.

## `42,10,16#18`: a single nonsquare block suffices when Euler is in the forest

The [5-root, 770-edge forest](<Forest1618.json>) uses exact row `3^16` and excludes the Euler-outside-forest case with all-even floor 2444. If Euler is in the forest, the same `x=Φ43(16148168401)/7439` has no Euler prime in its support. Its support is disjoint not only from all vertices and exact rows but also from the quotient of the forest baseline by `x`. The usual forest floor is 2396 and `floor(B/L)=6688`. The [deterministic replay](<Verify1618.py>) rechecks 21 surviving primes among 77 progression terms (independent scanner: all 77 terms) and proves `L*6689>B`. No full decomposition of the complementary unpriced part of `D` is used. Parent remains open at `#16`.

## Two additional direct forest certificates

The [forest batch](<ForestBatch.json>) excludes `42,2,42#16` and `42,2,36#18` with the canonical absence of `19` and the individually verified abundance absence of `5`. In each exact state both frozen integer recurrences agree on the serialized bound, with decimal floors 2441 and 2451, respectively. The [extra Pocklington entries](<ForestBatchPrimeCertificates.json>) are checked before use by [VerifyForestBatch.py](<VerifyForestBatch.py>), with other primes supplied by the frozen deterministic prime bank. The remainder of `42,2,42` is `#4,#6`, and the remainder of `42,2,36` is `#6,#10,#16`, relative to the prior local coverage. Neither parent is claimed closed here. ECM aided discovery only; the verification does not require ECM or trust a factorization presented as complete.

## `42,2,96#4`: whole-parent closure by a 115-digit pivot split

The exact rows are `(7,12), (16148168401,42), (173,2), (3,96), (48845962828028421155731228333,4)`. This is distinct from the public `42,10,96#4`: the exponent of `173` here is **2**, the proved abundance exclusions are only `(5,)`, and all forests are evaluated afresh for this target. The two cells share the 115-digit prime `Q=Φ5(48845962828028421155731228333)`; its recursive Pocklington proof is included. In [Parent96.json](<Parent96.json>), the auxiliary forest omits `Q` from every vertex, and `v_Q(D)=1`. By the same support-separation argument, its exact bound `L` yields `N >= (L/Q) Q^v` when `v=v_Q(N)`. The auxiliary floor is 2146 and the verifier checks `(L/Q) Q^4 > B`. Hence `v>=4` is impossible; `v=3` is incompatible with Euler's exponent condition; and exact `v=1,2` are excluded by two dual-replayed forests at floors 2408 and 2630. No other exponent remains. The frozen parent domain is `[2,4]`; [VerifyParent96.py](<VerifyParent96.py>) additionally replays the already-proved [old `#2` certificate](<Parent96Baseline2.json>) without the overnight cache. This closes a second whole parent, `42,2,96`, with only `#4` counted as new.

## `42,10,46#16`: a third whole parent using two rough blocks

The state uses exact row `3^46` (and the other rows of `42,10,30#16` unchanged). The [packet](<Parent46.json>) contains a 6-root, 2613-edge forest with ordinary floor 2379 and all-even floor 2460. If Euler is outside, the all-even forest closes. Otherwise the two disjoint forced blocks `Φ43/7439` and `Φ17` (the same pair as for `42,10,30#16`) both get the non-Euler valuation lift. [VerifyParent46.py](<VerifyParent46.py>) replays both complete scans through `R=34894973940`, the two deterministic new Pocklington entries, and the exact comparison `L(R+1)^2 > B`. It also replays the previous `#18` forest at floor 2412, exhausting the frozen domain `[16,18]`.

## `42,2,60#6` and `42,10,60#6`: two singleton parents with shared new prime roots

Set `P=105293313660391861035901`. For each parent, `Residual4.json` leaves that pivot only at exponent 6. Three new certified primes `718901021320819`, `4410884419161208787`, and `64663566214386726581` divide `Φ7(P)`, so all three are roots in both new forests, irrespective of the remaining cofactor's factorization. [VerifyParents60.py](<VerifyParents60.py>) proves these primes and the joint exact divisibility, rechecks the individual absence scopes `(5,)` and `(5,11,13)`, and evaluates the [bundled forests](<Parents60.json>) by both engines: floor 2448 (6 roots / 3271 edges) for `42,2,60#6`, and 2530 (7 roots / 3372 edges) for `42,10,60#6`. Both whole parents are now closed. Factor discovery has no place in replay and no full factorization is assumed.

## Replay

Requires Python 3.11+ and the frozen repository's published forest/primality code and data (not the overnight cache). The two data files [new forest](<Forest16.json>) and [Pocklington](<PrimeCertificates.json>), plus the [old sibling forest](<Forest18Baseline.json>), are bundled. The new proof does not depend on local `run_overnight` files except that the helper auto-discovers that path when run in the original research workspace without `--repo`. Windows users can run the same commands inside Ubuntu WSL, using `/mnt/e/...` in place of `E:\...`. No network or Python third-party library is used for replay.

Run `bash RunAll.sh --repo /path/to/PerfectNumbers --workers 5` for all certificates and both independent scanners. [RunAll.sh](<RunAll.sh>) compiles the two scanner binaries locally; do not commit the generated executables. Equivalent individual commands:

```sh
# In this packet's directory, Linux or WSL:
g++ -O3 -std=c++17 Rough.cpp -lgmp -o Rough
g++ -O3 -std=c++17 -fopenmp RoughIndependent.cpp -o RoughIndependent
python3 -I -S -B Verify.py --repo /path/to/PerfectNumbers \
  --rough ./Rough --independent-rough ./RoughIndependent --workers 5
python3 -I -S -B Verify5218.py --repo /path/to/PerfectNumbers \
  --rough ./Rough --independent-rough ./RoughIndependent --workers 5
python3 -I -S -B Verify2818.py --repo /path/to/PerfectNumbers \
  --rough ./Rough --independent-rough ./RoughIndependent --workers 5
python3 -I -S -B Verify1618.py --repo /path/to/PerfectNumbers \
  --rough ./Rough --independent-rough ./RoughIndependent --workers 5
python3 -I -S -B VerifyParent46.py --repo /path/to/PerfectNumbers \
  --rough ./Rough --independent-rough ./RoughIndependent --workers 5
python3 -I -S -B VerifyForestBatch.py --repo /path/to/PerfectNumbers
python3 -I -S -B VerifyParent96.py --repo /path/to/PerfectNumbers
python3 -I -S -B VerifyParents60.py --repo /path/to/PerfectNumbers
```

The `--independent-rough` option is an additional check and may be omitted; the segmented scan remains mandatory. The segmented scanner has a 180-second internal budget per block; the direct scanner defaults to 300 seconds per block, configurable with `--independent-seconds`. Exceeding a budget is failure, never partial credit. The bundled sibling checks `floor=2426` in both integer recurrences and is not counted as a new cell.
