# Exact prescreen for a larger outside-source-only domain

Use the [overlap-safe cap](<Q12ExteriorOverlapProof.md>) and the same certified `R14`. Let `M=2·19^a q^j`, so `π=Mt−1≥(M−1)t`, and define `C=1+floor(B/(X·Z·R·(M−1)²))`. Each eligible `t` is odd and coprime to `19q`; it is below the separately certified roughness, so it cannot include a prime of `Z`. Define `T` as the product of the even completions of the exact prime powers in `t`.

* **Disjoint emitter:** the cost from `T` and `r^h>2π/3` gives the necessary integer inequality `2t²T≤3C`.
* **Shared emitter:** if `r^e||t`, let `D=r^e` and `S=T/r^{e+(e mod 2)}`. The exact congruence lower bound from the prior proof gives `r^h>π(D(r−2)+1)/r`, so the necessary inequality is `t²(D(r−2)+1)S≤rC`.

The scanner rejects on mass only when the disjoint inequality and **every** shared inequality fail. Segment-sieve the odd `t` using every prime through the square root of its segment endpoint. Every remaining cofactor is thus 1 or prime. To avoid overflow, the backend compares the cost against integer `C` quotients by `t²`, rather than multiplying all the factors together. With `t≤2·10^9`, the full square completion is at most `t²<2^64`; subsequent unsigned 128-bit terms have headroom, including `rC`. In practice scanner costs are relaxed using `(M−1)t`, so no case is lost from rounding. All unpriced candidates undergo exact GMP base-2 Fermat; passing candidates are not asserted prime and instead undergo the exact overlap-height and disjoint-root checks.

The [C++ prescreen](<Q12OutsidePrescreen.cpp>) and [Python verifier](<VerifyQ12OutsidePrescreen.py>) independently reproduce the 122 disjoint-root rows of a prior full `(28,7)` replay. The domain partition there is `2,187,677 = 1,999,777 small-divisor + 135,498 prescreen + 51,146 Fermat failures + 1,256 exact survivors`. For `(26,7)` both the scan and exact final root/overlap arithmetic completed with exit 0. All `110,914,424` eligible multipliers in the cap `234,152,672` partition as `101,400,029` exact small-divisor, `7,424,884` exact factor-cost prescreen, `2,040,228` exact Fermat failures and `49,283` final checked entries; `2,163` needed complete root rows. The original independently replayed cold transcript SHA256 is `94d7385ae640bbc79e7ceab8f3e4e6f10e1d197898ad5d381a982732a5245d43`. The necessary outside-source domain now has exactly 66 levels (`j=6,a=7..46`; `j=7,a=0..25`). This does not alter the unrestricted q^12 open count, 195. The `--part FIRST LAST` option is explicitly a partial domain, not a full-level proof.

```sh
c++ -O3 -std=c++17 Q12OutsidePrescreen.cpp -lgmp -o /tmp/PNQ12OutsidePrescreen
python -I -S -B VerifyQ12OutsidePrescreen.py --scanner /tmp/PNQ12OutsidePrescreen --workers 4 --level 26
```
