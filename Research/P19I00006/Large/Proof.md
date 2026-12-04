# Canonical `(19,18)`: first fibers at `t ≥ 30`

**New whole-fiber exclusions:** `30, 33, 36, 37, 38, 40, 42`; **OPEN in this scope:** none. The bound is `N ≤ 10^2400`; `Q = σ(19^18) = 109912203092239643840221` and `t = v_Q(N)` is exact. There are no canonical smaller-prime bans for this key. The starting live residual in scope is `[30,33,36,37,38,40,42]` in the [LowKeys proof](../../Dec04Frontier2400/LowKeys/Proof.md). Values outside that list are already excluded or outside the arithmetic-live domain; none are new claims here.

## Uniform screen and proof selection

The same exploratory V22 settings (600 nodes, depth 8, 3 s, trial 75000, forest head 32; factor-bank hints only for search) returned OPEN in all seven fibers, with respectively `287,226,200,246,152,236,196` unresolved leaves. A deeper V22 run at `38` also did not finish. Explicit weight-two valuation pricing and separate forest growth yielded the complete proofs below. These exploratory searches are not acceptance premises.

## Integer weight-two pricing

The [price checker](Price.py) uses the proved prime `Q` and a fully factored `Q−1` to establish two statements, for every capped valuation `a≤41`:

* Any ordinary power `r^e` within the global bound, with even `e`, pays `r^e ≥ Q^(2a)` for `a=min(41,v_Q(σ(r^e)))`.
* If `r^(4k+1)` is the Euler prime power, then `σ(r^(4k+1))=(r+1)σ((r²)^(2k))`. The square atom pays `r^(4k) ≥ Q^(2a)` for `a=min(41,v_Q(σ((r²)^(2k))))` (trivial at `k=0`).

To see completeness, the index `L=e+1`, or `2k+1`, is odd and strictly below `Q` under the size bound. If the ordinary base `r` or atom base `r²` is `1 mod Q`, its sigma is `L mod Q` and supplies nothing. Otherwise its order `o` modulo `Q` must be an odd divisor of `Q−1` dividing `L`. No index LTE gain is possible (`Q∤L`), so the valuation is that of `r^o−1` or `r^(2o)−1`. The exponent floor in base `r` is `E=o−1` or `2(o−1)`. Modulo `Q` enumerate primitive order-`o` roots using the certified cyclic generator; for the atom include both signs (these are exactly the roots whose squares have order `o`). Each root is simple and has one Hensel lift per level. If `r^E<Q^(2a)`, then for `a≤H` the base occurs as its own residue at level `a`, since `E≥2`; for `a>H`, it occurs at level `H=ceil(82/E)` since `r^E<Q^82`. This justifies the computed lift cap `min(41,ceil(82/E))`. Direct modular evaluation computes the actual capped valuation for every candidate; the checker accepts zero exceptions only after removing provably composite bases via divisibility or a Fermat witness. The fixed bases `19,Q` are never exterior suppliers.

These statements stay true with any smaller valuation cap. For even `t`, with `i=min(t−1,v_Q(r_E+1))`, the distinct ordinary powers and the Euler atom together pay `Q^(2(t−1−i))`: the fixed rows supply exactly one `Q`, and capping any atom at `t−1` cannot reduce the sum below the remaining demand. The remaining Euler linear cost is at least `max(5,2Q^i−1)`.

## Complete arithmetic proofs

