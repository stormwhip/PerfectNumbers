# Assisted `(7,24):f18:g10`: one whole second fibre closed

For odd perfect `N≤10^2400`, take the exact rows `7^24`, `31280679788951^18`, and `P^10`, where `P=1459180622460730357595416187071631`, with `19∤N`. This result excludes **every completion of the whole second fibre `g=10`**. It does not exclude a whole first fibre, key, or shard.

A bounded ECM discovery run (family `1:2118289`, stage bounds `275000,1500000000`) found `q=184114989462427` in `σ(P^10)/(11·23)`. Replay uses deterministic 64-bit primality and exact integer divisibility rather than the discovery output. This makes `q` compulsory with positive even exponent. The best axis in the previous local trial had 61 compatible heights; `q` has **22** under the parent ban `19∤N` and **14** after the [independently authenticated local absence of 3](../Round9/AssistEighteenG10.md). The naked strict tail starts at 90. Heights below 90 missing from the baseline compatible domain are rejected by the exact arithmetic split, not assumed impossible because forests did not mention them.

| Disposition on the baseline domain | `v_q(N)` |
|---|---|
| `3∤N` removes the height | 2, 8, 14, 20, 26, 32, 38, 44 |
| Empty compulsory-height join | 40 |
| Strict exact forest | 4, 6, 10, 12, 16, 18, 22, 24, 28, 30, 34, 36, 42 |
| Unresolved | none |

For height 40, direct checked prime divisors of its sigma force `83,821,4019,82493,153942127`, in addition to the distinct compulsory `11,23,2551,2801`. The [arithmetic verifier](EighteenTen.py) enumerates each compulsory exponent from its already-forced valuation through a monotone bare size cutoff, permits only Euler-compatible exponents, and recursively checks exact forbidden-prime, abundancy, saturation, and size constraints. At each node `X·D` is mandatory stock; each still-unassigned ordinary prime with exactly one unit in `D` needs at least one additional power. Multiplying these distinct unspent powers gives a safe lower bound. The height-40 tree is empty after 114 checked nodes; hitting the work cap cannot certify an empty tree. Alternative pivot cuts from this verifier overlap and are not counted as new whole fibres.

The [packet](EighteenTenPacket.json) contains 301 ECPP subjects, all used. The optional [forest screen](EighteenTenSearch.py) and [packet builder](EighteenTenPack.py) are discovery tools and are not imported by the cold adapter. For each forest the [cold adapter](EighteenTenReplay.py) checks exact coverage from the ban-19 baseline and independently proves the inherited ban 3; Compose and MaskedForest must give equal integer lower bounds strictly above `10^2400`. Two decimal floors display as `2400`, but the strict integer comparisons pass. The [receipt](EighteenTenReceipt.json) identifies packet SHA-256 `b267e6a214bee986416db0b58a1867e7da2fd2381d6c72e05b71c69087f50c43`.

```powershell
python -I -S -B Research/CounterexampleGuidedTheoremDiscovery/Round10/EighteenTenReplay.py
```
