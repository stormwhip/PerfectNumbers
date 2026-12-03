# Two anonymous blocks: exact LTE, frozen scope, and joint ordinary rows

## Frozen obligations, not closure counts

The checkout baseline is `d35ca7c7bdc27399138926c367ee94b59239d031`. For canonical `(31,268)` with `7,11,19∤N`, the sole open first exponent is `v₃₂₂₉(N)=102` (75/76 excluded; [checkpoint](../../AstraFinalAfternoon2400/Checkpoint.md#L14-L16)). Set `B=10^2400`, `P=31`, `S=3229`, `X=P^268 S^102`, `A=Φ269(P)/S`, `C=Φ103(S)`, `D=AC`. Use the already certified disjoint, non-prime-power blocks, each `R=10^11+1` rough ([two-block input and reserve](../../DualKeyBreakthrough2400/Theory/Narrow.md#L3-L9)). The fixed inputs emit exactly one copy of `S` and no `P`, leaving true deficits `(268,101)`.

- The [Dec02 linear ledger](../../Dec02Frontier2400/Readme.md#L21-L23) gives `q<13·10^580` and 23,881 open **double-positive linear coordinate cells** at its stated grid settings, not 23,881 actual Euler bases, and not all axes/origin. The [axis replay](../../Dec02Frontier2400/AxisNineProof.md#L9-L13), [double-positive replay](../../Dec02Frontier2400/Reserve8FiveProof.md) and [origin ninth replay](../../Dec02Frontier2400/Origin09Proof.md) restrict the Euler exponent to `{1,5}`, with exponent 5 only when `gcd(q+1,PS)=1`.
- In the fifth-power origin, the old near census below `10^7` covers only `q≡1 mod3` for `q>1000` (its step 84 starts at 1009). Do not propagate the old blanket `q>10^7` sentence. The later [V22 audit and receipts](../../ProofTreeV22/ResidualEuler.md#L26-L50) exclude four specific smaller omitted bases and 4,677 of 5,860 pairs in three disjoint intervals from `10^7` to 11,800,000; 1,183 in those intervals are not closed by that packet. The old zero-**true**-return high tail `q>10^8` is separate, as are positive true return classes. The completed [fifth-layer cover](../FifthLayer.md) now settles every one of these historical leftovers; the above paragraph records the pre-increment baseline, not the current frontier.
- For `(13,618)`, the [accepted endpoint receipt](../../AstraFinalAfternoon2400/ElevenThirteen/FinalReceipt.md#L19-L19) gives `v₁₃(q+1)≤532`. The [position proof](../../LiteratureBreakthrough2400/Thirteen.md#L5-L18) forces `α=1` for `v₁₃(q+1)≥160` and exteriority for `≥177`. The [internal cubic bound](../../LiteratureBreakthrough2400/ThirteenQuadratic.md) gives `v₁₃(Φ₃(r))≤361` in `Z=Φ619(13)`; the [frozen roughness](../../GeminiMorning2400/Proof.md#L145-L146) is `2·10^9`. Those are three different quantities; none is an entire-key closure.

## Exact flow and length corrections

For any odd prime `p` and input row `r^a`, put `n=a+1`. If `p|r`, its output `1+r+⋯+r^a` is 1 modulo `p`. Otherwise put `d=ord_p(r)`. Then

\[
 v_p(\sigma(r^a))=\begin{cases}
 v_p(n)&d=1,\\
 0&d>1,\ d\nmid n,\\
 v_p(r^d-1)+v_p(n)&d>1,\ d\mid n.
 \end{cases}
\]

Indeed `σ=(r^n−1)/(r−1)`; at order one LTE cancels the denominator; at order greater than one the denominator is a unit and LTE on `(r^d)^(n/d)` gives the last case, since `p∤d`. Thus on any positive `q+1` axis the Euler return is **exactly** `v_p(q+1)+v_p(α+1)` (order 2 divides the even length). A zero `q+1` coordinate supplies no order-two contribution, not necessarily zero return. For `α=1` the return is exactly the `q+1` pair. For `α=5`, `n=6` and the targeted nontrivial orders are 2, 3, 6; the factors are `q+1`, `q²+q+1`, `q²−q+1`. Neither target divides 6. At an origin each target can still receive from one of its two quadratic factors. Example `q=6671113, α=5` has `v₃₁(q+1)=0`, `ord₃₁(q)=6`, `v₃₁(σ(q⁵))=1`; this is arithmetic, not an OPN witness.

For several targets, exact order restrictions share the **same** length: if `L` is the least common multiple of the required nontrivial orders and `k_p=v_p(n)` at designated coordinates, the joint divisor of `n` is `lcm(L,∏p^k_p)`. Reject if `v_p(L)>k_p` where equality of index valuation is required. Do not multiply `L` by that whole product unless coprime; e.g. `r=127,n=7` has order 7 modulo 43 and order 1 modulo 7, and supplies both without requiring `49|n`. The simultaneous length correction is never larger than the corresponding target-supported part of `n`. Each actual row is paid once. Its actual returned valuations nevertheless add across different outputs, because `2N=∏σ(r^a)`.

In `(13,618)` an ordinary row in `Φ619(13)` has `h≤184` by frozen roughness and `13^618 r^h≤B`. Its order-one flow is at most 2. At order three, a nonzero 13-index shift forces `39|h+1`, hence `h≥38`, and the shift is at most 1 since `3·13²>185`. With `U=floor((B/13^618)^(1/38))`, exact comparison gives `13·(U²+U+1)<13^82`, so such shifted order-three rows supply at most 81 copies of 13. Thus a CHGN cubic primitive cutoff at any threshold `≥82` applies unchanged to **true** supply for the order-three family; this does not speak to other odd orders.

For example, whatever the position of `q`, write `c=v_q(D)` and `M_q=P^iS^j` with **true** pair `(i,j)` of the Euler output. Then `XD·q^(α−c)·σ(q^α)/(2M_q) | N`. Indeed the q-support of `σ(q^α)` is empty; fixed target support is stripped from it; and residual output products at all other primes multiply rather than take an lcm. Also `v₂(σ(q^α))=1` by `q≡α≡1 mod4`. This pays only the Euler top-up; it cannot be multiplied by an independent bound that has already bought overlapping factors. If both `q+1` coordinates are positive, `M_q=31^i3229^j·V` with here `i,j` denoting the `q+1` pair and `V|(α+1)`; for a crossed coordinate use its actual order, not this formula.

## Checked joint ordinary bound at `(31,268):f102`

For any actual nonfixed ordinary row `r^h` with `r|Z` for `Z∈{A,C}`, put `a=v₃₁(σ(r^h))`, `b=v₃₂₂₉(σ(r^h))`. If **both** are positive, then the checked condition is

\[
    10^4(2\ell\,31^a3229^b)^3\le Z,
    \qquad \ell=269\ (A),\;103\ (C).
\]

The comparison is against the [historical single-axis bounds](../../AstraFinalAfternoon2400/Overnight31268/REPORT.md#L269-L329) `b≤57` or `52` on cubic primitive depth; those alone cannot bound the two coordinates at once. The existing [internal Euler tables](../../UnifiedEvening2400/C/README.md#L11-L22) concern `q≡−1` classes, not these ordinary exact odd orders. The [joint ordinary pricing envelope](../../DualKeyBreakthrough2400/Theory/Narrow.md#L5-L9) covers a low-price subset of classes, not this cap across all affordable internal rows. Below-cube verification here uses an exact divisor enumeration, not a transfer of Lenstra's above-cube count. This result is distinct from simultaneous CHGN **single-target** cubic caps in the companion work, and gives no extra whole-cell or key closure count.

**Orders and index.** The period contribution `r≡1 mod 2ℓ` follows since every prime factor in a block has order exactly the prime cyclotomic length `ℓ`: order one would force `r=ℓ` and base `1 mod ℓ`, excluded here. As `R≤r` and `Xr^h|N`, exact integer comparisons give `h≤149`. The odd orders beyond 1 at the two targets are `[3,5,15]` and `[3]` in the affordable length range. If `31∤h+1`, both positive coordinates are primitive and exact LTE has no shift at either target. If `31|h+1`, positive 3229 supply forces order 3 there (3229 never divides `h+1`); hence `h≥92` and, from `h+1≤150`, the 31 order is 1 or 3. In the latter case both primitive target powers divide one integer `r²+r+1`; in the former only the 3229 power is needed. Their true product is at most `31·(U²+U+1)` where `U=floor((B/X)^(1/92))` and `v₃₁(h+1)=1`. The verifier checks this bound is safely below the claimed cutoff in both blocks. Ignoring the index-one case would miss real allowed row shapes.

**Complete finite replay.** In the unshifted case, build all 37 + 33 minimal weighted positive pairs `(a,b)` for which the displayed inequality fails; the larger finite rectangle `(268,101)` is covered by dominance. For each pair and relevant order, use all simple Hensel lifts of exact order, intersect by CRT with `r≡1 mod 2ℓ`, and limit to `[R,min(floor(Z/R),floor((B/X)^(1/(lcm(d₃₁,3)−1))))]`. The `Z/R` bound follows because `Z` is composite and hence the true prime row has cofactor at least `R`. The exact replay checks 148 + 132 divisor windows (118,145 dyadic boxes, 1,657,218 line values), 42 direct tests, and 1,638 classes removed by the base interval. Direct division or the [frozen exact dyadic divisor routine](../../UnifiedEvening2400/C/Divisors.py) rejects every affordable class, including both signs of every quadratic discriminant. The `limit` bounds the dyadic x range; replay explicitly intersects the returned divisors with the remaining full interval. No base in the empty classes is dropped by a probable-prime filter. See the [receipt](JointReceipt.json) and [checker](VerifyJoint.py).

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/VerifyJoint.py
```
