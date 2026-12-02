# Conditional 1/7: mixed ordinary supports and a separate Euler refund

This is a follow-up to the [matched window comparison](ReserveComparison.md). It proves a stronger reserve on a specified subset of actual internal ordinary owners and applies it to a fifth-power Euler subregion, without claiming a universal `1/7` reserve or any whole Euler cell. Inputs are the canonical `(31,268), v₃₂₂₉(N)=102`, bans `7,11,19`, `N≤B=10^2400`, fixed powers `X=31^268·3229^102`, and certified coprime rough non-prime-power blocks `A,C`, `D=AC`, `R=10^11+1`. Use the [old 1/8 ordinary reserve](../../Dec02Frontier2400/Reserve8Proof.md), the [net premium](../../Conserved2400/D/Proof.md#L13-L23), and [Nielsen's applicable bound](../../LiteratureBreakthrough2400/LeakagePricing.md#L13-L13).

## Eligible ordinary rows

For an ordinary internal prime power `r^h`, put `c=v_r(D)>0` and `m=31^a3229^b` for its **true** sigma return. Call it good if `h≥4`, or if `h=2` and `m≤10^54`. Each good row satisfies `r^(h−c/7)≥m^(39/20)`.

**High rows.** The bound `X R^h≤B` gives `h≤149`, so 3229 cannot divide `h+1`, and the 31-index correction is at most 1. The possible odd orders modulo 31 and 3229 are respectively `{1,3,5,15}` and `{1,3}`. If no primitive factor contributes, `m≤31`; this permits even `h≥4`. If any order-three factor contributes but no higher order contributes to 31, both cubic primitive contributions divide the **same** `F(r)=r²+r+1`, so `m≤31F(r)<62r²`, and `h≥8` since `3|h+1` and this is a high ordinary row. If 31 order 5/15 contributes and 3229 order three does not, `m≤31² r` from Nielsen (the index correction here is zero since `5·31>150`). With a contributing 3229 cubic on top, `m<2·31²r³` and `h≥14` because `15|h+1`. In these last two cases `r≤max(A,C)<10^1000` and 31 is a nonexceptional small target for Nielsen. The checker verifies all four bounds by comparing `R^(120h₀−273e)>K^273` for the corresponding `m≤K r^e`, `h≥h₀`. Since `c≤h`, this proves the claimed reserve. High rows are not checked by importing or charging a square row.

**Square rows.** Here `c=1` or 2. Both positive target coordinates are cubic, and there is no length correction because `h+1=3`. The zero return has price 1. For every positive mass `m≤10^54` use all exact order-three Hensel roots at its positive coordinate heights, CRT with `r≡1 mod 2ℓ`, and `r^c|Z` in the designated block `Z`. The only possible new deficient interval is

```
floor((m^312−1)^(1/(20(16−c)))) < r ≤ floor((m^273−1)^(1/(20(14−c))))
```

The lower bound uses the old proved ordinary `1/8` inequality itself, not a relaxed upper endpoint of a previous enumeration. Intersect this interval with `r≥R`, `r^c≤Z/R`. If `Z=r^c k`, then `k` belongs to the unique reciprocal class `Zr^(−c) mod 2ℓm`. Verify the shorter entire side, testing exact roots and the original residue when using a cofactor. The [cold checker](VerifyMixedReserve.py) tests 2,591 new intervals with 20,431,926 divisions (maximum shorter side 120,102), and finds no hit. No modulus threshold, conjectural factorization, or probable-prime filter is used. In particular **all** internal ordinary rows pay `1/7` if every internal ordinary square is low-return in this sense.

## Product on disjoint supports

Let `G=∏r^c` over the good **ordinary** internal owners; in particular `q∤G`. Keep the historical `1/8` reserve on all other ordinary internal owners and give only these good owners the extra share `1/7−1/8=1/56`. If `c_E=v_q(D)`, the combined support reserve is exactly

\[
D^{1/8}G^{1/56}q^{-c_E/8}.
\]

The factor `q^α` is paid once, separately from that reserve. When `q` is exterior, `c_E=0`; when internal, `c_E≤α` and the relaxed combined Euler payment is `q^(7α/8)`. **Do not** multiply the result by either `D` or a second full ordinary or Euler price. The good share can instead be bounded using just an identified subset of the good owners; no independence of output supports is assumed.

For the following application take the frozen `39/20` ordinary price and the certified `10^42` net premium for `q>10^8`, with improved exterior loss bound `2^237` at scale 20. The internal rows are handled entirely by their reserve inequalities. Only the small ordinary rows with active $C_r=\max(1,r^h/m_r^2)>1$ are removed from the generic bank and charged $C_rm_r^{39/20}\le r^h$; all other small ordinary rows stay in the bank. The active premium rows are outside the rough blocks. The improved rebate parents and children are likewise exterior, and the paid children exceed `10^8`, so are not among the premium's small owners. Moreover none can be the particular Euler row in this application: the [historical verifier](../../Dec02Frontier2400/VerifyOrigin05Small.py#L20-L29) checks their incompatibility with the zero-return fifth-power Euler case; the new checker verifies that none can satisfy the three specified positive true-return classes and Euler-origin conditions. Thus the old reserve/premium bank is applied to disjoint ordinary groups and only the Euler refund changes with location.

## Observable gain against the old scalar

Suppose `α=5`, `q>10^8`, `gcd(q+1,31·3229)=1`, and the **actual** return of `σ(q^5)` is one of the following pairs. With `Y=31^268·3229^101`, `M=31^i3229^j` for that actual pair, a necessary comparison for exterior Euler is

```
X^280 D^35 G^5 (Y/M)^546 q^1400 10^11760 ≤ B^280 2^(14·237).
```

For internal Euler replace exponent 1400 by 1225. At `q≥R`, the internal test fails in all three pairs even at `G=1`: **this is an old `1/8` scalar exclusion**, not new credit. For exterior Euler, compare exactly at `q₀=10^8+1`; these are the least integer powers of ten giving uniform thresholds at this endpoint (not asserting no tighter thresholds via congruences):

| Actual return pair `(i,j)` | Sufficient good prepaid share to exclude the exterior Euler row |
|---|---:|
| `(1,0)` | `G≥10^118` |
| `(2,0)` | `G≥10^281` |
| `(0,1)` | `G≥10^339` |

Thus it suffices to exhibit disjoint good ownership of the indicated prepaid mass. The full ordinary `1/7` hypothesis above implies `G=D` for an exterior Euler base, so implies each threshold. As a strict scalar comparison, the checker certifies that the arithmetic candidates `100002337` at `(1,0)` and `100012753` at `(2,0)` pass the named **old scalar** at the same premium and loss but fail at `1/7` (both lie below `R`, hence exterior). They are prime by trial division and meet the checked Euler residue, ban and origin conditions; they are not perfect-number witnesses and might fail other historical tests. No claim of non-overlap with every historical Euler argument is made.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/VerifyMixedReserve.py
```
