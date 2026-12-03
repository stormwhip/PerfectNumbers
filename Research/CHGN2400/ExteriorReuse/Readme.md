# Exact q10 f10.h228 exclusion using disjoint return pricing

The [standard-library replay](Replay.py) excludes exact components `19^46`, `Q46^10`, `4098026841288271^10`, and `23^228` in an odd perfect integer `N≤10^2400`, where `Q46=(19^47−1)/18`. No result for any other cell is assumed.

The [certified h232 factors](../ExteriorFactors/Primes.jsonl) are checked again and charged only at their actual exact valuations. They reduce the raw linear exterior progression from `46827371136817609320716134667202` terms to 896. Only seven candidates survive the exact-depth check, Fermat witness and simple return budget. For a hypothetical linear Euler prime `q` outside `XD`, the odd part of each required return factor outside `XD` is disjoint from the square-completion support on `D` and also coprime to `q`. Thus the verified completion price can multiply the part of the return supported outside `D`, after checking its consistency with exact `X`. Six candidates exceed this product bound.

The seventh is `q=114·23^145−1`, with net return 3. It must be assumed prime only conditionally, since it is an Euler candidate. At this candidate the remaining budget beyond `q` and the baseline completion price is 514. Ordinary 3 has even exponent:

- `v₃≥6` costs at least `3^6=729`.
- `v₃=2` forces 13 by `σ(3²)=13`. Since 13 is outside `XDq` and ordinary, the cost is at least `3²·13²`.
- `v₃=4` forces two further 11-adic contributions by `σ(3⁴)=121`. The baseline already prices `11²` in the final number: one 11 in `D` and one in the explicitly named parity multiplier. The original fixed-σ valuation of 11 is one (as follows from its exact deficit and absence from `X`), so combined with `σ(3⁴)` it forces `11³`, hence `11⁴` by ordinary parity. The incremental price above the baseline is `3⁴·11²`.

The replay covers all nonlinear returns (1,181 lifted roots), and all internal linear windows (65 wide calls, 392 direct probes). Internal coverage uses 422 historical h212 bands and three h210 direct bands only. No new lattice or later f16 archive was needed. The scoped f10 row now has **110** remaining heights, one fewer than the preceding [f10/f12 packet](../ExteriorFactors/Readme.md). f10.h226 still leaves 98,772,030,293 raw exterior terms after the same price and is not claimed; no f12 claim is made here.

```text
python -I -S -B Research/CHGN2400/ExteriorReuse/Replay.py 228
```
