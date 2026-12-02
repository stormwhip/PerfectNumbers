# A separate cutoff for emitter return exactly 31

In the `(31,268):f102` fiber with the canonical bans and size horizon, let `q∥N` be exterior to `DX`, with `q>10^8`. Assume the **actual** Euler return is `M=1`, and its unique ordinary emitter `r^h` is exterior to `DX`, with `r≤10^8` and actual emitter return `K=31`: `v₃₁(σ(r^h))=1` and `v₃₂₂₉(σ(r^h))=0`. Then

**`q < 405141826917385152628390728`.**

This is a separate nonzero-return subcase, not covered by the height cap or upper bands for `K=1`. No assumption `h≤38` is used.

## Joint budget and exact two-prime output

Use the [same disjoint accounting](Proof.md) and [small leave-one-emitter-out premium](../ExteriorLinear2/Proof.md). The reserve, raw loss bank and leave-one-out premium apply on the same disjoint groups. Since the exact chosen ordinary row supplies 31, the other rows have fixed-target demand `Y/31` instead of `Y`; the Euler row supplies neither target. Retaining the actual emitter input gives `F(qr^h)^40 ≤ H·31^78`, with the same `F,H` as in the zero-return calculation. Thus `q·r^h≤W₃₁=10176673794913301053442132082844331243374117808113230231`.

The odd integer `σ(r^h)/q` is divisible by 31, since `q≠31`. If it is greater than 31, it is at least 93. But `σ(r^h)<3r^h/2≤3W₃₁/(2q)`. For every `q≥Q=1+floor(sqrt(W₃₁/62))`, this is incompatible with `σ(r^h)≥93q`. Therefore `σ(r^h)=31q` in the proposed tail. This is a product of **two distinct primes**, not an output allowed a second power of 31.

## Rule out the length without a length census

Let `n=h+1≥3` be odd. Every nontrivial divisor `d|n` contributes `Φ_d(r)>1` to `σ(r^h)`: since `r≥3`, each complex root of unity is at distance at least `r−1>1`, and the polynomial is positive. Consequently `n` has at most two nontrivial divisors. If `n` is composite it must be `ℓ²` with `ℓ` prime (a product of two different primes has at least three nontrivial divisors, as does a higher prime power). Now `Φ_{ℓ²}(r)=1+r^ℓ+r^{2ℓ}>31`, so `Φ_ℓ(r)=31`. For `ℓ≥5`, the geometric sum at even the base 3 is at least 121. At `ℓ=3` the equality forces `r=5`, but the complementary factor is then 15751, far below `Q`.

If `n=ℓ` is prime, use `31|Φ_ℓ(r)`. If `r≡1 mod31`, reduction of the geometric sum shows `ℓ=31`; LTE moreover gives valuation exactly one for this prime length. This length requires `r≥32`, while even `31^30·Q>W₃₁`. If `r` is not 1 modulo 31, it cannot be 0 modulo 31 (the output would be 1), and its exact order modulo 31 is `ℓ`. Hence `ℓ|30`, leaving 3 or 5. Length 3 has full output at most `1+10^8+10^16<Q`. For length 5, `Φ₅(r)≡1 mod4` for odd `r`, but `31q≡3 mod4` because `q≡1 mod4`. All lengths are excluded.

The [arithmetic verifier](Mixed31.py) checks the endpoint, the monotone arithmetic comparisons and the prime-length alternatives without guessing emitter bases or factoring any Euler output.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/Mixed31.py
```
