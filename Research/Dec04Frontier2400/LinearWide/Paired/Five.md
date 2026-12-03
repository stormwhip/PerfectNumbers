# Exterior linear Euler: accepted full fifth reserve and the 139-digit cutoff

**Theorem.** For canonical `(31,268)`, `31^268·3229^102 | N ≤ 10^2400`, on the remaining linear Euler fiber with the canonical bans, `q∤AC` and `10^139 < q < 10^537`. This proves no key or shard closure. We do not consume the 536 or smaller upper comparisons. The stronger lower bound is on the actual Euler, not an assumption on its supplier or its cofactor.

1. Verify the [frozen K140 internal exclusion](Internal140.py) and its original 30/958 position domains. K150 is proved before exteriority and before any lower floor above the near exclusion; it is not bought by the later `q>10^139`.
2. Apply [full ordinary reserve 1/5](../../HighBlocks/FullReserve5.py) to all of A and C precisely because `q∤D`. For `M=31^i 3229^j` and `q=2Mk−1`, the new scalar price is `X^40 D^8 (Y/M)^78 10^6000 q^40 ≤ 2^474 B^40`. The [exact projection](Grid7.py) uses integer powers, not decimal cutoffs. It closes 1,801 entire low coordinates, 1,672 of them doubly positive; it contains every one of the earlier 1/7 scalar cuts (804/720) and 30 disjoint 1/7 unique-source cuts (28 positive, 167 multipliers) hence these are not cumulative additions. The earliest scalar position is `(77,5)`, `2M−1 >10^132`. The original three 537 high bands (32 cells) and the subsequent fourth band (14 more) are disjoint and counted separately. No location-only predicate is credited as a whole positive cell.
3. Exhaust the original axes and all 22,193 possible positive coordinates, restricting `q≤10^139`, the rebated price and necessary congruences only. [ExteriorFloor.py](ExteriorFloor.py) reconstructs the **67** actual Fermat-surviving candidates; it does not require a primality conjecture or any historic 1/7 whole-cell receipt for these 67. For each individually, the unique ordinary supplier branches are exhausted as in [Exterior.md](Exterior.md). The *arbitrary single-row* supplier calculation uses the raw 594 rather than 474 at scale 40. Full fifth reserve keeps `D^8`; for `r|D` subtract its own prepayment `8c` (or weaken to `32h≤40h−8c`, since `c≤h`), for `r∤D` use `40h`. Missing an affordable large-exterior satellite is handled by refunding one extra full weight; missing a small supplier removes one actual compulsory row and all its outputs. The source thresholds K75/K85 use the frozen K135 `q>10^58` predecessor, not this new q bound. The six candidates under the mixed `A:1/7, C:1/5` bound through `10^113` are an intermediate check, not required for the full 1/5 conclusion.

### Cold replay

From the repository root, assertions enabled, Python stdlib only:

```
python -I -S -B Research/Dec04Frontier2400/HighBlocks/FullReserve5.py
python -I -S -B Research/Dec04Frontier2400/LinearWide/Paired/Internal140.py
python -I -S -B Research/Dec04Frontier2400/LinearWide/Paired/ExteriorFloor.py 139 --mode five --prove
python -I -S -B Research/Dec04Frontier2400/LinearWide/Paired/Replay.py --workers 3
```

[Replay.py](Replay.py) includes both the source-specific debts and uniform price chain, historical CHGN and mixed-ordinary checks, large and small supplier omission, and the exact surviving set. The upper cut is strict 537; [Residual.json](Residual.json) separates strict actual-q and coordinate-only lower bounds. Partial `--part sets` is bookkeeping only, not proof of component arithmetic.
