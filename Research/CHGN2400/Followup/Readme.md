# Repeated internal divisors and the sparse `(13,618)` Euler window

Let `A=Φ619(13)=(13^619−1)/12`. This packet separately certifies a stronger multiplicity bound and applies it to an open, explicitly sparse subdomain. It does **not** assume that `A` is actually sparse or squarefree.

## Unconditional integer result

If `r>1` is a positive integer with `r²|A`, then **`v13(r²+r+1)≤89`**. The previous [repeated-divisor bound](../../Session20261126/Anonymous/AnonymousGuard.md#L13-L15) excluded depth ≥125. This proof is distinct from the [parent's depth-166 bound](../Readme.md) on every divisor regardless of multiplicity, and from the [Euler position pilot](../EulerPilot/Readme.md).

For any prime divisor of `A`, order 619 for 13 follows from the prime index and `13≢1 mod 619`, and so every divisor is `1 mod 1238`. At depth ≥90, exactly two simple cubic roots lift modulo `13^90`. The checker rebuilds both CRT classes modulo `1238·13^90`, checking unit conditions, and exhausts `2≤r≤⌊√A⌋`. This time no reciprocal class is needed, because the square itself divides `A`.

In a window, center the progression variable and write `r=s(x₀+w)+a`. Put `f(w)=w+c`, `c≡x₀+a·s⁻¹ (mod A)`. At a true divisor `r²|A` and `r|f(w)`. With `u≥1`, the degree-`j` row is

```
k=min(j,2u);  A^(u−floor(k/2)) · w^(j−k) · f(w)^k .
```

Every row evaluates to a multiple of `r^(2u)` at any true solution. A nonzero polynomial is certified by triangular integer lattice membership and the strict `L¹` coefficient bound on the centered interval. Its exact integer roots are computed by the [parent engine](../Verify.py), then tested for square divisibility. A shift or repeated modular root is not treated as an empty result. The [archive](Repeated.json.gz) and [stdlib verifier](VerifyRepeated.py) cover every progression index with adjacent intervals and no gaps. [Optional FLINT discovery](DiscoverRepeated.py) is not trusted by the replay.

## Scoped payoff in the open key

Assume a canonical odd perfect `N≤10^2400` with `13^618∥N`, the canonical bans `7,11,19,31`, **at most two distinct primes in `A`**, and **external linear Euler** `q∤A`, `α=1`. Set `s=v13(q+1)`. Then `s≥133`; if `s≥395`, **every** ordinary row emitting `q` has its base in `A`. The upper endpoint `s≤532` is the [accepted historical bound](../../AstraFinalAfternoon2400/ElevenThirteen/FinalReceipt.md#L19-L19), not reproved here. The old [unrestricted shape test](../../AstraFinalAfternoon2400/Propagation/Anonymous13.md#L5-L10) required `s≥460` to force internal emitters; the new result strengthens that implication by 65 depths **only under the sparse assumption**.

### Prices and support bookkeeping

1. Every prime factor of `A` is a unit modulo 13. If both support primes had order 3 and primitive depth ≥2, then `A³≡1 mod 169`, regardless of multiplicity. The checker certifies the contrary, so at most one internal ordinary row can supply more than 2 units. Indeed order 1 emits only a length shift `k=v13(h+1)≤2`; order 3 at primitive depth ≤1 adds a shift at most 1. These bounds follow from bare size: `13^618·1239^(13³−1)>B`, and for order 3 a shift ≥2 requires `h≥506`; `1239∤A` and `13^618·2477^506>B`. All ordinary orders other than 1 and 3 are even modulo 13 and cannot divide the odd length. Designate one existing row with 13-flow ≤2 as the low row. The other row, if it exists, contributes its actual flow `u` (even when `u≤2`); set `u=0` only if no other row exists. The parent lattice cap and exact LTE give `0≤u≤165`; if the shift is positive, `h≥38`, and `r²+r+1<2r²` forces `u≤82` by the exact comparison `13^618·13^(19·82)>2^19 B`. Thus `u≥90` is unshifted and of order 3.
2. At an internal prime of primitive order-three depth `t`, exact product/gcd for the lifted CRT classes proves `r>10^5·13^t` through `t=165`. If `u≥90`, the new lattice packet additionally forces `v_r(A)=1`. An ordinary exponent is at least 2, so there is a top-up `K=10^5·13^u` beyond the compulsory `A`. For smaller `u`, take `K=1`. This is not an extra charge on the whole row already inside `A`.
3. Ordinary primes outside `A` pay `13^(2v)` for total 13-flow `v`, up to one global factor `U=2771`. For primitive cubic depth `t`, a prime less than `13^t` must be a least Hensel representative. For each candidate, apply only necessary elementary prime tests (small proper divisors and a base-2 Fermat contradiction), retain the maximum ratio `13^(2t)/r²` per distinct base, then multiply all retained ratios. For order-one flow, `h≥13^k−1` pays the shift directly. At order 3, `h≥3·13^k−1`, so `h−2≥3(13^k−1)` pays the shift in addition to the two units allocated to primitive flow. The checker validates these comparisons for all possible `k` and the product of the seven retained ratios.
4. Put `Y=13^s`, `Q=max(5,2Y−1)`, `v=max(0,618−s−2−u)`, `T=13^618·A·Q`. The fixed row gives no 13. Since `q` is outside `A` and linear, the disjoint charges require `T·K·13^(2v)≤B·U`.
5. If a particular exterior ordinary row emits `q` and has 13-flow `j`, its output is divisible by `q·13^j`. Hence its actual prime power is `>2q·13^j/3`. Apply the ordinary price only to the **other** exterior rows. Because `j+2max(0,v−j)≥v`, this gives the necessary inequality `2T·Q·K·13^v≤3B·U`. The comparison is made for each possible such row, so it excludes all exterior emitters, not just one particular choice. At least one emitter exists because the fixed root row and Euler row do not emit this external prime.

The [exact replay](VerifySparse.py) enumerates `0≤s≤532` and `0≤u≤165` without assuming a prime realization of any remaining pair. Keeping all inputs identical except for the multiplicity cutoff gives this controlled comparison:

| Squared-divisor cutoff | Necessary `s` interval | `s` interval where an exterior emitter has not been excluded |
|---:|---:|---:|
| Historical 125 (matched control) | 63–532 | 63–429 |
| New 90 | **133–532** | **133–394** |

Thus the lattice improvement removes 70 depths in this sparse Euler subdomain and advances forced internality by 35 depths in this matched calculation. These are different statements and should not be added. The historical depth-125 control is a comparison, not a dependency of the new proof. The live unrestricted key and shard remain open; no count of actual Euler bases or emitters is inferred.

## Replay

The [certificate](Repeated.json.gz) has 62 windows, 501,471 bytes, and SHA-256 `8bc89a4910629bebd10bb7e5217fad1d3df025f14fd1660e9af2d0bbf2a12e51`.

```text
python -I -S -B Research/CHGN2400/Followup/VerifyRepeated.py
python -I -S -B Research/CHGN2400/Followup/VerifySparse.py
python -I -S -B Research/CHGN2400/Followup/TestRepeated.py
```
