# Linear internal Euler: origin is tractable for a price bound, not divisor exhaustion

Scope: canonical `(31,268)` under `N≤10^2400`, same first fiber `3229^102∥N` and bans `7,11,19`, with Euler `q∥N` and `q|D=AC`. Use `X,A,C,R` as in the [parent note](../BaselineAndLTE.md) and `Y=31^268·3229^101`. Here the true return of `σ(q)` is exactly the two valuations of `q+1`. We do not reduce positive heights with a divisor lattice or double-count existing internal-position controls.

## Origin: exact refund and a strict conditional gain

The linear assumption gives **`v_q(D)=1`**, not just `q|D`, and the Euler input is fully prepaid as a divisor of `D`. To use the fractional pricing bank one must nevertheless multiply the whole Euler input `q` by the reserve refund `q^(−1/8)`. The ordinary owners do not include `q`. Put `G` equal to the prepaid product of the qualifying ordinary owners in the [mixed reserve](../MixedReserve.md) (all ordinary high rows and square rows with true return mass at most `10^54`). The remaining prepaid ordinary mass is `D/(qG)`. Apply `1/7` to the qualifying part and `1/8` to the rest, independent of overlapping **outputs**. The exact joint support charge with Euler input is

\[
  qG^{1/7}(D/(qG))^{1/8}=q^{7/8}D^{1/8}G^{1/56}.
\]

Use the historical exterior bank and net premium `10^42` at `q≥R>10^8`, as in the [interior fifth-power proof](../InternalFifth/Proof.md#1-price-the-actual-internal-multiplicity-then-bound-both-target-returns). At the linear origin the reserve comparison is

```
X^280 D^35 Y^546 10^11760 q^245 G^5 ≤ B^280·2^(14·237).
```

The old `1/8` comparison is recovered with `G=1`. Its exact origin cap is `624943340284124559938914566348211180326363120`. With any certified qualifying share, the exact minimum integer power of ten for the left monotone cutoff is as follows (no new claim that a specific share exists):

| Euler lower cutoff | Sufficient good prepaid share to exclude its upper tail |
|---:|---:|
| `10^30` | `10^725` |
| `10^35` | `10^480` |
| `10^40` | `10^235` |
| `10^41` | `10^186` |
| `10^42` | `10^137` |
| `10^43` | `10^88` |
| `10^44` | `10^39` |

If all internal ordinary owners qualify, then **`G=D/q`** exactly; substituting *before* taking the root gives exponent **240**, not 245. This yields the stricter upper cap `1043168291252727478201022429332`, with no additional assumption on the ordinary cofactor's factorization. One must not substitute `G=D` in the internal case.

## Ranking and obstacle

1. **Origin with certified ordinary-good cofactor:** this is the cleanest useful strengthening because no Euler return is deducted. However the canonical block constraint gives only `q≡1 mod 4ℓ` (`ℓ=269` or 103). The old scalar leaves roughly `5.81·10^41` or `1.52·10^42` raw progression positions. Even the all-good cap leaves roughly `9.69·10^26` or `2.53·10^27` raw positions. These are relaxed search widths, not prime candidates or realizability claims. The reciprocal cofactor faces the same small modulus and is vastly larger: at the all-good endpoint `Z/q` exceeds `10^326` in either block. Neither a direct scan nor an off-the-shelf large-modulus divisor certificate is justified from this information alone.
2. **Axes:** the same old cap replaces `Y` by `Y/(31^i3229^j)` and hence worsens as the return grows. Example decimal floors: 78 at `(10,0)`, 76 at `(0,4)`, 162 at `(0,15)`, and 271 at `(0,29)`. Reciprocity already removes the `A` location when `i>0`. Positive-coordinate divisor tables, old or in parallel, are not revisited here; a smaller scalar alone is not a difference against them.
3. **Three-high control only:** if the three high ordinary bases are `3,31,3229`, then the third row's exact return is zero except `h=806` with one 3229. Taking it out of the ordinary bank and paying its full `3^h`, while **dropping** the overlapping `10^42` premium, excludes `h=806` and gives `h≤150`. The checker additionally verifies ordinary square-to-ban chains on every even `104≤h≤150`, giving `h≤102` as an independent arithmetic control. But the [historical full three-high proof](../../../UnifiedEvening2400/F/ThreeHigh.md) already excludes all of this slice, and the [four-high proof](../../../UnifiedEvening2400/D/H4/FinalTheorem.md) also leaves only `H≥5`. This control earns zero new closure credit and must not be used as a live provider restriction.

The [exact checker](Verify.py) verifies the reserve ledger arithmetic, the quantitative widths, and the old-domain control locally. No live whole origin or axis coordinate is claimed closed, and no historical module was changed.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/InternalLinear/Verify.py
```