* **`t=37`:** `Q` already occupies the Euler slot (`Q≡37≡1 mod 4`). All other rows paying the unmet supply `36` are ordinary. The root lower bound is `19^18 Q^(37+72) > 10^2534`.
* **`t=33`:** Euler is also fixed. Four distinct mandatory ordinary primes dividing `σ(Q^33)/2` have zero possible `Q` supply and their squares multiply the weight-two bound. The largest, `5521838991802805552462341`, is proved prime by Pocklington with complete `n−1` factorization. Its exponent is either `≥4`, giving an extra square, or `2`, requiring the squares of two fresh primes dividing its sigma. These also have zero `Q` supply. Both strict bounds exceed `B`, with decimal floors `2416,2436`.
* **`t=42`:** the price and Euler linear cost force `i≥21`. Write `X=19^18Q^42`, `D=σ(Q^42)`, and `M=Q^21`. Both `XD(2M−1)>B` (Euler exterior) and `X(2M−1)^5>B` (nonlinear exponent) are strict. For any internal Euler prime `r_E | D`, `r_E≡−1 (mod M)` forces `D/r_E≡−D (mod M)`. Even the least positive representative already exceeds `D/(2M−1)`, so no internal Euler remains.
* **`t=40`:** the same argument uses `M=Q^20` after counting proved zero-`Q` ordinary mass. The forced primes `83,86272283,139054888204987` occur once in `D=σ(Q^40)` and are ordinary by `3 mod 4`. For each, exponent `2` forces distinct fresh named satellites from its square sigma; exponent `≥4` pays at least a fourth power. For `83` the fourth power is refined into exact exponent `4` (another proved sigma satellite) and exponent `≥6`. For `i≥1` the Euler prime is larger than every named prime, so the named fresh factors are also ordinary. The product `K` of local minimum full costs is disjoint from all `Q` suppliers. Its quotient `F` by the product of the three forced roots counts only mass beyond `D`. The unadorned price already rejects `i=0`; the improved price rejects `1…19`. The remaining windows fail `XDF(2M−1)>B` (exterior), `X(2M−1)^5>B`, or the same strict internal complement test.

All constants and divisibilities are in the [arithmetic certificate](Certificate.json); the checker validates the primalities, factor distinctness, zero-supply predicates, exact strict inequalities, and finite window coverage.

## Complete forests

The [t30 forest](P19f30.forest.json.gz) has five roots and 833 edges, with no added bans. The [t38 forest](P19f38.forest.json.gz) has ten roots, 61 edges, and the abundance-derived ban `5`. Cold replay invokes the scope-independent [forest checker](../Small/Replay.py) to verify the root and prime evidence, unique parent ownership, any abundance bans, and both exact integer forest recurrences. No search-side hints or large-prime oracle are used on replay.

## Zero-supply forest closes t36

With `D=σ(Q^36)`, the known roots `57584685673,3247740871027` divide `D` exactly once and cannot supply `Q` as ordinary primes. Their squares multiply the price bound for `i≥1`, which first restricts `i=min(35,v_Q(r_E+1))` to `i≥5`. The [zero-supply forest](P19f36.zero-forest.json.gz) then supplies 484 owned edges. Every named vertex is proved prime, smaller than `2Q^5−1` (hence ordinary), unable to supply `Q` as an ordinary prime, and outside `D` except the two roots. The recurrence charges **only named prime powers**, assigning each child to a unique parent output and never charging an anonymous sigma factor. The resulting minimum `K` exceeds `10^336`; dividing out the two exact occurrences in `D` gives the extra beyond-`D` lower bound `F`. Thus `K` can multiply the weight-two price (disjoint ordinary support) and `F` can multiply a bound already including `D`, but these two combined tests are separate, not stacked.

For internal Euler the two named roots divide the complement, allowing the affine residue test on `D/(57584685673·3247740871027)`. If the Euler exponent is `α`, the combined tests use `X K (2Q^i−1)^α Q^(2(35−i))` and `X D F (2Q^i−1)^(α−1)` for internal Euler (or `X D F (2Q^i−1)^α` for exterior). The combined price rejects every `i≤17`. The internal complement excludes all `i≥18`, and the exterior bound `X D F (2 Q^18−1)>B` excludes every `i≥18` outside `D`. Every larger legal Euler exponent only raises these costs. Thus both Euler locations have no surviving windows.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Large/Replay.py
```
