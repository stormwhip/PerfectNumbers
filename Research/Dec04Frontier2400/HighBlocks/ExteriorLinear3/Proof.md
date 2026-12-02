# Small exterior zero-return emitter: exponent at most 38 at the linear origin

Scope: `(31,268):f102` with `N≤10^2400`, bans `7,11,19`, and Euler `q∥N` with `q∤D=AC`, `q>10^8`. Assume `(v₃₁(q+1),v₃₂₂₉(q+1))=(0,0)`. Let `r^h` be its unique ordinary emitting row, and assume `r≤10^8` and `σ(r^h)` has zero return at both fixed targets. These assumptions concern the **particular** Euler emitter, not the other ordinary rows. Then **`h≤38`** and **`ord_q(r)` is an odd divisor of `h+1≤39`, greater than one**. No origin closure is claimed.

## Finite budget on the exact emitter input

Use `X,A,C,D` and `Y=31^268·3229^101` as in the [exterior proof](../ExteriorLinear/Proof.md). Because exactly one actual ordinary row supplies the exterior linear Euler prime, removing that row and pricing it separately is legitimate. Its zero target return leaves the full ordinary demand `Y` to the other ordinary rows. Apply the [leave-one-emitter-out premium](../ExteriorLinear2/Proof.md) `>10^30` to the **other** small rows, the historical `1/8` reserve to the internal ordinary rows, and the raw `39/20` loss ceiling `2^297` at scale 20 to the uncharged exterior rows. Do not use the two rebates here. Unlike a bound based only on `σ(r^h)`, this account pays the exact `r^h` separately:

```
F (q*r^h)^40 ≤ H,
F = X^40 D^5 Y^78 10^1200,
H = B^40 2^594.
```

The exact joint cap is `W=floor((H/F)^(1/40))=12573336849685673179724354311367478522820441284883378`. Because `q≥10^8+1`, `h≥94` is impossible even for `r=3`. For `h≥40`, `r≥13` is impossible, and the only eligible smaller primes are 3 and 5 (7 and 11 are banned). Hence `h≥40` reduces to 39 affordable `(r,h)` pairs. This is a structural exponent cap, not a scan of `q` up to the prior `1.38·10^26` bound.

## Exact remaining high rows and a distinct mandatory owner

Ten of the 39 rows emit a banned prime or have nonzero fixed-target return. For each of the other 29 complete geometric sums, the [verifier](Verify.py) multiplies its full listed prime factorization and proves each factor (deterministic 64-bit primality below `2^64`, explicit Pocklington certificates above it). No probable-prime result enters the cold proof. The only possible `q` are factors with exact multiplicity one, congruent to `1 mod4`, exterior to `XD`, passing `(q+1)` bans and origin, satisfying the lower size requirement and `q*r^h≤W`. This leaves eleven exact `(r,h,q)` triples.

For each triple the verifier finds its stated mandatory large ordinary satellite `t`, a certified prime dividing `σ(r^h)` or `(q+1)/2`. In all eleven cases `t>10^8`, `t∤DX`, and `t` is distinct from `q,r` and banned primes. Thus it does not overlap the internal reserve, the leave-one-out small premium, or the separately paid emitter. Its actual ordinary input relative to its own true supply can be charged using the [exact ordinary net minimizer](../../../Dec02Frontier2400/FastOriginNet.py), with remaining ordinary rows priced by the **raw** loss bank. The exact minimum is of `(t^a)^20/g_t^39` over all affordable permitted ordinary even exponents `a`; at scale 40 any claimed weight is squared. The verifier checks

```
F (q*r^h)^40 numerator(net_t)^2 > H denominator(net_t)^2
```

for every candidate. The right-hand condition is a strict excess over the full budget. The raw bank bounds arbitrary subsets, so removing `t` for this charge does not buy its input twice; no ordinary premium has already paid it. This excludes the entire `h≥40` tail in scope.

Finally `q>r` implies `r` is a nonzero nonidentity residue modulo `q`. As `q|σ(r^h)`, its order divides the odd `h+1`, so `3≤ord_q(r)≤39`, and `q≡1 mod (4·ord_q(r))`. This does not assert that the remaining orders or heights are realized.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/Verify.py
```
